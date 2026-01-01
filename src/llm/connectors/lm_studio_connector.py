#!/usr/bin/env python3
"""
LM Studio Connector - CPU-based LLM for observer and passive tasks
Connection: http://lm_studio:1234 or http://localhost:1234
Models: qwen2.5-7b-instruct (for observer tasks)
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any, List, Optional, AsyncIterator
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
        
        # Performance tracking
        self._request_count = 0
        self._total_latency = 0.0
        self._total_tokens = 0
        self._errors = 0
        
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
                    
                    # Update metrics
                    self._request_count += 1
                    self._total_latency += data.get("usage", {}).get("total_tokens", 0)
                    self._total_tokens += data.get("usage", {}).get("total_tokens", 0)
                    
                    return {
                        "response": choice["message"]["content"],
                        "model": model,
                        "tokens": data.get("usage", {}).get("total_tokens", 0)
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"LM Studio error ({resp.status}): {error}")
        
        except Exception as e:
            self._errors += 1
            logger.error(f"LM Studio generation error: {e}")
            raise
    
    async def generate_stream(
        self,
        prompt: str,
        model: Optional[str] = None,
        config: Optional[LMStudioConfig] = None,
        system: Optional[str] = None
    ) -> AsyncIterator[str]:
        """
        Generate streaming response using LM Studio.
        
        Args:
            prompt: User prompt
            model: Model name
            config: Model configuration
            system: System prompt
            
        Yields:
            Token strings as they are generated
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
            "top_p": config.top_p,
            "stream": True
        }
        
        try:
            session = await self._get_session()
            
            async with session.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload
            ) as resp:
                if resp.status == 200:
                    async for line in resp.content:
                        if line and line.strip():
                            try:
                                # Skip data: [DONE] line
                                if line.strip() == b"data: [DONE]":
                                    break
                                
                                # Parse JSON response
                                if line.startswith(b"data: "):
                                    chunk = json.loads(line[6:])  # Remove "data: " prefix
                                    if chunk.get("choices") and chunk["choices"][0].get("delta").get("content"):
                                        yield chunk["choices"][0]["delta"]["content"]
                            except json.JSONDecodeError:
                                logger.warning(f"Failed to decode chunk: {line}")
                else:
                    error = await resp.text()
                    raise Exception(f"LM Studio streaming error ({resp.status}): {error}")
        
        except Exception as e:
            self._errors += 1
            logger.error(f"LM Studio streaming error: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        config: Optional[LMStudioConfig] = None
    ) -> Dict[str, Any]:
        """
        Chat completion using LM Studio.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name
            config: Model configuration
            
        Returns:
            Response dict
        """
        model = model or self.default_model
        config = config or LMStudioConfig(name=model)
        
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
                    
                    # Update metrics
                    self._request_count += 1
                    self._total_latency += data.get("usage", {}).get("total_tokens", 0)
                    self._total_tokens += data.get("usage", {}).get("total_tokens", 0)
                    
                    return {
                        "response": choice["message"]["content"],
                        "model": model,
                        "tokens": data.get("usage", {}).get("total_tokens", 0)
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"LM Studio chat error ({resp.status}): {error}")
        
        except Exception as e:
            self._errors += 1
            logger.error(f"LM Studio chat error: {e}")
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
        """Get performance statistics"""
        avg_latency = self._total_latency / self._request_count if self._request_count > 0 else 0
        avg_tokens_per_sec = self._total_tokens / self._total_latency if self._total_latency > 0 else 0
        
        return {
            "total_requests": self._request_count,
            "total_tokens": self._total_tokens,
            "avg_latency": avg_latency,
            "avg_tokens_per_second": avg_tokens_per_sec,
            "errors": self._errors,
            "error_rate": self._errors / self._request_count if self._request_count > 0 else 0
        }
    
    def is_available(self) -> bool:
        """Check if LM Studio server is available"""
        try:
            models = asyncio.run(self.list_models())
            return len(models) > 0
        except:
            return False


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

async def create_lm_studio_connector(
    base_url: str = "http://localhost:1234",
    default_model: str = "qwen2.5-7b-instruct"
) -> LMStudioConnector:
    """
    Factory function to create LM Studio connector.
    
    Args:
        base_url: LM Studio server URL
        default_model: Default model
        
    Returns:
        Initialized LMStudioConnector
    """
    connector = LMStudioConnector(base_url=base_url, default_model=default_model)
    
    # Verify connection
    models = await connector.list_models()
    if not models:
        logger.warning("No models found in LM Studio. You may need to load models.")
    else:
        logger.info(f"LM Studio connected. Available models: {models}")
    
    return connector


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_lm_studio():
        """Test LM Studio connector"""
        
        print("Testing LM Studio Connector...")
        
        # Create connector
        connector = await create_lm_studio_connector()
        
        try:
            # Test model listing
            print("\n1. Listing models...")
            models = await connector.list_models()
            for model in models:
                print(f"  - {model}")
            
            # Test generation
            print("\n2. Testing generation...")
            result = await connector.generate(
                prompt="What is 2+2? Answer in one word.",
                model="qwen2.5-7b-instruct"
            )
            print(f"  Response: {result['response']}")
            print(f"  Tokens: {result['tokens']}")
            
            # Test streaming
            print("\n3. Testing streaming...")
            print("  Response: ", end='')
            async for token in connector.generate_stream(
                prompt="Count from 1 to 3",
                model="qwen2.5-7b-instruct"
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
            result = await connector.chat(messages, model="qwen2.5-7b-instruct")
            print(f"  Response: {result['response']}")
            
            # Stats
            print("\n5. Performance stats:")
            stats = connector.get_stats()
            for key, value in stats.items():
                print(f"  {key}: {value}")
        
        finally:
            await connector.close()
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_lm_studio())
