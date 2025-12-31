"""
Screen Capture Module

Captures screen content for behavioral analysis:
- Capture every 30 seconds
- Analyze content using vision models
- Log to behavioral database
"""

import time
import threading
import logging
import os
import platform
from typing import Optional, Tuple
import numpy as np

try:
    import mss
    import cv2
    from PIL import Image
    HAS_MSS = True
except ImportError:
    HAS_MSS = False
    logging.warning("mss or PIL not available, screen capture will be limited")

logger = logging.getLogger(__name__)


class ScreenCapture:
    def __init__(self, capture_interval: int = 30, analysis_interval: int = 15):
        """
        Initialize screen capture module.
        
        Args:
            capture_interval: Seconds between screen captures (default: 30)
            analysis_interval: Seconds between analysis cycles (default: 15)
        """
        self.capture_interval = capture_interval
        self.analysis_interval = analysis_interval
        self.running = threading.Event()
        self.capture_thread = None
        self.analysis_thread = None
        self.last_capture_time = 0
        self.last_analysis_time = 0
        self.captured_frames = []
        self.max_frames = 3  # Keep last 3 frames for analysis
        self.lock = threading.Lock()
        
        # Check if screen capture is available
        self.screen_capture_available = HAS_MSS
        if not self.screen_capture_available:
            logger.warning("Screen capture dependencies not available")
        
        logger.info(f"Screen Capture initialized (interval: {capture_interval}s)")

    def start(self):
        """Start screen capture and analysis threads."""
        if not self.screen_capture_available:
            logger.warning("Cannot start screen capture - dependencies missing")
            return False
        
        self.running.set()
        
        # Start capture thread
        self.capture_thread = threading.Thread(
            target=self._capture_loop,
            name="ScreenCaptureThread",
            daemon=True
        )
        self.capture_thread.start()
        
        # Start analysis thread
        self.analysis_thread = threading.Thread(
            target=self._analysis_loop,
            name="ScreenAnalysisThread",
            daemon=True
        )
        self.analysis_thread.start()
        
        logger.info("Screen capture and analysis threads started")
        return True

    def stop(self):
        """Stop screen capture and analysis threads."""
        self.running.clear()
        
        if self.capture_thread:
            self.capture_thread.join(timeout=5)
        if self.analysis_thread:
            self.analysis_thread.join(timeout=5)
        
        logger.info("Screen capture and analysis threads stopped")

    def _capture_loop(self):
        """Main capture loop - captures screen at regular intervals."""
        logger.info("Screen capture loop started")
        
        with mss.mss() as sct:
            # Get primary monitor dimensions
            monitor = sct.monitors[1]  # Primary monitor is index 1
            
            while self.running.is_set():
                try:
                    current_time = time.time()
                    
                    # Check if it's time to capture
                    if current_time - self.last_capture_time >= self.capture_interval:
                        # Capture screen
                        screenshot = sct.grab(monitor)
                        
                        # Convert to numpy array
                        frame = np.array(screenshot)
                        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                        
                        # Store frame for analysis
                        with self.lock:
                            self.captured_frames.append({
                                "timestamp": current_time,
                                "frame": frame,
                                "monitor": monitor
                            })
                            
                            # Keep only recent frames
                            if len(self.captured_frames) > self.max_frames:
                                self.captured_frames.pop(0)
                        
                        self.last_capture_time = current_time
                        logger.debug(f"Screen captured at {current_time}")
                        
                    # Sleep to avoid busy waiting
                    time.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Screen capture error: {e}")
                    time.sleep(5)  # Wait before retrying

    def _analysis_loop(self):
        """Main analysis loop - analyzes captured frames at regular intervals."""
        logger.info("Screen analysis loop started")
        
        while self.running.is_set():
            try:
                current_time = time.time()
                
                # Check if it's time to analyze
                if current_time - self.last_analysis_time >= self.analysis_interval:
                    # Get frames for analysis
                    frames_to_analyze = []
                    with self.lock:
                        if self.captured_frames:
                            # Get the most recent frame
                            frames_to_analyze = [self.captured_frames[-1]]
                            # Clear old frames
                            self.captured_frames = []
                    
                    if frames_to_analyze:
                        # Analyze the frame
                        self._analyze_frame(frames_to_analyze[0])
                        self.last_analysis_time = current_time
                    
                # Sleep to avoid busy waiting
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Screen analysis error: {e}")
                time.sleep(5)  # Wait before retrying

    def _analyze_frame(self, frame_data: dict):
        """Analyze a captured frame using vision models."""
        try:
            frame = frame_data["frame"]
            timestamp = frame_data["timestamp"]
            monitor = frame_data["monitor"]
            
            logger.debug(f"Analyzing frame from {timestamp}")
            
            # Basic analysis - detect content type
            content_type = self._detect_content_type(frame)
            
            # Extract text from screen (simple OCR placeholder)
            content_summary = self._extract_content_summary(frame)
            
            # Detect active application (platform-specific)
            application, window_title = self._get_active_window_info()
            
            # Log to behavioral database
            from src.vision.behavioral_logger import BehavioralLogger
            
            logger_instance = BehavioralLogger()
            logger_instance.log_screen_content(
                content_type=content_type,
                content_summary=content_summary,
                application=application,
                window_title=window_title
            )
            
            # Also log as behavioral event
            logger_instance.log_event(
                event_type="screen_content_detected",
                event_data={
                    "content_type": content_type,
                    "content_summary": content_summary,
                    "application": application,
                    "window_title": window_title,
                    "monitor_width": monitor["width"],
                    "monitor_height": monitor["height"]
                },
                confidence=0.8,
                source="screen_capture"
            )
            
            logger.info(f"Screen analysis completed: {content_type}")
            
        except Exception as e:
            logger.error(f"Frame analysis error: {e}")

    def _detect_content_type(self, frame: np.ndarray) -> str:
        """Detect the type of content on the screen."""
        try:
            # Simple heuristic-based content detection
            height, width = frame.shape[:2]
            
            # Check if frame is mostly uniform (could be idle screen)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            std_dev = np.std(gray)
            
            if std_dev < 10:
                return "idle_screen"
            
            # Check for text-heavy content (simple edge detection)
            edges = cv2.Canny(gray, 50, 150)
            edge_ratio = np.sum(edges > 0) / (width * height)
            
            if edge_ratio > 0.1:
                return "text_content"
            
            # Check for image/video content
            # Simple color variance check
            color_variance = np.var(frame, axis=(0, 1)).mean()
            if color_variance > 1000:
                return "media_content"
            
            return "mixed_content"
            
        except Exception as e:
            logger.error(f"Content type detection error: {e}")
            return "unknown"

    def _extract_content_summary(self, frame: np.ndarray) -> str:
        """Extract a summary of screen content (placeholder for OCR)."""
        try:
            # This is a placeholder - in production, use Tesseract OCR or similar
            # For now, return a simple description
            
            height, width = frame.shape[:2]
            
            # Simple color analysis
            avg_color = np.mean(frame, axis=(0, 1))
            brightness = np.mean(avg_color)
            
            if brightness > 200:
                return "Bright screen with light content"
            elif brightness < 50:
                return "Dark screen with dark content"
            else:
                return "Normal brightness screen content"
            
        except Exception as e:
            logger.error(f"Content summary extraction error: {e}")
            return "Unknown screen content"

    def _get_active_window_info(self) -> Tuple[str, str]:
        """Get information about the active window (platform-specific)."""
        try:
            system = platform.system()
            
            if system == "Windows":
                return self._get_active_window_windows()
            elif system == "Linux":
                return self._get_active_window_linux()
            elif system == "Darwin":  # macOS
                return self._get_active_window_mac()
            else:
                return "unknown", "unknown"
                
        except Exception as e:
            logger.error(f"Active window detection error: {e}")
            return "unknown", "unknown"

    def _get_active_window_windows(self) -> Tuple[str, str]:
        """Get active window info on Windows."""
        try:
            import ctypes
            from ctypes import wintypes
            
            # Get foreground window
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            
            # Get window title length
            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            
            # Get window title
            buff = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
            
            title = buff.value
            
            # Get process name
            pid = wintypes.DWORD()
            ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            
            process = None
            try:
                import psutil
                process = psutil.Process(pid.value)
                app_name = process.name()
            except:
                app_name = "unknown"
            
            return app_name, title
            
        except Exception as e:
            logger.error(f"Windows active window detection error: {e}")
            return "unknown", "unknown"

    def _get_active_window_linux(self) -> Tuple[str, str]:
        """Get active window info on Linux."""
        try:
            # Use xprop or similar tools
            import subprocess
            
            try:
                # Try to get active window ID
                result = subprocess.run(
                    ["xdotool", "getactivewindow"],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                
                if result.returncode == 0:
                    window_id = result.stdout.strip()
                    
                    # Get window title
                    title_result = subprocess.run(
                        ["xprop", "-id", window_id, "WM_NAME"],
                        capture_output=True,
                        text=True,
                        timeout=2
                    )
                    
                    if title_result.returncode == 0:
                        # Parse title from xprop output
                        title_line = [line for line in title_result.stdout.split('\n') 
                                     if 'WM_NAME' in line]
                        if title_line:
                            title = title_line[0].split('=')[1].strip().strip('"')
                        else:
                            title = "unknown"
                    else:
                        title = "unknown"
                    
                    # Get process name
                    pid_result = subprocess.run(
                        ["xprop", "-id", window_id, "_NET_WM_PID"],
                        capture_output=True,
                        text=True,
                        timeout=2
                    )
                    
                    if pid_result.returncode == 0:
                        pid_line = [line for line in pid_result.stdout.split('\n') 
                                  if '_NET_WM_PID' in line]
                        if pid_line:
                            pid = pid_line[0].split('=')[1].strip()
                            try:
                                import psutil
                                process = psutil.Process(int(pid))
                                app_name = process.name()
                            except:
                                app_name = "unknown"
                        else:
                            app_name = "unknown"
                    else:
                        app_name = "unknown"
                    
                    return app_name, title
            except:
                pass
            
            return "unknown", "unknown"
            
        except Exception as e:
            logger.error(f"Linux active window detection error: {e}")
            return "unknown", "unknown"

    def _get_active_window_mac(self) -> Tuple[str, str]:
        """Get active window info on macOS."""
        try:
            import subprocess
            
            # Use AppleScript to get active application
            script = '''
            tell application "System Events"
                set frontApp to name of first application process whose frontmost is true
                set frontApp to frontApp as string
            end tell
            '''
            
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                app_name = result.stdout.strip()
            else:
                app_name = "unknown"
            
            # Get window title (more complex, requires additional scripting)
            title = "unknown"
            
            return app_name, title
            
        except Exception as e:
            logger.error(f"macOS active window detection error: {e}")
            return "unknown", "unknown"

    def capture_single_frame(self) -> Optional[np.ndarray]:
        """Capture a single frame from the screen."""
        if not self.screen_capture_available:
            logger.warning("Screen capture not available")
            return None
        
        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Primary monitor
                screenshot = sct.grab(monitor)
                frame = np.array(screenshot)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                return frame
        except Exception as e:
            logger.error(f"Single frame capture error: {e}")
            return None

    def is_running(self) -> bool:
        """Check if screen capture is running."""
        return self.running.is_set()