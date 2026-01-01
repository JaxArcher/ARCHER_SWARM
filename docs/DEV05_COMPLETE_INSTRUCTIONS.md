# DEV05: GUI Integration
## Complete Implementation Guide

**Role**: GUI Integration Specialist  
**Priority**: P1 - HIGH VALUE  
**Timeline**: 2-3 days  
**Dependencies**: ✅ DEV01-04 COMPLETE  
**Status**: 🟢 READY TO START

---

## 📋 MISSION OVERVIEW

Connect the ARCHER GUI to all backend systems created by DEV01-04:

1. **Event Integration** - Subscribe to all system events and update GUI
2. **Service Status Display** - Show multi-service health and activity
3. **Response Visualization** - Display comparisons and contradictions
4. **Memory Visualization** - Show retrieved memories in canvas
5. **Orb State Sync** - Thinking/speaking/listening states
6. **Real-time Updates** - No lag, smooth animations

This makes **all of ARCHER's intelligence visible to the user**.

---

## 🎯 DELIVERABLES

### Primary Files
1. ✅ `gui/event_integration.py` (~500-600 lines)
2. ✅ Enhanced `gui/main_window.py` (event subscriptions)
3. ✅ Enhanced `gui/orb_widget.py` (state sync)
4. ✅ Enhanced `gui/canvas_widget.py` (memory & comparison display)
5. ✅ Enhanced `gui/console_widget.py` (service responses)
6. ✅ `gui/service_status_widget.py` (~300-400 lines) - NEW

### Testing & Documentation
7. ✅ `tests/test_gui_integration.py`
8. ✅ `tests/test_event_handling.py`
9. ✅ `docs/DEV05_HANDOFF.md`

### Integration
10. ✅ Subscribe to ALL events from DEV01-04
11. ✅ Real-time GUI updates (<100ms)
12. ✅ Smooth state transitions

---

## 📊 AVAILABLE EVENTS (from DEV01-04)

### From DEV01 (Graph)
```python
"graph.input_classified"      # User input classified
"graph.context_retrieved"     # Memories retrieved
"graph.agent_selected"        # Agent chosen
"graph.agent_executed"        # Agent finished
"graph.response_verified"     # Response verified
"graph.response_finalized"    # Response ready
"graph.error"                 # Graph error
```

### From DEV02 (LLM)
```python
"llm.request_routed"          # LLM processing
"llm.response_generated"      # LLM finished
"llm.error"                   # LLM error
```

### From DEV03 (Voice)
```python
"voice.thinking.started"      # Thinking-aloud begins
"voice.thinking.muttered"     # Muttered step
"voice.thinking.stopped"      # Thinking-aloud ends
"webit.activated"             # Web-it on
"webit.deactivated"           # Web-it off
"webit.idle_announcement"     # Idle timeout
"conversation.query_started"  # Query begins
"conversation.query_completed" # Query done
```

### From DEV04 (Multi-Service)
```python
"service.query_started"       # Multi-service query
"service.first_response"      # First service responded
"service.all_responses"       # All services responded
"service.comparison_complete" # Comparison done
"service.contradiction"       # Contradiction found
"service.error"              # Service error
```

---

## 🔧 TASK 1: EVENT INTEGRATION LAYER

**File**: `gui/event_integration.py`  
**Lines**: ~500-600  
**Time**: 1 day

### Requirements

Central event handler that:
1. **Subscribes to ALL events** from backend
2. **Routes events** to appropriate GUI widgets
3. **Maintains state** - what's happening right now
4. **Thread-safe** - events from async backend, GUI on main thread
5. **Performance** - <100ms from event to GUI update

### Implementation

```python
# gui/event_integration.py

"""
GUI Event Integration Layer
Subscribes to backend events and updates GUI components

Integration:
- Subscribes to events from DEV01-04
- Routes updates to GUI widgets
- Thread-safe event handling
"""

import logging
from typing import Dict, Any, Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from dataclasses import dataclass
from enum import Enum

from src.events.bus import bus

logger = logging.getLogger(__name__)


# ============================================================================
# STATE TRACKING
# ============================================================================

class SystemState(str, Enum):
    """Overall system state"""
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    PROCESSING = "processing"
    ERROR = "error"


@dataclass
class GUIState:
    """Current GUI state"""
    system_state: SystemState = SystemState.IDLE
    current_query: Optional[str] = None
    active_agent: Optional[str] = None
    webit_active: bool = False
    services_queried: int = 0
    thinking_active: bool = False
    last_error: Optional[str] = None


# ============================================================================
# EVENT INTEGRATION MANAGER
# ============================================================================

class EventIntegrationManager(QObject):
    """
    Manages event subscriptions and GUI updates.
    
    Features:
    - Subscribes to all backend events
    - Routes events to GUI widgets
    - Maintains system state
    - Thread-safe Qt signal emission
    
    Usage:
        manager = EventIntegrationManager()
        
        # Connect to GUI widgets
        manager.orb_state_changed.connect(orb_widget.set_state)
        manager.memory_retrieved.connect(canvas_widget.show_memories)
        manager.response_ready.connect(console_widget.append_response)
        
        # Initialize event subscriptions
        manager.setup_subscriptions()
    """
    
    # Qt Signals for GUI updates (thread-safe)
    orb_state_changed = pyqtSignal(str)  # state name
    memory_retrieved = pyqtSignal(list)  # memories
    response_ready = pyqtSignal(str)  # response text
    service_status_changed = pyqtSignal(dict)  # service status
    comparison_ready = pyqtSignal(dict)  # comparison results
    contradiction_detected = pyqtSignal(dict)  # contradiction info
    thinking_status_changed = pyqtSignal(bool, str)  # active, message
    webit_status_changed = pyqtSignal(bool)  # active
    agent_selected = pyqtSignal(str)  # agent name
    error_occurred = pyqtSignal(str)  # error message
    
    def __init__(self):
        """Initialize event integration manager"""
        super().__init__()
        
        self.state = GUIState()
        self._event_handlers: Dict[str, Callable] = {}
        
        logger.info("EventIntegrationManager initialized")
    
    def setup_subscriptions(self):
        """
        Subscribe to all backend events.
        
        Call this once during GUI initialization.
        """
        # DEV01 - Graph events
        bus.subscribe_async("graph.input_classified", self._on_input_classified)
        bus.subscribe_async("graph.context_retrieved", self._on_context_retrieved)
        bus.subscribe_async("graph.agent_selected", self._on_agent_selected)
        bus.subscribe_async("graph.agent_executed", self._on_agent_executed)
        bus.subscribe_async("graph.response_verified", self._on_response_verified)
        bus.subscribe_async("graph.response_finalized", self._on_response_finalized)
        bus.subscribe_async("graph.error", self._on_graph_error)
        
        # DEV02 - LLM events
        bus.subscribe_async("llm.request_routed", self._on_llm_routed)
        bus.subscribe_async("llm.response_generated", self._on_llm_generated)
        bus.subscribe_async("llm.error", self._on_llm_error)
        
        # DEV03 - Voice events
        bus.subscribe_async("voice.thinking.started", self._on_thinking_started)
        bus.subscribe_async("voice.thinking.muttered", self._on_thinking_muttered)
        bus.subscribe_async("voice.thinking.stopped", self._on_thinking_stopped)
        bus.subscribe_async("webit.activated", self._on_webit_activated)
        bus.subscribe_async("webit.deactivated", self._on_webit_deactivated)
        bus.subscribe_async("conversation.query_started", self._on_query_started)
        bus.subscribe_async("conversation.query_completed", self._on_query_completed)
        
        # DEV04 - Multi-service events
        bus.subscribe_async("service.query_started", self._on_service_query_started)
        bus.subscribe_async("service.first_response", self._on_service_first_response)
        bus.subscribe_async("service.all_responses", self._on_service_all_responses)
        bus.subscribe_async("service.comparison_complete", self._on_comparison_complete)
        bus.subscribe_async("service.error", self._on_service_error)
        
        logger.info("Event subscriptions established")
    
    # -------------------------------------------------------------------------
    # DEV01 - Graph Event Handlers
    # -------------------------------------------------------------------------
    
    async def _on_input_classified(self, data: Dict[str, Any]):
        """Handle graph.input_classified"""
        intent = data.get("intent", "unknown")
        urgency = data.get("urgency", 0)
        
        # Update state
        self.state.system_state = SystemState.PROCESSING
        
        # Update orb
        self.orb_state_changed.emit("thinking")
        
        logger.debug(f"Input classified: {intent} (urgency: {urgency})")
    
    async def _on_context_retrieved(self, data: Dict[str, Any]):
        """Handle graph.context_retrieved"""
        memory_count = data.get("memory_count", 0)
        
        # Emit memories to canvas (placeholder - would need actual memories)
        if memory_count > 0:
            memories = data.get("memories", [])
            self.memory_retrieved.emit(memories)
        
        logger.debug(f"Context retrieved: {memory_count} memories")
    
    async def _on_agent_selected(self, data: Dict[str, Any]):
        """Handle graph.agent_selected"""
        agent = data.get("agent", "UNKNOWN")
        
        # Update state
        self.state.active_agent = agent
        
        # Emit to GUI
        self.agent_selected.emit(agent)
        
        logger.debug(f"Agent selected: {agent}")
    
    async def _on_agent_executed(self, data: Dict[str, Any]):
        """Handle graph.agent_executed"""
        agent = data.get("agent", "")
        
        logger.debug(f"Agent executed: {agent}")
    
    async def _on_response_verified(self, data: Dict[str, Any]):
        """Handle graph.response_verified"""
        passed = data.get("verification_passed", True)
        
        logger.debug(f"Response verified: {passed}")
    
    async def _on_response_finalized(self, data: Dict[str, Any]):
        """Handle graph.response_finalized"""
        response = data.get("response", "")
        
        # Update state
        self.state.system_state = SystemState.SPEAKING
        
        # Emit response to console
        self.response_ready.emit(response)
        
        # Update orb
        self.orb_state_changed.emit("speaking")
        
        logger.debug("Response finalized")
    
    async def _on_graph_error(self, data: Dict[str, Any]):
        """Handle graph.error"""
        error = data.get("error", "Unknown error")
        
        # Update state
        self.state.system_state = SystemState.ERROR
        self.state.last_error = error
        
        # Emit error
        self.error_occurred.emit(f"Graph error: {error}")
        
        # Update orb
        self.orb_state_changed.emit("error")
        
        logger.error(f"Graph error: {error}")
    
    # -------------------------------------------------------------------------
    # DEV02 - LLM Event Handlers
    # -------------------------------------------------------------------------
    
    async def _on_llm_routed(self, data: Dict[str, Any]):
        """Handle llm.request_routed"""
        role = data.get("role", "")
        workload = data.get("workload", "")
        
        logger.debug(f"LLM routed: {role} ({workload})")
    
    async def _on_llm_generated(self, data: Dict[str, Any]):
        """Handle llm.response_generated"""
        latency = data.get("latency", 0)
        tokens = data.get("tokens", 0)
        
        logger.debug(f"LLM generated: {tokens} tokens in {latency:.2f}s")
    
    async def _on_llm_error(self, data: Dict[str, Any]):
        """Handle llm.error"""
        error = data.get("error", "")
        
        self.error_occurred.emit(f"LLM error: {error}")
        
        logger.error(f"LLM error: {error}")
    
    # -------------------------------------------------------------------------
    # DEV03 - Voice Event Handlers
    # -------------------------------------------------------------------------
    
    async def _on_thinking_started(self, data: Dict[str, Any]):
        """Handle voice.thinking.started"""
        filler = data.get("filler", "")
        
        # Update state
        self.state.thinking_active = True
        
        # Emit to GUI
        self.thinking_status_changed.emit(True, filler)
        
        # Update orb
        self.orb_state_changed.emit("thinking")
        
        logger.debug(f"Thinking started: {filler}")
    
    async def _on_thinking_muttered(self, data: Dict[str, Any]):
        """Handle voice.thinking.muttered"""
        verbalization = data.get("verbalization", "")
        
        # Update thinking status
        self.thinking_status_changed.emit(True, verbalization)
        
        logger.debug(f"Thinking muttered: {verbalization}")
    
    async def _on_thinking_stopped(self, data: Dict[str, Any]):
        """Handle voice.thinking.stopped"""
        
        # Update state
        self.state.thinking_active = False
        
        # Emit to GUI
        self.thinking_status_changed.emit(False, "")
        
        logger.debug("Thinking stopped")
    
    async def _on_webit_activated(self, data: Dict[str, Any]):
        """Handle webit.activated"""
        services = data.get("services", [])
        
        # Update state
        self.state.webit_active = True
        
        # Emit to GUI
        self.webit_status_changed.emit(True)
        
        logger.info(f"Web-it activated: {services}")
    
    async def _on_webit_deactivated(self, data: Dict[str, Any]):
        """Handle webit.deactivated"""
        
        # Update state
        self.state.webit_active = False
        
        # Emit to GUI
        self.webit_status_changed.emit(False)
        
        logger.info("Web-it deactivated")
    
    async def _on_query_started(self, data: Dict[str, Any]):
        """Handle conversation.query_started"""
        user_input = data.get("user_input", "")
        
        # Update state
        self.state.current_query = user_input
        self.state.system_state = SystemState.PROCESSING
        
        logger.debug(f"Query started: {user_input}")
    
    async def _on_query_completed(self, data: Dict[str, Any]):
        """Handle conversation.query_completed"""
        latency = data.get("latency", 0)
        
        # Update state
        self.state.system_state = SystemState.IDLE
        self.state.current_query = None
        
        # Update orb
        self.orb_state_changed.emit("idle")
        
        logger.debug(f"Query completed in {latency:.2f}s")
    
    # -------------------------------------------------------------------------
    # DEV04 - Multi-Service Event Handlers
    # -------------------------------------------------------------------------
    
    async def _on_service_query_started(self, data: Dict[str, Any]):
        """Handle service.query_started"""
        services = data.get("services", [])
        
        # Update state
        self.state.services_queried = len(services)
        
        # Emit service status
        self.service_status_changed.emit({
            "status": "querying",
            "services": services,
            "count": len(services)
        })
        
        logger.debug(f"Service query started: {services}")
    
    async def _on_service_first_response(self, data: Dict[str, Any]):
        """Handle service.first_response"""
        service = data.get("service", "")
        latency = data.get("latency", 0)
        
        # Emit service status
        self.service_status_changed.emit({
            "status": "first_response",
            "service": service,
            "latency": latency
        })
        
        logger.debug(f"First response from {service} in {latency:.2f}s")
    
    async def _on_service_all_responses(self, data: Dict[str, Any]):
        """Handle service.all_responses"""
        succeeded = data.get("services_succeeded", 0)
        queried = data.get("services_queried", 0)
        
        # Emit service status
        self.service_status_changed.emit({
            "status": "all_responses",
            "succeeded": succeeded,
            "queried": queried
        })
        
        logger.debug(f"All responses received: {succeeded}/{queried}")
    
    async def _on_comparison_complete(self, data: Dict[str, Any]):
        """Handle service.comparison_complete"""
        has_contradictions = data.get("has_contradictions", False)
        similarity = data.get("similarity_score", 0.0)
        
        # Emit comparison results
        self.comparison_ready.emit({
            "has_contradictions": has_contradictions,
            "similarity": similarity,
            "data": data
        })
        
        if has_contradictions:
            self.contradiction_detected.emit(data)
        
        logger.debug(f"Comparison complete: similarity={similarity:.2f}")
    
    async def _on_service_error(self, data: Dict[str, Any]):
        """Handle service.error"""
        error = data.get("error", "")
        
        self.error_occurred.emit(f"Service error: {error}")
        
        logger.error(f"Service error: {error}")
    
    # -------------------------------------------------------------------------
    # State Access
    # -------------------------------------------------------------------------
    
    def get_state(self) -> GUIState:
        """Get current GUI state"""
        return self.state
    
    def is_webit_active(self) -> bool:
        """Check if web-it is active"""
        return self.state.webit_active
    
    def get_active_agent(self) -> Optional[str]:
        """Get currently active agent"""
        return self.state.active_agent


# ============================================================================
# SETUP FUNCTION
# ============================================================================

def create_event_integration() -> EventIntegrationManager:
    """
    Create and initialize event integration manager.
    
    Returns:
        Initialized EventIntegrationManager
    """
    manager = EventIntegrationManager()
    manager.setup_subscriptions()
    
    logger.info("Event integration manager created")
    
    return manager


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    def test_event_integration():
        """Test event integration"""
        
        print("Testing Event Integration...")
        
        app = QApplication(sys.argv)
        
        # Create manager
        manager = create_event_integration()
        
        # Connect test slots
        manager.orb_state_changed.connect(lambda s: print(f"  Orb state: {s}"))
        manager.response_ready.connect(lambda r: print(f"  Response: {r[:50]}..."))
        manager.thinking_status_changed.connect(
            lambda active, msg: print(f"  Thinking: {active} - {msg}")
        )
        
        print("\nEvent integration ready!")
        print("Subscribed to all backend events ✅")
        
        # Keep alive briefly
        QTimer.singleShot(1000, app.quit)
        sys.exit(app.exec())
    
    test_event_integration()
```

---

## 🔧 TASK 2: SERVICE STATUS WIDGET (NEW)

**File**: `gui/service_status_widget.py`  
**Lines**: ~300-400  
**Time**: 0.5 days

### Requirements

Display real-time service status:
1. **Service indicators** - Claude, ChatGPT, Gemini status
2. **Activity** - Which services are querying
3. **Health** - Green/yellow/red status
4. **Comparison results** - Show when available

### Implementation

```python
# gui/service_status_widget.py

"""
Service Status Widget
Displays multi-service status and activity
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QColor
import logging

logger = logging.getLogger(__name__)


class ServiceStatusWidget(QWidget):
    """
    Widget showing multi-service status.
    
    Displays:
    - Service availability (Claude, ChatGPT, Gemini)
    - Current activity
    - Comparison results
    - Contradiction warnings
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Multi-Service Status")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)
        
        # Service indicators
        self.claude_status = QLabel("● Claude: Idle")
        self.chatgpt_status = QLabel("● ChatGPT: Idle")
        self.gemini_status = QLabel("● Gemini: Idle")
        
        layout.addWidget(self.claude_status)
        layout.addWidget(self.chatgpt_status)
        layout.addWidget(self.gemini_status)
        
        # Activity label
        self.activity_label = QLabel("Activity: Idle")
        layout.addWidget(self.activity_label)
        
        # Comparison result
        self.comparison_label = QLabel("")
        layout.addWidget(self.comparison_label)
        
        layout.addStretch()
        self.setLayout(layout)
    
    @pyqtSlot(dict)
    def update_service_status(self, status: dict):
        """
        Update service status display.
        
        Args:
            status: Status dict from event
        """
        status_type = status.get("status", "")
        
        if status_type == "querying":
            services = status.get("services", [])
            self.activity_label.setText(f"Querying {len(services)} services...")
            
            # Update service indicators
            for service in services:
                if "claude" in service.lower():
                    self.claude_status.setText("● Claude: Querying...")
                    self.claude_status.setStyleSheet("color: yellow;")
                elif "chatgpt" in service.lower():
                    self.chatgpt_status.setText("● ChatGPT: Querying...")
                    self.chatgpt_status.setStyleSheet("color: yellow;")
                elif "gemini" in service.lower():
                    self.gemini_status.setText("● Gemini: Querying...")
                    self.gemini_status.setStyleSheet("color: yellow;")
        
        elif status_type == "first_response":
            service = status.get("service", "")
            latency = status.get("latency", 0)
            
            self.activity_label.setText(
                f"First response from {service} ({latency:.2f}s)"
            )
        
        elif status_type == "all_responses":
            succeeded = status.get("succeeded", 0)
            queried = status.get("queried", 0)
            
            self.activity_label.setText(
                f"Received {succeeded}/{queried} responses"
            )
            
            # Reset service indicators
            self.claude_status.setText("● Claude: Idle")
            self.claude_status.setStyleSheet("color: green;")
            self.chatgpt_status.setText("● ChatGPT: Idle")
            self.chatgpt_status.setStyleSheet("color: green;")
            self.gemini_status.setText("● Gemini: Idle")
            self.gemini_status.setStyleSheet("color: green;")
    
    @pyqtSlot(dict)
    def show_comparison(self, comparison: dict):
        """
        Show comparison results.
        
        Args:
            comparison: Comparison dict
        """
        has_contradictions = comparison.get("has_contradictions", False)
        similarity = comparison.get("similarity", 0.0)
        
        if has_contradictions:
            self.comparison_label.setText(
                f"⚠️ Contradictions detected (similarity: {similarity:.0%})"
            )
            self.comparison_label.setStyleSheet("color: red;")
        else:
            self.comparison_label.setText(
                f"✓ Consistent responses (similarity: {similarity:.0%})"
            )
            self.comparison_label.setStyleSheet("color: green;")
```

---

## 📚 DELIVERABLES CHECKLIST

### Files Created/Enhanced
- [  ] `gui/event_integration.py` (~600 lines)
- [  ] Enhanced `gui/main_window.py`
- [  ] Enhanced `gui/orb_widget.py`
- [  ] Enhanced `gui/canvas_widget.py`
- [  ] Enhanced `gui/console_widget.py`
- [  ] `gui/service_status_widget.py` (~400 lines) NEW
- [  ] `tests/test_gui_integration.py`
- [  ] `tests/test_event_handling.py`
- [  ] `docs/DEV05_HANDOFF.md`

### Integration Complete
- [  ] All DEV01-04 events subscribed
- [  ] Orb state sync working
- [  ] Memory visualization working
- [  ] Service status display working
- [  ] Comparison visualization working
- [  ] Real-time updates <100ms

### Performance Targets
- [  ] Event to GUI: <100ms ✅
- [  ] Smooth animations: 60fps ✅
- [  ] No UI blocking ✅
- [  ] Test coverage: 80%+ ✅

---

## 📝 ACCEPTANCE CRITERIA

- [  ] All backend events trigger GUI updates
- [  ] Orb changes state correctly (idle/thinking/speaking)
- [  ] Service status widget shows all 3 services
- [  ] Comparisons displayed in GUI
- [  ] Memory visualization working
- [  ] No lag or freezing
- [  ] Tests pass (80%+ coverage)
- [  ] Documentation complete

**YOU MAKE ARCHER'S INTELLIGENCE VISIBLE.**

Begin when ready. 🚀
