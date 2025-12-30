# ARCHER GUI API Reference

## Table of Contents

1. [ARCHERGUI Class](#archergui-class)
2. [OrbAnimation Class](#orbanimation-class)
3. [Signals and Events](#signals-and-events)
4. [Integration Guide](#integration-guide)
5. [Examples](#examples)

## ARCHERGUI Class

### Overview

The main GUI class for ARCHER AI Assistant.

### Constructor

```python
from src.ui.archer_gui import ARCHERGUI

gui = ARCHERGUI()
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `input_field` | QLineEdit | Text input field |
| `response_area` | QTextEdit | Response display area |
| `transcription_area` | QTextEdit | Live transcription display |
| `status_label` | QLabel | Status bar label |
| `orb_animation` | OrbAnimation | 3D orb animation widget |

### Methods

#### User Input

```python
def update_input_placeholder(self, placeholder: str)
```
Update the input field placeholder text.

**Parameters:**
- `placeholder` (str): Text to display as placeholder

**Example:**
```python
gui.update_input_placeholder("Ask me anything...")
```

#### Status Management

```python
def update_status(self, message: str)
```
Update the status bar message.

**Parameters:**
- `message` (str): Status message to display

**Example:**
```python
gui.update_status("Processing your request...")
```

#### Orb State Management

```python
def set_orb_state(self, state: str)
```
Set the 3D orb state.

**Parameters:**
- `state` (str): One of 'idle', 'listening', 'thinking', 'speaking', 'error'

**Example:**
```python
gui.set_orb_state("listening")
```

```python
def get_orb_state(self) -> str
```
Get the current orb state.

**Returns:**
- `str`: Current state ('idle', 'listening', 'thinking', 'speaking', 'error')

**Example:**
```python
current_state = gui.get_orb_state()
```

#### Transcription Management

```python
def add_transcription(self, text: str)
```
Add text to the live transcription display.

**Parameters:**
- `text` (str): Transcription text to add

**Example:**
```python
gui.add_transcription("Hello, how can I help you today?")
```

```python
def clear_transcription(self)
```
Clear the transcription display.

**Example:**
```python
gui.clear_transcription()
```

#### Response Management

```python
def add_response(self, response: str)
```
Add ARCHER response to the display.

**Parameters:**
- `response` (str): Response text to display

**Example:**
```python
gui.add_response("The weather today is sunny with a high of 75°F.")
```

### Signals

| Signal | Description |
|--------|-------------|
| `user_input_submitted(str)` | Emitted when user submits input |

**Example:**
```python
gui.user_input_submitted.connect(lambda text: print(f"User said: {text}"))
```

## OrbAnimation Class

### Overview

3D orb animation widget using PyVista.

### Constructor

```python
from src.ui.orb_animation import OrbAnimation

orb = OrbAnimation()
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `current_state` | str | Current orb state |
| `state_colors` | dict | Color mapping for states |
| `pulse_amplitude` | float | Animation pulse amplitude |
| `pulse_speed` | float | Animation pulse speed |

### Methods

```python
def set_state(self, state: str)
```
Set the orb state.

**Parameters:**
- `state` (str): One of 'idle', 'listening', 'thinking', 'speaking', 'error'

**Example:**
```python
orb.set_state("thinking")
```

```python
def get_state(self) -> str
```
Get the current orb state.

**Returns:**
- `str`: Current state

**Example:**
```python
state = orb.get_state()
```

```python
def close(self)
```
Clean up resources and stop animation.

**Example:**
```python
orb.close()
```

### State Colors

The orb uses the following color scheme:

```python
state_colors = {
    "idle": "#808080",      # Gray
    "listening": "#3498db",  # Blue
    "thinking": "#f39c12",   # Orange
    "speaking": "#2ecc71",   # Green
    "error": "#e74c3c"       # Red
}
```

## Signals and Events

### User Input Events

```python
# Connect to user input signal
gui.user_input_submitted.connect(handle_user_input)

def handle_user_input(text):
    print(f"User input: {text}")
    # Process the input
```

### System State Events

```python
# Monitor orb state changes
from src.events.bus import bus

bus.subscribe("system.state_changed", lambda state: gui.set_orb_state(state))
```

### Transcription Events

```python
# Connect to voice pipeline transcription events
bus.subscribe("voice.transcription", gui.add_transcription)
```

## Integration Guide

### Basic Integration

```python
from src.ui.archer_gui import ARCHERGUI
from src.events.bus import bus

# Create GUI
gui = ARCHERGUI()
gui.show()

# Connect events
bus.subscribe("assistant.response", gui.add_response)
bus.subscribe("voice.transcription", gui.add_transcription)
bus.subscribe("system.state", gui.set_orb_state)

# Start application
app.exec()
```

### Voice Pipeline Integration

```python
from src.voice.stt import speech_to_text
from src.voice.tts import text_to_speech

# Connect voice events
def on_speech_started():
    gui.set_orb_state("listening")
    gui.clear_transcription()

def on_speech_recognized(text):
    gui.add_transcription(text)
    gui.set_orb_state("thinking")

def on_response_started():
    gui.set_orb_state("speaking")

def on_response_completed():
    gui.set_orb_state("idle")

# Register callbacks
speech_to_text.on_started = on_speech_started
speech_to_text.on_recognized = on_speech_recognized
text_to_speech.on_started = on_response_started
text_to_speech.on_completed = on_response_completed
```

### Custom Event Handling

```python
# Custom event handler for system status
def handle_system_status(status):
    gui.update_status(f"System: {status}")
    
    # Map system status to orb states
    status_map = {
        "ready": "idle",
        "processing": "thinking",
        "error": "error"
    }
    
    if status in status_map:
        gui.set_orb_state(status_map[status])

bus.subscribe("system.status", handle_system_status)
```

## Examples

### Complete GUI Integration

```python
import sys
from PyQt6.QtWidgets import QApplication
from src.ui.archer_gui import ARCHERGUI
from src.events.bus import bus
from src.voice.stt import speech_to_text
from src.voice.tts import text_to_speech

def main():
    # Create application
    app = QApplication(sys.argv)
    
    # Create and show GUI
    gui = ARCHERGUI()
    gui.show()
    
    # Connect voice pipeline
    speech_to_text.on_recognized = lambda text: (
        gui.add_transcription(text),
        gui.set_orb_state("thinking")
    )
    
    text_to_speech.on_started = lambda: gui.set_orb_state("speaking")
    text_to_speech.on_completed = lambda: gui.set_orb_state("idle")
    
    # Connect assistant responses
    bus.subscribe("assistant.response", gui.add_response)
    
    # Connect system events
    bus.subscribe("system.state", gui.set_orb_state)
    bus.subscribe("system.status", gui.update_status)
    
    # Start application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

### Custom Orb Animation

```python
# Customize orb appearance and behavior
orb = gui.orb_animation

# Change colors
orb.state_colors["listening"] = "#2980b9"  # Darker blue
orb.state_colors["thinking"] = "#e67e22"  # Darker orange

# Adjust animation parameters
orb.pulse_amplitude = 0.15  # Larger pulse
orb.pulse_speed = 0.08      # Faster pulse

# Add custom state
orb.state_colors["recording"] = "#9b59b6"  # Purple
orb.set_state("recording")
```

### Advanced Transcription Display

```python
# Custom transcription formatting
def format_transcription(text, confidence):
    if confidence > 0.9:
        return f"🎤 {text}"
    elif confidence > 0.7:
        return f"🎧 {text}"
    else:
        return f"❓ {text} (low confidence)"

# Connect with custom formatting
bus.subscribe("voice.transcription", lambda text, confidence: 
    gui.add_transcription(format_transcription(text, confidence)))
```

## Best Practices

### Performance Optimization

```python
# Reduce orb animation quality for better performance
orb = gui.orb_animation
orb.radius = 0.8  # Smaller orb
orb.resolution = 30  # Lower resolution

# Limit transcription history
MAX_TRANSCRIPTION_LINES = 50
def on_transcription(text):
    gui.add_transcription(text)
    
    # Limit history
    lines = gui.transcription_area.toPlainText().split('\n')
    if len(lines) > MAX_TRANSCRIPTION_LINES:
        gui.transcription_area.setPlainText('\n'.join(lines[-MAX_TRANSCRIPTION_LINES:]))
```

### Error Handling

```python
# Graceful error handling
def safe_update_gui():
    try:
        gui.set_orb_state("thinking")
        gui.update_status("Processing...")
        
        # Your processing code here
        result = process_request()
        
        gui.add_response(result)
        gui.set_orb_state("idle")
        
    except Exception as e:
        gui.set_orb_state("error")
        gui.update_status(f"Error: {str(e)}")
        gui.add_response(f"Sorry, an error occurred: {str(e)}")
        
        # Log error
        logging.error(f"GUI update failed: {e}")
```

### Thread Safety

```python
# Use Qt signals for thread-safe GUI updates
from PyQt6.QtCore import QObject, pyqtSignal

class SafeGUIUpdater(QObject):
    update_signal = pyqtSignal(str, str)  # state, message
    
    def __init__(self, gui):
        super().__init__()
        self.gui = gui
        self.update_signal.connect(self._safe_update)
    
    def _safe_update(self, state, message):
        self.gui.set_orb_state(state)
        self.gui.update_status(message)
    
    def update(self, state, message):
        self.update_signal.emit(state, message)

# Usage in background thread
updater = SafeGUIUpdater(gui)

def background_task():
    # ... processing ...
    updater.update("thinking", "Processing data...")
    # ... more processing ...
    updater.update("idle", "Task completed")
```

## API Reference Summary

### Quick Reference

```python
# Basic GUI operations
gui = ARCHERGUI()
gui.show()

gui.update_status("Ready")
gui.set_orb_state("idle")
gui.add_transcription("Hello")
gui.add_response("Hi there!")

# Event connections
gui.user_input_submitted.connect(handle_input)
bus.subscribe("assistant.response", gui.add_response)

# Orb customization
orb = gui.orb_animation
orb.set_state("listening")
orb.state_colors["custom"] = "#ff00ff"
```

### State Management

```python
# System states and orb mapping
STATE_MAP = {
    "ready": "idle",
    "listening": "listening", 
    "processing": "thinking",
    "responding": "speaking",
    "error": "error"
}

def update_system_state(state):
    orb_state = STATE_MAP.get(state, "idle")
    gui.set_orb_state(orb_state)
    gui.update_status(f"System: {state}")
```

## Support

For API-related questions and issues:

- **Documentation:** This API reference
- **User Guide:** `docs/ARCHER_User_Guide.md`
- **GitHub Issues:** Report bugs and request features
- **Community:** Join the discussion forums

## Version Information

- **API Version:** 2.0
- **Last Updated:** 2024
- **Compatibility:** ARCHER v2.0+

## License

This API reference is part of the ARCHER project, licensed under the MIT License.