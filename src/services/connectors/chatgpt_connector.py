"""
ChatGPT Connector for ARCHER SWARM 2.0

Integration with OpenAI's ChatGPT service

Features:
- Query ChatGPT models
- Streaming support
- Rate limiting
- Error handling
- Health monitoring
"""

import asyncio
import logging
import os
import time
from typing import Dict, Any, Optional

from src.services.multi_service import ServiceConfig, ServiceConnector

logger = logging.getLogger(__name__)


class ChatGPTConnector(ServiceConnector):
    """
    Connector for OpenAI ChatGPT service.
    
    Supports:
    - GPT-4 Turbo
    - GPT-4
    - GPT-3.5 Turbo
    """
    
    def __init__(self, config: Optional[ServiceConfig] = None):
        """
        Initialize ChatGPT connector.
        
        Args:
            config: Service configuration
        """
        if config is None:
            config = ServiceConfig(
                name="chatgpt",
                api_key=os.getenv("OPENAI_API_KEY"),
                timeout_seconds=30,
                cost_per_1k_tokens=0.01,  # Approximate cost for GPT-4 Turbo
                supports_streaming=True,
                supports_vision=True,
                supports_function_calling=True
            )
        
        super().__init__(config)
        
        # Initialize client
        self._client = None
        self._initialize_client()
        
        # Rate limiting
        self._last_query_time = 0
        self._query_count = 0
        
        logger.info("ChatGPT connector initialized")
    
    def _initialize_client(self):
        """Initialize OpenAI client."""
        try:
            import openai
            
            if not self.config.api_key:
                logger.warning("OPENAI_API_KEY not set")
                return
            
            self._client = openai.AsyncOpenAI(api_key=self.config.api_key)
            logger.info("✓ OpenAI client initialized")
            
        except ImportError:
            logger.error("openai package not installed")
            self._client = None
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            self._client = None
    
    def is_available(self) -> bool:
        """
        Check if ChatGPT service is available.
        
        Returns:
            True if service is available
        """
        return self._client is not None and bool(self.config.api_key)
    
    async def query(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query ChatGPT service.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Dictionary with response and metadata
            
        Raises:
            Exception: If query fails
        """
        if not self.is_available():
            raise RuntimeError("ChatGPT service not available")
        
        # Rate limiting
        await self._check_rate_limit()
        
        start_time = time.time()
        
        try:
            # Build messages
            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # Add context if provided
            if context:
                system_prompt = self._build_system_prompt(context)
                messages.insert(0, {
                    "role": "system",
                    "content": system_prompt
                })
            
            # Query ChatGPT
            response = await self._client.chat.completions.create(
                model="gpt-4-1106-preview",
                max_tokens=4096,
                temperature=0.7,
                messages=messages
            )
            
            # Extract response
            response_text = response.choices[0].message.content if response.choices else ""
            
            # Calculate tokens
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = input_tokens + output_tokens
            
            latency = time.time() - start_time
            
            return {
                "response": response_text,
                "tokens": total_tokens,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "latency": latency,
                "service": "chatgpt",
                "model": "gpt-4-1106-preview",
                "cached": False,
                "timestamp": time.time()
            }
            
        except asyncio.TimeoutError:
            logger.warning("ChatGPT query timed out")
            raise
        except Exception as e:
            logger.error(f"ChatGPT query failed: {e}")
            raise
    
    async def _check_rate_limit(self):
        """Check rate limits before querying."""
        current_time = time.time()
        
        # Reset query count if it's been more than a minute
        if current_time - self._last_query_time > 60:
            self._query_count = 0
            self._last_query_time = current_time
        
        # Check if we've exceeded rate limit
        if self._query_count >= self.config.requests_per_minute:
            wait_time = 60 - (current_time - self._last_query_time)
            logger.warning(f"ChatGPT rate limit exceeded, waiting {wait_time:.1f}s")
            await asyncio.sleep(wait_time + 0.1)
            self._query_count = 0
            self._last_query_time = time.time()
        
        self._query_count += 1
    
    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build system prompt from context."""
        system_parts = ["You are ARCHER, an advanced AI assistant."]
        
        # Add context information
        if context.get("user_name"):
            system_parts.append(f"The user's name is {context['user_name']}.")
        
        if context.get("emotion"):
            system_parts.append(f"The user appears to be feeling {context['emotion']}.")
        
        if context.get("preferences"):
            system_parts.append(f"User preferences: {context['preferences']}")
        
        if context.get("conversation_history"):
            system_parts.append("Relevant conversation history:")
            for item in context['conversation_history'][-3:]:  # Last 3 items
                system_parts.append(f"  {item['role']}: {item['content']}")
        
        return " ".join(system_parts)
    
    async def query_streaming(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Query ChatGPT with streaming response.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Async generator for streaming response
        """
        if not self.is_available():
            raise RuntimeError("ChatGPT service not available")
        
        # Rate limiting
        await self._check_rate_limit()
        
        try:
            # Build messages
            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # Add context if provided
            if context:
                system_prompt = self._build_system_prompt(context)
                messages.insert(0, {
                    "role": "system",
                    "content": system_prompt
                })
            
            # Stream response
            stream = await self._client.chat.completions.create(
                model="gpt-4-1106-preview",
                max_tokens=4096,
                temperature=0.7,
                messages=messages,
                stream=True
            )
            
            return stream
            
        except Exception as e:
            logger.error(f"ChatGPT streaming query failed: {e}")
            raise
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get service information.
        
        Returns:
            Dictionary with service information
        """
        info = super().get_info()
        info.update({
            "service_type": "chatgpt",
            "models": ["gpt-4-1106-preview", "gpt-4", "gpt-3.5-turbo"],
            "capabilities": {
                "streaming": True,
                "vision": True,
                "function_calling": True,
                "max_tokens": 4096
            },
            "cost_per_1k_tokens": self.config.cost_per_1k_tokens,
            "available": self.is_available()
        })
        return info
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status of ChatGPT service.
        
        Returns:
            Dictionary with health status
        """
        return {
            "service": "chatgpt",
            "available": self.is_available(),
            "last_query_time": self._last_query_time,
            "query_count": self._query_count,
            "api_key_available": bool(self.config.api_key)
        }


# ============================================================================
# MODULE INITIALIZATION
# ============================================================================

def create_chatgpt_connector() -> ChatGPTConnector:
    """
    Create a ChatGPT connector instance.
    
    Returns:
        ChatGPTConnector instance
    """
    return ChatGPTConnector()


# ============================================================================
# TESTING FUNCTIONS
# ============================================================================

async def test_chatgpt_connector():
    """Test ChatGPT connector functionality."""
    connector = create_chatgpt_connector()
    
    if not connector.is_available():
        logger.warning("ChatGPT connector not available for testing")
        return False
    
    try:
        # Test simple query
        result = await connector.query("What is the capital of France?")
        logger.info(f"ChatGPT test successful: {result['response'][:50]}...")
        return True
    except Exception as e:
        logger.error(f"ChatGPT test failed: {e}")
        return False


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

__all__ = [
    'ChatGPTConnector',
    'create_chatgpt_connector',
    'test_chatgpt_connector'
]