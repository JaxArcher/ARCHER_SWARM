"""
Thinking-Out-Loud System
Verbalizes LLM processing steps with human-like muttering

Integration:
- Subscribes to graph.* events from DEV01
- Uses TTS service for verbalization
- Publishes voice.thinking.* events
"""

import asyncio
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import random
import time

from src.events.bus import bus, EventPriority
from src.voice.tts import get_tts_manager

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

class ComplexityLevel(str, Enum):
    """Query complexity levels"""
    SIMPLE = "simple"          # Quick lookup (1-3 words)
    MODERATE = "moderate"      # Normal reasoning (4-15 words)
    COMPLEX = "complex"        # Multi-step thinking (15+ words)


@dataclass
class MutterConfig:
    """Configuration for muttering behavior"""
    enabled: bool = True
    verbosity: float = 0.5  # 0.0-1.0, how much to verbalize
    use_filler_sounds: bool = True
    use_process_steps: bool = True
    speed_multiplier: float = 1.2  # Faster than normal speech
    volume: float = 0.7  # Slightly quieter than normal
    
    # Complexity thresholds for verbalization
    simple_threshold: float = 0.3
    moderate_threshold: float = 0.5
    complex_threshold: float = 0.8


# ============================================================================
# THINKING-ALOUD ENGINE
# ============================================================================

class ThinkingAloudEngine:
    """
    Engine for verbalizing processing steps during LLM inference.
    
    Creates natural "thinking-out-loud" behavior by:
    1. Playing immediate filler sounds
    2. Verbalizing key processing steps
    3. Using human-like hesitation patterns
    4. Adapting to query complexity
    
    Usage:
        engine = ThinkingAloudEngine(tts_service)
        
        # Subscribe to graph events
        bus.subscribe_async("graph.context_retrieved", engine.on_context_retrieved)
        bus.subscribe_async("graph.agent_selected", engine.on_agent_selected)
        
        # Or use context manager
        async with engine.thinking_context(complexity=ComplexityLevel.MODERATE):
            # Processing happens here
            await process_query()
    """
    
    # Filler sounds (played immediately while waiting)
    FILLER_SOUNDS = [
        "Hmm...",
        "Let me see...",
        "One moment...",
        "Okay...",
        "Right...",
        "Let me think...",
        "Alright...",
        "Uh huh...",
    ]
    
    # Hesitation sounds (inserted randomly)
    HESITATION_SOUNDS = [
        "uh...",
        "um...",
        "er...",
        "ah...",
        "",  # Sometimes no hesitation
        "",  # Weight towards no hesitation
    ]
    
    # Processing step templates
    STEP_TEMPLATES = {
        "searching": [
            "searching {target}...",
            "looking through {target}...",
            "checking {target}...",
            "let me check {target}...",
        ],
        "found": [
            "found {count} {items}...",
            "got {count} {items}...",
            "okay, {count} {items}...",
            "I see {count} {items}...",
        ],
        "analyzing": [
            "analyzing...",
            "processing...",
            "thinking about this...",
            "considering...",
        ],
        "selecting": [
            "deciding...",
            "choosing the best approach...",
            "figuring this out...",
        ],
        "verifying": [
            "double checking...",
            "making sure this is safe...",
            "verifying...",
        ]
    }
    
    def __init__(
        self,
        config: Optional[MutterConfig] = None
    ):
        """
        Initialize thinking-aloud engine.
        
        Args:
            config: Muttering configuration
        """
        self.config = config or MutterConfig()
        self.tts_manager = get_tts_manager()
        
        # State
        self._currently_thinking = False
        self._current_complexity = ComplexityLevel.MODERATE
        self._last_mutter_time = 0.0
        self._min_mutter_interval = 0.5  # Min 500ms between mutters
        
        # Statistics
        self._total_thinking_sessions = 0
        self._total_mutters = 0
        
        logger.info("ThinkingAloudEngine initialized")
    
    def _assess_complexity(self, user_input: str) -> ComplexityLevel:
        """
        Assess query complexity based on length and content.
        
        Args:
            user_input: User's query
        
        Returns:
            Complexity level
        """
        word_count = len(user_input.split())
        
        # Simple heuristic based on word count
        if word_count <= 3:
            return ComplexityLevel.SIMPLE
        elif word_count <= 15:
            return ComplexityLevel.MODERATE
        else:
            return ComplexityLevel.COMPLEX
    
    def _should_verbalize(self) -> bool:
        """
        Determine if we should verbalize based on complexity and config.
        
        Returns:
            True if should verbalize
        """
        if not self.config.enabled:
            return False
        
        # Check complexity threshold
        complexity_thresholds = {
            ComplexityLevel.SIMPLE: self.config.simple_threshold,
            ComplexityLevel.MODERATE: self.config.moderate_threshold,
            ComplexityLevel.COMPLEX: self.config.complex_threshold
        }
        
        threshold = complexity_thresholds.get(
            self._current_complexity,
            self.config.moderate_threshold
        )
        
        return self.config.verbosity >= threshold
    
    def _get_filler(self) -> str:
        """Get a random filler sound"""
        return random.choice(self.FILLER_SOUNDS)
    
    def _get_hesitation(self) -> str:
        """Get a random hesitation sound (or none)"""
        return random.choice(self.HESITATION_SOUNDS)
    
    def _verbalize_step(
        self,
        step_type: str,
        **kwargs
    ) -> Optional[str]:
        """
        Generate verbalization for a processing step.
        
        Args:
            step_type: Type of step (searching, found, analyzing, etc.)
            **kwargs: Template variables
        
        Returns:
            Verbalized step or None
        """
        if step_type not in self.STEP_TEMPLATES:
            logger.warning(f"Unknown step type: {step_type}")
            return None
        
        template = random.choice(self.STEP_TEMPLATES[step_type])
        
        try:
            # Add hesitation occasionally (30% chance)
            hesitation = ""
            if random.random() < 0.3:
                hesitation = self._get_hesitation() + " "
            
            # Format template
            verbalization = hesitation + template.format(**kwargs)
            return verbalization
        
        except KeyError as e:
            logger.warning(f"Missing template variable: {e}")
            return None
    
    async def start_thinking(
        self,
        user_input: Optional[str] = None,
        complexity: Optional[ComplexityLevel] = None
    ):
        """
        Start thinking mode (play initial filler).
        
        Args:
            user_input: User query (for complexity assessment)
            complexity: Override complexity level
        """
        # Assess complexity
        if complexity:
            self._current_complexity = complexity
        elif user_input:
            self._current_complexity = self._assess_complexity(user_input)
        
        if not self._should_verbalize():
            logger.debug("Skipping thinking-aloud (below threshold)")
            return
        
        self._currently_thinking = True
        self._total_thinking_sessions += 1
        
        # Play initial filler sound
        if self.config.use_filler_sounds:
            filler = self._get_filler()
            
            try:
                # Use TTS to speak the filler
                success = self.tts_manager.speak(filler)
                
                if success:
                    # Publish event
                    await bus.publish_async(
                        "voice.thinking.started",
                        {
                            "filler": filler,
                            "complexity": self._current_complexity.value,
                            "timestamp": time.time()
                        },
                        priority=EventPriority.HIGH
                    )
                    
                    logger.debug(f"Started thinking: {filler} (complexity: {self._current_complexity})")
                else:
                    logger.error("Failed to play filler sound")
            
            except Exception as e:
                logger.error(f"Error playing filler: {e}")
    
    async def mutter_step(
        self,
        step_type: str,
        **kwargs
    ):
        """
        Mutter a processing step.
        
        Args:
            step_type: Type of step (searching, found, analyzing, etc.)
            **kwargs: Template variables for the step
        """
        if not self._currently_thinking:
            return
        
        if not self.config.use_process_steps:
            return
        
        # Rate limiting - don't mutter too frequently
        current_time = time.time()
        if current_time - self._last_mutter_time < self._min_mutter_interval:
            logger.debug("Skipping mutter (too soon)")
            return
        
        # Generate verbalization
        verbalization = self._verbalize_step(step_type, **kwargs)
        if not verbalization:
            return
        
        try:
            # Speak the mutter
            success = self.tts_manager.speak(verbalization)
            
            if success:
                self._last_mutter_time = current_time
                self._total_mutters += 1
                
                # Publish event
                await bus.publish_async(
                    "voice.thinking.muttered",
                    {
                        "step_type": step_type,
                        "verbalization": verbalization,
                        "timestamp": current_time
                    },
                    priority=EventPriority.NORMAL
                )
                
                logger.debug(f"Muttered: {verbalization}")
            else:
                logger.error("Failed to mutter step")
        
        except Exception as e:
            logger.error(f"Error muttering step: {e}")
    
    async def stop_thinking(self):
        """Stop thinking mode"""
        if not self._currently_thinking:
            return
        
        self._currently_thinking = False
        
        # Publish event
        await bus.publish_async(
            "voice.thinking.stopped",
            {"timestamp": time.time()},
            priority=EventPriority.NORMAL
        )
        
        logger.debug("Stopped thinking")
    
    # -------------------------------------------------------------------------
    # EVENT HANDLERS (Subscribe to graph events)
    # -------------------------------------------------------------------------
    
    async def on_context_retrieved(self, data: Dict[str, Any]):
        """
        Handle graph.context_retrieved event.
        
        Args:
            data: Event data with memory_count
        """
        if not self._currently_thinking:
            return
        
        memory_count = data.get("memory_count", 0)
        
        if memory_count > 0:
            await self.mutter_step(
                "found",
                count=memory_count,
                items="memories" if memory_count > 1 else "memory"
            )
        else:
            await self.mutter_step("searching", target="my memories")
    
    async def on_agent_selected(self, data: Dict[str, Any]):
        """
        Handle graph.agent_selected event.
        
        Args:
            data: Event data with agent name
        """
        if not self._currently_thinking:
            return
        
        await self.mutter_step("selecting")
    
    async def on_agent_executed(self, data: Dict[str, Any]):
        """
        Handle graph.agent_executed event.
        
        Args:
            data: Event data with agent info
        """
        if not self._currently_thinking:
            return
        
        await self.mutter_step("analyzing")
    
    async def on_response_verified(self, data: Dict[str, Any]):
        """
        Handle graph.response_verified event.
        
        Args:
            data: Event data with verification result
        """
        if not self._currently_thinking:
            return
        
        verification_passed = data.get("verification_passed", True)
        
        if verification_passed:
            await self.mutter_step("verifying")
    
    # -------------------------------------------------------------------------
    # CONTEXT MANAGER (Easy usage)
    # -------------------------------------------------------------------------
    
    async def __aenter__(self):
        """Enter thinking context"""
        await self.start_thinking()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit thinking context"""
        await self.stop_thinking()
    
    def thinking_context(
        self,
        user_input: Optional[str] = None,
        complexity: Optional[ComplexityLevel] = None
    ):
        """
        Create a thinking context manager.
        
        Args:
            user_input: User query
            complexity: Override complexity
        
        Returns:
            Self as context manager
        
        Example:
            async with engine.thinking_context(user_input="What is AI?"):
                # Process query
                await process()
        """
        # Store parameters for __aenter__
        self._context_user_input = user_input
        self._context_complexity = complexity
        return self
    
    # Override __aenter__ to use stored context
    async def __aenter__(self):
        user_input = getattr(self, '_context_user_input', None)
        complexity = getattr(self, '_context_complexity', None)
        await self.start_thinking(user_input, complexity)
        return self
    
    # -------------------------------------------------------------------------
    # STATISTICS & MONITORING
    # -------------------------------------------------------------------------
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get thinking-aloud statistics.
        
        Returns:
            Stats dictionary
        """
        return {
            "total_sessions": self._total_thinking_sessions,
            "total_mutters": self._total_mutters,
            "avg_mutters_per_session": (
                self._total_mutters / self._total_thinking_sessions
                if self._total_thinking_sessions > 0 else 0
            ),
            "config": {
                "enabled": self.config.enabled,
                "verbosity": self.config.verbosity,
                "use_filler": self.config.use_filler_sounds,
                "use_steps": self.config.use_process_steps
            }
        }


# ============================================================================
# SETUP FUNCTION
# ============================================================================

def setup_thinking_aloud(
    config: Optional[MutterConfig] = None
) -> ThinkingAloudEngine:
    """
    Setup thinking-aloud engine and subscribe to graph events.
    
    Args:
        config: Muttering configuration
    
    Returns:
        Initialized ThinkingAloudEngine
    """
    engine = ThinkingAloudEngine(config)
    
    # Subscribe to graph events
    bus.subscribe_async("graph.context_retrieved", engine.on_context_retrieved)
    bus.subscribe_async("graph.agent_selected", engine.on_agent_selected)
    bus.subscribe_async("graph.agent_executed", engine.on_agent_executed)
    bus.subscribe_async("graph.response_verified", engine.on_response_verified)
    
    logger.info("Thinking-aloud engine subscribed to graph events")
    
    return engine


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_thinking_aloud():
        """Test thinking-aloud system"""
        
        print("Testing Thinking-Aloud Engine...")
        
        # Create mock TTS
        class MockTTS:
            def speak(self, text):
                print(f"  [TTS] {text}")
                return True
        
        # Monkey patch the TTS manager
        class MockTTSManager:
            def speak(self, text):
                print(f"  [TTS] {text}")
                return True
        
        # Test with mock
        engine = ThinkingAloudEngine()
        engine.tts_manager = MockTTSManager()
        
        # Test context manager
        print("\n1. Testing context manager...")
        async with engine.thinking_context(user_input="What is quantum physics?"):
            print("  Processing...")
            await asyncio.sleep(0.1)
        
        # Test event handlers
        print("\n2. Testing event handlers...")
        await engine.start_thinking(user_input="test")
        await engine.on_context_retrieved({"memory_count": 5})
        await asyncio.sleep(0.6)  # Wait for rate limit
        await engine.on_agent_selected({"agent": "ASSISTANT"})
        await asyncio.sleep(0.6)
        await engine.stop_thinking()
        
        # Stats
        print("\n3. Statistics...")
        stats = engine.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_thinking_aloud())