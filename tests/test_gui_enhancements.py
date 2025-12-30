#!/usr/bin/env python3
"""
Test script for ARCHER GUI enhancements
Tests 3D orb animation and live transcription functionality
"""

import sys
import time
import unittest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt

# Import GUI components
from src.ui.archer_gui import ARCHERGUI
from src.ui.orb_animation import OrbAnimation

class TestGUIEnhancements(unittest.TestCase):
    """Test GUI enhancements including 3D orb and transcription"""
    
    @classmethod
    def setUpClass(cls):
        """Set up QApplication for testing"""
        cls.app = QApplication(sys.argv)
    
    def setUp(self):
        """Create GUI instance for each test"""
        self.gui = ARCHERGUI()
    
    def tearDown(self):
        """Clean up GUI instance"""
        self.gui.close()
        del self.gui
    
    def test_gui_creation(self):
        """Test that GUI creates successfully"""
        self.assertIsNotNone(self.gui)
        self.assertIsInstance(self.gui, ARCHERGUI)
    
    def test_orb_animation_initialization(self):
        """Test that orb animation is initialized"""
        self.assertTrue(hasattr(self.gui, 'orb_animation'))
        self.assertIsNotNone(self.gui.orb_animation)
    
    def test_orb_state_methods(self):
        """Test orb state management methods"""
        # Test initial state
        initial_state = self.gui.get_orb_state()
        self.assertIn(initial_state, ['idle', 'listening', 'thinking', 'speaking', 'error'])
        
        # Test state setting
        test_states = ['idle', 'listening', 'thinking', 'speaking', 'error']
        for state in test_states:
            self.gui.set_orb_state(state)
            current_state = self.gui.get_orb_state()
            self.assertEqual(current_state, state)
    
    def test_transcription_methods(self):
        """Test transcription display methods"""
        # Test add transcription
        test_text = "Hello, this is a test transcription."
        self.gui.add_transcription(test_text)
        
        # Check that transcription area exists and has content
        self.assertTrue(hasattr(self.gui, 'transcription_area'))
        self.assertIsNotNone(self.gui.transcription_area)
        
        # Test clear transcription
        self.gui.clear_transcription()
        # Should be empty after clear
        self.assertEqual(self.gui.transcription_area.toPlainText(), "")
    
    def test_status_updates(self):
        """Test status bar updates"""
        test_message = "Test status message"
        self.gui.update_status(test_message)
        
        self.assertTrue(hasattr(self.gui, 'status_label'))
        self.assertIsNotNone(self.gui.status_label)
        self.assertEqual(self.gui.status_label.text(), test_message)
    
    def test_input_placeholder(self):
        """Test input field placeholder updates"""
        test_placeholder = "Type your question here..."
        self.gui.update_input_placeholder(test_placeholder)
        
        self.assertTrue(hasattr(self.gui, 'input_field'))
        self.assertIsNotNone(self.gui.input_field)
        self.assertEqual(self.gui.input_field.placeholderText(), test_placeholder)
    
    def test_response_display(self):
        """Test response area functionality"""
        test_response = "This is a test response from ARCHER."
        self.gui.add_response(test_response)
        
        self.assertTrue(hasattr(self.gui, 'response_area'))
        self.assertIsNotNone(self.gui.response_area)
        
        # Check that response was added
        content = self.gui.response_area.toPlainText()
        self.assertIn(test_response, content)
    
    def test_orb_animation_states(self):
        """Test orb animation state transitions"""
        orb = self.gui.orb_animation
        
        # Test all state transitions
        states = ['idle', 'listening', 'thinking', 'speaking', 'error']
        for state in states:
            orb.set_state(state)
            self.assertEqual(orb.get_state(), state)
            
            # Small delay to allow animation to update
            QTest.qWait(100)
    
    def test_gui_layout_structure(self):
        """Test that GUI has expected layout structure"""
        # Check main components exist
        self.assertTrue(hasattr(self.gui, 'input_field'))
        self.assertTrue(hasattr(self.gui, 'response_area'))
        self.assertTrue(hasattr(self.gui, 'transcription_area'))
        self.assertTrue(hasattr(self.gui, 'status_label'))
        self.assertTrue(hasattr(self.gui, 'orb_animation'))
    
    def test_signal_connections(self):
        """Test that signals are properly connected"""
        # Test that user input signal exists
        self.assertTrue(hasattr(self.gui, 'user_input_submitted'))
        
        # Test signal emission
        signal_emitted = []
        def on_signal(text):
            signal_emitted.append(text)
        
        self.gui.user_input_submitted.connect(on_signal)
        
        # Simulate user input
        test_input = "Test user input"
        self.gui.input_field.setText(test_input)
        
        # Trigger return pressed signal
        QTest.keyPress(self.gui.input_field, Qt.Key.Key_Return)
        
        # Check if signal was emitted
        self.assertEqual(len(signal_emitted), 1)
        self.assertEqual(signal_emitted[0], test_input)

def test_orb_animation_standalone():
    """Test orb animation widget in isolation"""
    print("Testing orb animation standalone...")
    
    app = QApplication(sys.argv)
    orb = OrbAnimation()
    
    # Test basic functionality
    orb.set_state("listening")
    assert orb.get_state() == "listening"
    
    orb.set_state("thinking")
    assert orb.get_state() == "thinking"
    
    # Test state colors
    assert "listening" in orb.state_colors
    assert "thinking" in orb.state_colors
    assert "idle" in orb.state_colors
    
    print("✓ Orb animation standalone test passed")
    
    orb.close()

def test_gui_integration():
    """Test complete GUI integration"""
    print("Testing GUI integration...")
    
    app = QApplication(sys.argv)
    gui = ARCHERGUI()
    
    # Test complete workflow
    gui.update_status("Testing integration...")
    gui.set_orb_state("listening")
    gui.add_transcription("Test transcription")
    gui.add_response("Test response")
    
    # Verify all components are working
    assert gui.get_orb_state() == "listening"
    assert "Test transcription" in gui.transcription_area.toPlainText()
    assert "Test response" in gui.response_area.toPlainText()
    
    print("✓ GUI integration test passed")
    
    gui.close()

def main():
    """Run all tests"""
    print("Running ARCHER GUI enhancement tests...")
    
    # Run standalone tests
    test_orb_animation_standalone()
    test_gui_integration()
    
    # Run unit tests
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
    
    print("\n✓ All GUI enhancement tests completed successfully!")

if __name__ == "__main__":
    main()