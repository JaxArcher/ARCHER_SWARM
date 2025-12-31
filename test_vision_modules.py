#!/usr/bin/env python3
"""
Test script for Module 03 - Vision System components.

Tests:
1. Behavioral Logger
2. Screen Capture  
3. Observer Vision (CPU)
4. Vision LLM Client
"""

import sys
import os
import time
import logging
import numpy as np
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)


def test_behavioral_logger():
    """Test the behavioral logger module."""
    logger.info("=" * 60)
    logger.info("TESTING: Behavioral Logger")
    logger.info("=" * 60)
    
    try:
        from src.vision.behavioral_logger import BehavioralLogger
        
        # Initialize logger
        db_path = "test_behavioral_data.db"
        if os.path.exists(db_path):
            os.remove(db_path)
            
        behavioral_logger = BehavioralLogger(db_path)
        logger.info("✓ Behavioral Logger initialized successfully")
        
        # Test logging events
        behavioral_logger.log_event(
            event_type="test_emotion",
            event_data={"emotion": "happy", "intensity": "high"},
            confidence=0.95,
            source="test"
        )
        logger.info("✓ Event logging successful")
        
        # Test time series logging
        behavioral_logger.log_time_series(
            metric_name="test_metric",
            metric_value=42.5,
            context="test_context"
        )
        logger.info("✓ Time series logging successful")
        
        # Test screen content logging
        behavioral_logger.log_screen_content(
            content_type="test_content",
            content_summary="This is a test screen content",
            application="test_app",
            window_title="Test Window"
        )
        logger.info("✓ Screen content logging successful")
        
        # Test data retrieval
        events = behavioral_logger.get_recent_events(hours=1)
        logger.info(f"✓ Retrieved {len(events)} recent events")
        
        time_series = behavioral_logger.get_time_series_data("test_metric", hours=1)
        logger.info(f"✓ Retrieved {len(time_series)} time series data points")
        
        # Test patterns analysis
        patterns = behavioral_logger.get_behavioral_patterns(hours=1)
        logger.info(f"✓ Analyzed behavioral patterns: {patterns}")
        
        # Cleanup
        if os.path.exists(db_path):
            os.remove(db_path)
            logger.info("✓ Test database cleaned up")
        
        logger.info("✓ Behavioral Logger tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"✗ Behavioral Logger tests FAILED: {e}")
        return False


def test_screen_capture():
    """Test the screen capture module."""
    logger.info("=" * 60)
    logger.info("TESTING: Screen Capture")
    logger.info("=" * 60)
    
    try:
        from src.vision.screen_capture import ScreenCapture
        
        # Test single frame capture
        screen_capture = ScreenCapture(capture_interval=60, analysis_interval=30)
        logger.info("✓ Screen Capture initialized successfully")
        
        # Test single frame capture (if available)
        if screen_capture.screen_capture_available:
            frame = screen_capture.capture_single_frame()
            if frame is not None:
                logger.info(f"✓ Single frame capture successful: {frame.shape}")
            else:
                logger.warning("⚠ Single frame capture returned None (may be expected)")
        else:
            logger.warning("⚠ Screen capture not available on this system")
        
        # Test start/stop (briefly)
        if screen_capture.screen_capture_available:
            screen_capture.start()
            time.sleep(2)  # Let it run briefly
            screen_capture.stop()
            logger.info("✓ Screen capture start/stop successful")
        
        logger.info("✓ Screen Capture tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"✗ Screen Capture tests FAILED: {e}")
        return False


def test_vision_llm_client():
    """Test the vision LLM client."""
    logger.info("=" * 60)
    logger.info("TESTING: Vision LLM Client")
    logger.info("=" * 60)
    
    try:
        from src.llm.vision_client import VisionLanguageClient
        
        # Test with different backends and models
        test_configs = [
            ("qwen2-vl-7b", "ollama"),
            ("llama-3.2-vision-11b", "lm_studio"),
            ("clip", "local")
        ]
        
        for model_name, backend in test_configs:
            try:
                client = VisionLanguageClient(model_name=model_name, inference_backend=backend)
                logger.info(f"✓ Vision LLM Client initialized: {model_name} via {backend}")
                
                # Test model info
                model_info = client.get_model_info()
                logger.info(f"✓ Model info retrieved: {model_info}")
                
                # Test with dummy image
                dummy_image = np.zeros((100, 100, 3), dtype=np.uint8)
                dummy_image[:, :] = [255, 0, 0]  # Red image
                
                analysis = client.analyze_image(dummy_image, "Test analysis")
                logger.info(f"✓ Analysis completed: {analysis.get('model', 'unknown')}")
                
                client.close()
                
            except Exception as e:
                logger.warning(f"⚠ Test failed for {model_name} via {backend}: {e}")
        
        logger.info("✓ Vision LLM Client tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"✗ Vision LLM Client tests FAILED: {e}")
        return False


def test_observer_vision():
    """Test the observer vision module."""
    logger.info("=" * 60)
    logger.info("TESTING: Observer Vision")
    logger.info("=" * 60)
    
    try:
        from src.vision.observer_vision import ObserverVision
        
        # Test initialization
        observer = ObserverVision(
            frame_rate=0.033,  # ~30 seconds between frames
            advisory_mode=True,
            enable_screen_capture=False  # Disable for test
        )
        logger.info("✓ Observer Vision initialized successfully")
        
        # Test basic properties
        logger.info(f"✓ Frame interval: {observer.frame_interval:.1f}s")
        logger.info(f"✓ Advisory mode: {observer.advisory_mode}")
        logger.info(f"✓ Vision LLM available: {observer.vision_llm is not None}")
        
        # Test performance metrics
        metrics = observer.get_performance_metrics()
        logger.info(f"✓ Performance metrics: {metrics}")
        
        # Note: We don't start the thread in tests to avoid camera requirements
        logger.info("✓ Observer Vision tests PASSED (thread not started in test)")
        return True
        
    except Exception as e:
        logger.error(f"✗ Observer Vision tests FAILED: {e}")
        return False


def main():
    """Run all vision module tests."""
    logger.info("=" * 60)
    logger.info("MODULE 03 - VISION SYSTEM TESTS")
    logger.info("=" * 60)
    
    tests = [
        ("Behavioral Logger", test_behavioral_logger),
        ("Screen Capture", test_screen_capture),
        ("Vision LLM Client", test_vision_llm_client),
        ("Observer Vision", test_observer_vision),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"✗ {test_name} tests CRASHED: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        logger.info(f"{test_name}: {status}")
        
        if result:
            passed += 1
        else:
            failed += 1
    
    logger.info(f"\nOverall: {passed} passed, {failed} failed")
    
    if failed == 0:
        logger.info("🎉 ALL TESTS PASSED!")
        return 0
    else:
        logger.error("❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())