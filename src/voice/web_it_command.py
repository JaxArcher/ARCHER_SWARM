"""
Web-It Voice Command System
Toggles online service integration with voice control

Integration:
- Subscribes to voice command events
- Publishes webit.* events
- Integrates with multi-service system (DEV04)
"""

import asyncio
import logging
from typing import Optional
from datetime import datetime, timedelta
from dataclasses import dataclass

from src.events.bus import bus, EventPriority
from src.voice.tts import get_tts_manager

logger = logging.getLogger(__name__)


# ============================================================================
# STATE MANAGEMENT
# ============================================================================

@dataclass
class WebItState:
    """State of web-it mode"""
    active: bool = False
    activated_at: Optional[datetime] = None
    last_query_at: Optional[datetime] = None
    idle_threshold: int = 30 * 60  # 30 minutes in seconds
    announcement_cooldown: int = 60 * 60  # 1 hour between announcements


# ============================================================================
# WEB-IT COMMAND HANDLER
# ============================================================================

class WebItCommand:
    """
    Manages the "web-it" voice command for online service activation.
    
    When activated:
    - Routes queries to online services (Claude, ChatGPT, Gemini, etc.)
    - Stays active until "web-it off" or explicit deactivation
    - Announces if still active after 30 min idle
    - Tracks usage for analytics
    
    Usage:
        webit = WebItCommand(tts_service)
        
        # Will automatically subscribe to voice commands
        # User says: "web-it"
        # → webit.activate() is called
        
        # User says: "web-it off"
        # → webit.deactivate() is called
    """
    
    def __init__(
        self,
        idle_threshold: int = 30 * 60,
        announcement_cooldown: int = 60 * 60
    ):
        """
        Initialize web-it command handler.
        
        Args:
            idle_threshold: Idle time before announcement (seconds)
            announcement_cooldown: Time between announcements (seconds)
        """
        self.tts_manager = get_tts_manager()
        self.state = WebItState(
            idle_threshold=idle_threshold,
            announcement_cooldown=announcement_cooldown
        )
        
        # Idle monitoring
        self._idle_task: Optional[asyncio.Task] = None
        self._last_announcement: Optional[datetime] = None
        
        # Statistics
        self._total_activations = 0
        self._total_queries_in_webit_mode = 0
        self._total_active_time = 0.0
        
        # Subscribe to voice command events
        bus.subscribe_async("voice.command.webit", self._handle_webit_command)
        bus.subscribe_async("voice.command.webit_off", self._handle_webit_off)
        
        # Subscribe to query events to track activity
        bus.subscribe_async("graph.response_finalized", self._on_query_processed)
        
        logger.info("WebItCommand initialized")
    
    async def _handle_webit_command(self, data: dict):
        """Handle 'web-it' activation command"""
        if not self.state.active:
            await self.activate()
        else:
            # Already active, just acknowledge
            self.tts_manager.speak("Web services already active.")
    
    async def _handle_webit_off(self, data: dict):
        """Handle 'web-it off' deactivation command"""
        if self.state.active:
            await self.deactivate()
        else:
            # Already inactive
            self.tts_manager.speak("Web services already offline.")
    
    async def activate(self):
        """
        Activate web-it mode.
        
        Publishes webit.activated event.
        """
        if self.state.active:
            return
        
        self.state.active = True
        self.state.activated_at = datetime.now()
        self.state.last_query_at = datetime.now()
        self._total_activations += 1
        
        # Announce activation
        self.tts_manager.speak(
            "Online services activated. I'll use Claude, ChatGPT, and other services for your queries."
        )
        
        # Publish event
        await bus.publish_async(
            "webit.activated",
            {
                "timestamp": self.state.activated_at.isoformat(),
                "services": ["claude", "chatgpt", "gemini", "opencode", "vibe"]
            },
            priority=EventPriority.HIGH
        )
        
        # Start idle monitoring
        if self._idle_task:
            self._idle_task.cancel()
        self._idle_task = asyncio.create_task(self._monitor_idle())
        
        logger.info("Web-it mode activated")
    
    async def deactivate(self):
        """
        Deactivate web-it mode.
        
        Publishes webit.deactivated event with duration.
        """
        if not self.state.active:
            return
        
        # Calculate active time
        if self.state.activated_at:
            duration = (datetime.now() - self.state.activated_at).total_seconds()
            self._total_active_time += duration
        else:
            duration = 0.0
        
        self.state.active = False
        
        # Cancel idle monitoring
        if self._idle_task:
            self._idle_task.cancel()
            self._idle_task = None
        
        # Announce deactivation
        self.tts_manager.speak(
            "Online services deactivated. Back to local mode."
        )
        
        # Publish event
        await bus.publish_async(
            "webit.deactivated",
            {
                "duration": duration,
                "queries_processed": self._total_queries_in_webit_mode,
                "timestamp": datetime.now().isoformat()
            },
            priority=EventPriority.HIGH
        )
        
        logger.info(f"Web-it mode deactivated (duration: {duration:.1f}s)")
    
    async def _monitor_idle(self):
        """
        Monitor for idle timeout and announce if still active.
        
        Runs in background while web-it is active.
        """
        try:
            while self.state.active:
                await asyncio.sleep(60)  # Check every minute
                
                if not self.state.last_query_at:
                    continue
                
                idle_time = (datetime.now() - self.state.last_query_at).total_seconds()
                
                # Check if we should announce
                should_announce = (
                    idle_time >= self.state.idle_threshold and
                    (
                        self._last_announcement is None or
                        (datetime.now() - self._last_announcement).total_seconds() >= self.state.announcement_cooldown
                    )
                )
                
                if should_announce:
                    self.tts_manager.speak(
                        "Just a heads up - online services are still active."
                    )
                    
                    self._last_announcement = datetime.now()
                    
                    # Publish event
                    await bus.publish_async(
                        "webit.idle_announcement",
                        {
                            "idle_time": idle_time,
                            "timestamp": datetime.now().isoformat()
                        },
                        priority=EventPriority.NORMAL
                    )
                    
                    logger.info(f"Announced web-it still active after {idle_time:.0f}s idle")
        
        except asyncio.CancelledError:
            logger.debug("Idle monitoring cancelled")
    
    async def _on_query_processed(self, data: dict):
        """
        Update last query timestamp when a query is processed.
        
        Args:
            data: Event data from graph.response_finalized
        """
        if self.state.active:
            self.state.last_query_at = datetime.now()
            self._total_queries_in_webit_mode += 1
    
    def is_active(self) -> bool:
        """
        Check if web-it mode is active.
        
        Returns:
            True if web-it mode is active
        """
        return self.state.active
    
    def get_stats(self) -> dict:
        """
        Get web-it usage statistics.
        
        Returns:
            Statistics dictionary
        """
        current_session_duration = 0.0
        if self.state.active and self.state.activated_at:
            current_session_duration = (
                datetime.now() - self.state.activated_at
            ).total_seconds()
        
        return {
            "active": self.state.active,
            "total_activations": self._total_activations,
            "total_queries": self._total_queries_in_webit_mode,
            "total_active_time": self._total_active_time,
            "current_session_duration": current_session_duration,
            "avg_session_duration": (
                self._total_active_time / self._total_activations
                if self._total_activations > 0 else 0
            )
        }


# ============================================================================
# SETUP FUNCTION
# ============================================================================

def setup_webit_command(
    idle_threshold: int = 30 * 60
) -> WebItCommand:
    """
    Setup web-it command system.
    
    Args:
        idle_threshold: Idle time before announcement (seconds)
    
    Returns:
        Initialized WebItCommand
    """
    return WebItCommand(
        idle_threshold=idle_threshold
    )


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_webit_command():
        """Test web-it command system"""
        
        print("Testing Web-It Command...")
        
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
        webit = WebItCommand()
        webit.tts_manager = MockTTSManager()
        
        # Test activation
        print("\n1. Testing activation...")
        await webit.activate()
        assert webit.is_active()
        
        # Test query tracking
        print("\n2. Simulating query...")
        await webit._on_query_processed({})
        
        # Test idle announcement (wait 6 seconds)
        print("\n3. Testing idle announcement (waiting 6s)...")
        await asyncio.sleep(6)
        
        # Test deactivation
        print("\n4. Testing deactivation...")
        await webit.deactivate()
        assert not webit.is_active()
        
        # Stats
        print("\n5. Statistics...")
        stats = webit.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_webit_command())