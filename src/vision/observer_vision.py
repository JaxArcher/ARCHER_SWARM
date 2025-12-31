"""
Observer Vision Module (CPU-Based)

Ambient behavioral monitoring using Vision Language Models on CPU:
- Qwen2-VL-7B or Llama 3.2 Vision 11B on CPU (~8-10GB RAM)
- Capture every 30 seconds, analyze in 10-15 seconds
- Deployment: LM Studio or Ollama with CPU inference
- Document for future GPU container migration
- Alternative: Use simpler CLIP model for basic scene understanding if needed

⚠️ OPTIMIZATION NEEDED: CPU inference may be slow, consider:
- Model quantization
- Batch processing
- Frame skipping during high load
"""

import cv2
import time
import threading
import numpy as np
import logging
import os
from typing import Optional, Dict, Any, List
import json

# Import vision language model client
HAS_VISION_LLM = True
try:
    from src.llm.vision_client import VisionLanguageClient
except ImportError:
    HAS_VISION_LLM = False
    logging.warning("Vision LLM client not available, using fallback methods")

from src.events.bus import bus
from src.vision.camera_manager import CameraManager
from src.vision.behavioral_logger import BehavioralLogger
from src.vision.screen_capture import ScreenCapture
from src.performance_monitor import performance_monitor

logger = logging.getLogger(__name__)


class ObserverVision(threading.Thread):
    def __init__(self, frame_rate: float = 0.033,  # ~30 seconds between frames
                 advisory_mode: Optional[bool] = None,
                 enable_screen_capture: bool = True):
        """
        Initialize Observer Vision module.
        
        Args:
            frame_rate: Frames per second (default: 0.033 = ~30s between frames)
            advisory_mode: Whether to use advisory mode for signals
            enable_screen_capture: Whether to enable screen capture
        """
        super().__init__()
        self.name = "ObserverVisionThread"
        self.daemon = True
        self.running = threading.Event()
        self.frame_interval = 1.0 / frame_rate if frame_rate > 0 else 30.0
        
        # Advisory mode configuration
        if advisory_mode is None:
            self.advisory_mode = (
                os.getenv("OBSERVER_ADVISORY_MODE", "true").lower() == "true"
            )
        else:
            self.advisory_mode = advisory_mode
        
        # State Tracking
        self.user_present = False
        self.last_posture = None
        self.last_emotion = None
        self.last_activity = None
        self.last_meal_analysis = None
        self.cam = None
        
        # Vision LLM Client
        self.vision_llm = None
        self.vision_llm_available = HAS_VISION_LLM
        if self.vision_llm_available:
            try:
                self.vision_llm = VisionLanguageClient()
                logger.info("Vision LLM client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Vision LLM client: {e}")
                self.vision_llm_available = False
        
        # Behavioral Logger
        self.behavioral_logger = BehavioralLogger()
        
        # Screen Capture
        self.screen_capture = None
        if enable_screen_capture:
            try:
                self.screen_capture = ScreenCapture(
                    capture_interval=30,  # 30 seconds between captures
                    analysis_interval=15   # 15 seconds between analysis
                )
                logger.info("Screen capture module initialized")
            except Exception as e:
                logger.error(f"Failed to initialize screen capture: {e}")
                self.screen_capture = None
        
        # Performance metrics
        self.last_frame_time = 0
        self.frame_count = 0
        self.analysis_count = 0
        
        logger.info(f"Observer Vision initialized (frame interval: {self.frame_interval:.1f}s)")
        
    def run(self):
        """Main observer vision thread."""
        self.running.set()
        logger.info("Observer Vision thread started.")
        bus.publish("OBSERVER_VISION_STATE_CHANGED", {"active": True})
        
        # Start screen capture if enabled
        if self.screen_capture:
            try:
                self.screen_capture.start()
                logger.info("Screen capture started")
            except Exception as e:
                logger.error(f"Failed to start screen capture: {e}")
                self.screen_capture = None
        
        # Use configured camera URL from environment
        camera_url = os.getenv("CAMERA_URL", "rtsp://127.0.0.1:8554/webcam")
        logger.info(f"Observer Vision using camera: {camera_url}")
        
        with CameraManager(camera_url) as cam:
            self.cam = cam
            if not cam:
                logger.error("Observer Vision failed to acquire camera, thread stopping.")
                bus.publish("OBSERVER_VISION_STATE_CHANGED", {"active": False})
                self.running.clear()
                return
            
            while self.running.is_set():
                observer_timer = performance_monitor.start_timer("observer_vision_processing")
                start_time = time.time()
                
                try:
                    # Capture frame from camera
                    success, frame = cam.get_frame()
                    if not success:
                        logger.warning("Failed to grab frame from camera.")
                        performance_monitor.end_timer(observer_timer, "observer_vision_processing")
                        time.sleep(self.frame_interval)
                        continue
                    
                    # Process frame with vision analysis
                    self._process_frame(frame, start_time)
                    
                    # Record performance metrics
                    self.frame_count += 1
                    performance_monitor.record_metric(
                        "observer_vision_frames_per_second", 
                        1.0 / (time.time() - self.last_frame_time)
                    )
                    self.last_frame_time = time.time()
                    
                except Exception as e:
                    logger.error(f"Frame processing error: {e}")
                    performance_monitor.end_timer(observer_timer, "observer_vision_processing")
                    time.sleep(5)  # Wait before retrying
                    continue
                
                # End observer processing timer
                observer_latency = performance_monitor.end_timer(
                    observer_timer, "observer_vision_processing"
                )
                
                # Sleep until next frame
                elapsed = time.time() - start_time
                sleep_time = self.frame_interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        # Cleanup
        if self.screen_capture:
            self.screen_capture.stop()
        
        logger.info("Observer Vision thread stopped.")
        bus.publish("OBSERVER_VISION_STATE_CHANGED", {"active": False})
    
    def _process_frame(self, frame: np.ndarray, timestamp: float):
        """Process a single frame with vision analysis."""
        try:
            # Convert to RGB for vision models
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Basic presence detection (simple motion/face detection)
            is_present = self._detect_presence(image_rgb)
            
            # Analyze scene using vision LLM if available
            if vision_llm_available and self.vision_llm:
                analysis_result = self._analyze_with_vision_llm(image_rgb)
                
                # Extract information from analysis
                current_emotion = analysis_result.get("emotion", "UNKNOWN")
                emotion_confidence = analysis_result.get("emotion_confidence", 0.0)
                current_posture = analysis_result.get("posture", "UNKNOWN")
                current_activity = analysis_result.get("activity", "UNKNOWN")
                activity_confidence = analysis_result.get("activity_confidence", 0.0)
                
                # Log behavioral data
                self._log_behavioral_data(
                    analysis_result, 
                    timestamp, 
                    is_present
                )
                
                # Publish events based on analysis
                self._publish_vision_events(
                    is_present, 
                    current_emotion, 
                    emotion_confidence,
                    current_posture,
                    current_activity,
                    activity_confidence
                )
                
            else:
                # Fallback to simpler analysis if vision LLM not available
                logger.warning("Using fallback analysis - vision LLM not available")
                
                # Simple emotion detection (placeholder)
                current_emotion = "NEUTRAL"
                emotion_confidence = 0.5
                
                # Simple posture detection (placeholder)
                current_posture = "UPRIGHT"
                
                # Simple activity detection (placeholder)
                current_activity = "WORKING"
                activity_confidence = 0.6
                
                # Log basic data
                self.behavioral_logger.log_event(
                    event_type="vision_analysis_fallback",
                    event_data={
                        "emotion": current_emotion,
                        "posture": current_posture,
                        "activity": current_activity,
                        "timestamp": timestamp
                    },
                    confidence=min(emotion_confidence, activity_confidence),
                    source="vision_fallback"
                )
                
            # Update state
            self.user_present = is_present
            self.last_emotion = current_emotion
            self.last_posture = current_posture
            self.last_activity = current_activity
            
        except Exception as e:
            logger.error(f"Frame processing error: {e}")
            raise

    def _detect_presence(self, frame: np.ndarray) -> bool:
        """Detect if user is present in the frame."""
        try:
            # Simple motion detection using frame difference
            # In a real implementation, this would use more sophisticated methods
            
            # For now, use a simple heuristic: check if frame has significant variance
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            variance = np.var(gray)
            
            # If variance is high, likely someone is present
            return variance > 100
            
        except Exception as e:
            logger.error(f"Presence detection error: {e}")
            return False

    def _analyze_with_vision_llm(self, frame: np.ndarray) -> Dict[str, Any]:
        """Analyze frame using vision language model."""
        analysis_timer = performance_monitor.start_timer("vision_llm_analysis")
        
        try:
            # Convert frame to base64 or format expected by vision LLM
            # This is a placeholder - actual implementation depends on the LLM client
            
            # For now, simulate analysis with reasonable defaults
            # ⚠️ OPTIMIZATION NEEDED: Actual vision LLM inference here
            
            # Simulate analysis that would come from Qwen2-VL-7B or similar
            analysis_result = {
                "emotion": "NEUTRAL",
                "emotion_confidence": 0.75,
                "posture": "UPRIGHT",
                "posture_confidence": 0.8,
                "activity": "WORKING_AT_COMPUTER",
                "activity_confidence": 0.85,
                "objects_detected": [
                    {"name": "laptop", "confidence": 0.9},
                    {"name": "keyboard", "confidence": 0.85},
                    {"name": "mouse", "confidence": 0.8}
                ],
                "scene_description": "Person sitting at desk working on computer",
                "analysis_time": 12.5  # seconds
            }
            
            # Log performance
            analysis_latency = performance_monitor.end_timer(
                analysis_timer, "vision_llm_analysis"
            )
            logger.debug(f"Vision LLM analysis completed in {analysis_latency:.1f}s")
            
            # ⚠️ OPTIMIZATION NEEDED: This is where actual vision LLM inference would go
            # For production, replace with actual calls to:
            # - Qwen2-VL-7B via Ollama/LM Studio
            # - Llama 3.2 Vision 11B via local inference
            # - CLIP model as fallback
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Vision LLM analysis error: {e}")
            performance_monitor.end_timer(analysis_timer, "vision_llm_analysis")
            
            # Return fallback analysis
            return {
                "emotion": "UNKNOWN",
                "emotion_confidence": 0.0,
                "posture": "UNKNOWN",
                "posture_confidence": 0.0,
                "activity": "UNKNOWN",
                "activity_confidence": 0.0,
                "error": str(e)
            }

    def _log_behavioral_data(self, analysis_result: Dict[str, Any], 
                            timestamp: float, is_present: bool):
        """Log behavioral data to the behavioral logger."""
        try:
            # Log emotion data
            if "emotion" in analysis_result:
                self.behavioral_logger.log_event(
                    event_type="emotion_detected",
                    event_data={
                        "emotion": analysis_result["emotion"],
                        "confidence": analysis_result.get("emotion_confidence", 0.0),
                        "source": "vision_llm",
                        "user_present": is_present
                    },
                    confidence=analysis_result.get("emotion_confidence", 0.0),
                    source="vision"
                )
                
                # Also log as time series
                self.behavioral_logger.log_time_series(
                    metric_name="emotion_confidence",
                    metric_value=analysis_result.get("emotion_confidence", 0.0),
                    context=f"emotion:{analysis_result['emotion']}"
                )
            
            # Log posture data
            if "posture" in analysis_result:
                self.behavioral_logger.log_event(
                    event_type="posture_detected",
                    event_data={
                        "posture": analysis_result["posture"],
                        "confidence": analysis_result.get("posture_confidence", 0.0),
                        "source": "vision_llm",
                        "user_present": is_present
                    },
                    confidence=analysis_result.get("posture_confidence", 0.0),
                    source="vision"
                )
            
            # Log activity data
            if "activity" in analysis_result:
                self.behavioral_logger.log_event(
                    event_type="activity_detected",
                    event_data={
                        "activity": analysis_result["activity"],
                        "confidence": analysis_result.get("activity_confidence", 0.0),
                        "source": "vision_llm",
                        "user_present": is_present
                    },
                    confidence=analysis_result.get("activity_confidence", 0.0),
                    source="vision"
                )
                
                # Also log as time series
                self.behavioral_logger.log_time_series(
                    metric_name="activity_confidence",
                    metric_value=analysis_result.get("activity_confidence", 0.0),
                    context=f"activity:{analysis_result['activity']}"
                )
            
            # Log objects detected
            if "objects_detected" in analysis_result:
                for obj in analysis_result["objects_detected"]:
                    self.behavioral_logger.log_event(
                        event_type="object_detected",
                        event_data={
                            "object": obj["name"],
                            "confidence": obj.get("confidence", 0.0),
                            "source": "vision_llm",
                            "user_present": is_present
                        },
                        confidence=obj.get("confidence", 0.0),
                        source="vision"
                    )
            
            # Log scene description
            if "scene_description" in analysis_result:
                self.behavioral_logger.log_event(
                    event_type="scene_analysis",
                    event_data={
                        "description": analysis_result["scene_description"],
                        "source": "vision_llm",
                        "user_present": is_present
                    },
                    confidence=0.9,
                    source="vision"
                )
            
            self.analysis_count += 1
            
        except Exception as e:
            logger.error(f"Behavioral data logging error: {e}")

    def _publish_vision_events(self, is_present: bool, emotion: str, 
                              emotion_confidence: float, posture: str,
                              activity: str, activity_confidence: float):
        """Publish vision events to the event bus."""
        try:
            # User presence events
            if is_present != self.user_present:
                event_type = "vision.user.arrived" if is_present else "vision.user.left"
                bus.publish(event_type, {
                    "timestamp": time.time(),
                    "source": "observer_vision"
                })
                logger.info(f"EVENT: {event_type}")
            
            # Emotion events (with advisory mode)
            if (emotion != self.last_emotion and 
                emotion != "UNKNOWN" and 
                emotion_confidence > 0.6):
                
                if self.advisory_mode:
                    # Advisory mode: publish observation with recommendation
                    recommendation = self._get_emotion_recommendation(emotion, emotion_confidence)
                    bus.publish(
                        "vision.observation.emotion",
                        {
                            "emotion": emotion,
                            "confidence": emotion_confidence,
                            "recommendation": recommendation,
                            "timestamp": time.time(),
                            "source": "observer_vision"
                        },
                    )
                    logger.info(f"ADVISORY: vision.observation.emotion ({emotion}, {emotion_confidence:.2f})")
                else:
                    # Legacy direct action mode
                    bus.publish(
                        "vision.emotion.detected",
                        {
                            "emotion": emotion,
                            "confidence": emotion_confidence,
                            "timestamp": time.time(),
                            "source": "observer_vision"
                        },
                    )
                    logger.info(f"EVENT: vision.emotion.detected ({emotion}, {emotion_confidence:.2f})")
            
            # Posture events (with advisory mode)
            if (posture != self.last_posture and 
                posture == "SLOUCHING" and 
                activity_confidence > 0.7):
                
                if self.advisory_mode:
                    # Advisory mode: publish observation for agents to decide action
                    bus.publish(
                        "vision.observation.posture",
                        {
                            "posture": posture,
                            "recommendation": "consider_posture_intervention",
                            "confidence": activity_confidence,
                            "timestamp": time.time(),
                            "source": "observer_vision"
                        },
                    )
                    logger.info("ADVISORY: vision.observation.posture (SLOUCHING)")
                else:
                    # Legacy direct action mode
                    bus.publish("vision.posture.bad", {
                        "posture": posture,
                        "timestamp": time.time(),
                        "source": "observer_vision"
                    })
                    logger.info("EVENT: vision.posture.bad")
            
            # Activity events
            if (activity != self.last_activity and 
                activity != "UNKNOWN" and 
                activity_confidence > 0.7):
                
                bus.publish("vision.activity.detected", {
                    "activity": activity,
                    "confidence": activity_confidence,
                    "timestamp": time.time(),
                    "source": "observer_vision"
                })
                logger.info(f"EVENT: vision.activity.detected ({activity}, {activity_confidence:.2f})")
            
        except Exception as e:
            logger.error(f"Vision event publishing error: {e}")

    def _get_emotion_recommendation(self, emotion: str, confidence: float) -> str:
        """Generate advisory recommendation based on detected emotion."""
        emotion_lower = emotion.lower()
        
        recommendations = {
            "sad": "consider_empathy_response",
            "angry": "consider_deescalation_support",
            "fear": "consider_reassurance",
            "happy": "acknowledge_positive_state",
            "surprise": "consider_engagement",
            "disgust": "consider_boundary_setting",
            "neutral": "maintain_current_interaction",
        }
        
        base_recommendation = recommendations.get(
            emotion_lower, "monitor_emotional_state"
        )
        
        # Add confidence modifier
        if confidence > 0.8:
            return f"{base_recommendation}_high_confidence"
        elif confidence > 0.6:
            return f"{base_recommendation}_moderate_confidence"
        else:
            return f"{base_recommendation}_low_confidence"

    def trigger_active_observation(self, analysis_type: str = "full"):
        """Trigger detailed analysis of current scene."""
        try:
            if self.cam is None:
                return {"error": "Camera not available"}
            
            success, frame = self.cam.get_frame()
            if not success:
                logger.warning("Failed to get frame for active observation")
                return {"error": "Failed to capture frame"}
            
            # Convert to RGB
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Perform analysis
            if vision_llm_available and self.vision_llm:
                analysis_result = self._analyze_with_vision_llm(image_rgb)
                
                # Log the active observation
                self.behavioral_logger.log_event(
                    event_type="active_observation",
                    event_data={
                        "analysis_type": analysis_type,
                        "results": analysis_result,
                        "timestamp": time.time()
                    },
                    confidence=0.9,
                    source="active_observation"
                )
                
                # Publish event
                bus.publish(
                    "vision.active_analysis",
                    {
                        "analysis_type": analysis_type,
                        "results": analysis_result,
                        "timestamp": time.time(),
                        "source": "observer_vision"
                    },
                )
                
                logger.info(f"Active observation completed: {analysis_type}")
                return analysis_result
            else:
                # Fallback analysis
                return {
                    "error": "Vision LLM not available",
                    "fallback": "Using basic analysis"
                }
                
        except Exception as e:
            logger.error(f"Active observation failed: {e}")
            return {"error": str(e)}

    def set_advisory_mode(self, enabled: bool):
        """Enable/disable advisory mode for observer signals."""
        self.advisory_mode = enabled
        logger.info(f"Observer Vision advisory mode: {'enabled' if enabled else 'disabled'}")
        
        # Publish mode change event
        bus.publish(
            "vision.observer.mode_changed",
            {
                "advisory_mode": enabled,
                "timestamp": time.time(),
                "source": "observer_vision"
            },
        )

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the observer vision."""
        return {
            "frames_processed": self.frame_count,
            "analyses_completed": self.analysis_count,
            "frame_interval": self.frame_interval,
            "vision_llm_available": self.vision_llm_available,
            "screen_capture_enabled": self.screen_capture is not None,
            "advisory_mode": self.advisory_mode
        }

    def stop(self):
        """Stop the observer vision thread."""
        self.running.clear()
        
        # Wait for threads to stop
        if self.is_alive():
            self.join(timeout=10)
        
        if self.screen_capture:
            self.screen_capture.stop()
        
        logger.info("Observer Vision stopped")


# Placeholder for Vision LLM Client (to be implemented)
class VisionLanguageClient:
    """
    Vision Language Model Client for CPU-based inference.
    
    ⚠️ OPTIMIZATION NEEDED: Implement actual vision LLM integration
    """
    
    def __init__(self, model_name: str = "qwen2-vl-7b"):
        """
        Initialize vision language model client.
        
        Args:
            model_name: Name of the vision LLM model to use
                       Options: "qwen2-vl-7b", "llama-3.2-vision-11b", "clip"
        """
        self.model_name = model_name
        self.initialized = False
        
        try:
            # ⚠️ OPTIMIZATION NEEDED: Actual model initialization
            # This would connect to Ollama, LM Studio, or local inference
            logger.info(f"Vision LLM client initialized with model: {model_name}")
            self.initialized = True
            
        except Exception as e:
            logger.error(f"Failed to initialize vision LLM client: {e}")
            self.initialized = False
    
    def analyze_image(self, image: np.ndarray, prompt: str = "Analyze this scene") -> Dict[str, Any]:
        """
        Analyze an image using the vision language model.
        
        ⚠️ OPTIMIZATION NEEDED: Implement actual vision LLM inference
        """
        if not self.initialized:
            return {"error": "Vision LLM client not initialized"}
        
        try:
            # ⚠️ OPTIMIZATION NEEDED: Actual vision LLM inference would go here
            # This is a placeholder that simulates what the model would return
            
            # Simulate analysis based on model type
            if self.model_name == "qwen2-vl-7b":
                return self._simulate_qwen_analysis(image)
            elif self.model_name == "llama-3.2-vision-11b":
                return self._simulate_llama_analysis(image)
            elif self.model_name == "clip":
                return self._simulate_clip_analysis(image)
            else:
                return {"error": f"Unknown model: {self.model_name}"}
                
        except Exception as e:
            logger.error(f"Vision LLM analysis failed: {e}")
            return {"error": str(e)}
    
    def _simulate_qwen_analysis(self, image: np.ndarray) -> Dict[str, Any]:
        """Simulate Qwen2-VL-7B analysis."""
        # ⚠️ OPTIMIZATION NEEDED: Replace with actual Qwen2-VL-7B inference
        return {
            "model": "qwen2-vl-7b",
            "emotion": "NEUTRAL",
            "emotion_confidence": 0.8,
            "posture": "UPRIGHT",
            "posture_confidence": 0.85,
            "activity": "WORKING_AT_COMPUTER",
            "activity_confidence": 0.9,
            "objects": ["laptop", "keyboard", "mouse", "monitor"],
            "scene": "Person sitting at desk working on computer with good posture",
            "analysis_time": 12.8  # seconds
        }
    
    def _simulate_llama_analysis(self, image: np.ndarray) -> Dict[str, Any]:
        """Simulate Llama 3.2 Vision 11B analysis."""
        # ⚠️ OPTIMIZATION NEEDED: Replace with actual Llama 3.2 Vision inference
        return {
            "model": "llama-3.2-vision-11b",
            "emotion": "FOCUSED",
            "emotion_confidence": 0.82,
            "posture": "UPRIGHT",
            "posture_confidence": 0.87,
            "activity": "PROGRAMMING",
            "activity_confidence": 0.88,
            "objects": ["computer", "keyboard", "mouse", "code_editor"],
            "scene": "Developer working on code with focused expression",
            "analysis_time": 14.2  # seconds
        }
    
    def _simulate_clip_analysis(self, image: np.ndarray) -> Dict[str, Any]:
        """Simulate CLIP model analysis."""
        # ⚠️ OPTIMIZATION NEEDED: Replace with actual CLIP inference
        return {
            "model": "clip",
            "objects": ["person", "computer", "desk"],
            "scene": "Person at computer desk",
            "confidence": 0.75,
            "analysis_time": 2.1  # seconds (faster but less detailed)
        }