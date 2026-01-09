# TTS Troubleshooting Report - 04JAN2026

## Issue Description

The ARCHER desktop GUI successfully tests TTS functionality when using the "Test TTS" button, but does not produce TTS responses when receiving responses from the LLM backend.

## Root Cause Analysis

### Current Implementation

1. **TTS Test Functionality (Working)**:
   - The GUI has a dedicated "Test TTS" button that calls `test_tts()` method
   - This method directly uses `get_tts_manager().speak(text)` to generate speech
   - The TTS system is properly initialized and functional

2. **LLM Response Handling (Not Working)**:
   - The `BackendWorker` class sends prompts to the backend API at `/agent/invoke`
   - When responses are received, they are emitted via `response_received` signal
   - The `on_response_received()` method only:
     - Logs the response to the console
     - Displays the response on the canvas
     - Resets the orb state to "idle"
   - **Missing**: No call to TTS system to speak the response

### Architecture Mismatch

The issue stems from an architectural disconnect:

1. **Conversation Flow System** (`src/voice/conversation_flow.py`):
   - Designed to automatically handle TTS for LLM responses
   - Uses `ConversationFlowManager` with integrated TTS
   - Calls `self.tts_manager.speak(response_text)` automatically
   - This is the "proper" way responses should be handled

2. **GUI Backend Worker** (`archer_desktop_gui.py`):
   - Uses a simplified approach with direct HTTP calls
   - Bypasses the conversation flow system entirely
   - Only handles text responses, no TTS integration

### Code Evidence

**Missing TTS call in `on_response_received()`:**
```python
def on_response_received(self, response):
    """Handle response from backend."""
    self.console_widget.log(f"ARCHER: {response}", "SUCCESS")
    self.canvas_widget.display_content(response, "ARCHER Response")
    
    # Reset orb state
    self.orb_widget.set_state("idle")
    
    # MISSING: TTS call should be here!
    # self._speak_response(response)
```

**Working TTS in conversation flow:**
```python
# From src/voice/conversation_flow.py
# Update state
self._state = ConversationState.SPEAKING

# Speak response - THIS IS WHAT'S MISSING IN GUI
self.tts_manager.speak(response_text)
```

## Recommended Solutions

### Option 1: Quick Fix (Minimal Change)
Add TTS call directly to `on_response_received()`:

```python
def on_response_received(self, response):
    """Handle response from backend."""
    self.console_widget.log(f"ARCHER: {response}", "SUCCESS")
    self.canvas_widget.display_content(response, "ARCHER Response")
    
    # Speak the response
    try:
        from src.voice.tts import get_tts_manager
        tts = get_tts_manager()
        self.orb_widget.set_state("speaking")
        tts.speak(response)
    except Exception as e:
        self.console_widget.log(f"TTS error: {e}", "ERROR")
    finally:
        self.orb_widget.set_state("idle")
```

### Option 2: Architectural Fix (Recommended)
Integrate the conversation flow system into the GUI:

1. Modify `BackendWorker` to use `ConversationFlowManager`
2. Replace direct HTTP calls with the conversation flow pipeline
3. This provides proper state management and TTS integration

### Option 3: Configuration-Based Solution
Add a configuration option to enable/disable auto-TTS:

```python
# In GUI initialization
self.auto_tts_enabled = True  # Could be from config/env

# In on_response_received
def on_response_received(self, response):
    # ... existing code ...
    
    if self.auto_tts_enabled:
        self._speak_response(response)
```

## Additional Findings

1. **TTS Status Updates**: The GUI properly shows TTS status and engine info
2. **TTS Engine Selection**: The system supports multiple engines (Chatterbox, Coqui, IndexTTS)
3. **Error Handling**: TTS errors are properly logged to the console
4. **State Management**: Orb state changes work correctly for manual TTS testing

## Verification Steps

To verify the fix works:

1. **Test TTS Button**: Should continue to work as before
2. **LLM Responses**: Should now be spoken automatically
3. **Error Handling**: Should gracefully handle TTS failures
4. **State Management**: Orb should show "speaking" state during TTS

## Files That Need Modification

- `archer_desktop_gui.py`: Add TTS call to `on_response_received()` method
- Optional: Add configuration for auto-TTS feature

## Conclusion

The issue is a simple missing TTS call in the response handler, not a fundamental problem with the TTS system itself. The TTS infrastructure is working correctly (as evidenced by the test button), but the GUI's response handling doesn't trigger it for LLM responses.

The fix requires adding a TTS call to the `on_response_received()` method, similar to how the conversation flow system handles responses in the voice pipeline.