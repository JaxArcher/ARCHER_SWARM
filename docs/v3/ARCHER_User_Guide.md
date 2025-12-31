# ARCHER User Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [GUI Overview](#gui-overview)
3. [3D Orb Animation](#3d-orb-animation)
4. [Live Transcription](#live-transcription)
5. [Voice Interaction](#voice-interaction)
6. [Troubleshooting](#troubleshooting)
7. [Advanced Features](#advanced-features)

## Getting Started

### System Requirements

- **Hardware:** NVIDIA RTX 5080 (16GB), 128GB RAM, 10TB Storage
- **Software:** Python 3.10+, PyQt6, PyVista, OpenCV
- **Dependencies:** See `src/requirements.txt`

### Installation

```bash
# Clone the repository
git clone https://github.com/your-repo/ARCHER.git
cd ARCHER

# Install dependencies
pip install -r src/requirements.txt

# Launch ARCHER
python src/main.py
```

## GUI Overview

The ARCHER GUI features a four-quadrant layout with enhanced visual elements:

### Layout Structure

```
┌─────────────────┬─────────────────┐
│ Voice Pipeline   │ 3D Orb          │
│ Status          │ Animation       │
├─────────────────┼─────────────────┤
│ Memory Status   │ Response Area   │
├─────────────────┴─────────────────┤
│ Live Transcription Display        │
└───────────────────────────────────┘
```

### Main Components

1. **Header:** Title and version information
2. **Input Area:** Text input field with submit button
3. **Quadrants:** Four information panels
4. **Status Bar:** System status and notifications
5. **3D Orb:** Animated state indicator
6. **Live Transcription:** Real-time speech display

## 3D Orb Animation

### Overview

The 3D orb is a visual representation of ARCHER's current state, providing intuitive feedback about system activity.

### State Colors

| State | Color | Description |
|-------|-------|-------------|
| Idle | Gray (#808080) | System is ready and waiting |
| Listening | Blue (#3498db) | ARCHER is actively listening to your voice |
| Thinking | Orange (#f39c12) | Processing your request |
| Speaking | Green (#2ecc71) | ARCHER is responding |
| Error | Red (#e74c3c) | System error occurred |

### Animation Features

- **Pulsing Effect:** The orb gently pulses to indicate activity
- **State Transitions:** Smooth color changes between states
- **Real-time Updates:** Instant visual feedback

### Usage

The orb automatically updates based on system state. You can also programmatically control it:

```python
# Set orb state
gui.set_orb_state("listening")

# Get current state
current_state = gui.get_orb_state()
```

## Live Transcription

### Overview

The live transcription display shows real-time speech-to-text conversion of your voice input, providing visual feedback during voice interactions.

### Features

- **Monospace Formatting:** Easy-to-read technical font
- **Auto-scrolling:** Always shows the latest transcription
- **Clear Functionality:** One-click clearing of transcription history

### Usage

```python
# Add transcription text
gui.add_transcription("Hello, how are you today?")

# Clear transcription
gui.clear_transcription()
```

### Tips

- Use transcription to verify ARCHER heard you correctly
- Helpful for debugging voice recognition issues
- Provides a visual record of your conversation

## Voice Interaction

### Wake Word

- **Default Wake Word:** "ARCHER"
- **Activation:** Say the wake word to start interaction
- **Session Timeout:** 10 seconds of silence resets authentication

### Basic Commands

| Command | Description |
|---------|-------------|
| "ARCHER" | Wake up ARCHER |
| "ARCHER HALT" | Emergency stop all actions |
| "What time is it?" | Get current time |
| "Tell me about..." | Request information |

### Advanced Voice Features

- **Barge-In:** Interrupt ARCHER while speaking
- **Fillers:** Natural "Hmm..." sounds during processing
- **Multi-turn Conversations:** Maintain context across interactions

## Troubleshooting

### Common Issues

#### GUI Doesn't Launch

**Symptoms:** Application fails to start, error messages about missing dependencies

**Solutions:**
- Ensure all dependencies are installed: `pip install -r src/requirements.txt`
- Check PyVista installation: `pip install pyvista pyvistaqt`
- Verify OpenGL compatibility

#### 3D Orb Not Displaying

**Symptoms:** Orb animation missing or showing errors

**Solutions:**
- Install PyVista: `pip install pyvista pyvistaqt`
- Check OpenGL drivers are up to date
- Try software rendering: `export PYVISTA_OFF_SCREEN=True`

#### Live Transcription Not Working

**Symptoms:** No text appears during voice input

**Solutions:**
- Check microphone permissions
- Verify voice pipeline is running
- Test with: `python -m src.voice.stt`

### Performance Optimization

- **Reduce Animation Quality:** Lower orb resolution in `orb_animation.py`
- **Disable 3D Effects:** Use 2D fallback mode
- **Limit Transcription History:** Clear regularly to save memory

## Advanced Features

### Customizing the GUI

You can customize various aspects of the GUI:

```python
# Change orb colors
gui.orb_animation.state_colors["listening"] = "#2980b9"  # Darker blue

# Adjust animation speed
gui.orb_animation.pulse_speed = 0.1  # Faster pulsing

# Modify transcription display
gui.transcription_area.setStyleSheet("""
    QTextEdit {
        background-color: #000000;
        color: #00ff00;
        font-family: 'Courier New', monospace;
    }
""")
```

### Integration with Other Systems

The GUI can be integrated with external systems:

```python
# Connect to external transcription service
def external_transcription_callback(text):
    gui.add_transcription(f"[External]: {text}")

# Update orb based on external system state
def system_state_callback(state):
    gui.set_orb_state(state)
```

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+Enter | Submit input |
| Ctrl+C | Clear transcription |
| Ctrl+R | Reset orb state |
| Esc | Emergency stop |

## Best Practices

### Voice Interaction

- Speak clearly and naturally
- Use the wake word at the beginning of each session
- Allow brief pauses for processing
- Use barge-in to interrupt if needed

### GUI Usage

- Monitor the 3D orb for system state
- Use live transcription to verify input
- Check quadrants for system status
- Use the response area for detailed output

### Maintenance

- Regularly clear transcription history
- Monitor memory usage with long sessions
- Update dependencies periodically
- Backup configuration files

## Technical Reference

### GUI Architecture

```
ARCHERGUI (Main Window)
├── Header
├── Input Area
├── Quadrants
│   ├── Voice Pipeline
│   ├── 3D Orb (OrbAnimation)
│   ├── Memory Status
│   └── Response Area
├── Live Transcription
└── Status Bar
```

### Key Classes

- `ARCHERGUI`: Main window class
- `OrbAnimation`: 3D orb animation widget
- `QtInteractor`: PyVista Qt integration
- `QTextEdit`: Used for response and transcription displays

### Event Flow

1. User speaks → Voice pipeline processes audio
2. STT converts speech to text → Live transcription updated
3. ARCHER processes request → Orb state changes to "thinking"
4. Response generated → Orb state changes to "speaking"
5. TTS converts response to speech → Response displayed in GUI

## Support

For issues and questions:

- **Documentation:** `docs/` directory
- **API Reference:** `docs/API_Reference.md`
- **Troubleshooting:** This guide
- **Community:** GitHub issues and discussions

## Changelog

### Version 2.0 (Current)

- Added 3D orb animation with PyVista
- Implemented live transcription display
- Enhanced four-quadrant layout
- Improved state management and visual feedback

### Version 1.0

- Basic PyQt6 GUI
- Four-quadrant layout
- Voice pipeline integration
- Status indicators

## License

ARCHER is released under the MIT License. See `LICENSE` for details.