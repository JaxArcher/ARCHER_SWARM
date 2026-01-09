#!/usr/bin/env python3
"""
Orb Animation - Stub version without pyvista dependency
"""

import logging
logger = logging.getLogger(__name__)

class OrbAnimation:
    """Stub orb animation that doesn't require pyvista"""
    
    def __init__(self):
        """Initialize stub orb animation"""
        logger.warning("OrbAnimation running in stub mode (pyvista not available)")
        self.state = "idle"
    
    def set_state(self, state):
        """Set orb state"""
        self.state = state
        logger.info(f"Orb state set to: {state}")
    
    def get_state(self):
        """Get current orb state"""
        return self.state