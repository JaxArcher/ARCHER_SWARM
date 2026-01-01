from collections import defaultdict, deque
from typing import Callable, Any, DefaultDict, List, Dict, Optional, Tuple
from datetime import datetime
from enum import IntEnum
import logging
import asyncio
import threading
import re
from dataclasses import dataclass
import time
from functools import lru_cache

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EventPriority(IntEnum):
    """Event priority levels"""
    CRITICAL = 0   # System errors
    HIGH = 1       # User interactions
    NORMAL = 2     # General events
    LOW = 3        # Background tasks


@dataclass
class Event:
    """Event data structure with metadata"""
    name: str
    data: Dict[str, Any]
    priority: EventPriority
    timestamp: datetime
    source: Optional[str] = None


class OptimizedEventBus:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(OptimizedEventBus, cls).__new__(cls)
                    cls._instance.subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)
                    cls._instance.async_subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)
                    cls._instance.event_history: deque = deque(maxlen=1000)
                    cls._instance.async_event_queue = asyncio.PriorityQueue()
                    cls._instance.running = False
                    cls._instance.async_task = None
                    cls._instance.pattern_cache: Dict[str, re.Pattern] = {}
                    cls._instance.batch_queue: deque = deque(maxlen=1000)
                    cls._instance.batch_size = 10
                    cls._instance.batch_timeout = 0.01  # 10ms
                    cls._instance.batch_task = None
                    cls._instance.metrics = {
                        'total_events': 0,
                        'avg_latency': 0,
                        'max_latency': 0
                    }
                    logger.info("Optimized EventBus singleton instance created.")
        return cls._instance

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe a callback function to a specific event type."""
        self.subscribers[event_type].append(callback)
        logger.debug(f"Callback {callback.__name__} subscribed to event '{event_type}'")

    def subscribe_async(self, event_type: str, callback: Callable):
        """Subscribe an async callback function to a specific event type."""
        self.async_subscribers[event_type].append(callback)
        logger.debug(f"Async callback {callback.__name__} subscribed to event '{event_type}'")
        
        # Start async processing if not already running
        if not self.running:
            self._start_async_processing()

    def publish(self, event_type: str, data: Dict[str, Any], priority: EventPriority = EventPriority.NORMAL, source: Optional[str] = None):
        """Publish an event, calling all subscribed callbacks."""
        start_time = time.perf_counter()
        
        event = Event(
            name=event_type,
            data=data,
            priority=priority,
            timestamp=datetime.now(),
            source=source
        )
        
        # Add to history
        self.event_history.append(event)
        
        logger.debug(f"Publishing event '{event_type}' with priority {priority.name}")
        
        # Execute synchronous callbacks
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                try:
                    callback(event.data)
                except Exception as e:
                    logger.error(f"Error executing callback for event '{event_type}': {e}", exc_info=True)
        
        # Update metrics
        latency = (time.perf_counter() - start_time) * 1000
        self.metrics['total_events'] += 1
        self.metrics['avg_latency'] = (self.metrics['avg_latency'] * (self.metrics['total_events'] - 1) + latency) / self.metrics['total_events']
        self.metrics['max_latency'] = max(self.metrics['max_latency'], latency)

    async def publish_async(self, event_type: str, data: Dict[str, Any], priority: EventPriority = EventPriority.NORMAL, source: Optional[str] = None):
        """Publish an event asynchronously with priority."""
        event = Event(
            name=event_type,
            data=data,
            priority=priority,
            timestamp=datetime.now(),
            source=source
        )
        
        # Add to history
        self.event_history.append(event)
        
        # Add to priority queue with negative priority for min-heap behavior
        await self.async_event_queue.put((-priority.value, event))
        logger.debug(f"Async event '{event_type}' queued with priority {priority.name}")

    def publish_batch(self, events: List[Tuple[str, Dict[str, Any], EventPriority, Optional[str]]]):
        """Publish multiple events efficiently in batch mode."""
        start_time = time.perf_counter()
        
        # Group events by type for efficient processing
        event_groups = defaultdict(list)
        
        for event_type, data, priority, source in events:
            event = Event(
                name=event_type,
                data=data,
                priority=priority,
                timestamp=datetime.now(),
                source=source
            )
            event_groups[event_type].append(event)
            self.event_history.append(event)
        
        # Process each event type group
        for event_type, event_list in event_groups.items():
            if event_type in self.subscribers:
                for callback in self.subscribers[event_type]:
                    try:
                        # Call callback with batch of events
                        if hasattr(callback, '__name__') and 'batch' in callback.__name__.lower():
                            callback(event_list)
                        else:
                            # Call individually for non-batch callbacks
                            for event in event_list:
                                callback(event.data)
                    except Exception as e:
                        logger.error(f"Error executing batch callback for event '{event_type}': {e}", exc_info=True)
        
        # Update metrics
        batch_latency = (time.perf_counter() - start_time) * 1000
        events_count = len(events)
        self.metrics['total_events'] += events_count
        avg_latency = batch_latency / events_count
        self.metrics['avg_latency'] = (self.metrics['avg_latency'] * (self.metrics['total_events'] - events_count) + avg_latency) / self.metrics['total_events']
        self.metrics['max_latency'] = max(self.metrics['max_latency'], avg_latency)

    def _start_batch_processing(self):
        """Start the batch processing loop."""
        if not hasattr(self, '_batch_running') or not self._batch_running:
            self._batch_running = True
            
            async def process_batches():
                while self._batch_running:
                    try:
                        # Wait for batch to accumulate or timeout
                        start_time = time.perf_counter()
                        
                        # Wait for batch size or timeout
                        while len(self.batch_queue) < self.batch_size:
                            if (time.perf_counter() - start_time) > self.batch_timeout:
                                break
                            await asyncio.sleep(0.001)
                        
                        # Process accumulated batch
                        if self.batch_queue:
                            batch = list(self.batch_queue)
                            self.batch_queue.clear()
                            self.publish_batch(batch)
                            
                    except Exception as e:
                        logger.error(f"Batch processing error: {e}", exc_info=True)
                    finally:
                        await asyncio.sleep(0.001)  # Small delay to prevent CPU overload
            
            # Start the batch task
            try:
                # Check if we're in an async context
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        self.batch_task = asyncio.create_task(process_batches())
                    else:
                        # Create a new task that will start when the loop runs
                        self.batch_task = asyncio.ensure_future(process_batches())
                except RuntimeError:
                    # No running loop, will start when loop is created
                    self.batch_task = asyncio.ensure_future(process_batches())
                
                logger.info("Batch event processing started")
            except Exception as e:
                logger.error(f"Failed to start batch processing: {e}")
                self._batch_running = False

    def _start_async_processing(self):
        """Start the async event processing loop."""
        if not self.running:
            self.running = True
            self._start_batch_processing()  # Also start batch processing
            
            async def process_events():
                while self.running:
                    try:
                        # Get event with priority
                        priority, event = await self.async_event_queue.get()
                        event_type = event.name
                        
                        if event_type in self.async_subscribers:
                            for callback in self.async_subscribers[event_type]:
                                try:
                                    await callback(event.data)
                                except Exception as e:
                                    logger.error(f"Error executing async callback for event '{event_type}': {e}", exc_info=True)
                    except Exception as e:
                        logger.error(f"Async event processing error: {e}", exc_info=True)
                    finally:
                        self.async_event_queue.task_done()
            
            # Start the async task
            try:
                # Check if we're in an async context
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        self.async_task = asyncio.create_task(process_events())
                    else:
                        # Create a new task that will start when the loop runs
                        self.async_task = asyncio.ensure_future(process_events())
                except RuntimeError:
                    # No running loop, will start when loop is created
                    self.async_task = asyncio.ensure_future(process_events())
                
                logger.info("Async event processing started")
            except Exception as e:
                logger.error(f"Failed to start async processing: {e}")
                self.running = False

    def stop_async_processing(self):
        """Stop the async event processing loop."""
        self.running = False
        self._batch_running = False
        if self.async_task:
            self.async_task.cancel()
        if self.batch_task:
            self.batch_task.cancel()
        logger.info("Async and batch event processing stopped")

    @lru_cache(maxsize=1000)
    def _compile_pattern(self, pattern: str) -> re.Pattern:
        """Compile regex pattern for efficient matching."""
        # Convert simple wildcard patterns to regex
        regex_pattern = pattern.replace("*.", ".*").replace("*", ".*")
        return re.compile(f"^{regex_pattern}$")

    def _pattern_matches(self, event_pattern: str, sub_pattern: str) -> bool:
        """Optimized pattern matching using compiled regex."""
        if sub_pattern not in self.pattern_cache:
            self.pattern_cache[sub_pattern] = self._compile_pattern(sub_pattern)
        
        return bool(self.pattern_cache[sub_pattern].match(event_pattern))

    def get_history(self, event_name: Optional[str] = None, limit: int = 100) -> List[Event]:
        """
        Retrieve past events from history
        
        Args:
            event_name: Optional filter for specific event type
            limit: Maximum number of events to return
            
        Returns:
            List of Event objects
        """
        if event_name:
            return [event for event in self.event_history if event.name == event_name][-limit:]
        else:
            return list(self.event_history)[-limit:]

    def get_metrics(self) -> Dict[str, Any]:
        """Get event bus metrics"""
        return {
            "total_events": self.metrics['total_events'],
            "avg_latency_ms": self.metrics['avg_latency'],
            "max_latency_ms": self.metrics['max_latency'],
            "subscriber_count": len(self.subscribers),
            "async_subscriber_count": len(self.async_subscribers),
            "async_queue_size": self.async_event_queue.qsize() if hasattr(self.async_event_queue, 'qsize') else 0,
            "batch_queue_size": len(self.batch_queue)
        }

    def clear_history(self):
        """Clear the event history"""
        self.event_history.clear()
        logger.info("Event history cleared")

    def optimize_for_performance(self):
        """Apply performance optimizations"""
        # Pre-compile common patterns
        common_patterns = ["graph.*", "memory.*", "agent.*", "system.*"]
        for pattern in common_patterns:
            self._compile_pattern(pattern)
        
        # Adjust batch settings for optimal performance
        self.batch_size = 20
        self.batch_timeout = 0.005  # 5ms
        
        logger.info("Performance optimizations applied")


# Global instance for easy import and use across the application
optimized_bus = OptimizedEventBus()

# Alias for backward compatibility
bus = optimized_bus