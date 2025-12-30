#!/usr/bin/env python3
"""
Test the response system independently
"""

import time
from src.events.bus import bus
from src.response_handler import ResponseHandler

def test_response():
    print("Testing response system...")
    
    # Initialize handler
    handler = ResponseHandler()
    
    # Emit test input
    print("Emitting test input...")
    bus.emit("user.input", {"text": "are you active"})
    
    # Wait for response
    time.sleep(2)
    
    print("Test complete!")

if __name__ == "__main__":
    test_response()
