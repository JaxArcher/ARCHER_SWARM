# Module 05: Computer Control & Automation
# 
# This module provides enhanced PC control, window management, and smart home integration.
# 
# WARNING: This module contains SAFETY-CRITICAL components.
# All implementations must follow safety protocols and integrate with Module 08 security.

from .emergency_halt.halt_system import EmergencyHALT
from .window_manager.window_manager import WindowManager
from .smart_home.smart_home import SmartHomeController

__version__ = "0.1.0"
__status__ = "PLANNING"
__dependencies__ = ["module_08_security"]

# Module components (will be implemented after Module 08 is ready)
__all__ = [
    "EmergencyHALT",
    "WindowManager", 
    "SmartHomeController"
]