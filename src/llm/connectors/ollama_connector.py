#!/usr/bin/env python3
"""
Ollama Connector - Local LLM integration for GPU-accelerated inference
Optimized for conversational AI with streaming support

Connection: http://ollama:11434 (Docker internal) or http://localhost:11434 (external)
Models: llama3.1:8b, qwen2.5:7b, mistral:7b
"""

import asyncio
import aiohttp
import json
import logging
import time
from typing import Dict, Any, List, Optional, AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import lru_cache
import hashlib

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

@dataclass
class OllamaModelConfig:
    """Configuration for an Ollama model"""
    
    # Model identification
    name: str
    
    # Context and generation
    context_length: int = 4096
    num_predict: int = -1  # -1 = infinite
    num_ctx: int = 2048
    
    # Sampling parameters
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1
    
    # Performance settings
    num_gpu: int = 1  # Number of GPU layers
    num_thread: int = 8
    use_mmap: bool = True
    use_mlock: bool = False
    
    # Stop sequences
    stop: List[str] = field(default_factory=list)
    
    # Timeout
    timeout: int = 300  # seconds
    
    def to_ollama_options(self) -> Dict[str, Any]:
        """Convert to Ollama API options format"""
        return {
            "temperature": self.temperature,
            "top_p": self.top_p,
            "top_k": self.top_k,
            "repeat_penalty": self.repeat_penalty,
            "num_predict": self.num_predict,
            "num_ctx": self.num_ctx,
            "num_gpu": self.num_gpu,
            "num_thread": self.num_thread,
            "stop": self.stop
        }


@dataclass
class CacheEntry:
    """Cache entry for responses"""
    response: str
    timestamp: datetime
    model: str
    tokens: int
    
    def is_expired(self, ttl_seconds: int = 300) -> bool:
        """Check if cache entry is expired"""
        return (datetime.now() - self.timestamp).total_seconds() > ttl_seconds


# ============================================================================
# OLLAMA CONNECTOR
# ============================================================================

class OllamaConnector:
    """
    Connector for Ollama local LLM server.
    
    Features:
    - Streaming and non-streaming generation
    - Model management and loading
    - GPU optimization
    - Response caching
    - Performance tracking
    - Automatic retries
    
    Usage:
        connector = OllamaConnector(base_url="http://localhost:11434")
        
        # Non-streaming
        result = await connector.generate(
            prompt="What is AI?",
            model="llama3.1:8b"
        )
        
        # Streaming
        async for token in connector.generate_stream(
            prompt="Explain quantum physics",
            model="llama3.1:8b"
        ):
            print(token, end='', flush=True)
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        default_model: str = "llama3.1:8b",
        max_retries: int = 3,
        cache_enabled: bool = True,
        cache_ttl: int = 300
    ):
        """
        Initialize Ollama connector.
        
        Args:
            base_url: Ollama server URL
            default_model: Default model to use
            max_retries: Max retry attempts for failed requests
            cache_enabled: Enable response caching
            cache_ttl: Cache time-to-live in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.default_model = default_model
        self.max_retries = max_retries
        self.cache_enabled = cache_enabled
        self.cache_ttl = cache_ttl
        
        # Model cache
        self._loaded_models: Dict[str, bool] = {}
        
        # Response cache
        self._response_cache: Dict[str, CacheEntry] = {}
        
        # Performance tracking
        self._request_count = 0
        self._total_latency = 0.0
        self._total_tokens = 0
        self._errors = 0
        
        # Session for connection pooling
        self._session: Optional[aiohttp.ClientSession] = None
        
        logger.info(f"OllamaConnector initialized: {base_url}")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session"""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=300)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session
    
    async def close(self):
        """Close HTTP session"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    def _get_cache_key(self, prompt: str, model: str, config: OllamaModelConfig) -> str:
        """Generate cache key for request"""
        key_data = f"{prompt}:{model}:{config.temperature}:{config.top_p}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _get_cached_response(self, cache_key: str) -> Optional[str]:
        """Get cached response if available and not expired"""
        if not self.cache_enabled:
            return None
        
        entry = self._response_cache.get(cache_key)
        if entry and not entry.is_expired(self.cache_ttl):
            logger.debug(f"Cache hit: {cache_key}")
            return entry.response
        
        return None
    
    def _cache_response(
        self,
        cache_key: str,
        response: str,
        model: str,
        tokens: int
    ):
        """Cache a response"""
        if not self.cache_enabled:
            return
        
        self._response_cache[cache_key] = CacheEntry(
            response=response,
            timestamp=datetime.now(),
            model=model,
            tokens=tokens
        )
        
        # Clean up expired entries
        if len(self._response_cache) > 1000:
            self._cleanup_cache()
    
    def _cleanup_cache(self):
        """Remove expired cache entries"""
        expired_keys = [
            key for key, entry in self._response_cache.items()
            if entry.is_expired(self.cache_ttl)
        ]
        for key in expired_keys:
            del self._response_cache[key]
        
        logger.debug(f"Cache cleanup: removed {len(expired_keys)} expired entries")
    
    async def _ensure_model_loaded(self, model: str) -> bool:
        """
        Ensure model is loaded in Ollama.
        
        Args:
            model: Model name (e.g., "llama3.1:8b")
            
        Returns:
            True if model is loaded
        """
        if model in self._loaded_models:
            return True
        
        try:
            session = await self._get_session()
            
            # Check if model exists
            async with session.get(f"{self.base_url}/api/tags") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = [m["name"] for m in data.get("models", [])]
                    
                    if model in models:
                        self._loaded_models[model] = True
                        logger.info(f"Model available: {model}")
                        return True
                    else:
                        logger.error(f"Model not found: {model}")
                        logger.info(f"Available models: {models}")
                        return False
                else:
                    logger.error(f"Failed to check models: {resp.status}")
                    return False
        
        except Exception as e:
            logger.error(f"Error checking model: {e}")
            return False
    
    async def _retry_request(
        self,
        request_func,
        *args,
        **kwargs
    ):
        """
        Retry a request with exponential backoff.
        
        Args:
            request_func: Async function to retry
            *args, **kwargs: Arguments to pass to function
            
        Returns:
            Result from successful request
            
        Raises:
            Exception if all retries fail
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return await request_func(*args, **kwargs)
            
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(
                        f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}. "
                        f"Retrying in {wait_time}s..."
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"All {self.max_retries} attempts failed")
        
        raise last_exception
    
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        config: Optional[OllamaModelConfig] = None,
        system: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a response from Ollama (non-streaming).
        
        Args:
            prompt: User prompt
            model: Model name (uses default if None)
            config: Model configuration
            system: System prompt
            use_cache: Whether to use response cache
            
        Returns:
            Response dict with 'response', 'tokens', 'latency', etc.
            
        Example:
            result = await connector.generate(
                prompt="What is the capital of France?",
                model="llama3.1:8b"
            )
            print(result['response'])  # "The capital of France is Paris."
        """
        model = model or self.default_model
        config = config or OllamaModelConfig(name=model)
        
        # Check cache
        if use_cache:
            cache_key = self._get_cache_key(prompt, model, config)
            cached = self._get_cached_response(cache_key)
            if cached:
                return {
                    "response": cached,
                    "model": model,
                    "tokens": 0,
                    "latency": 0.0,
                    "tokens_per_second": 0.0,
                    "cached": True
                }
        
        # Ensure model is loaded
        if not await self._ensure_model_loaded(model):
            raise ValueError(f"Model not available: {model}")
        
        async def _do_generate():
            start_time = time.time()
            
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": config.to_ollama_options()
            }
            
            if system:
                payload["system"] = system
            
            session = await self._get_session()
            
            async with session.post(
                f"{self.base_url}/api/generate",
                json=payload
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    latency = time.time() - start_time
                    tokens = data.get("eval_count", 0)
                    response_text = data.get("response", "")
                    
                    # Update metrics
                    self._request_count += 1
                    self._total_latency += latency
                    self._total_tokens += tokens
                    
                    # Cache response
                    if use_cache:
                        self._cache_response(cache_key, response_text, model, tokens)
                    
                    return {
                        "response": response_text,
                        "model": model,
                        "tokens": tokens,
                        "latency": latency,
                        "tokens_per_second": tokens / latency if latency > 0 else 0,
                        "cached": False
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"Ollama error ({resp.status}): {error}")
        
        try:
            return await self._retry_request(_do_generate)
        except Exception as e:
            self._errors += 1
            logger.error(f"Ollama generation error: {e}")
            raise
    
    async def generate_stream(
        self,
        prompt: str,
        model: Optional[str] = None,
        config: Optional[OllamaModelConfig] = None,
        system: Optional[str] = None
    ) -> AsyncIterator[str]:
        """
        Generate a streaming response from Ollama.
        
        Args:
            prompt: User prompt
            model: Model name
            config: Model configuration
            system: System prompt
            
        Yields:
            Token strings as they are generated
            
        Example:
            async for token in connector.generate_stream("Count to 5"):
                print(token, end='', flush=True)
        """
        model = model or self.default_model
        config = config or OllamaModelConfig(name=model)
        
        if not await self._ensure_model_loaded(model):
            raise ValueError(f"Model not available: {model}")
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": config.to_ollama_options()
        }
        
        if system:
            payload["system"] = system
        
        try:
            session = await self._get_session()
            
            async with session.post(
                f"{self.base_url}/api/generate",
                json=payload
            ) as resp:
                if resp.status == 200:
                    async for line in resp.content:
                        if line:
                            try:
                                chunk = json.loads(line)
                                if "response" in chunk:
                                    yield chunk["response"]
                                if chunk.get("done", False):
                                    break
                            except json.JSONDecodeError:
                                logger.warning(f"Failed to decode chunk: {line}")
                else:
                    error = await resp.text()
                    raise Exception(f"Ollama streaming error ({resp.status}): {error}")
        
        except Exception as e:
            self._errors += 1
            logger.error(f"Ollama streaming error: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        config: Optional[OllamaModelConfig] = None
    ) -> Dict[str, Any]:
        """
        Chat completion (multi-turn conversation).
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name
            config: Model configuration
            
        Returns:
            Response dict
            
        Example:
            messages = [
                {"role": "user", "content": "Hello!"},
                {"role": "assistant", "content": "Hi! How can I help?"},
                {"role": "user", "content": "What's the weather?"}
            ]
            result = await connector.chat(messages)
        """
        model = model or self.default_model
        config = config or OllamaModelConfig(name=model)
        
        if not await self._ensure_model_loaded(model):
            raise ValueError(f"Model not available: {model}")
        
        start_time = time.time()
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": config.to_ollama_options()
        }
        
        try:
            session = await self._get_session()
            
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    latency = time.time() - start_time
                    tokens = data.get("eval_count", 0)
                    
                    self._request_count += 1
                    self._total_latency += latency
                    self._total_tokens += tokens
                    
                    return {
                        "response": data.get("message", {}).get("content", ""),
                        "model": model,
                        "tokens": tokens,
                        "latency": latency,
                        "tokens_per_second": tokens / latency if latency > 0 else 0
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"Ollama chat error ({resp.status}): {error}")
        
        except Exception as e:
            self._errors += 1
            logger.error(f"Ollama chat error: {e}")
            raise
    
    async def list_models(self) -> List[Dict[str, Any]]:
        """
        Get list of available models.
        
        Returns:
            List of model dicts with name, size, modified, etc.
        """
        try:
            session = await self._get_session()
            
            async with session.get(f"{self.base_url}/api/tags") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("models", [])
                else:
                    logger.error(f"Failed to list models: {resp.status}")
                    return []
        
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    async def pull_model(self, model: str) -> bool:
        """
        Pull/download a model.
        
        Args:
            model: Model name to pull
            
        Returns:
            True if successful
        """
        try:
            session = await self._get_session()
            
            payload = {"name": model}
            
            async with session.post(
                f"{self.base_url}/api/pull",
                json=payload
            ) as resp:
                if resp.status == 200:
                    logger.info(f"Successfully pulled model: {model}")
                    return True
                else:
                    error = await resp.text()
                    logger.error(f"Failed to pull model: {error}")
                    return False
        
        except Exception as e:
            logger.error(f"Error pulling model: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get performance statistics.
        
        Returns:
            Stats dict with metrics
        """
        avg_latency = self._total_latency / self._request_count if self._request_count > 0 else 0
        avg_tokens_per_sec = self._total_tokens / self._total_latency if self._total_latency > 0 else 0
        
        return {
            "total_requests": self._request_count,
            "total_tokens": self._total_tokens,
            "avg_latency": avg_latency,
            "avg_tokens_per_second": avg_tokens_per_sec,
            "errors": self._errors,
            "error_rate": self._errors / self._request_count if self._request_count > 0 else 0,
            "loaded_models": list(self._loaded_models.keys()),
            "cache_size": len(self._response_cache),
            "cache_enabled": self.cache_enabled
        }
    
    def clear_cache(self):
        """Clear response cache"""
        self._response_cache.clear()
        logger.info("Response cache cleared")


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

async def create_ollama_connector(
    base_url: str = "http://localhost:11434",
    default_model: str = "llama3.1:8b"
) -> OllamaConnector:
    """
    Factory function to create Ollama connector.
    
    Args:
        base_url: Ollama server URL
        default_model: Default model
        
    Returns:
        Initialized OllamaConnector
    """
    connector = OllamaConnector(base_url=base_url, default_model=default_model)
    
    # Verify connection
    models = await connector.list_models()
    if not models:
        logger.warning("No models found in Ollama. You may need to pull models.")
    else:
        logger.info(f"Ollama connected. Available models: {[m['name'] for m in models]}")
    
    return connector


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_ollama():
        """Test Ollama connector"""
        
        print("Testing Ollama Connector...")
        
        # Create connector
        connector = await create_ollama_connector()
        
        try:
            # Test model listing
            print("\n1. Listing models...")
            models = await connector.list_models()
            for model in models:
                print(f"  - {model['name']} ({model.get('size', 'unknown size')})")
            
            # Test generation
            print("\n2. Testing generation...")
            result = await connector.generate(
                prompt="What is 2+2? Answer in one word.",
                model="llama3.1:8b"
            )
            print(f"  Response: {result['response']}")
            print(f"  Latency: {result['latency']:.2f}s")
            print(f"  Tokens/sec: {result['tokens_per_second']:.1f}")
            
            # Test streaming
            print("\n3. Testing streaming...")
            print("  Response: ", end='')
            async for token in connector.generate_stream(
                prompt="Count from 1 to 5",
                model="llama3.1:8b"
            ):
                print(token, end='', flush=True)
            print()
            
            # Test chat
            print("\n4. Testing chat...")
            messages = [
                {"role": "user", "content": "Hello!"},
                {"role": "assistant", "content": "Hi! How can I help?"},
                {"role": "user", "content": "What's your name?"}
            ]
            result = await connector.chat(messages, model="llama3.1:8b")
            print(f"  Response: {result['response']}")
            
            # Test cache
            print("\n5. Testing cache...")
            start = time.time()
            result1 = await connector.generate("What is 2+2?")
            time1 = time.time() - start
            
            start = time.time()
            result2 = await connector.generate("What is 2+2?")
            time2 = time.time() - start
            
            print(f"  First call: {time1:.3f}s (cached: {result1.get('cached', False)})")
            print(f"  Second call: {time2:.3f}s (cached: {result2.get('cached', False)})")
            
            # Stats
            print("\n6. Performance stats:")
            stats = connector.get_stats()
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        finally:
            await connector.close()
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_ollama())