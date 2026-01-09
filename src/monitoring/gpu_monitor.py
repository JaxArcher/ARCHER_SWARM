#!/usr/bin/env python3
"""
GPU Monitor for ARCHER
Based on ARCHER Containerization Implementation Plan
"""

import threading
import time
import logging
from typing import Dict, Any

try:
    import GPUtil
    import psutil
    GPU_MONITORING_AVAILABLE = True
except ImportError:
    GPU_MONITORING_AVAILABLE = False

from src.events.bus import bus

logger = logging.getLogger(__name__)


class GPUMonitor:
    """Monitors GPU utilization and health"""
    
    def __init__(self, interval: float = 5.0):
        """
        Initialize GPU monitor
        
        Args:
            interval: Monitoring interval in seconds
        """
        self.interval = interval
        self.running = False
        self.thread = None
        
        if not GPU_MONITORING_AVAILABLE:
            logger.warning("GPU monitoring libraries not available")
            return
        
        logger.info("GPU Monitor initialized")
    
    def start(self):
        """Start GPU monitoring thread"""
        if not GPU_MONITORING_AVAILABLE:
            return
        
        if self.running:
            logger.warning("GPU monitor already running")
            return
        
        self.running = True
        self.thread = threading.Thread(
            target=self._monitor_loop,
            daemon=True,
            name="GPUMonitorThread"
        )
        self.thread.start()
        logger.info(f"GPU monitor started with {self.interval}s interval")
    
    def stop(self):
        """Stop GPU monitoring thread"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("GPU monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                self._check_gpu_status()
                time.sleep(self.interval)
            except Exception as e:
                logger.error(f"GPU monitoring error: {e}")
                time.sleep(10)  # Longer delay on error
    
    def _check_gpu_status(self):
        """Check GPU status and publish events"""
        try:
            # Get GPU information
            gpus = GPUtil.getGPUs()
            if not gpus:
                logger.warning("No GPUs detected")
                return
            
            # Get first GPU (primary)
            gpu = gpus[0]
            
            # Collect GPU metrics
            gpu_stats = {
                'id': gpu.id,
                'name': gpu.name,
                'load': gpu.load,
                'memory_used': gpu.memoryUsed,
                'memory_total': gpu.memoryTotal,
                'memory_util': gpu.memoryUtil,
                'temperature': gpu.temperature,
                'driver': gpu.driver,
                'uuid': gpu.uuid
            }
            
            # Publish GPU status event
            bus.publish("gpu.status", gpu_stats)
            
            # Check for high GPU usage
            if gpu.load > 0.9:
                bus.publish("gpu.warning", {
                    'message': 'High GPU utilization detected',
                    'load': gpu.load,
                    'temperature': gpu.temperature
                })
            
            # Check for high memory usage
            if gpu.memoryUtil > 0.9:
                bus.publish("gpu.memory_warning", {
                    'message': 'High GPU memory usage detected',
                    'memory_used': gpu.memoryUsed,
                    'memory_total': gpu.memoryTotal,
                    'memory_util': gpu.memoryUtil
                })
            
            # Check for high temperature
            if gpu.temperature > 85:
                bus.publish("gpu.temperature_warning", {
                    'message': 'High GPU temperature detected',
                    'temperature': gpu.temperature
                })
            
            logger.debug(f"GPU Status: {gpu_stats}")
            
        except Exception as e:
            logger.error(f"Failed to get GPU status: {e}")
            bus.publish("gpu.error", {'error': str(e)})
    
    def get_gpu_stats(self) -> Dict[str, Any]:
        """Get current GPU statistics"""
        if not GPU_MONITORING_AVAILABLE:
            return {'error': 'GPU monitoring not available'}
        
        try:
            gpus = GPUtil.getGPUs()
            if not gpus:
                return {'error': 'No GPUs detected'}
            
            gpu = gpus[0]
            return {
                'id': gpu.id,
                'name': gpu.name,
                'load': gpu.load,
                'memory_used': gpu.memoryUsed,
                'memory_total': gpu.memoryTotal,
                'memory_util': gpu.memoryUtil,
                'temperature': gpu.temperature,
                'driver': gpu.driver,
                'uuid': gpu.uuid,
                'healthy': True
            }
        except Exception as e:
            return {'error': str(e), 'healthy': False}


def check_gpu_health() -> Dict[str, Any]:
    """Check GPU health status"""
    monitor = GPUMonitor()
    return monitor.get_gpu_stats()