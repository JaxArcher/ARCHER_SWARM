#!/usr/bin/env python3
"""
ARCHER Desktop GUI - PyQt6 Implementation

Four-quadrant desktop application for ARCHER voice assistant.
"""

import sys
import os
import cv2
import numpy as np
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton,
    QFrame,
    QSplitter,
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QRect
from PyQt6.QtGui import QImage, QPixmap, QPainter, QColor, QBrush, QFont

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.platform_utils import ensure_xvfb_running, is_headless, get_platform

try:
    import requests

    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class WebcamWidget(QLabel):
    """Widget for displaying live webcam feed."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(320, 240)
        self.setStyleSheet("border: 2px solid #333; background-color: #111;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("Initializing webcam...")

        # Webcam capture
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

    def start_capture(self):
        """Start webcam capture with cross-platform support."""
        platform = get_platform()

        # Platform-specific camera detection
        if platform in ["linux", "wsl"]:
            # Linux/WSL: check /dev/video* devices
            import glob

            camera_devices = glob.glob("/dev/video*")
            if not camera_devices:
                self.setText("No camera detected")
                return
        elif platform == "windows":
            # Windows: assume camera might be available, let OpenCV handle it
            pass
        else:
            self.setText("Camera not supported on this platform")
            return

        try:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                self.timer.start(33)  # ~30 FPS
                self.setText("")
            else:
                self.setText("Webcam not available")
        except Exception as e:
            self.setText("Camera error")
            print(f"Camera initialization failed: {e}")

    def stop_capture(self):
        """Stop webcam capture."""
        self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None

    def update_frame(self):
        """Update webcam frame."""
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                # Convert to RGB and resize
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = frame.shape
                bytes_per_line = ch * w
                qt_image = QImage(
                    frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888
                )
                pixmap = QPixmap.fromImage(qt_image)

                # Scale to fit widget
                scaled_pixmap = pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self.setPixmap(scaled_pixmap)


class OrbWidget(QWidget):
    """Animated 3D orb representing ARCHER's state."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(200, 200)
        self.state = "idle"  # idle, listening, thinking, speaking
        self.animation_phase = 0.0

        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(50)  # 20 FPS

    def set_state(self, state):
        """Set the orb's state."""
        self.state = state
        self.update()

    def update_animation(self):
        """Update animation phase."""
        self.animation_phase += 0.1
        if self.animation_phase > 2 * np.pi:
            self.animation_phase = 0
        self.update()

    def paintEvent(self, event):
        """Paint the orb."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Center and radius
        center = self.rect().center()
        radius = min(self.width(), self.height()) // 2 - 10

        # Colors based on state
        colors = {
            "idle": QColor(100, 100, 100),  # Gray
            "listening": QColor(0, 100, 255),  # Blue
            "thinking": QColor(255, 200, 0),  # Yellow
            "speaking": QColor(0, 255, 100),  # Green
        }

        base_color = colors.get(self.state, QColor(100, 100, 100))

        # Pulsing effect
        pulse = 1.0 + 0.2 * np.sin(self.animation_phase)
        current_radius = int(radius * pulse)

        # Draw outer glow
        glow_color = base_color.lighter(150)
        glow_color.setAlpha(100)
        painter.setBrush(QBrush(glow_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, current_radius + 20, current_radius + 20)

        # Draw main orb
        painter.setBrush(QBrush(base_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, current_radius, current_radius)

        # Draw inner highlight
        highlight_color = base_color.lighter(120)
        painter.setBrush(QBrush(highlight_color))
        highlight_rect = QRect(
            center.x() - current_radius // 2,
            center.y() - current_radius // 2,
            current_radius,
            current_radius // 2,
        )
        painter.drawEllipse(highlight_rect)

        # State text
        painter.setPen(Qt.GlobalColor.white)
        font = QFont("Arial", 12, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
            self.state.upper(),
        )


class ConsoleWidget(QTextEdit):
    """Console for displaying system logs and responses."""

    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: 'Courier New', monospace;
                font-size: 10px;
                border: 1px solid #333;
            }
        """)
        self.append("ARCHER Console Initialized...")
        self.append("=" * 50)

    def log(self, message, level="INFO"):
        """Log a message to the console."""
        from datetime import datetime

        timestamp = datetime.now().strftime("%H:%M:%S")
        colored_message = f"[{timestamp}] [{level}] {message}"

        # Color coding
        if level == "ERROR":
            colored_message = f'<span style="color: #ff6b6b;">{colored_message}</span>'
        elif level == "WARNING":
            colored_message = f'<span style="color: #ffd93d;">{colored_message}</span>'
        elif level == "SUCCESS":
            colored_message = f'<span style="color: #6bcf7f;">{colored_message}</span>'

        self.append(colored_message)
        # Auto scroll to bottom
        cursor = self.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.setTextCursor(cursor)


class CanvasWidget(QWidget):
    """Canvas for displaying charts, images, and interactive content."""

    def __init__(self):
        super().__init__()
        self.setStyleSheet("background-color: #2d2d2d; border: 1px solid #333;")
        layout = QVBoxLayout()

        self.title_label = QLabel("ARCHER Canvas")
        self.title_label.setStyleSheet(
            "color: white; font-size: 14px; font-weight: bold;"
        )
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.content_area = QLabel("Canvas ready for charts and visualizations")
        self.content_area.setStyleSheet("color: #cccccc; padding: 20px;")
        self.content_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_area.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.content_area, 1)
        self.setLayout(layout)

    def display_content(self, content, title="ARCHER Canvas"):
        """Display content on the canvas."""
        self.title_label.setText(title)
        self.content_area.setText(content)


class BackendWorker(QThread):
    """Worker thread for backend communication."""

    response_received = pyqtSignal(str)
    status_updated = pyqtSignal(str, str)  # state, message

    def __init__(self, backend_url=None):
        super().__init__()
        import os
        # Use environment variable for backend URL with fallback to localhost:8002
        # Default changed from 8000 to 8002 to avoid conflict with ChromaDB container (8001:8000)
        default_port = os.getenv("ARCHER_BACKEND_PORT", "8002")
        
        # Handle Docker environment vs local development
        backend_host = os.getenv("BACKEND_HOST", "localhost")
        self.backend_url = backend_url or f"http://{backend_host}:{default_port}"
        self.running = True

    def run(self):
        """Main worker loop."""
        while self.running:
            # Poll for status updates (placeholder)
            self.msleep(1000)

    def send_prompt(self, prompt):
        """Send a prompt to the backend."""
        if not REQUESTS_AVAILABLE:
            self.response_received.emit("Error: requests library not available")
            return

        try:
            self.status_updated.emit("thinking", "Processing request...")

            response = requests.post(
                f"{self.backend_url}/agent/invoke",
                json={"messages": [{"role": "user", "content": prompt}]},
                timeout=30,
            )

            if response.status_code == 200:
                data = response.json()
                self.response_received.emit(data.get("final_response", "No response"))
                self.status_updated.emit("speaking", "Response ready")
            else:
                self.response_received.emit(f"Error: {response.status_code}")

        except Exception as e:
            self.response_received.emit(f"Error: {str(e)}")
            self.status_updated.emit("error", "Request failed")

    def stop(self):
        """Stop the worker thread."""
        self.running = False


class ARCHER_GUI(QMainWindow):
    """Main ARCHER desktop GUI application."""

    def __init__(self):
        super().__init__()
        self.backend_worker = BackendWorker()
        self.backend_worker.response_received.connect(self.on_response_received)
        self.backend_worker.status_updated.connect(self.on_status_updated)
        self.backend_worker.start()

        self.init_ui()
        self.init_connections()

    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("ARCHER - Advanced Responsive Computing Helper")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet("background-color: #1a1a1a; color: white;")

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)

        # Top control bar
        control_layout = QHBoxLayout()

        self.prompt_input = QTextEdit()
        self.prompt_input.setMaximumHeight(60)
        self.prompt_input.setPlaceholderText("Speak or type your request to ARCHER...")
        self.prompt_input.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                color: white;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px;
            }
        """)

        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #007acc;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #005aa3;
            }
        """)

        control_layout.addWidget(self.prompt_input)
        control_layout.addWidget(self.send_button)

        main_layout.addLayout(control_layout)

        # TTS Testing Section
        self.tts_group = QFrame()
        self.tts_group.setFrameStyle(QFrame.Shape.Box)
        self.tts_group.setStyleSheet(
            "border: 1px solid #555; border-radius: 5px; margin: 5px;"
        )
        tts_layout = QVBoxLayout(self.tts_group)

        tts_title = QLabel("🎵 TTS Testing")
        tts_title.setStyleSheet("font-weight: bold; color: white; margin-bottom: 5px;")
        tts_layout.addWidget(tts_title)

        # TTS controls
        tts_controls = QHBoxLayout()

        self.tts_input = QTextEdit()
        self.tts_input.setMaximumHeight(40)
        self.tts_input.setPlaceholderText("Enter text to test TTS...")
        self.tts_input.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                padding: 3px;
            }
        """)

        self.tts_button = QPushButton("🔊 Test TTS")
        self.tts_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)

        tts_controls.addWidget(self.tts_input)
        tts_controls.addWidget(self.tts_button)

        tts_layout.addLayout(tts_controls)

        # TTS status
        self.tts_status = QLabel("Ready")
        self.tts_status.setStyleSheet(
            "color: #cccccc; font-size: 11px; margin-top: 2px;"
        )
        tts_layout.addWidget(self.tts_status)

        main_layout.addWidget(self.tts_group)

        # Four-quadrant splitter layout
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left side splitter (vertical)
        left_splitter = QSplitter(Qt.Orientation.Vertical)

        # Top-left: Webcam
        self.webcam_widget = WebcamWidget()
        left_splitter.addWidget(self.webcam_widget)

        # Bottom-left: Console
        self.console_widget = ConsoleWidget()
        left_splitter.addWidget(self.console_widget)

        left_splitter.setSizes([400, 400])

        # Right side splitter (vertical)
        right_splitter = QSplitter(Qt.Orientation.Vertical)

        # Top-right: Orb
        self.orb_widget = OrbWidget()
        right_splitter.addWidget(self.orb_widget)

        # Bottom-right: Canvas
        self.canvas_widget = CanvasWidget()
        right_splitter.addWidget(self.canvas_widget)

        right_splitter.setSizes([300, 500])

        # Add to main splitter
        splitter.addWidget(left_splitter)
        splitter.addWidget(right_splitter)
        splitter.setSizes([600, 600])

        main_layout.addWidget(splitter)

        # Status bar
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #cccccc; padding: 5px;")
        main_layout.addWidget(self.status_label)

    def init_connections(self):
        """Initialize signal connections."""
        self.send_button.clicked.connect(self.send_prompt)
        self.tts_button.clicked.connect(self.test_tts)

        # Start webcam
        self.webcam_widget.start_capture()

        # Log initialization
        self.console_widget.log("ARCHER GUI initialized", "SUCCESS")
        self.console_widget.log("Webcam feed started", "INFO")
        self.console_widget.log("Backend connection established", "INFO")

        # Initialize TTS status
        self.update_tts_status()

    def send_prompt(self):
        """Send prompt to backend."""
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            return

        self.console_widget.log(f"User: {prompt}", "INFO")
        self.prompt_input.clear()

        # Update orb state
        self.orb_widget.set_state("listening")

        # Send to backend
        self.backend_worker.send_prompt(prompt)

    def on_response_received(self, response):
        """Handle response from backend."""
        self.console_widget.log(f"ARCHER: {response}", "SUCCESS")
        self.canvas_widget.display_content(response, "ARCHER Response")

        # Speak the response using TTS
        try:
            from src.voice.tts import get_tts_manager
            
            # Update orb to show speaking state
            self.orb_widget.set_state("speaking")
            
            tts = get_tts_manager()
            success = tts.speak(response)
            
            if not success:
                self.console_widget.log("TTS failed to speak response", "WARNING")
        except Exception as e:
            self.console_widget.log(f"TTS error: {e}", "ERROR")
        finally:
            # Reset orb state after speaking
            self.orb_widget.set_state("idle")

    def on_status_updated(self, state, message):
        """Handle status updates."""
        self.orb_widget.set_state(state)
        self.status_label.setText(message)
        self.console_widget.log(message, "INFO")

    def test_tts(self):
        """Test TTS functionality."""
        text = self.tts_input.toPlainText().strip()
        if not text:
            self.tts_status.setText("❌ Please enter text to test")
            return

        self.tts_status.setText("🔊 Generating speech...")
        self.tts_button.setEnabled(False)

        try:
            from src.voice.tts import get_tts_manager

            tts = get_tts_manager()

            # Update orb to show speaking state
            self.orb_widget.set_state("speaking")

            success = tts.speak(text)

            if success:
                engine_info = tts.get_engine_info()
                self.tts_status.setText(
                    f"✅ TTS successful ({engine_info['current_engine']})"
                )
                self.console_widget.log(
                    f"TTS test successful with {engine_info['current_engine']}",
                    "SUCCESS",
                )
            else:
                self.tts_status.setText("❌ TTS failed")
                self.console_widget.log("TTS test failed", "ERROR")

        except Exception as e:
            self.tts_status.setText(f"❌ TTS Error: {str(e)}")
            self.console_widget.log(f"TTS error: {e}", "ERROR")
        finally:
            self.tts_button.setEnabled(True)
            self.orb_widget.set_state("idle")

    def update_tts_status(self):
        """Update TTS status display."""
        try:
            from src.voice.tts import get_tts_manager

            tts = get_tts_manager()
            info = tts.get_engine_info()
            engine = info["current_engine"]
            available = len(info["available_engines"])
            self.tts_status.setText(
                f"TTS Ready: {engine} ({available} engines available)"
            )
        except Exception as e:
            self.tts_status.setText(f"TTS Error: {str(e)}")

    def closeEvent(self, event):
        """Handle application close."""
        self.webcam_widget.stop_capture()
        self.backend_worker.stop()
        self.backend_worker.wait()
        event.accept()


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)

    # Set application properties
    app.setApplicationName("ARCHER")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("ARCHER Project")

    # Create and show main window
    window = ARCHER_GUI()
    window.show()

    # Start event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

