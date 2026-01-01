#!/usr/bin/env python3
"""
ARCHER GUI Event Integration System

Handles real-time event routing from backend services to GUI widgets.
Subscribes to 26 events from DEV01-04 modules and updates GUI in real-time.

Performance Targets:
- Event-to-GUI latency: <100ms
- GUI refresh rate: 60fps
- Test coverage: 80%+
"""

import asyncio
import logging
import time
from typing import Dict, Any, Callable, Optional, List
from PyQt6.QtCore import QObject, pyqtSignal, QTimer, Qt
from PyQt6.QtWidgets import QApplication

# Configure logging
logger = logging.getLogger(__name__)


class EventIntegration(QObject):
    """
    Main event integration system for ARCHER GUI.
    
    Handles 26 events from 4 backend modules:
    - graph.* (7 events from DEV01)
    - llm.* (3 events from DEV02)  
    - voice.*, webit.*, conversation.* (8 events from DEV03)
    - service.* (8 events from DEV04)
    """
    
    # Event signals for thread-safe GUI updates
    graph_state_changed = pyqtSignal(dict)
    llm_response_received = pyqtSignal(dict)
    voice_state_changed = pyqtSignal(dict)
    service_status_updated = pyqtSignal(dict)
    orb_state_changed = pyqtSignal(str)
    memory_updated = pyqtSignal(dict)
    comparison_result = pyqtSignal(dict)
    
    def __init__(self, event_bus=None):
        """Initialize event integration system."""
        super().__init__()
        self.event_bus = event_bus
        self.event_handlers = {}
        self.performance_metrics = {
            'total_events': 0,
            'avg_latency': 0,
            'max_latency': 0,
            'min_latency': float('inf')
        }
        self.last_event_time = 0
        
        # Initialize event tracking
        self._initialize_event_tracking()
        
        # Set up performance monitoring
        self._setup_performance_monitoring()
    
    def _initialize_event_tracking(self):
        """Set up tracking for all 26 events."""
        self.event_handlers = {
            # DEV01 - Graph Events (7 events)
            'graph.initialized': self._handle_graph_initialized,
            'graph.node_added': self._handle_graph_node_added,
            'graph.node_removed': self._handle_graph_node_removed,
            'graph.connection_created': self._handle_graph_connection_created,
            'graph.connection_removed': self._handle_graph_connection_removed,
            'graph.state_changed': self._handle_graph_state_changed,
            'graph.error': self._handle_graph_error,
            
            # DEV02 - LLM Events (3 events)
            'llm.response_started': self._handle_llm_response_started,
            'llm.response_completed': self._handle_llm_response_completed,
            'llm.error': self._handle_llm_error,
            
            # DEV03 - Voice/Webit/Conversation Events (8 events)
            'voice.listening_started': self._handle_voice_listening_started,
            'voice.listening_stopped': self._handle_voice_listening_stopped,
            'voice.transcription_complete': self._handle_voice_transcription_complete,
            'voice.tts_started': self._handle_voice_tts_started,
            'voice.tts_completed': self._handle_voice_tts_completed,
            'webit.activated': self._handle_webit_activated,
            'webit.deactivated': self._handle_webit_deactivated,
            'conversation.new': self._handle_conversation_new,
            
            # DEV04 - Service Events (8 events)
            'service.query_started': self._handle_service_query_started,
            'service.first_response': self._handle_service_first_response,
            'service.all_responses': self._handle_service_all_responses,
            'service.comparison_complete': self._handle_service_comparison_complete,
            'service.error': self._handle_service_error,
            'service.health_update': self._handle_service_health_update,
            'service.rate_limit': self._handle_service_rate_limit,
            'service.cost_update': self._handle_service_cost_update
        }
    
    def _setup_performance_monitoring(self):
        """Set up performance monitoring timer."""
        self.perf_timer = QTimer()
        self.perf_timer.setInterval(5000)  # 5 seconds
        self.perf_timer.timeout.connect(self._log_performance_metrics)
        self.perf_timer.start()
    
    def _log_performance_metrics(self):
        """Log performance metrics periodically."""
        if self.performance_metrics['total_events'] > 0:
            avg_latency = self.performance_metrics['avg_latency'] / self.performance_metrics['total_events']
            logger.info(f"Event Performance - Total: {self.performance_metrics['total_events']}, "
                       f"Avg Latency: {avg_latency:.2f}ms, "
                       f"Max: {self.performance_metrics['max_latency']:.2f}ms, "
                       f"Min: {self.performance_metrics['min_latency']:.2f}ms")
    
    def subscribe_to_events(self):
        """Subscribe to all events on the event bus."""
        if not self.event_bus:
            logger.warning("No event bus provided - cannot subscribe to events")
            return False
            
        try:
            # Subscribe to all 26 events
            for event_name, handler in self.event_handlers.items():
                self.event_bus.subscribe_async(event_name, handler)
                logger.info(f"Subscribed to event: {event_name}")
            
            logger.info(f"Successfully subscribed to {len(self.event_handlers)} events")
            return True
            
        except Exception as e:
            logger.error(f"Failed to subscribe to events: {e}")
            return False
    
    def unsubscribe_from_events(self):
        """Unsubscribe from all events."""
        if not self.event_bus:
            return
            
        try:
            for event_name in self.event_handlers.keys():
                self.event_bus.unsubscribe(event_name)
            logger.info("Unsubscribed from all events")
        except Exception as e:
            logger.error(f"Failed to unsubscribe from events: {e}")
    
    def _track_event_performance(self, event_name: str, start_time: float):
        """Track performance metrics for an event."""
        latency = (time.time() - start_time) * 1000  # Convert to ms
        
        self.performance_metrics['total_events'] += 1
        self.performance_metrics['avg_latency'] += latency
        
        if latency > self.performance_metrics['max_latency']:
            self.performance_metrics['max_latency'] = latency
            
        if latency < self.performance_metrics['min_latency']:
            self.performance_metrics['min_latency'] = latency
    
    # ========================================================================
    # DEV01 - Graph Event Handlers
    # ========================================================================
    
    async def _handle_graph_initialized(self, data: Dict[str, Any]):
        """Handle graph initialization event."""
        start_time = time.time()
        
        try:
            logger.debug(f"Graph initialized: {data.get('nodes', 0)} nodes, {data.get('connections', 0)} connections")
            
            # Emit signal for GUI update
            self.graph_state_changed.emit({
                'status': 'initialized',
                'nodes': data.get('nodes', 0),
                'connections': data.get('connections', 0),
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.initialized: {e}")
        
        finally:
            self._track_event_performance('graph.initialized', start_time)
    
    async def _handle_graph_node_added(self, data: Dict[str, Any]):
        """Handle graph node added event."""
        start_time = time.time()
        
        try:
            node_id = data.get('node_id', 'unknown')
            node_type = data.get('node_type', 'unknown')
            
            logger.debug(f"Graph node added: {node_id} ({node_type})")
            
            self.graph_state_changed.emit({
                'status': 'node_added',
                'node_id': node_id,
                'node_type': node_type,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.node_added: {e}")
        
        finally:
            self._track_event_performance('graph.node_added', start_time)
    
    async def _handle_graph_node_removed(self, data: Dict[str, Any]):
        """Handle graph node removed event."""
        start_time = time.time()
        
        try:
            node_id = data.get('node_id', 'unknown')
            
            logger.debug(f"Graph node removed: {node_id}")
            
            self.graph_state_changed.emit({
                'status': 'node_removed',
                'node_id': node_id,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.node_removed: {e}")
        
        finally:
            self._track_event_performance('graph.node_removed', start_time)
    
    async def _handle_graph_connection_created(self, data: Dict[str, Any]):
        """Handle graph connection created event."""
        start_time = time.time()
        
        try:
            source = data.get('source', 'unknown')
            target = data.get('target', 'unknown')
            connection_type = data.get('type', 'unknown')
            
            logger.debug(f"Graph connection created: {source} -> {target} ({connection_type})")
            
            self.graph_state_changed.emit({
                'status': 'connection_created',
                'source': source,
                'target': target,
                'type': connection_type,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.connection_created: {e}")
        
        finally:
            self._track_event_performance('graph.connection_created', start_time)
    
    async def _handle_graph_connection_removed(self, data: Dict[str, Any]):
        """Handle graph connection removed event."""
        start_time = time.time()
        
        try:
            source = data.get('source', 'unknown')
            target = data.get('target', 'unknown')
            
            logger.debug(f"Graph connection removed: {source} -> {target}")
            
            self.graph_state_changed.emit({
                'status': 'connection_removed',
                'source': source,
                'target': target,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.connection_removed: {e}")
        
        finally:
            self._track_event_performance('graph.connection_removed', start_time)
    
    async def _handle_graph_state_changed(self, data: Dict[str, Any]):
        """Handle graph state changed event."""
        start_time = time.time()
        
        try:
            state = data.get('state', 'unknown')
            
            logger.debug(f"Graph state changed: {state}")
            
            self.graph_state_changed.emit({
                'status': 'state_changed',
                'state': state,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.state_changed: {e}")
        
        finally:
            self._track_event_performance('graph.state_changed', start_time)
    
    async def _handle_graph_error(self, data: Dict[str, Any]):
        """Handle graph error event."""
        start_time = time.time()
        
        try:
            error = data.get('error', 'unknown error')
            
            logger.error(f"Graph error: {error}")
            
            self.graph_state_changed.emit({
                'status': 'error',
                'error': error,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling graph.error: {e}")
        
        finally:
            self._track_event_performance('graph.error', start_time)
    
    # ========================================================================
    # DEV02 - LLM Event Handlers
    # ========================================================================
    
    async def _handle_llm_response_started(self, data: Dict[str, Any]):
        """Handle LLM response started event."""
        start_time = time.time()
        
        try:
            llm_type = data.get('llm_type', 'unknown')
            prompt = data.get('prompt', '')[:50] + '...' if len(data.get('prompt', '')) > 50 else data.get('prompt', '')
            
            logger.debug(f"LLM response started: {llm_type}")
            
            self.llm_response_received.emit({
                'status': 'started',
                'llm_type': llm_type,
                'prompt': prompt,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('thinking')
            
        except Exception as e:
            logger.error(f"Error handling llm.response_started: {e}")
        
        finally:
            self._track_event_performance('llm.response_started', start_time)
    
    async def _handle_llm_response_completed(self, data: Dict[str, Any]):
        """Handle LLM response completed event."""
        start_time = time.time()
        
        try:
            llm_type = data.get('llm_type', 'unknown')
            response = data.get('response', '')[:100] + '...' if len(data.get('response', '')) > 100 else data.get('response', '')
            latency = data.get('latency', 0)
            
            logger.debug(f"LLM response completed: {llm_type} ({latency:.2f}s)")
            
            self.llm_response_received.emit({
                'status': 'completed',
                'llm_type': llm_type,
                'response': response,
                'latency': latency,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('speaking')
            
        except Exception as e:
            logger.error(f"Error handling llm.response_completed: {e}")
        
        finally:
            self._track_event_performance('llm.response_completed', start_time)
    
    async def _handle_llm_error(self, data: Dict[str, Any]):
        """Handle LLM error event."""
        start_time = time.time()
        
        try:
            llm_type = data.get('llm_type', 'unknown')
            error = data.get('error', 'unknown error')
            
            logger.error(f"LLM error: {llm_type} - {error}")
            
            self.llm_response_received.emit({
                'status': 'error',
                'llm_type': llm_type,
                'error': error,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('error')
            
        except Exception as e:
            logger.error(f"Error handling llm.error: {e}")
        
        finally:
            self._track_event_performance('llm.error', start_time)
    
    # ========================================================================
    # DEV03 - Voice/Webit/Conversation Event Handlers
    # ========================================================================
    
    async def _handle_voice_listening_started(self, data: Dict[str, Any]):
        """Handle voice listening started event."""
        start_time = time.time()
        
        try:
            logger.debug("Voice listening started")
            
            self.voice_state_changed.emit({
                'status': 'listening',
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('listening')
            
        except Exception as e:
            logger.error(f"Error handling voice.listening_started: {e}")
        
        finally:
            self._track_event_performance('voice.listening_started', start_time)
    
    async def _handle_voice_listening_stopped(self, data: Dict[str, Any]):
        """Handle voice listening stopped event."""
        start_time = time.time()
        
        try:
            duration = data.get('duration', 0)
            
            logger.debug(f"Voice listening stopped (duration: {duration:.2f}s)")
            
            self.voice_state_changed.emit({
                'status': 'listening_stopped',
                'duration': duration,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('processing')
            
        except Exception as e:
            logger.error(f"Error handling voice.listening_stopped: {e}")
        
        finally:
            self._track_event_performance('voice.listening_stopped', start_time)
    
    async def _handle_voice_transcription_complete(self, data: Dict[str, Any]):
        """Handle voice transcription complete event."""
        start_time = time.time()
        
        try:
            transcription = data.get('transcription', '')
            confidence = data.get('confidence', 0)
            
            logger.debug(f"Voice transcription complete: {transcription[:50]}... (confidence: {confidence:.2f})")
            
            self.voice_state_changed.emit({
                'status': 'transcription_complete',
                'transcription': transcription,
                'confidence': confidence,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling voice.transcription_complete: {e}")
        
        finally:
            self._track_event_performance('voice.transcription_complete', start_time)
    
    async def _handle_voice_tts_started(self, data: Dict[str, Any]):
        """Handle voice TTS started event."""
        start_time = time.time()
        
        try:
            text = data.get('text', '')[:50] + '...' if len(data.get('text', '')) > 50 else data.get('text', '')
            
            logger.debug(f"TTS started: {text}")
            
            self.voice_state_changed.emit({
                'status': 'tts_started',
                'text': text,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('speaking')
            
        except Exception as e:
            logger.error(f"Error handling voice.tts_started: {e}")
        
        finally:
            self._track_event_performance('voice.tts_started', start_time)
    
    async def _handle_voice_tts_completed(self, data: Dict[str, Any]):
        """Handle voice TTS completed event."""
        start_time = time.time()
        
        try:
            duration = data.get('duration', 0)
            
            logger.debug(f"TTS completed (duration: {duration:.2f}s)")
            
            self.voice_state_changed.emit({
                'status': 'tts_completed',
                'duration': duration,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('idle')
            
        except Exception as e:
            logger.error(f"Error handling voice.tts_completed: {e}")
        
        finally:
            self._track_event_performance('voice.tts_completed', start_time)
    
    async def _handle_webit_activated(self, data: Dict[str, Any]):
        """Handle webit activated event."""
        start_time = time.time()
        
        try:
            services = data.get('services', [])
            
            logger.debug(f"Webit activated - services: {services}")
            
            self.voice_state_changed.emit({
                'status': 'webit_activated',
                'services': services,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling webit.activated: {e}")
        
        finally:
            self._track_event_performance('webit.activated', start_time)
    
    async def _handle_webit_deactivated(self, data: Dict[str, Any]):
        """Handle webit deactivated event."""
        start_time = time.time()
        
        try:
            logger.debug("Webit deactivated")
            
            self.voice_state_changed.emit({
                'status': 'webit_deactivated',
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling webit.deactivated: {e}")
        
        finally:
            self._track_event_performance('webit.deactivated', start_time)
    
    async def _handle_conversation_new(self, data: Dict[str, Any]):
        """Handle conversation new event."""
        start_time = time.time()
        
        try:
            conversation_id = data.get('conversation_id', 'unknown')
            
            logger.debug(f"New conversation: {conversation_id}")
            
            self.voice_state_changed.emit({
                'status': 'conversation_new',
                'conversation_id': conversation_id,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling conversation.new: {e}")
        
        finally:
            self._track_event_performance('conversation.new', start_time)
    
    # ========================================================================
    # DEV04 - Service Event Handlers
    # ========================================================================
    
    async def _handle_service_query_started(self, data: Dict[str, Any]):
        """Handle service query started event."""
        start_time = time.time()
        
        try:
            query = data.get('query', '')[:50] + '...' if len(data.get('query', '')) > 50 else data.get('query', '')
            services = data.get('services', [])
            
            logger.debug(f"Service query started: {query} (services: {services})")
            
            self.service_status_updated.emit({
                'status': 'query_started',
                'query': query,
                'services': services,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('thinking')
            
        except Exception as e:
            logger.error(f"Error handling service.query_started: {e}")
        
        finally:
            self._track_event_performance('service.query_started', start_time)
    
    async def _handle_service_first_response(self, data: Dict[str, Any]):
        """Handle service first response event."""
        start_time = time.time()
        
        try:
            service = data.get('service', 'unknown')
            latency = data.get('latency', 0)
            has_code = data.get('has_code', False)
            
            logger.debug(f"First response from {service} ({latency:.2f}s, has_code: {has_code})")
            
            self.service_status_updated.emit({
                'status': 'first_response',
                'service': service,
                'latency': latency,
                'has_code': has_code,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling service.first_response: {e}")
        
        finally:
            self._track_event_performance('service.first_response', start_time)
    
    async def _handle_service_all_responses(self, data: Dict[str, Any]):
        """Handle service all responses event."""
        start_time = time.time()
        
        try:
            services_queried = data.get('services_queried', 0)
            services_succeeded = data.get('services_succeeded', 0)
            total_cost = data.get('total_cost', 0)
            
            logger.debug(f"All responses received: {services_succeeded}/{services_queried} succeeded (cost: ${total_cost:.4f})")
            
            self.service_status_updated.emit({
                'status': 'all_responses',
                'services_queried': services_queried,
                'services_succeeded': services_succeeded,
                'total_cost': total_cost,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling service.all_responses: {e}")
        
        finally:
            self._track_event_performance('service.all_responses', start_time)
    
    async def _handle_service_comparison_complete(self, data: Dict[str, Any]):
        """Handle service comparison complete event."""
        start_time = time.time()
        
        try:
            has_contradictions = data.get('has_contradictions', False)
            similarity_score = data.get('similarity_score', 0)
            
            logger.debug(f"Comparison complete: contradictions={has_contradictions}, similarity={similarity_score:.2f}")
            
            self.service_status_updated.emit({
                'status': 'comparison_complete',
                'has_contradictions': has_contradictions,
                'similarity_score': similarity_score,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update comparison result for visualization
            self.comparison_result.emit({
                'has_contradictions': has_contradictions,
                'similarity_score': similarity_score
            })
            
        except Exception as e:
            logger.error(f"Error handling service.comparison_complete: {e}")
        
        finally:
            self._track_event_performance('service.comparison_complete', start_time)
    
    async def _handle_service_error(self, data: Dict[str, Any]):
        """Handle service error event."""
        start_time = time.time()
        
        try:
            service = data.get('service', 'unknown')
            error = data.get('error', 'unknown error')
            
            logger.error(f"Service error: {service} - {error}")
            
            self.service_status_updated.emit({
                'status': 'error',
                'service': service,
                'error': error,
                'timestamp': data.get('timestamp', time.time())
            })
            
            # Update orb state
            self.orb_state_changed.emit('error')
            
        except Exception as e:
            logger.error(f"Error handling service.error: {e}")
        
        finally:
            self._track_event_performance('service.error', start_time)
    
    async def _handle_service_health_update(self, data: Dict[str, Any]):
        """Handle service health update event."""
        start_time = time.time()
        
        try:
            service = data.get('service', 'unknown')
            health_status = data.get('health_status', 'unknown')
            
            logger.debug(f"Service health update: {service} - {health_status}")
            
            self.service_status_updated.emit({
                'status': 'health_update',
                'service': service,
                'health_status': health_status,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling service.health_update: {e}")
        
        finally:
            self._track_event_performance('service.health_update', start_time)
    
    async def _handle_service_rate_limit(self, data: Dict[str, Any]):
        """Handle service rate limit event."""
        start_time = time.time()
        
        try:
            service = data.get('service', 'unknown')
            retry_after = data.get('retry_after', 0)
            
            logger.warning(f"Service rate limited: {service} (retry after {retry_after}s)")
            
            self.service_status_updated.emit({
                'status': 'rate_limit',
                'service': service,
                'retry_after': retry_after,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling service.rate_limit: {e}")
        
        finally:
            self._track_event_performance('service.rate_limit', start_time)
    
    async def _handle_service_cost_update(self, data: Dict[str, Any]):
        """Handle service cost update event."""
        start_time = time.time()
        
        try:
            service = data.get('service', 'unknown')
            cost = data.get('cost', 0)
            total_cost = data.get('total_cost', 0)
            
            logger.debug(f"Service cost update: {service} - ${cost:.6f} (total: ${total_cost:.6f})")
            
            self.service_status_updated.emit({
                'status': 'cost_update',
                'service': service,
                'cost': cost,
                'total_cost': total_cost,
                'timestamp': data.get('timestamp', time.time())
            })
            
        except Exception as e:
            logger.error(f"Error handling service.cost_update: {e}")
        
        finally:
            self._track_event_performance('service.cost_update', start_time)
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics."""
        return self.performance_metrics.copy()
    
    def reset_performance_metrics(self):
        """Reset performance metrics."""
        self.performance_metrics = {
            'total_events': 0,
            'avg_latency': 0,
            'max_latency': 0,
            'min_latency': float('inf')
        }


class EventIntegrationManager:
    """
    Singleton manager for event integration system.
    """
    
    _instance = None
    
    def __new__(cls, event_bus=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize(event_bus)
        return cls._instance
    
    def _initialize(self, event_bus=None):
        self.event_integration = EventIntegration(event_bus)
        self.event_bus = event_bus
    
    def get_event_integration(self) -> EventIntegration:
        """Get the event integration instance."""
        return self.event_integration
    
    def subscribe_to_events(self) -> bool:
        """Subscribe to all events."""
        return self.event_integration.subscribe_to_events()
    
    def unsubscribe_from_events(self):
        """Unsubscribe from all events."""
        self.event_integration.unsubscribe_from_events()
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        return self.event_integration.get_performance_metrics()
    
    def reset_performance_metrics(self):
        """Reset performance metrics."""
        self.event_integration.reset_performance_metrics()


# Global instance for easy access
EventManager = EventIntegrationManager()


def initialize_event_system(event_bus=None) -> EventIntegration:
    """
    Initialize the event integration system.
    
    Args:
        event_bus: Event bus instance to subscribe to
        
    Returns:
        EventIntegration instance
    """
    manager = EventIntegrationManager(event_bus)
    
    # Subscribe to all events
    success = manager.subscribe_to_events()
    
    if success:
        logger.info("Event integration system initialized successfully")
        logger.info(f"Subscribed to {len(manager.get_event_integration().event_handlers)} events")
    else:
        logger.error("Failed to initialize event integration system")
    
    return manager.get_event_integration()


if __name__ == "__main__":
    # Test the event integration system
    from unittest.mock import MagicMock
    
    # Create mock event bus
    mock_bus = MagicMock()
    
    # Initialize event system
    event_system = initialize_event_system(mock_bus)
    
    # Test event handling
    test_data = {
        'query': 'Test query',
        'services': ['claude', 'chatgpt'],
        'timestamp': time.time()
    }
    
    # Simulate event
    asyncio.run(event_system._handle_service_query_started(test_data))
    
    print("Event integration test completed successfully!")