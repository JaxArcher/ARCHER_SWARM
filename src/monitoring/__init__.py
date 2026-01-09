"""
ARCHER Monitoring Module
Based on ARCHER Containerization Implementation Plan
"""

from .gpu_monitor import GPUMonitor, check_gpu_health
from .system_monitor import SystemMonitor, check_system_health

__all__ = [
    'GPUMonitor',
    'SystemMonitor', 
    'check_gpu_health',
    'check_system_health'
]


def start_monitoring():
    """Start all monitoring systems"""
    gpu_monitor = GPUMonitor()
    system_monitor = SystemMonitor()
    
    gpu_monitor.start()
    system_monitor.start()
    
    return gpu_monitor, system_monitor