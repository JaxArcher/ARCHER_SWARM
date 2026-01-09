#!/usr/bin/env python3
"""
ARCHER 3D Orb GUI - PyVista Implementation

A revolutionary 3D interactive interface for ARCHER with real-time animations
and immersive user experience.
"""

import sys
import os
import threading
import time
import numpy as np
from typing import Optional, Tuple, Dict, Any
from enum import Enum

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

try:
    import pyvista as pv
    from pyvistaqt import BackgroundPlotter

    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False
    print("❌ PyVista not available. Install with: pip install pyvista pyvistaqt")

try:
    import PyQt6.QtWidgets as QtWidgets
    import PyQt6.QtCore as QtCore
    import PyQt6.QtGui as QtGui

    PYQT_AVAILABLE = True
except ImportError:
    try:
        import PyQt5.QtWidgets as QtWidgets
        import PyQt5.QtCore as QtCore
        import PyQt5.QtGui as QtGui

        PYQT_AVAILABLE = True
    except ImportError:
        PYQT_AVAILABLE = False
        print("❌ PyQt not available. Install with: pip install PyQt6")


class OrbState(Enum):
    """ARCHER Orb states for different interaction modes."""

    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    ERROR = "error"


class ARCHEROrbGUI:
    """
    3D PyVista-based GUI for ARCHER with interactive orb and real-time animations.

    Features:
    - 3D reactive orb with state-based animations
    - Live webcam feed integration
    - Real-time captioning overlay
    - Immersive user experience
    - Multi-threaded architecture for smooth performance
    """

    def __init__(self):
        if not PYVISTA_AVAILABLE:
            raise ImportError("PyVista required for 3D orb GUI")

        if not PYQT_AVAILABLE:
            raise ImportError("PyQt required for GUI framework")

        # Initialize state
        self.current_state = OrbState.IDLE
        self.is_running = False
        self.animation_thread: Optional[threading.Thread] = None
        self.state_lock = threading.Lock()

        # GUI components
        self.app = QtWidgets.QApplication.instance()
        if self.app is None:
            self.app = QtWidgets.QApplication(sys.argv)

        self.main_window = QtWidgets.QMainWindow()
        self.main_window.setWindowTitle("ARCHER - Advanced Responsive Computing Helper")
        self.main_window.setGeometry(100, 100, 1400, 900)

        # PyVista plotter
        self.plotter = BackgroundPlotter(
            window_size=(800, 600), show=False, title="ARCHER Orb"
        )

        # Orb properties
        self.orb_radius = 1.0
        self.orb_resolution = 50
        self.animation_speed = 2.0

        # Colors for different states
        self.state_colors = {
            OrbState.IDLE: (0.2, 0.8, 1.0),  # Blue
            OrbState.LISTENING: (0.0, 1.0, 0.0),  # Green
            OrbState.THINKING: (1.0, 0.5, 0.0),  # Orange
            OrbState.SPEAKING: (1.0, 0.0, 1.0),  # Magenta
            OrbState.ERROR: (1.0, 0.0, 0.0),  # Red
        }

        # Create the orb
        self.orb_mesh = self._create_orb_mesh()
        self.orb_actor = self.plotter.add_mesh(
            self.orb_mesh, color=self.state_colors[self.current_state]
        )

        # Add pulsing effect
        self.pulse_mesh = self._create_pulse_mesh()
        self.pulse_actor = self.plotter.add_mesh(
            self.pulse_mesh, color=self.state_colors[self.current_state], opacity=0.3
        )

        # Setup GUI layout
        self._setup_gui_layout()

        # Start animation thread
        self._start_animation_thread()

    def _create_orb_mesh(self) -> pv.PolyData:
        """Create the main orb mesh."""
        return pv.Sphere(
            radius=self.orb_radius,
            theta_resolution=self.orb_resolution,
            phi_resolution=self.orb_resolution,
        )

    def _create_pulse_mesh(self) -> pv.PolyData:
        """Create the pulsing outer mesh."""
        return pv.Sphere(
            radius=self.orb_radius * 1.2,
            theta_resolution=self.orb_resolution // 2,
            phi_resolution=self.orb_resolution // 2,
        )

    def _setup_gui_layout(self):
        """Setup the main GUI layout with orb and controls."""
        # Create central widget
        central_widget = QtWidgets.QWidget()
        self.main_window.setCentralWidget(central_widget)

        # Main layout
        main_layout = QtWidgets.QHBoxLayout(central_widget)

        # Left panel - 3D Orb
        orb_frame = QtWidgets.QFrame()
        orb_frame.setFrameStyle(QtWidgets.QFrame.Box)
        orb_layout = QtWidgets.QVBoxLayout(orb_frame)

        # Status label
        self.status_label = QtWidgets.QLabel("ARCHER Status: Ready")
        self.status_label.setAlignment(QtCore.Qt.AlignCenter)
        self.status_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; margin: 10px;"
        )
        orb_layout.addWidget(self.status_label)

        # Add PyVista widget to layout
        orb_layout.addWidget(self.plotter.interactor)

        main_layout.addWidget(orb_frame, 2)  # 2/3 width

        # Right panel - Controls and Info
        control_frame = QtWidgets.QFrame()
        control_frame.setFrameStyle(QtWidgets.QFrame.Box)
        control_layout = QtWidgets.QVBoxLayout(control_frame)

        # Status section
        status_group = QtWidgets.QGroupBox("System Status")
        status_layout = QtWidgets.QVBoxLayout(status_group)

        self.voice_status = QtWidgets.QLabel("🎤 Voice: Ready")
        self.vision_status = QtWidgets.QLabel("👁️ Vision: Ready")
        self.memory_status = QtWidgets.QLabel("🧠 Memory: Active")
        self.llm_status = QtWidgets.QLabel("🤖 LLM: Connected")

        for label in [
            self.voice_status,
            self.vision_status,
            self.memory_status,
            self.llm_status,
        ]:
            label.setStyleSheet("font-size: 12px; margin: 5px;")
            status_layout.addWidget(label)

        control_layout.addWidget(status_group)

        # Control buttons
        control_group = QtWidgets.QGroupBox("Controls")
        control_layout_inner = QtWidgets.QVBoxLayout(control_group)

        self.listen_btn = QtWidgets.QPushButton("🎧 Start Listening")
        self.listen_btn.clicked.connect(self._toggle_listening)
        self.listen_btn.setStyleSheet("font-size: 14px; padding: 10px;")

        self.reset_btn = QtWidgets.QPushButton("🔄 Reset Orb")
        self.reset_btn.clicked.connect(self._reset_orb)
        self.reset_btn.setStyleSheet("font-size: 14px; padding: 10px;")

        control_layout_inner.addWidget(self.listen_btn)
        control_layout_inner.addWidget(self.reset_btn)
        control_layout.addWidget(control_group)

        # Live captioning
        caption_group = QtWidgets.QGroupBox("Live Captioning")
        caption_layout = QtWidgets.QVBoxLayout(caption_group)

        self.caption_text = QtWidgets.QTextEdit()
        self.caption_text.setMaximumHeight(100)
        self.caption_text.setReadOnly(True)
        self.caption_text.setStyleSheet("font-size: 12px;")
        caption_layout.addWidget(self.caption_text)

        control_layout.addWidget(caption_group)

        # Webcam preview (placeholder)
        webcam_group = QtWidgets.QGroupBox("Webcam Feed")
        webcam_layout = QtWidgets.QVBoxLayout(webcam_group)

        self.webcam_label = QtWidgets.QLabel("Webcam feed would appear here")
        self.webcam_label.setAlignment(QtCore.Qt.AlignCenter)
        self.webcam_label.setStyleSheet(
            "border: 1px solid #ccc; padding: 20px; font-size: 12px;"
        )
        self.webcam_label.setMinimumSize(320, 240)
        webcam_layout.addWidget(self.webcam_label)

        control_layout.addWidget(webcam_group)

        main_layout.addWidget(control_frame, 1)  # 1/3 width

    def _start_animation_thread(self):
        """Start the animation thread for real-time orb updates."""
        self.is_running = True
        self.animation_thread = threading.Thread(
            target=self._animation_loop, daemon=True
        )
        self.animation_thread.start()

    def _animation_loop(self):
        """Main animation loop for orb state changes."""
        pulse_scale = 1.0
        pulse_direction = 1.0
        base_time = time.time()

        while self.is_running:
            current_time = time.time()
            elapsed = current_time - base_time

            with self.state_lock:
                current_state = self.current_state

            # Update orb color
            color = self.state_colors[current_state]

            # Animate based on state
            if current_state == OrbState.IDLE:
                # Gentle pulsing
                pulse_scale += pulse_direction * 0.01
                if pulse_scale > 1.1 or pulse_scale < 0.9:
                    pulse_direction *= -1

            elif current_state == OrbState.LISTENING:
                # Fast pulsing green
                pulse_scale = 1.0 + 0.3 * np.sin(elapsed * 8)
                color = (0.0, 1.0, 0.0)  # Bright green

            elif current_state == OrbState.THINKING:
                # Rotating effect
                rotation_angle = elapsed * 2
                self.orb_mesh.rotate_z(2)  # Rotate 2 degrees per frame
                pulse_scale = 1.0 + 0.2 * np.sin(elapsed * 4)

            elif current_state == OrbState.SPEAKING:
                # Speaking animation - faster pulsing
                pulse_scale = 1.0 + 0.4 * np.sin(elapsed * 12)
                color = (1.0, 0.0, 1.0)  # Magenta

            elif current_state == OrbState.ERROR:
                # Error state - red flashing
                pulse_scale = 1.0 + 0.5 * np.sin(elapsed * 20)
                color = (1.0, 0.0, 0.0)  # Red

            # Update pulse mesh scale
            self.pulse_mesh.points *= pulse_scale / self.pulse_mesh.points.mean()
            self.pulse_mesh.points /= pulse_scale  # Reset scale for next iteration

            # Update colors by removing and re-adding meshes with new colors
            self.plotter.remove_actor(self.orb_actor)
            self.plotter.remove_actor(self.pulse_actor)
            self.orb_actor = self.plotter.add_mesh(self.orb_mesh, color=color)
            self.pulse_actor = self.plotter.add_mesh(
                self.pulse_mesh, color=color, opacity=0.3
            )

            # Update status label
            status_text = f"ARCHER Status: {current_state.value.title()}"
            # Use QTimer to update GUI from main thread
            QtCore.QMetaObject.invokeMethod(
                self.status_label,
                "setText",
                QtCore.Qt.QueuedConnection,
                QtCore.Q_ARG(str, status_text),
            )

            time.sleep(0.05)  # ~20 FPS

    def set_orb_state(self, state: OrbState):
        """Set the orb state with thread safety."""
        with self.state_lock:
            self.current_state = state

        # Update button text based on state
        if state == OrbState.LISTENING:
            button_text = "⏹️ Stop Listening"
        else:
            button_text = "🎧 Start Listening"

        QtCore.QMetaObject.invokeMethod(
            self.listen_btn,
            "setText",
            QtCore.Qt.QueuedConnection,
            QtCore.Q_ARG(str, button_text),
        )

    def update_caption(self, text: str):
        """Update the live captioning text."""
        QtCore.QMetaObject.invokeMethod(
            self.caption_text,
            "setPlainText",
            QtCore.Qt.QueuedConnection,
            QtCore.Q_ARG(str, text),
        )

    def update_status(self, component: str, status: str):
        """Update component status display."""
        status_text = f"{component}: {status}"

        if component == "Voice":
            label = self.voice_status
        elif component == "Vision":
            label = self.vision_status
        elif component == "Memory":
            label = self.memory_status
        elif component == "LLM":
            label = self.llm_status
        else:
            return

        QtCore.QMetaObject.invokeMethod(
            label, "setText", QtCore.Qt.QueuedConnection, QtCore.Q_ARG(str, status_text)
        )

    def _toggle_listening(self):
        """Toggle listening state."""
        with self.state_lock:
            if self.current_state == OrbState.LISTENING:
                self.set_orb_state(OrbState.IDLE)
            else:
                self.set_orb_state(OrbState.LISTENING)

    def _reset_orb(self):
        """Reset orb to idle state."""
        self.set_orb_state(OrbState.IDLE)
        self.update_caption("")
        self.update_status("Voice", "Ready")
        self.update_status("Vision", "Ready")

    def show(self):
        """Show the GUI."""
        self.main_window.show()
        self.plotter.show()

    def run(self):
        """Run the GUI application."""
        self.show()

        # Start Qt event loop
        try:
            sys.exit(self.app.exec())
        except SystemExit:
            pass
        finally:
            self.is_running = False
            if self.animation_thread:
                self.animation_thread.join(timeout=1.0)

    def close(self):
        """Clean shutdown."""
        self.is_running = False
        if self.animation_thread:
            self.animation_thread.join(timeout=1.0)
        self.plotter.close()
        self.main_window.close()


def launch_3d_orb_gui():
    """Launch the 3D ARCHER Orb GUI."""
    if not PYVISTA_AVAILABLE:
        print("❌ PyVista not installed. Install with: pip install pyvista pyvistaqt")
        return

    if not PYQT_AVAILABLE:
        print("❌ PyQt not installed. Install with: pip install PyQt6")
        return

    try:
        gui = ARCHEROrbGUI()
        print("Launching ARCHER 3D Orb GUI...")
        gui.run()
    except Exception as e:
        print(f"Failed to launch 3D GUI: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    launch_3d_orb_gui()
