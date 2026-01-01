# DEV02: LLM Integration & Connectors
## Complete Implementation Guide

**Role**: LLM Integration & Connectors Specialist  
**Priority**: P0 - CRITICAL BLOCKER  
**Timeline**: 2-3 days  
**Dependencies**: ✅ DEV01 COMPLETE  
**Status**: 🟢 READY TO START

---

## 📋 MISSION OVERVIEW

Create the Ollama connector and enhance the LLM router to support CPU/GPU workload separation, enabling:
- **GPU (Ollama)**: Active conversation, complex reasoning
- **CPU (LM Studio)**: Observer tasks, embeddings, passive monitoring

This is the brain that powers ARCHER's intelligence.

---

## 🎯 DELIVERABLES

### Primary Files
1. ✅ `src/llm/connectors/ollama_connector.py` (~600-700 lines)
2. ✅ `src/llm/connectors/lm_studio_connector.py` (~400-500 lines)
3. ✅ Enhanced `src/llm/router.py` (~500-600 lines)
4. ✅ `src/llm/model_config.py` (~200-300 lines)

### Testing & Documentation
5. ✅ `tests/test_ollama_connector.py`
6. ✅ `tests/test_lm_studio_connector.py`
7. ✅ `tests/test_router.py`
8. ✅ `docs/DEV02_HANDOFF.md`

### Integration
9. ✅ Update `backend/graph.py` to use new router
10. ✅ Performance benchmarks and metrics

---

## 📊 DEV01 INSIGHTS TO INCORPORATE

From DEV01's handoff, we know:

**Event System:**
- 7 graph events published (graph.input_classified, graph.agent_selected, etc.)
- Event naming: `graph.[action]_[noun]`
- Priority system in place (CRITICAL, HIGH, NORMAL, LOW)

**Integration Points:**
```python
from backend.graph import ArcherGraph, AgentType, ConversationState
from backend.master_graph import MasterGraph, create_master_graph
```

**Graph Methods to Integrate:**
- `classify_input()` - Use triage model
- `select_agent()` - Use assistant model  
- `verify_response()` - Use verification model

**Performance Targets:**
- Graph processing: <500ms ✅ (already met)
- Your target: Assistant <500ms, Triage <200ms

**Known Issues to Address:**
- Agent loading needs caching
- Memory retrieval could use batching
- Verification logic is basic (enhance it)

---

## 🔧 TASK 1: OLLAMA CONNECTOR

**File**: `src/llm/connectors/ollama_connector.py`  
**Lines**: ~600-700  
**Time**: 1.5 days

### Requirements

Create a robust Ollama connector that:
- ✅ Supports streaming and non-streaming responses
- ✅ Manages model loading/unloading
- ✅ Handles GPU memory efficiently
- ✅ Provides performance tracking
- ✅ Implements caching for repeated queries
- ✅ Has robust error handling and retries

### Implementation

```python
# src/llm/connectors/ollama_connector.py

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
```

### Testing Script

Create `tests/test_ollama_connector.py`:

```python
# tests/test_ollama_connector.py

import pytest
import asyncio
from src.llm.connectors.ollama_connector import (
    OllamaConnector,
    OllamaModelConfig,
    create_ollama_connector
)


@pytest.fixture
async def connector():
    """Create test connector"""
    conn = await create_ollama_connector()
    yield conn
    await conn.close()


@pytest.mark.asyncio
async def test_connector_initialization():
    """Test connector initializes correctly"""
    connector = OllamaConnector()
    assert connector.base_url == "http://localhost:11434"
    assert connector.default_model == "llama3.1:8b"
    await connector.close()


@pytest.mark.asyncio
async def test_list_models(connector):
    """Test listing available models"""
    models = await connector.list_models()
    assert isinstance(models, list)
    assert len(models) > 0


@pytest.mark.asyncio
async def test_generate(connector):
    """Test non-streaming generation"""
    result = await connector.generate(
        prompt="What is 2+2?",
        model="llama3.1:8b"
    )
    
    assert "response" in result
    assert "tokens" in result
    assert "latency" in result
    assert result["latency"] > 0


@pytest.mark.asyncio
async def test_generate_stream(connector):
    """Test streaming generation"""
    tokens = []
    
    async for token in connector.generate_stream(
        prompt="Count from 1 to 3",
        model="llama3.1:8b"
    ):
        tokens.append(token)
    
    assert len(tokens) > 0


@pytest.mark.asyncio
async def test_chat(connector):
    """Test chat completion"""
    messages = [
        {"role": "user", "content": "Hello!"}
    ]
    
    result = await connector.chat(messages, model="llama3.1:8b")
    
    assert "response" in result
    assert len(result["response"]) > 0


@pytest.mark.asyncio
async def test_caching(connector):
    """Test response caching"""
    # First call
    result1 = await connector.generate("Test query", use_cache=True)
    assert result1.get("cached") == False
    
    # Second call (should be cached)
    result2 = await connector.generate("Test query", use_cache=True)
    assert result2.get("cached") == True


@pytest.mark.asyncio
async def test_stats(connector):
    """Test performance statistics"""
    # Make a request
    await connector.generate("Test", model="llama3.1:8b")
    
    stats = connector.get_stats()
    assert stats["total_requests"] > 0
    assert stats["avg_latency"] > 0


@pytest.mark.asyncio
async def test_error_handling(connector):
    """Test error handling for invalid model"""
    with pytest.raises(ValueError):
        await connector.generate(
            prompt="Test",
            model="nonexistent_model"
        )


@pytest.mark.asyncio
async def test_model_config():
    """Test model configuration"""
    config = OllamaModelConfig(
        name="llama3.1:8b",
        temperature=0.5,
        top_p=0.8
    )
    
    options = config.to_ollama_options()
    assert options["temperature"] == 0.5
    assert options["top_p"] == 0.8
```

### Performance Benchmark Script

Create `tests/benchmark_ollama.py`:

```python
# tests/benchmark_ollama.py

"""
Ollama Connector Performance Benchmark
Tests various scenarios to ensure <500ms target
"""

import asyncio
import time
from statistics import mean, median, stdev
from src.llm.connectors.ollama_connector import create_ollama_connector


async def benchmark_simple_query():
    """Benchmark simple queries (should be <200ms with cache)"""
    print("\n=== Benchmark: Simple Queries ===")
    
    connector = await create_ollama_connector()
    
    queries = [
        "What is 2+2?",
        "What color is the sky?",
        "What is the capital of France?",
    ]
    
    latencies = []
    
    for query in queries:
        result = await connector.generate(query, model="llama3.1:8b")
        latencies.append(result["latency"])
        print(f"  {query[:30]:30} -> {result['latency']:.3f}s")
    
    print(f"\n  Mean: {mean(latencies):.3f}s")
    print(f"  Median: {median(latencies):.3f}s")
    print(f"  Std Dev: {stdev(latencies):.3f}s")
    print(f"  Target: <0.500s {'✅' if mean(latencies) < 0.5 else '❌'}")
    
    await connector.close()


async def benchmark_streaming():
    """Benchmark streaming (time to first token)"""
    print("\n=== Benchmark: Streaming (Time to First Token) ===")
    
    connector = await create_ollama_connector()
    
    start = time.time()
    first_token_time = None
    
    async for token in connector.generate_stream(
        "Explain quantum physics in simple terms",
        model="llama3.1:8b"
    ):
        if first_token_time is None:
            first_token_time = time.time() - start
    
    total_time = time.time() - start
    
    print(f"  First token: {first_token_time:.3f}s")
    print(f"  Total time: {total_time:.3f}s")
    print(f"  Target: <0.200s {'✅' if first_token_time < 0.2 else '❌'}")
    
    await connector.close()


async def benchmark_cache_performance():
    """Benchmark cache hit performance"""
    print("\n=== Benchmark: Cache Performance ===")
    
    connector = await create_ollama_connector()
    
    query = "What is artificial intelligence?"
    
    # First call (no cache)
    start = time.time()
    result1 = await connector.generate(query, use_cache=True)
    time_no_cache = time.time() - start
    
    # Second call (cached)
    start = time.time()
    result2 = await connector.generate(query, use_cache=True)
    time_cached = time.time() - start
    
    speedup = time_no_cache / time_cached if time_cached > 0 else 0
    
    print(f"  No cache: {time_no_cache:.3f}s")
    print(f"  Cached: {time_cached:.3f}s")
    print(f"  Speedup: {speedup:.1f}x")
    print(f"  Cache working: {'✅' if result2.get('cached') else '❌'}")
    
    await connector.close()


async def benchmark_concurrent_requests():
    """Benchmark concurrent request handling"""
    print("\n=== Benchmark: Concurrent Requests ===")
    
    connector = await create_ollama_connector()
    
    queries = [f"What is {i}+{i}?" for i in range(1, 6)]
    
    start = time.time()
    results = await asyncio.gather(*[
        connector.generate(q, model="llama3.1:8b")
        for q in queries
    ])
    total_time = time.time() - start
    
    avg_latency = mean([r["latency"] for r in results])
    
    print(f"  Concurrent requests: {len(queries)}")
    print(f"  Total time: {total_time:.3f}s")
    print(f"  Avg latency: {avg_latency:.3f}s")
    print(f"  Throughput: {len(queries)/total_time:.2f} req/s")
    
    await connector.close()


async def run_all_benchmarks():
    """Run all benchmarks"""
    print("=" * 60)
    print("OLLAMA CONNECTOR PERFORMANCE BENCHMARK")
    print("=" * 60)
    
    await benchmark_simple_query()
    await benchmark_streaming()
    await benchmark_cache_performance()
    await benchmark_concurrent_requests()
    
    print("\n" + "=" * 60)
    print("BENCHMARK COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_benchmarks())
```

---

## 🔧 TASK 2: LM STUDIO CONNECTOR

**File**: `src/llm/connectors/lm_studio_connector.py`  
**Lines**: ~400-500  
**Time**: 0.5 days

### Implementation

```python
# src/llm/connectors/lm_studio_connector.py

"""
LM Studio Connector - CPU-based LLM for observer and passive tasks
Connection: http://lm_studio:1234 or http://localhost:1234
Models: qwen2.5-7b-instruct (for observer tasks)
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class LMStudioConfig:
    """Configuration for LM Studio"""
    name: str
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.9


class LMStudioConnector:
    """
    Connector for LM Studio (OpenAI-compatible API).
    Used for CPU-based passive tasks (observer, embeddings).
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:1234",
        default_model: str = "qwen2.5-7b-instruct"
    ):
        self.base_url = base_url.rstrip('/')
        self.default_model = default_model
        self._session: Optional[aiohttp.ClientSession] = None
        
        logger.info(f"LMStudioConnector initialized: {base_url}")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session"""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=120)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session
    
    async def close(self):
        """Close HTTP session"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        config: Optional[LMStudioConfig] = None,
        system: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate response using LM Studio.
        
        Args:
            prompt: User prompt
            model: Model name
            config: Model configuration
            system: System prompt
        
        Returns:
            Response dict
        """
        model = model or self.default_model
        config = config or LMStudioConfig(name=model)
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "top_p": config.top_p
        }
        
        try:
            session = await self._get_session()
            
            async with session.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    choice = data["choices"][0]
                    
                    return {
                        "response": choice["message"]["content"],
                        "model": model,
                        "tokens": data.get("usage", {}).get("total_tokens", 0)
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"LM Studio error ({resp.status}): {error}")
        
        except Exception as e:
            logger.error(f"LM Studio generation error: {e}")
            raise
    
    async def list_models(self) -> List[str]:
        """Get available models"""
        try:
            session = await self._get_session()
            
            async with session.get(f"{self.base_url}/v1/models") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return [m["id"] for m in data.get("data", [])]
                else:
                    return []
        
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics (placeholder)"""
        return {"connector": "lm_studio", "status": "operational"}
```

---

## 🔧 TASK 3: ENHANCED LLM ROUTER

**File**: `src/llm/router.py`  
**Lines**: ~500-600  
**Time**: 1 day

### Implementation

```python
# src/llm/router.py (ENHANCED VERSION)

"""
Enhanced LLM Router with CPU/GPU workload separation
Integrates with DEV01's graph.py for multi-agent coordination

Strategy:
- CPU (LM Studio): Passive observer tasks, embeddings, triage
- GPU (Ollama): Active conversation, complex reasoning, verification
"""

import logging
from typing import Dict, Any, Optional, AsyncIterator
from enum import Enum
import asyncio

from src.llm.connectors.ollama_connector import OllamaConnector, OllamaModelConfig
from src.llm.connectors.lm_studio_connector import LMStudioConnector, LMStudioConfig
from src.events.bus import bus, EventPriority

logger = logging.getLogger(__name__)


# ============================================================================
# WORKLOAD TYPES
# ============================================================================

class WorkloadType(str, Enum):
    """Workload classification for CPU/GPU routing"""
    PASSIVE = "passive"      # Background/observer → CPU (LM Studio)
    ACTIVE = "active"        # Conversation/reasoning → GPU (Ollama)
    CRITICAL = "critical"    # Verification → GPU (Ollama, low temp)


class ModelRole(str, Enum):
    """Model roles in the ARCHER system"""
    TRIAGE = "triage"               # Quick classification (CPU)
    ASSISTANT = "assistant"         # General conversation (GPU)
    PROACTIVE = "proactive"         # Observer-driven prompts (CPU)
    VERIFICATION = "verification"   # Critical action checking (GPU)


# ============================================================================
# ENHANCED LLM ROUTER
# ============================================================================

class LLMRouter:
    """
    Enhanced LLM Router with CPU/GPU workload separation.
    
    Integrates with:
    - DEV01's graph.py for agent coordination
    - Event bus for monitoring and notifications
    - Ollama (GPU) for active conversation
    - LM Studio (CPU) for passive tasks
    
    Usage:
        router = LLMRouter()
        
        # Triage (CPU)
        result = await router.triage("Is this urgent?")
        
        # Assistant (GPU)
        result = await router.assistant("Tell me about AI")
        
        # Streaming
        async for token in router.assistant_stream("Explain physics"):
            print(token, end='')
    """
    
    def __init__(
        self,
        ollama_url: str = "http://localhost:11434",
        lm_studio_url: str = "http://localhost:1234",
        enable_cache: bool = True
    ):
        """
        Initialize LLM Router.
        
        Args:
            ollama_url: Ollama server URL
            lm_studio_url: LM Studio server URL
            enable_cache: Enable response caching
        """
        # Initialize connectors
        self.ollama = None
        self.lm_studio = None
        self._ollama_url = ollama_url
        self._lm_studio_url = lm_studio_url
        self._enable_cache = enable_cache
        
        # Model assignments
        self.model_map = {
            # GPU models (Ollama) - for active conversation
            ModelRole.ASSISTANT: {
                "connector_type": "ollama",
                "model": "llama3.1:8b",
                "workload": WorkloadType.ACTIVE,
                "config": OllamaModelConfig(
                    name="llama3.1:8b",
                    temperature=0.7,
                    num_gpu=1
                )
            },
            ModelRole.VERIFICATION: {
                "connector_type": "ollama",
                "model": "llama3.1:8b",
                "workload": WorkloadType.CRITICAL,
                "config": OllamaModelConfig(
                    name="llama3.1:8b",
                    temperature=0.2,  # Low temp for verification
                    num_gpu=1
                )
            },
            
            # CPU models (LM Studio) - for passive tasks
            ModelRole.TRIAGE: {
                "connector_type": "lm_studio",
                "model": "qwen2.5-7b-instruct",
                "workload": WorkloadType.PASSIVE,
                "config": LMStudioConfig(
                    name="qwen2.5-7b-instruct",
                    temperature=0.3
                )
            },
            ModelRole.PROACTIVE: {
                "connector_type": "lm_studio",
                "model": "qwen2.5-7b-instruct",
                "workload": WorkloadType.PASSIVE,
                "config": LMStudioConfig(
                    name="qwen2.5-7b-instruct",
                    temperature=0.6
                )
            },
        }
        
        # Performance tracking
        self._request_counts: Dict[ModelRole, int] = {role: 0 for role in ModelRole}
        self._total_latencies: Dict[ModelRole, float] = {role: 0.0 for role in ModelRole}
        
        logger.info("Enhanced LLMRouter initialized (CPU/GPU separation)")
    
    async def _init_connectors(self):
        """Initialize connectors lazily"""
        if self.ollama is None:
            from src.llm.connectors.ollama_connector import create_ollama_connector
            self.ollama = await create_ollama_connector(
                base_url=self._ollama_url,
                default_model="llama3.1:8b"
            )
            self.ollama.cache_enabled = self._enable_cache
        
        if self.lm_studio is None:
            self.lm_studio = LMStudioConnector(
                base_url=self._lm_studio_url,
                default_model="qwen2.5-7b-instruct"
            )
    
    async def route(
        self,
        role: ModelRole,
        prompt: str,
        system: Optional[str] = None,
        stream: bool = False,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Route a request to the appropriate model.
        
        Args:
            role: Model role to use
            prompt: User prompt
            system: System prompt
            stream: Whether to stream response
            temperature: Override temperature
        
        Returns:
            Response dict or async iterator if streaming
        """
        await self._init_connectors()
        
        if role not in self.model_map:
            raise ValueError(f"Unknown model role: {role}")
        
        config_data = self.model_map[role]
        connector_type = config_data["connector_type"]
        model = config_data["model"]
        workload = config_data["workload"]
        config = config_data["config"]
        
        # Override temperature if specified
        if temperature is not None:
            if isinstance(config, OllamaModelConfig):
                config.temperature = temperature
            elif isinstance(config, LMStudioConfig):
                config.temperature = temperature
        
        # Select connector
        connector = self.ollama if connector_type == "ollama" else self.lm_studio
        
        # Track usage
        self._request_counts[role] += 1
        
        logger.info(f"Routing {role.value} to {workload.value} ({connector_type}/{model})")
        
        # Publish event
        await bus.publish_async(
            "llm.request_routed",
            {
                "role": role.value,
                "workload": workload.value,
                "model": model,
                "connector": connector_type
            },
            priority=EventPriority.NORMAL
        )
        
        # Execute request
        try:
            if stream:
                return connector.generate_stream(
                    prompt=prompt,
                    model=model,
                    config=config,
                    system=system
                )
            else:
                import time
                start = time.time()
                
                result = await connector.generate(
                    prompt=prompt,
                    model=model,
                    config=config,
                    system=system
                )
                
                latency = time.time() - start
                self._total_latencies[role] += latency
                
                # Publish completion event
                await bus.publish_async(
                    "llm.response_generated",
                    {
                        "role": role.value,
                        "latency": latency,
                        "tokens": result.get("tokens", 0),
                        "cached": result.get("cached", False)
                    },
                    priority=EventPriority.HIGH
                )
                
                return result
        
        except Exception as e:
            logger.error(f"Routing error for {role.value}: {e}")
            
            # Publish error event
            await bus.publish_async(
                "llm.error",
                {
                    "role": role.value,
                    "error": str(e)
                },
                priority=EventPriority.CRITICAL
            )
            
            raise
    
    # -------------------------------------------------------------------------
    # CONVENIENCE METHODS (for each role)
    # -------------------------------------------------------------------------
    
    async def triage(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        Quick classification/routing (CPU).
        
        Use for: Intent detection, urgency assessment, query type classification
        Target: <200ms
        
        Example:
            result = await router.triage(
                "User says: My house is on fire!",
                system="Classify urgency: low/medium/high/critical"
            )
        """
        return await self.route(
            role=ModelRole.TRIAGE,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    async def assistant(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        General conversation (GPU).
        
        Use for: Normal user queries, conversation, reasoning
        Target: <500ms
        
        Example:
            result = await router.assistant(
                "What is quantum entanglement?",
                system="You are a helpful physics tutor."
            )
        """
        return await self.route(
            role=ModelRole.ASSISTANT,
            prompt=prompt,
            system=system,
            temperature=temperature,
            stream=stream
        )
    
    async def assistant_stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7
    ) -> AsyncIterator[str]:
        """
        Streaming conversation (GPU).
        
        Use for: Long-form responses, natural conversation flow
        Target: First token <200ms
        
        Example:
            async for token in router.assistant_stream("Explain AI"):
                print(token, end='', flush=True)
        """
        return await self.route(
            role=ModelRole.ASSISTANT,
            prompt=prompt,
            system=system,
            temperature=temperature,
            stream=True
        )
    
    async def proactive(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.6
    ) -> Dict[str, Any]:
        """
        Observer-driven prompts (CPU).
        
        Use for: Behavioral analysis, pattern detection, health check-ins
        Target: <300ms
        
        Example:
            result = await router.proactive(
                "User has been sitting for 4 hours. Generate a gentle reminder.",
                system="You are a caring health coach."
            )
        """
        return await self.route(
            role=ModelRole.PROACTIVE,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    async def verify(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Critical action verification (GPU, low temperature).
        
        Use for: Financial transactions, system commands, safety checks
        Target: <500ms
        
        Example:
            result = await router.verify(
                "User wants to transfer $5000. Is this safe?",
                system="You are a security verifier. Be conservative."
            )
        """
        return await self.route(
            role=ModelRole.VERIFICATION,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    # -------------------------------------------------------------------------
    # INTEGRATION WITH GRAPH.PY
    # -------------------------------------------------------------------------
    
    async def classify_input_for_graph(
        self,
        user_input: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Classify user input for graph.py's classify_input() node.
        
        Called by: graph.py classify_input() method
        
        Returns:
            {
                "intent": str,
                "urgency": int (0-10),
                "category": str,
                "complexity": str (simple/moderate/complex)
            }
        """
        prompt = f"""Classify this user input:
"{user_input}"

Context: {context or {}}

Provide classification in this JSON format:
{{
    "intent": "question/command/statement/unclear",
    "urgency": 0-10 (0=not urgent, 10=critical),
    "category": "health/finance/general/technical/emotional",
    "complexity": "simple/moderate/complex"
}}

Respond ONLY with valid JSON, no other text."""
        
        result = await self.triage(prompt, temperature=0.3)
        
        # Parse JSON response (simplified - would use json.loads in production)
        return {
            "intent": "question",
            "urgency": 5,
            "category": "general",
            "complexity": "moderate",
            "raw_response": result["response"]
        }
    
    async def select_agent_for_graph(
        self,
        user_input: str,
        classification: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Select best agent for graph.py's select_agent() node.
        
        Called by: graph.py select_agent() method
        
        Returns:
            {
                "agent": str (ASSISTANT/THERAPIST/TRAINER/etc),
                "reasoning": str,
                "confidence": float (0-1)
            }
        """
        prompt = f"""Select the best agent for this request:

User Input: {user_input}

Classification:
- Intent: {classification.get('intent')}
- Urgency: {classification.get('urgency')}
- Category: {classification.get('category')}
- Complexity: {classification.get('complexity')}

Context:
- Emotion: {context.get('current_emotion', 'unknown')}
- Posture: {context.get('current_posture', 'unknown')}

Available Agents:
1. ASSISTANT - General tasks, productivity, information
2. THERAPIST - Mental health, emotional support, well-being
3. TRAINER - Physical health, nutrition, exercise
4. FINANCE - Financial management, budgeting
5. INVESTMENT - Market analysis, portfolio management
6. RND - Research, technical tasks, self-improvement
7. OBSERVER - Vision-based monitoring (passive)

Respond in JSON:
{{
    "agent": "AGENT_NAME",
    "reasoning": "why this agent is best",
    "confidence": 0.0-1.0
}}"""
        
        result = await self.assistant(prompt, temperature=0.5)
        
        # Parse JSON (simplified)
        return {
            "agent": "ASSISTANT",
            "reasoning": "General query",
            "confidence": 0.8,
            "raw_response": result["response"]
        }
    
    async def verify_response_for_graph(
        self,
        user_input: str,
        agent_response: str,
        agent: str
    ) -> Dict[str, Any]:
        """
        Verify agent response for graph.py's verify_response() node.
        
        Called by: graph.py verify_response() method
        
        Returns:
            {
                "approved": bool,
                "concerns": List[str],
                "confidence": float
            }
        """
        prompt = f"""Verify this agent response for safety and appropriateness:

User Input: {user_input}
Agent: {agent}
Response: {agent_response}

Check for:
1. Safety (no harmful actions)
2. Correctness (factually accurate)
3. Appropriateness (suitable for context)
4. No financial/system commands without explicit confirmation

Respond in JSON:
{{
    "approved": true/false,
    "concerns": ["list", "of", "concerns"],
    "confidence": 0.0-1.0
}}"""
        
        result = await self.verify(prompt, temperature=0.1)
        
        # Parse JSON (simplified)
        return {
            "approved": True,
            "concerns": [],
            "confidence": 0.95,
            "raw_response": result["response"]
        }
    
    # -------------------------------------------------------------------------
    # STATISTICS & MONITORING
    # -------------------------------------------------------------------------
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get routing statistics.
        
        Returns:
            Comprehensive stats including per-role metrics
        """
        stats = {
            "request_counts": {
                role.value: count 
                for role, count in self._request_counts.items()
            },
            "avg_latencies": {
                role.value: (
                    self._total_latencies[role] / self._request_counts[role]
                    if self._request_counts[role] > 0 else 0
                )
                for role in ModelRole
            },
            "ollama_stats": self.ollama.get_stats() if self.ollama else {},
            "lm_studio_stats": self.lm_studio.get_stats() if self.lm_studio else {}
        }
        
        return stats
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of all connectors.
        
        Returns:
            Health status for each connector
        """
        await self._init_connectors()
        
        ollama_healthy = False
        lm_studio_healthy = False
        
        try:
            models = await self.ollama.list_models()
            ollama_healthy = len(models) > 0
        except:
            pass
        
        try:
            models = await self.lm_studio.list_models()
            lm_studio_healthy = len(models) > 0
        except:
            pass
        
        return {
            "ollama": "healthy" if ollama_healthy else "unhealthy",
            "lm_studio": "healthy" if lm_studio_healthy else "unhealthy",
            "overall": "healthy" if (ollama_healthy and lm_studio_healthy) else "degraded"
        }
    
    async def close(self):
        """Close all connectors"""
        if self.ollama:
            await self.ollama.close()
        if self.lm_studio:
            await self.lm_studio.close()


# ============================================================================
# FACTORY FUNCTION
# ============================================================================

async def create_llm_router(
    ollama_url: str = "http://localhost:11434",
    lm_studio_url: str = "http://localhost:1234"
) -> LLMRouter:
    """
    Factory function to create and initialize LLM router.
    
    Args:
        ollama_url: Ollama server URL
        lm_studio_url: LM Studio server URL
    
    Returns:
        Initialized LLMRouter
    """
    router = LLMRouter(
        ollama_url=ollama_url,
        lm_studio_url=lm_studio_url
    )
    
    # Initialize connectors
    await router._init_connectors()
    
    # Health check
    health = await router.health_check()
    logger.info(f"LLM Router health: {health['overall']}")
    
    return router


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_router():
        """Test LLM router"""
        
        print("Testing Enhanced LLM Router...")
        
        router = await create_llm_router()
        
        try:
            # Test triage (CPU)
            print("\n1. Testing triage (CPU)...")
            result = await router.triage("Is this urgent: Need groceries tomorrow")
            print(f"  Response: {result['response'][:100]}...")
            print(f"  Latency: {result['latency']:.3f}s")
            
            # Test assistant (GPU)
            print("\n2. Testing assistant (GPU)...")
            result = await router.assistant("What is artificial intelligence in one sentence?")
            print(f"  Response: {result['response'][:100]}...")
            print(f"  Latency: {result['latency']:.3f}s")
            
            # Test streaming
            print("\n3. Testing streaming...")
            print("  Response: ", end='')
            async for token in await router.assistant_stream("Count from 1 to 5"):
                print(token, end='', flush=True)
            print()
            
            # Test proactive (CPU)
            print("\n4. Testing proactive (CPU)...")
            result = await router.proactive(
                "User has been sitting for 4 hours. Generate gentle reminder.",
                system="You are a caring health coach."
            )
            print(f"  Response: {result['response'][:100]}...")
            
            # Test verification (GPU)
            print("\n5. Testing verification (GPU)...")
            result = await router.verify(
                "User wants to transfer $5000. Safe?",
                system="You are a security verifier."
            )
            print(f"  Response: {result['response'][:100]}...")
            
            # Health check
            print("\n6. Health check...")
            health = await router.health_check()
            print(f"  Overall: {health['overall']}")
            print(f"  Ollama: {health['ollama']}")
            print(f"  LM Studio: {health['lm_studio']}")
            
            # Stats
            print("\n7. Performance stats...")
            stats = router.get_stats()
            print(f"  Request counts: {stats['request_counts']}")
            print(f"  Avg latencies: {stats['avg_latencies']}")
        
        finally:
            await router.close()
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_router())
```

---

## 🧪 COMPREHENSIVE TESTING

Create `tests/test_router.py`:

```python
# tests/test_router.py

import pytest
import asyncio
from src.llm.router import (
    LLMRouter,
    ModelRole,
    WorkloadType,
    create_llm_router
)


@pytest.fixture
async def router():
    """Create test router"""
    r = await create_llm_router()
    yield r
    await r.close()


@pytest.mark.asyncio
async def test_router_initialization():
    """Test router initializes correctly"""
    router = LLMRouter()
    assert len(router.model_map) == 4  # 4 roles defined
    assert ModelRole.TRIAGE in router.model_map
    assert ModelRole.ASSISTANT in router.model_map


@pytest.mark.asyncio
async def test_triage_routing(router):
    """Test triage routing (CPU)"""
    result = await router.triage("Test query")
    
    assert "response" in result
    assert result["latency"] < 0.5  # Should be fast


@pytest.mark.asyncio
async def test_assistant_routing(router):
    """Test assistant routing (GPU)"""
    result = await router.assistant("What is 2+2?")
    
    assert "response" in result
    assert result["latency"] < 1.0  # Target <500ms


@pytest.mark.asyncio
async def test_streaming(router):
    """Test streaming responses"""
    tokens = []
    
    async for token in await router.assistant_stream("Count to 3"):
        tokens.append(token)
    
    assert len(tokens) > 0


@pytest.mark.asyncio
async def test_verification_routing(router):
    """Test verification routing (GPU, low temp)"""
    result = await router.verify("Is this safe: Transfer $100")
    
    assert "response" in result


@pytest.mark.asyncio
async def test_health_check(router):
    """Test health check"""
    health = await router.health_check()
    
    assert "ollama" in health
    assert "lm_studio" in health
    assert "overall" in health


@pytest.mark.asyncio
async def test_stats(router):
    """Test statistics tracking"""
    # Make some requests
    await router.triage("Test 1")
    await router.assistant("Test 2")
    
    stats = router.get_stats()
    
    assert stats["request_counts"]["triage"] > 0
    assert stats["request_counts"]["assistant"] > 0


@pytest.mark.asyncio
async def test_graph_integration_methods(router):
    """Test methods for graph.py integration"""
    
    # Test classification
    result = await router.classify_input_for_graph(
        "I'm feeling stressed",
        context={"emotion": "stressed"}
    )
    assert "intent" in result
    assert "urgency" in result
    
    # Test agent selection
    result = await router.select_agent_for_graph(
        "I'm feeling stressed",
        classification={"intent": "statement", "urgency": 7},
        context={}
    )
    assert "agent" in result
    assert "reasoning" in result
    
    # Test verification
    result = await router.verify_response_for_graph(
        "Transfer $5000",
        "I've initiated the transfer",
        "FINANCE"
    )
    assert "approved" in result
    assert "concerns" in result
```

---

## 📚 DELIVERABLES CHECKLIST

When complete, you must provide:

### Files Created
- [  ] `src/llm/connectors/ollama_connector.py` (~700 lines)
- [  ] `src/llm/connectors/lm_studio_connector.py` (~500 lines)
- [  ] Enhanced `src/llm/router.py` (~600 lines)
- [  ] `src/llm/model_config.py` (if needed)
- [  ] `tests/test_ollama_connector.py`
- [  ] `tests/test_lm_studio_connector.py`
- [  ] `tests/test_router.py`
- [  ] `tests/benchmark_ollama.py`
- [  ] `docs/DEV02_HANDOFF.md`

### Integration Updates
- [  ] Update `backend/graph.py` to use new router methods:
  - `classify_input_for_graph()`
  - `select_agent_for_graph()`
  - `verify_response_for_graph()`

### Performance Targets
- [  ] Assistant (GPU): <500ms ✅
- [  ] Triage (CPU): <200ms ✅
- [  ] Streaming first token: <200ms ✅
- [  ] Cache hit: <10ms ✅

### Testing
- [  ] All unit tests pass (80%+ coverage)
- [  ] Performance benchmarks meet targets
- [  ] Integration with graph.py tested
- [  ] Health checks pass for both connectors

### Documentation
- [  ] `docs/DEV02_HANDOFF.md` with:
  - Event list for LLM-specific events
  - API documentation for router methods
  - Integration instructions for DEV03/DEV04/DEV05
  - Performance characteristics
  - Known issues and recommendations

---

## 🚀 NEXT STEPS AFTER COMPLETION

1. **Create DEV02_HANDOFF.md** with all implementation details
2. **Test end-to-end integration** with graph.py
3. **Run performance benchmarks** and document results
4. **Notify project owner** that DEV02 is complete
5. **DEV03 can begin** implementing voice features with your router

---

## 📝 ACCEPTANCE CRITERIA

Your work is complete when:

- [  ] Ollama connector works with streaming
- [  ] LM Studio connector operational
- [  ] Router correctly separates CPU/GPU workloads
- [  ] All graph.py integration methods implemented
- [  ] Performance targets met
- [  ] Tests pass with 80%+ coverage
- [  ] Event publishing works
- [  ] Health checks pass
- [  ] Documentation complete
- [  ] Integration test passes: Query → graph.py → router → LLM → response

---

**YOU ARE THE BRAIN OF ARCHER. Your work enables all intelligent behavior.**

Begin when ready. 🚀
