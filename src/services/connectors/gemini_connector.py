"""
Gemini Connector for ARCHER SWARM 2.0

Integration with Google's Gemini AI service

Features:
- Query Gemini models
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


class GeminiConnector(ServiceConnector):
    """
    Connector for Google Gemini AI service.
    
    Supports:
    - Gemini 1.5 Pro
    - Gemini 1.5 Flash
    - Gemini 1.0 Pro
    """
    
    def __init__(self, config: Optional[ServiceConfig] = None):
        """
        Initialize Gemini connector.
        
        Args:
            config: Service configuration
        """
        if config is None:
            config = ServiceConfig(
                name="gemini",
                api_key=os.getenv("GOOGLE_API_KEY"),
                timeout_seconds=30,
                cost_per_1k_tokens=0.0025,  # Approximate cost for Gemini 1.5 Pro
                supports_streaming=True,
                supports_vision=True,
                supports_function_calling=False
            )
        
        super().__init__(config)
        
        # Initialize client
        self._client = None
        self._initialize_client()
        
        # Rate limiting
        self._last_query_time = 0
        self._query_count = 0
        
        logger.info("Gemini connector initialized")
    
    def _initialize_client(self):
        """Initialize Google Generative AI client."""
        try:
            import google.generativeai as genai
            
            if not self.config.api_key:
                logger.warning("GOOGLE_API_KEY not set")
                return
            
            genai.configure(api_key=self.config.api_key)
            self._client = genai.GenerativeModel('gemini-1.5-pro-latest')
            logger.info("✓ Google Generative AI client initialized")
            
        except ImportError:
            logger.error("google-generativeai package not installed")
            self._client = None
        except Exception as e:
            logger.error(f"Failed to initialize Google Generative AI client: {e}")
            self._client = None
    
    def is_available(self) -> bool:
        """
        Check if Gemini service is available.
        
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
        Query Gemini service.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Dictionary with response and metadata
            
        Raises:
            Exception: If query fails
        """
        if not self.is_available():
            raise RuntimeError("Gemini service not available")
        
        # Rate limiting
        await self._check_rate_limit()
        
        start_time = time.time()
        
        try:
            # Build prompt with context
            full_prompt = self._build_full_prompt(prompt, context)
            
            # Query Gemini
            response = await self._client.generate_content_async(
                full_prompt,
                generation_config={
                    "max_output_tokens": 4096,
                    "temperature": 0.7
                }
            )
            
            # Extract response
            response_text = response.text if hasattr(response, 'text') else ""
            
            # Calculate tokens (approximate)
            # Note: Gemini doesn't provide exact token counts in the response
            input_tokens = len(full_prompt.split()) * 1.3  # Approximate tokens
            output_tokens = len(response_text.split()) * 1.3  # Approximate tokens
            total_tokens = input_tokens + output_tokens
            
            latency = time.time() - start_time
            
            return {
                "response": response_text,
                "tokens": int(total_tokens),
                "input_tokens": int(input_tokens),
                "output_tokens": int(output_tokens),
                "latency": latency,
                "service": "gemini",
                "model": "gemini-1.5-pro-latest",
                "cached": False,
                "timestamp": time.time()
            }
            
        except asyncio.TimeoutError:
            logger.warning("Gemini query timed out")
            raise
        except Exception as e:
            logger.error(f"Gemini query failed: {e}")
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
            logger.warning(f"Gemini rate limit exceeded, waiting {wait_time:.1f}s")
            await asyncio.sleep(wait_time + 0.1)
            self._query_count = 0
            self._last_query_time = time.time()
        
        self._query_count += 1
    
    def _build_full_prompt(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Build full prompt with context."""
        prompt_parts = []
        
        # Add system context
        if context:
            system_context = self._build_system_context(context)
            if system_context:
                prompt_parts.append(system_context)
        
        # Add main prompt
        prompt_parts.append(prompt)
        
        return "\n\n".join(prompt_parts)
    
    def _build_system_context(self, context: Dict[str, Any]) -> str:
        """Build system context from context."""
        context_parts = []
        
        # Add context information
        if context.get("user_name"):
            context_parts.append(f"The user's name is {context['user_name']}.")
        
        if context.get("emotion"):
            context_parts.append(f"The user appears to be feeling {context['emotion']}.")
        
        if context.get("preferences"):
            context_parts.append(f"User preferences: {context['preferences']}")
        
        if context.get("conversation_history"):
            context_parts.append("Relevant conversation history:")
            for item in context['conversation_history'][-3:]:  # Last 3 items
                context_parts.append(f"  {item['role']}: {item['content']}")
        
        if context_parts:
            return "Context: " + " ".join(context_parts)
        
        return ""
    
    async def query_streaming(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Query Gemini with streaming response.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Async generator for streaming response
        """
        if not self.is_available():
            raise RuntimeError("Gemini service not available")
        
        # Rate limiting
        await self._check_rate_limit()
        
        try:
            # Build full prompt
            full_prompt = self._build_full_prompt(prompt, context)
            
            # Stream response
            stream = await self._client.generate_content_async(
                full_prompt,
                generation_config={
                    "max_output_tokens": 4096,
                    "temperature": 0.7
                },
                stream=True
            )
            
            return stream
            
        except Exception as e:
            logger.error(f"Gemini streaming query failed: {e}")
            raise
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get service information.
        
        Returns:
            Dictionary with service information
        """
        info = super().get_info()
        info.update({
            "service_type": "gemini",
            "models": ["gemini-1.5-pro-latest", "gemini-1.5-flash-latest", "gemini-1.0-pro"],
            "capabilities": {
                "streaming": True,
                "vision": True,
                "function_calling": False,
                "max_tokens": 4096
            },
            "cost_per_1k_tokens": self.config.cost_per_1k_tokens,
            "available": self.is_available()
        })
        return info
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status of Gemini service.
        
        Returns:
            Dictionary with health status
        """
        return {
            "service": "gemini",
            "available": self.is_available(),
            "last_query_time": self._last_query_time,
            "query_count": self._query_count,
            "api_key_available": bool(self.config.api_key)
        }


# ============================================================================
# MODULE INITIALIZATION
# ============================================================================

def create_gemini_connector() -> GeminiConnector:
    """
    Create a Gemini connector instance.
    
    Returns:
        GeminiConnector instance
    """
    return GeminiConnector()


# ============================================================================
# TESTING FUNCTIONS
# ============================================================================

async def test_gemini_connector():
    """Test Gemini connector functionality."""
    connector = create_gemini_connector()
    
    if not connector.is_available():
        logger.warning("Gemini connector not available for testing")
        return False
    
    try:
        # Test simple query
        result = await connector.query("What is the capital of France?")
        logger.info(f"Gemini test successful: {result['response'][:50]}...")
        return True
    except Exception as e:
        logger.error(f"Gemini test failed: {e}")
        return False


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

__all__ = [
    'GeminiConnector',
    'create_gemini_connector',
    'test_gemini_connector'
]