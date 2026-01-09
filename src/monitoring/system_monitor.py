#!/usr/bin/env python3
"""
System Monitor for ARCHER
Based on ARCHER Containerization Implementation Plan
"""

import threading
import time
import logging
import platform
from typing import Dict, Any

try:
    import psutil
    SYSTEM_MONITORING_AVAILABLE = True
except ImportError:
    SYSTEM_MONITORING_AVAILABLE = False

from src.events.bus import bus

logger = logging.getLogger(__name__)


class SystemMonitor:
    """Monitors system resources and health"""
    
    def __init__(self, interval: float = 10.0):
        """
        Initialize system monitor
        
        Args:
            interval: Monitoring interval in seconds
        """
        self.interval = interval
        self.running = False
        self.thread = None
        
        if not SYSTEM_MONITORING_AVAILABLE:
            logger.warning("System monitoring libraries not available")
            return
        
        logger.info("System Monitor initialized")
    
    def start(self):
        """Start system monitoring thread"""
        if not SYSTEM_MONITORING_AVAILABLE:
            return
        
        if self.running:
            logger.warning("System monitor already running")
            return
        
        self.running = True
        self.thread = threading.Thread(
            target=self._monitor_loop,
            daemon=True,
            name="SystemMonitorThread"
        )
        self.thread.start()
        logger.info(f"System monitor started with {self.interval}s interval")
    
    def stop(self):
        """Stop system monitoring thread"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("System monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                self._check_system_status()
                time.sleep(self.interval)
            except Exception as e:
                logger.error(f"System monitoring error: {e}")
                time.sleep(10)  # Longer delay on error
    
    def _check_system_status(self):
        """Check system status and publish events"""
        try:
            # Collect system metrics
            system_stats = self._get_system_stats()
            
            # Publish system status event
            bus.publish("system.status", system_stats)
            
            # Check for high CPU usage
            if system_stats['cpu_util'] > 0.9:
                bus.publish("system.cpu_warning", {
                    'message': 'High CPU utilization detected',
                    'cpu_util': system_stats['cpu_util']
                })
            
            # Check for high memory usage
            if system_stats['memory_util'] > 0.9:
                bus.publish("system.memory_warning", {
                    'message': 'High memory usage detected',
                    'memory_used': system_stats['memory_used'],
                    'memory_total': system_stats['memory_total'],
                    'memory_util': system_stats['memory_util']
                })
            
            # Check for high disk usage
            if system_stats['disk_util'] > 0.9:
                bus.publish("system.disk_warning", {
                    'message': 'High disk usage detected',
                    'disk_used': system_stats['disk_used'],
                    'disk_total': system_stats['disk_total'],
                    'disk_util': system_stats['disk_util']
                })
            
            logger.debug(f"System Status: CPU {system_stats['cpu_util']:.1%}, "
                        f"Memory {system_stats['memory_util']:.1%}, "
                        f"Disk {system_stats['disk_util']:.1%}")
            
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            bus.publish("system.error", {'error': str(e)})
    
    def _get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics"""
        if not SYSTEM_MONITORING_AVAILABLE:
            return {'error': 'System monitoring not available'}
        
        try:
            # CPU information
            cpu_count = psutil.cpu_count()
            cpu_util = psutil.cpu_percent(interval=1) / 100.0
            
            # Memory information
            memory = psutil.virtual_memory()
            memory_used = memory.used
            memory_total = memory.total
            memory_util = memory.percent / 100.0
            
            # Disk information
            disk = psutil.disk_usage('/')
            disk_used = disk.used
            disk_total = disk.total
            disk_util = disk.percent / 100.0
            
            # Network information
            net_io = psutil.net_io_counters()
            
            # System information
            system_info = {
                'platform': platform.system(),
                'node': platform.node(),
                'release': platform.release(),
                'version': platform.version(),
                'machine': platform.machine()
            }
            
            return {
                'timestamp': time.time(),
                'system': system_info,
                'cpu_count': cpu_count,
                'cpu_util': cpu_util,
                'memory_used': memory_used,
                'memory_total': memory_total,
                'memory_util': memory_util,
                'disk_used': disk_used,
                'disk_total': disk_total,
                'disk_util': disk_util,
                'network_bytes_sent': net_io.bytes_sent,
                'network_bytes_recv': net_io.bytes_recv,
                'healthy': True
            }
        except Exception as e:
            return {'error': str(e), 'healthy': False}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get current system statistics"""
        if not SYSTEM_MONITORING_AVAILABLE:
            return {'error': 'System monitoring not available'}
        
        return self._get_system_stats()


def check_system_health() -> Dict[str, Any]:
    """Check system health status"""
    monitor = SystemMonitor()
    return monitor.get_system_stats()