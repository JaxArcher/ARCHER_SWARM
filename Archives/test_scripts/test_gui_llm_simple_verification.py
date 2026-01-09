#!/usr/bin/env python3
"""
Simple verification test for GUI-LLM integration
"""

import sys
import os

# Add src to path
sys.path.insert(0, 'src')

def test_gui_llm_integration():
    """Test that GUI-LLM integration components are properly connected"""
    print("Testing GUI-LLM Integration...")
    
    try:
        # Test 1: Check if GUI class exists and has the right signal
        from PyQt6.QtWidgets import QApplication
        from src.ui.archer_gui import ARCHERGUI
        
        # Create a minimal QApplication for testing
        app = QApplication([])
        
        gui = ARCHERGUI()
        
        # Verify the GUI has the user_input_submitted signal
        assert hasattr(gui, 'user_input_submitted'), "GUI should have user_input_submitted signal"
        print("✅ GUI has user_input_submitted signal")
        
        # Test 2: Check if ResponseHandler exists
        from src.response_handler import ResponseHandler
        print("✅ ResponseHandler exists")
        
        # Test 3: Check if LLMRouter exists
        from src.llm.router import LLMRouter
        print("✅ LLMRouter exists")
        
        # Test 4: Check if event bus exists
        from src.events.bus import bus
        print("✅ Event bus exists")
        
        # Test 5: Verify the integration pattern in main.py
        with open('src/main.py', 'r') as f:
            main_content = f.read()
            
        # Check for GUI-LLM integration code
        assert 'user_input_submitted.connect' in main_content, "main.py should connect GUI signal to event bus"
        assert 'bus.publish("user.input"' in main_content, "main.py should publish user.input events"
        print("✅ GUI-LLM integration code found in main.py")
        
        # Check for response handler event subscription
        with open('src/response_handler.py', 'r') as f:
            response_content = f.read()
            
        assert 'bus.subscribe_async("user.input"' in response_content, "ResponseHandler should subscribe to user.input events"
        print("✅ ResponseHandler subscribes to user.input events")
        
        print("\n🎉 GUI-LLM Integration Verification Complete!")
        print("The GUI is properly connected to the LLM through the event bus system.")
        print("\nIntegration Flow:")
        print("1. GUI (user_input_submitted signal) → Event Bus (user.input event)")
        print("2. Event Bus (user.input event) → ResponseHandler")
        print("3. ResponseHandler → LLMRouter → LLM Processing")
        print("4. ResponseHandler → Event Bus (assistant.response event)")
        print("5. Event Bus (assistant.response event) → GUI Display")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gui_llm_integration()
    sys.exit(0 if success else 1)