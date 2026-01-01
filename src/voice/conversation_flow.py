"""
Conversation Flow Optimization
Manages natural conversation rhythm and streaming

Integration:
- Coordinates STT → Graph → LLM → TTS pipeline
- Manages streaming responses for natural flow
- Handles interruptions and context switching
"""

import asyncio
import logging
import time
from typing import Optional, Dict, Any, AsyncIterator
from dataclasses import dataclass
from enum import Enum

from src.llm.router import LLMRouter, create_llm_router
from src.voice.tts import get_tts_manager
from src.voice.stt import SpeechToText
from src.voice.thinking_aloud import ThinkingAloudEngine
from src.events.bus import bus, EventPriority
from backend.master_graph import MasterGraph

logger = logging.getLogger(__name__)


# ============================================================================
# CONVERSATION STATE
# ============================================================================

class ConversationState(str, Enum):
    """Conversation state machine"""
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    INTERRUPTED = "interrupted"


@dataclass
class ConversationMetrics:
    """Metrics for conversation performance"""
    total_conversations: int = 0
    avg_latency: float = 0.0
    avg_response_length: int = 0
    total_interruptions: int = 0


# ============================================================================
# CONVERSATION FLOW MANAGER
# ============================================================================

class ConversationFlowManager:
    """
    Manages natural conversation flow with streaming and interruptions.
    
    Optimizations:
    - Streams LLM responses directly to TTS
    - Minimal buffering for low latency
    - Handles interruptions gracefully
    - Tracks conversation context
    
    Usage:
        flow = ConversationFlowManager(
            llm_router=router,
            tts_service=tts,
            stt_service=stt,
            master_graph=master_graph,
            thinking_engine=thinking
        )
        
        # Process user query
        await flow.process_query("What is AI?")
    """
    
    def __init__(
        self,
        llm_router: LLMRouter,
        master_graph: MasterGraph,
        thinking_engine: Optional[ThinkingAloudEngine] = None
    ):
        """
        Initialize conversation flow manager.
        
        Args:
            llm_router: LLM router from DEV02
            master_graph: Master graph from DEV01
            thinking_engine: Thinking-aloud engine (optional)
        """
        self.llm_router = llm_router
        self.tts_manager = get_tts_manager()
        self.graph = master_graph
        self.thinking = thinking_engine
        
        # State
        self._state = ConversationState.IDLE
        self._current_response: Optional[str] = None
        self._interruption_requested = False
        
        # Metrics
        self.metrics = ConversationMetrics()
        
        # Streaming buffer
        self._stream_buffer: list = []
        self._min_buffer_size = 10  # Min tokens before speaking
        
        logger.info("ConversationFlowManager initialized")
    
    async def process_query(
        self,
        user_input: str,
        user_id: str = "default",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user query with optimized conversation flow.
        
        Args:
            user_input: User's spoken query
            user_id: User identifier
            context: Additional context (emotion, posture, etc.)
        
        Returns:
            Response dictionary with metrics
        
        Example:
            result = await flow.process_query(
                "What's the weather?",
                context={"emotion": "neutral"}
            )
        """
        start_time = time.time()
        
        try:
            # Update state
            self._state = ConversationState.THINKING
            
            # Publish event
            await bus.publish_async(
                "conversation.query_started",
                {
                    "user_input": user_input,
                    "user_id": user_id,
                    "timestamp": start_time
                },
                priority=EventPriority.HIGH
            )
            
            # Start thinking-aloud if available
            if self.thinking:
                await self.thinking.start_thinking(user_input)
            
            # Process through graph (which will use router internally)
            graph_result = await self.graph.process(
                user_input=user_input,
                user_id=user_id,
                context=context
            )
            
            # Stop thinking-aloud
            if self.thinking:
                await self.thinking.stop_thinking()
            
            # Get response
            response_text = graph_result.get("response", "")
            
            # Update state
            self._state = ConversationState.SPEAKING
            
            # Speak response
            self.tts_manager.speak(response_text)
            
            # Update metrics
            latency = time.time() - start_time
            self.metrics.total_conversations += 1
            self.metrics.avg_latency = (
                (self.metrics.avg_latency * (self.metrics.total_conversations - 1) + latency) /
                self.metrics.total_conversations
            )
            self.metrics.avg_response_length = (
                (self.metrics.avg_response_length * (self.metrics.total_conversations - 1) + len(response_text)) /
                self.metrics.total_conversations
            )
            
            # Publish completion event
            await bus.publish_async(
                "conversation.query_completed",
                {
                    "user_input": user_input,
                    "response": response_text,
                    "latency": latency,
                    "timestamp": time.time()
                },
                priority=EventPriority.HIGH
            )
            
            # Update state
            self._state = ConversationState.IDLE
            
            return {
                "response": response_text,
                "latency": latency,
                "state": self._state.value,
                **graph_result
            }
        
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            
            # Update state
            self._state = ConversationState.IDLE
            
            # Speak error
            self.tts_manager.speak("I encountered an error processing that.")
            
            raise
    
    async def process_query_streaming(
        self,
        user_input: str,
        user_id: str = "default",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process query with streaming response to TTS.
        
        Optimized for minimal latency by streaming tokens directly.
        
        Args:
            user_input: User query
            user_id: User identifier
            context: Additional context
        
        Returns:
            Response dictionary with metrics
        """
        start_time = time.time()
        first_token_time = None
        token_count = 0
        
        try:
            # Update state
            self._state = ConversationState.THINKING
            
            # Start thinking-aloud
            if self.thinking:
                await self.thinking.start_thinking(user_input)
            
            # Get streaming response from router
            # (In real implementation, would route through graph first)
            token_stream = await self.llm_router.assistant_stream(
                prompt=user_input,
                system="You are ARCHER, a helpful AI assistant."
            )
            
            # Stop thinking-aloud before speaking
            if self.thinking:
                await self.thinking.stop_thinking()
            
            # Update state
            self._state = ConversationState.SPEAKING
            
            # Stream tokens to TTS
            full_response = ""
            
            async for token in token_stream:
                if first_token_time is None:
                    first_token_time = time.time() - start_time
                
                token_count += 1
                full_response += token
                
                # Buffer tokens for smoother speech
                self._stream_buffer.append(token)
                
                if len(self._stream_buffer) >= self._min_buffer_size:
                    chunk = "".join(self._stream_buffer)
                    self.tts_manager.speak(chunk)
                    self._stream_buffer.clear()
            
            # Speak remaining buffer
            if self._stream_buffer:
                chunk = "".join(self._stream_buffer)
                self.tts_manager.speak(chunk)
                self._stream_buffer.clear()
            
            # Calculate metrics
            total_latency = time.time() - start_time
            
            # Update metrics
            self.metrics.total_conversations += 1
            self.metrics.avg_latency = (
                (self.metrics.avg_latency * (self.metrics.total_conversations - 1) + total_latency) /
                self.metrics.total_conversations
            )
            
            # Update state
            self._state = ConversationState.IDLE
            
            logger.info(
                f"Streaming complete: {token_count} tokens, "
                f"first token: {first_token_time:.3f}s, "
                f"total: {total_latency:.3f}s"
            )
            
            return {
                "response": full_response,
                "latency": total_latency,
                "first_token_latency": first_token_time,
                "token_count": token_count,
                "state": self._state.value
            }
        
        except Exception as e:
            logger.error(f"Error in streaming query: {e}")
            self._state = ConversationState.IDLE
            raise
    
    def request_interruption(self):
        """
        Request interruption of current response.
        
        Called when user starts speaking while ARCHER is responding.
        """
        if self._state != ConversationState.SPEAKING:
            return
        
        self._interruption_requested = True
        self.metrics.total_interruptions += 1
        
        # Stop TTS
        # Note: Current TTS implementation doesn't support interruption
        # This would be enhanced in the TTS service improvements
        
        # Update state
        self._state = ConversationState.INTERRUPTED
        
        logger.info("Conversation interrupted")
    
    def get_state(self) -> ConversationState:
        """Get current conversation state"""
        return self._state
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get conversation metrics.
        
        Returns:
            Metrics dictionary
        """
        return {
            "total_conversations": self.metrics.total_conversations,
            "avg_latency": self.metrics.avg_latency,
            "avg_response_length": self.metrics.avg_response_length,
            "total_interruptions": self.metrics.total_interruptions,
            "current_state": self._state.value
        }


# ============================================================================
# SETUP FUNCTION
# ============================================================================

async def create_conversation_flow(
    llm_router: LLMRouter,
    master_graph: MasterGraph,
    thinking_engine: Optional[ThinkingAloudEngine] = None
) -> ConversationFlowManager:
    """
    Create and initialize conversation flow manager.
    
    Args:
        llm_router: LLM router
        master_graph: Master graph
        thinking_engine: Thinking-aloud engine
    
    Returns:
        Initialized ConversationFlowManager
    """
    flow = ConversationFlowManager(
        llm_router=llm_router,
        master_graph=master_graph,
        thinking_engine=thinking_engine
    )
    
    logger.info("Conversation flow manager created")
    
    return flow


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_conversation_flow():
        """Test conversation flow"""
        
        print("Testing Conversation Flow Manager...")
        
        # Would need actual services for real testing
        print("Note: Real testing requires actual LLM, TTS, STT services")
        
        print("\nConceptual test completed! ✅")
    
    asyncio.run(test_conversation_flow())