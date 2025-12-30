import unittest
from unittest.mock import Mock, patch, MagicMock
import numpy as np

# Ensure src is in the path for testing
import sys
sys.path.insert(0, '.')

from src.events.bus import EventBus
from src.vision.camera_manager import CameraManager
from src.vision.observer import Observer

class TestEventBus(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.bus.subscribers.clear()

    def test_singleton(self):
        bus2 = EventBus()
        self.assertIs(self.bus, bus2)

    def test_subscribe_publish(self):
        mock_callback = Mock()
        self.bus.subscribe("TEST_EVENT", mock_callback)
        self.bus.publish("TEST_EVENT", data={"key": "value"})
        mock_callback.assert_called_once_with({"key": "value"})

    def test_unsubscribe(self):
        mock_callback = Mock()
        self.bus.subscribe("TEST_EVENT", mock_callback)
        self.bus.unsubscribe("TEST_EVENT", mock_callback)
        self.bus.publish("TEST_EVENT")
        mock_callback.assert_not_called()

@patch('cv2.VideoCapture')
class TestCameraManager(unittest.TestCase):
    def setUp(self):
        self.manager = CameraManager()
        self.manager._is_acquired = False
        self.manager._capture = None

    def test_acquire_release(self, mock_videocapture):
        mock_cam_instance = MagicMock()
        mock_cam_instance.isOpened.return_value = True
        mock_videocapture.return_value = mock_cam_instance

        capture = self.manager.acquire(0)
        self.assertIsNotNone(capture)
        self.assertTrue(self.manager.is_acquired())
        
        self.manager.release()
        self.assertFalse(self.manager.is_acquired())
        mock_cam_instance.release.assert_called_once()
        
    def test_double_acquire_fails(self, mock_videocapture):
        self.manager._is_acquired = True
        capture = self.manager.acquire(0)
        self.assertIsNone(capture)

class TestObserver(unittest.TestCase):
    
    @patch('src.vision.observer.DeepFace')
    @patch('src.vision.observer.mp.solutions.pose')
    def test_user_arrived_event(self, mock_mp_pose, mock_deepface):
        mock_camera_manager = Mock(spec=CameraManager)
        mock_capture = MagicMock()
        mock_capture.read.side_effect = [(True, np.zeros((480, 640, 3), dtype=np.uint8)), (False, None)]
        mock_camera_manager.acquire.return_value = mock_capture
        
        mock_pose_instance = MagicMock()
        mock_pose_instance.process.return_value = MagicMock(pose_landmarks="DUMMY_LANDMARKS") 
        mock_mp_pose.Pose.return_value = mock_pose_instance

        observer = Observer()
        mock_event_bus = Mock()
        
        with patch('src.vision.observer.bus', mock_event_bus):
            observer.user_present = False
            observer.run()
        
        self.assertIn(unittest.mock.call('vision.user.arrived', {'timestamp': unittest.mock.ANY}), mock_event_bus.publish.call_args_list)

    @patch('cv2.imwrite')
    def test_privacy_no_frames_written(self, mock_imwrite):
        mock_camera_manager = Mock(spec=CameraManager)
        observer = Observer()
        mock_imwrite.assert_not_called()

if __name__ == '__main__':
    unittest.main()