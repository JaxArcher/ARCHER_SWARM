from collections import defaultdict, deque
from typing import Callable, Any, DefaultDict, List, Dict, Optional
from datetime import datetime
from enum import IntEnum
import logging
import asyncio
import threading
from dataclasses import dataclass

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


class EventBus:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(EventBus, cls).__new__(cls)
                    cls._instance.subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)
                    cls._instance.async_subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)
                    cls._instance.event_history: deque = deque(maxlen=1000)
                    cls._instance.async_event_queue = asyncio.Queue()
                    cls._instance.running = False
                    cls._instance.async_task = None
                    logger.info("Enhanced EventBus singleton instance created.")
        return cls._instance

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe a callback function to a specific event type."""
        self.subscribers[event_type].append(callback)
        logger.info(f"Callback {callback.__name__} subscribed to event '{event_type}'")

    def subscribe_async(self, event_type: str, callback: Callable):
        """Subscribe an async callback function to a specific event type."""
        self.async_subscribers[event_type].append(callback)
        logger.info(f"Async callback {callback.__name__} subscribed to event '{event_type}'")
        
        # Start async processing if not already running
        if not self.running:
            self._start_async_processing()

    def publish(self, event_type: str, data: Dict[str, Any], priority: EventPriority = EventPriority.NORMAL, source: Optional[str] = None):
        """Publish an event, calling all subscribed callbacks."""
        event = Event(
            name=event_type,
            data=data,
            priority=priority,
            timestamp=datetime.now(),
            source=source
        )
        
        # Add to history
        self.event_history.append(event)
        
        logger.info(f"Publishing event '{event_type}' with priority {priority.name}")
        
        # Execute synchronous callbacks
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                try:
                    callback(event.data)
                except Exception as e:
                    logger.error(f"Error executing callback for event '{event_type}': {e}", exc_info=True)

    async def publish_async(self, event_type: str, data: Dict[str, Any], priority: EventPriority = EventPriority.NORMAL, source: Optional[str] = None):
        """Publish an event asynchronously."""
        event = Event(
            name=event_type,
            data=data,
            priority=priority,
            timestamp=datetime.now(),
            source=source
        )
        
        # Add to history
        self.event_history.append(event)
        
        # Add to async queue
        await self.async_event_queue.put((event_type, event))
        logger.debug(f"Async event '{event_type}' queued with priority {priority.name}")

    def _start_async_processing(self):
        """Start the async event processing loop."""
        if not self.running:
            self.running = True
            
            async def process_events():
                while self.running:
                    try:
                        event_type, event = await self.async_event_queue.get()
                        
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
            self.async_task = asyncio.create_task(process_events())
            logger.info("Async event processing started")

    def stop_async_processing(self):
        """Stop the async event processing loop."""
        self.running = False
        if self.async_task:
            self.async_task.cancel()
        logger.info("Async event processing stopped")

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
            "total_events": len(self.event_history),
            "subscriber_count": len(self.subscribers),
            "async_subscriber_count": len(self.async_subscribers),
            "async_queue_size": self.async_event_queue.qsize() if hasattr(self.async_event_queue, 'qsize') else 0
        }

    def clear_history(self):
        """Clear the event history"""
        self.event_history.clear()
        logger.info("Event history cleared")


# Global instance for easy import and use across the application
bus = EventBus()