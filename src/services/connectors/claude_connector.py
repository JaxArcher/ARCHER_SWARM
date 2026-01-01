"""
Claude Connector for ARCHER SWARM 2.0

Integration with Anthropic's Claude AI service

Features:
- Query Claude models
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


class ClaudeConnector(ServiceConnector):
    """
    Connector for Anthropic Claude AI service.
    
    Supports:
    - Claude 3.5 Sonnet
    - Claude 3 Haiku
    - Claude 3 Opus
    """
    
    def __init__(self, config: Optional[ServiceConfig] = None):
        """
        Initialize Claude connector.
        
        Args:
            config: Service configuration
        """
        if config is None:
            config = ServiceConfig(
                name="claude",
                api_key=os.getenv("ANTHROPIC_API_KEY"),
                timeout_seconds=30,
                cost_per_1k_tokens=0.003,  # Approximate cost for Claude 3.5 Sonnet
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
        
        logger.info("Claude connector initialized")
    
    def _initialize_client(self):
        """Initialize Anthropic client."""
        try:
            import anthropic
            
            if not self.config.api_key:
                logger.warning("ANTHROPIC_API_KEY not set")
                return
            
            self._client = anthropic.Anthropic(api_key=self.config.api_key)
            logger.info("✓ Anthropic client initialized")
            
        except ImportError:
            logger.error("anthropic package not installed")
            self._client = None
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic client: {e}")
            self._client = None
    
    def is_available(self) -> bool:
        """
        Check if Claude service is available.
        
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
        Query Claude service.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Dictionary with response and metadata
            
        Raises:
            Exception: If query fails
        """
        if not self.is_available():
            raise RuntimeError("Claude service not available")
        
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
            
            # Query Claude
            response = await self._client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                temperature=0.7,
                messages=messages
            )
            
            # Extract response
            response_text = response.content[0].text if response.content else ""
            
            # Calculate tokens
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            total_tokens = input_tokens + output_tokens
            
            latency = time.time() - start_time
            
            return {
                "response": response_text,
                "tokens": total_tokens,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "latency": latency,
                "service": "claude",
                "model": "claude-3-5-sonnet-20241022",
                "cached": False,
                "timestamp": time.time()
            }
            
        except asyncio.TimeoutError:
            logger.warning("Claude query timed out")
            raise
        except Exception as e:
            logger.error(f"Claude query failed: {e}")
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
            logger.warning(f"Claude rate limit exceeded, waiting {wait_time:.1f}s")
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
        Query Claude with streaming response.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Async generator for streaming response
        """
        if not self.is_available():
            raise RuntimeError("Claude service not available")
        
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
            stream = await self._client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4096,
                temperature=0.7,
                messages=messages,
                stream=True
            )
            
            return stream
            
        except Exception as e:
            logger.error(f"Claude streaming query failed: {e}")
            raise
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get service information.
        
        Returns:
            Dictionary with service information
        """
        info = super().get_info()
        info.update({
            "service_type": "claude",
            "models": ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307", "claude-3-opus-20240229"],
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
        Get health status of Claude service.
        
        Returns:
            Dictionary with health status
        """
        return {
            "service": "claude",
            "available": self.is_available(),
            "last_query_time": self._last_query_time,
            "query_count": self._query_count,
            "api_key_available": bool(self.config.api_key)
        }


# ============================================================================
# MODULE INITIALIZATION
# ============================================================================

def create_claude_connector() -> ClaudeConnector:
    """
    Create a Claude connector instance.
    
    Returns:
        ClaudeConnector instance
    """
    return ClaudeConnector()


# ============================================================================
# TESTING FUNCTIONS
# ============================================================================

async def test_claude_connector():
    """Test Claude connector functionality."""
    connector = create_claude_connector()
    
    if not connector.is_available():
        logger.warning("Claude connector not available for testing")
        return False
    
    try:
        # Test simple query
        result = await connector.query("What is the capital of France?")
        logger.info(f"Claude test successful: {result['response'][:50]}...")
        return True
    except Exception as e:
        logger.error(f"Claude test failed: {e}")
        return False


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

__all__ = [
    'ClaudeConnector',
    'create_claude_connector',
    'test_claude_connector'
]