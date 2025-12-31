"""
Pattern Recognition Engine for Proactive Intelligence System - Module 01

This module implements pattern detection algorithms for behavioral analysis.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import json

from .database_schema import ProactiveIntelligenceDB

logger = logging.getLogger(__name__)


class PatternRecognizer:
    """
    Pattern recognition engine that detects behavioral patterns based on events.
    
    Uses rule-based detection with temporal, frequency, and sequential analysis.
    """
    
    def __init__(self, db: ProactiveIntelligenceDB):
        """
        Initialize the pattern recognizer.
        
        Args:
            db: Proactive Intelligence Database instance
        """
        self.db = db
        self.detection_rules = self._load_detection_rules()
        
        logger.info(f"PatternRecognizer initialized with {len(self.detection_rules)} detection rules")
    
    def _load_detection_rules(self) -> List[Dict[str, Any]]:
        """Load detection rules from database."""
        return self.db.get_detection_rules()
    
    def process_behavioral_events(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Process recent behavioral events to detect patterns.
        
        Args:
            user_id: User identifier
            limit: Maximum number of recent events to process
            
        Returns:
            List of detected patterns with details
        """
        # Get recent unprocessed events
        events = self.db.get_behavioral_events(
            user_id=user_id,
            limit=limit
        )
        
        if not events:
            logger.debug(f"No behavioral events found for user {user_id}")
            return []
        
        logger.info(f"Processing {len(events)} behavioral events for pattern detection")
        
        detected_patterns = []
        
        # Process each detection rule
        for rule in self.detection_rules:
            try:
                patterns = self._apply_detection_rule(rule, events, user_id)
                detected_patterns.extend(patterns)
                
                # Mark processed events
                for event in events:
                    if not event.get('processed', False):
                        self.db.mark_event_processed(event['event_id'])
                        
            except Exception as e:
                logger.error(f"Error applying rule {rule['rule_name']}: {e}")
        
        logger.info(f"Detected {len(detected_patterns)} patterns from {len(events)} events")
        return detected_patterns
    
    def _apply_detection_rule(self, rule: Dict[str, Any], events: List[Dict[str, Any]], 
                             user_id: str) -> List[Dict[str, Any]]:
        """
        Apply a specific detection rule to events.
        
        Args:
            rule: Detection rule to apply
            events: List of behavioral events
            user_id: User identifier
            
        Returns:
            List of detected patterns
        """
        rule_type = rule['rule_type']
        conditions = rule['conditions']
        
        logger.debug(f"Applying rule: {rule['rule_name']} (type: {rule_type})")
        
        if rule_type == 'temporal':
            return self._detect_temporal_pattern(rule, conditions, events, user_id)
        elif rule_type == 'event_based':
            return self._detect_event_based_pattern(rule, conditions, events, user_id)
        elif rule_type == 'frequency':
            return self._detect_frequency_pattern(rule, conditions, events, user_id)
        elif rule_type == 'sequential':
            return self._detect_sequential_pattern(rule, conditions, events, user_id)
        else:
            logger.warning(f"Unknown rule type: {rule_type}")
            return []
    
    def _detect_temporal_pattern(self, rule: Dict[str, Any], conditions: Dict[str, Any],
                                events: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
        """
        Detect temporal patterns (duration-based).
        
        Args:
            rule: Detection rule
            conditions: Rule conditions
            events: Behavioral events
            user_id: User identifier
            
        Returns:
            List of detected patterns
        """
        event_type = conditions['event_type']
        min_duration = timedelta(minutes=conditions['min_duration_minutes'])
        max_interruption = timedelta(minutes=conditions.get('max_interruption_minutes', 15))
        
        # Filter events by type
        relevant_events = [e for e in events if e['event_type'] == event_type]
        
        if len(relevant_events) < 2:
            return []
        
        # Sort by timestamp
        relevant_events.sort(key=lambda x: x['timestamp'])
        
        detected_patterns = []
        
        # Check for continuous duration patterns
        current_start = None
        current_duration = timedelta()
        
        for i, event in enumerate(relevant_events):
            event_time = datetime.fromisoformat(event['timestamp'])
            
            if current_start is None:
                current_start = event_time
                current_duration = timedelta()
            else:
                # Check if this event continues the pattern
                time_since_start = event_time - current_start
                
                if time_since_start <= max_interruption:
                    # Still within the same pattern
                    current_duration = time_since_start
                else:
                    # Pattern broken, check if previous pattern was long enough
                    if current_duration >= min_duration:
                        pattern = self._create_pattern_from_rule(
                            rule, user_id, 
                            context={
                                'duration_minutes': current_duration.total_seconds() / 60,
                                'event_count': i,
                                'start_time': current_start.isoformat(),
                                'end_time': (current_start + current_duration).isoformat()
                            }
                        )
                        detected_patterns.append(pattern)
                    
                    # Start new pattern
                    current_start = event_time
                    current_duration = timedelta()
        
        # Check final pattern
        if current_start and current_duration >= min_duration:
            pattern = self._create_pattern_from_rule(
                rule, user_id,
                context={
                    'duration_minutes': current_duration.total_seconds() / 60,
                    'event_count': len(relevant_events),
                    'start_time': current_start.isoformat(),
                    'end_time': (current_start + current_duration).isoformat()
                }
            )
            detected_patterns.append(pattern)
        
        return detected_patterns
    
    def _detect_event_based_pattern(self, rule: Dict[str, Any], conditions: Dict[str, Any],
                                   events: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
        """
        Detect event-based patterns (count within time window).
        
        Args:
            rule: Detection rule
            conditions: Rule conditions
            events: Behavioral events
            user_id: User identifier
            
        Returns:
            List of detected patterns
        """
        event_type = conditions['event_type']
        min_occurrences = conditions['min_occurrences']
        time_window = timedelta(minutes=conditions['time_window_minutes'])
        
        # Filter events by type
        relevant_events = [e for e in events if e['event_type'] == event_type]
        
        if len(relevant_events) < min_occurrences:
            return []
        
        # Sort by timestamp
        relevant_events.sort(key=lambda x: x['timestamp'])
        
        detected_patterns = []
        
        # Use sliding window approach
        window_start = 0
        
        for window_end in range(len(relevant_events)):
            current_event_time = datetime.fromisoformat(relevant_events[window_end]['timestamp'])
            start_event_time = datetime.fromisoformat(relevant_events[window_start]['timestamp'])
            
            # Move window start forward until within time window
            while (current_event_time - start_event_time) > time_window and window_start < window_end:
                window_start += 1
                start_event_time = datetime.fromisoformat(relevant_events[window_start]['timestamp'])
            
            # Check if we have enough events in current window
            window_size = window_end - window_start + 1
            if window_size >= min_occurrences:
                pattern = self._create_pattern_from_rule(
                    rule, user_id,
                    context={
                        'event_count': window_size,
                        'time_window_minutes': time_window.total_seconds() / 60,
                        'start_time': start_event_time.isoformat(),
                        'end_time': current_event_time.isoformat()
                    }
                )
                detected_patterns.append(pattern)
                
                # Move window start to avoid duplicate patterns
                window_start += 1
        
        return detected_patterns
    
    def _detect_frequency_pattern(self, rule: Dict[str, Any], conditions: Dict[str, Any],
                                 events: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
        """
        Detect frequency-based patterns.
        
        Args:
            rule: Detection rule
            conditions: Rule conditions
            events: Behavioral events
            user_id: User identifier
            
        Returns:
            List of detected patterns
        """
        event_type = conditions['event_type']
        min_occurrences = conditions['min_occurrences']
        time_window = timedelta(hours=conditions['time_window_hours'])
        
        # Filter events by type
        relevant_events = [e for e in events if e['event_type'] == event_type]
        
        if len(relevant_events) < min_occurrences:
            return []
        
        # Sort by timestamp
        relevant_events.sort(key=lambda x: x['timestamp'])
        
        # Check if all events fall within the time window
        first_time = datetime.fromisoformat(relevant_events[0]['timestamp'])
        last_time = datetime.fromisoformat(relevant_events[-1]['timestamp'])
        
        if (last_time - first_time) <= time_window:
            pattern = self._create_pattern_from_rule(
                rule, user_id,
                context={
                    'event_count': len(relevant_events),
                    'time_window_hours': time_window.total_seconds() / 3600,
                    'start_time': first_time.isoformat(),
                    'end_time': last_time.isoformat()
                }
            )
            return [pattern]
        
        return []
    
    def _detect_sequential_pattern(self, rule: Dict[str, Any], conditions: Dict[str, Any],
                                  events: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
        """
        Detect sequential patterns (A followed by B).
        
        Args:
            rule: Detection rule
            conditions: Rule conditions
            events: Behavioral events
            user_id: User identifier
            
        Returns:
            List of detected patterns
        """
        first_event_type = conditions['first_event']
        second_event_type = conditions['second_event']
        min_first_duration = timedelta(minutes=conditions['min_first_duration_minutes'])
        max_gap = timedelta(minutes=conditions['max_gap_minutes'])
        
        # Group events by type
        first_events = [e for e in events if e['event_type'] == first_event_type]
        second_events = [e for e in events if e['event_type'] == second_event_type]
        
        if not first_events or not second_events:
            return []
        
        # Sort events by timestamp
        first_events.sort(key=lambda x: x['timestamp'])
        second_events.sort(key=lambda x: x['timestamp'])
        
        detected_patterns = []
        
        # Check for sequences
        for first_event in first_events:
            first_time = datetime.fromisoformat(first_event['timestamp'])
            
            # Find second events that occur after first event
            for second_event in second_events:
                second_time = datetime.fromisoformat(second_event['timestamp'])
                
                # Check if second event occurs after first event
                if second_time <= first_time:
                    continue
                
                # Check if first event lasted long enough
                # For this simple implementation, we assume the first event
                # represents a state that lasted until the second event
                first_duration = second_time - first_time
                
                if first_duration >= min_first_duration:
                    # Check if gap between events is reasonable
                    gap = second_time - first_time
                    if gap <= max_gap:
                        pattern = self._create_pattern_from_rule(
                            rule, user_id,
                            context={
                                'first_event': first_event_type,
                                'second_event': second_event_type,
                                'first_duration_minutes': first_duration.total_seconds() / 60,
                                'gap_minutes': gap.total_seconds() / 60,
                                'first_event_time': first_time.isoformat(),
                                'second_event_time': second_time.isoformat()
                            }
                        )
                        detected_patterns.append(pattern)
                        # Only match each first event once
                        break
        
        return detected_patterns
    
    def _create_pattern_from_rule(self, rule: Dict[str, Any], user_id: str,
                                 context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Create a pattern record from a detection rule.
        
        Args:
            rule: Detection rule
            user_id: User identifier
            context: Additional context data
            
        Returns:
            Pattern dictionary with detection details
        """
        # Check if pattern already exists
        existing_patterns = self.db.get_patterns(
            user_id=user_id,
            pattern_type=rule['pattern_type'],
            active_only=True
        )
        
        # Look for existing pattern with same name
        pattern_name = rule['rule_name']
        existing_pattern = None
        
        for pattern in existing_patterns:
            if pattern['pattern_name'] == pattern_name:
                existing_pattern = pattern
                break
        
        if existing_pattern:
            # Update existing pattern
            pattern_id = existing_pattern['pattern_id']
            
            # Log new instance
            instance_id = self.db.log_pattern_instance(
                pattern_id=pattern_id,
                confidence=rule['threshold'],
                context_data=context
            )
            
            # Update pattern confidence and detection count
            new_confidence = min(1.0, existing_pattern['confidence'] + 0.1)
            
            self.db.update_pattern(
                pattern_id=pattern_id,
                confidence=new_confidence,
                last_detected=datetime.now().isoformat(),
                detection_count=existing_pattern['detection_count'] + 1,
                updated_at=datetime.now().isoformat()
            )
            
            return {
                'pattern_id': pattern_id,
                'instance_id': instance_id,
                'pattern_type': rule['pattern_type'],
                'pattern_name': pattern_name,
                'severity': rule['severity'],
                'confidence': new_confidence,
                'action': 'updated'
            }
        else:
            # Create new pattern
            pattern_id = self.db.create_pattern(
                user_id=user_id,
                pattern_type=rule['pattern_type'],
                pattern_name=pattern_name,
                description=rule['description'],
                severity=rule['severity']
            )
            
            # Log first instance
            instance_id = self.db.log_pattern_instance(
                pattern_id=pattern_id,
                confidence=rule['threshold'],
                context_data=context
            )
            
            return {
                'pattern_id': pattern_id,
                'instance_id': instance_id,
                'pattern_type': rule['pattern_type'],
                'pattern_name': pattern_name,
                'severity': rule['severity'],
                'confidence': rule['threshold'],
                'action': 'created'
            }
    
    def get_active_patterns(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all active patterns for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of active pattern dictionaries
        """
        return self.db.get_patterns(user_id=user_id, active_only=True)
    
    def get_pattern_details(self, pattern_id: int) -> Dict[str, Any]:
        """
        Get detailed information about a specific pattern.
        
        Args:
            pattern_id: Pattern identifier
            
        Returns:
            Pattern dictionary with instances and related data
        """
        # Get pattern info
        patterns = self.db.get_patterns(user_id="", active_only=False)
        pattern = next((p for p in patterns if p['pattern_id'] == pattern_id), None)
        
        if not pattern:
            return {}
        
        # Get pattern instances
        instances = self.db.get_pattern_instances(pattern_id)
        
        return {
            'pattern': pattern,
            'instances': instances,
            'instance_count': len(instances)
        }


class RealTimePatternMonitor:
    """
    Real-time pattern monitoring that processes events as they arrive.
    """
    
    def __init__(self, db: ProactiveIntelligenceDB):
        """
        Initialize the real-time pattern monitor.
        
        Args:
            db: Proactive Intelligence Database instance
        """
        self.db = db
        self.recognizer = PatternRecognizer(db)
        self.event_buffer = defaultdict(list)  # user_id -> [events]
        self.buffer_size = 50  # Max events to keep in buffer
    
    def process_event(self, user_id: str, event_type: str, 
                     event_data: Dict[str, Any], source: str = "vision",
                     timestamp: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Process a single behavioral event in real-time.
        
        Args:
            user_id: User identifier
            event_type: Type of behavioral event
            event_data: Event data
            source: Source of the event
            timestamp: Optional timestamp (ISO format)
            
        Returns:
            List of detected patterns from this event
        """
        # Log the event to database
        event_id = self.db.log_behavioral_event(
            user_id=user_id,
            event_type=event_type,
            event_data=event_data,
            source=source,
            timestamp=timestamp
        )
        
        # Add to event buffer
        if user_id not in self.event_buffer:
            self.event_buffer[user_id] = []
        
        self.event_buffer[user_id].append({
            'event_id': event_id,
            'user_id': user_id,
            'event_type': event_type,
            'event_data': event_data,
            'timestamp': datetime.now().isoformat(),
            'source': source
        })
        
        # Keep buffer size limited
        if len(self.event_buffer[user_id]) > self.buffer_size:
            self.event_buffer[user_id] = self.event_buffer[user_id][-self.buffer_size:]
        
        # Process patterns
        detected_patterns = self.recognizer.process_behavioral_events(
            user_id=user_id,
            limit=self.buffer_size
        )
        
        return detected_patterns
    
    def get_recent_events(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get recent events for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of events to return
            
        Returns:
            List of recent behavioral events
        """
        if user_id not in self.event_buffer:
            return []
        
        return self.event_buffer[user_id][-limit:]


# Example usage and testing
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')
    
    # Test the pattern recognition system
    print("Testing Pattern Recognition System...")
    
    # Initialize database
    db = ProactiveIntelligenceDB("test_pattern_recognition.db")
    
    try:
        # Create pattern recognizer
        recognizer = PatternRecognizer(db)
        
        # Test with some sample events
        sample_events = [
            {
                'event_id': 1,
                'user_id': 'test_user',
                'event_type': 'vision.posture.sitting',
                'event_data': {'posture': 'sitting', 'confidence': 0.95},
                'timestamp': (datetime.now() - timedelta(minutes=60)).isoformat(),
                'source': 'vision'
            },
            {
                'event_id': 2,
                'user_id': 'test_user',
                'event_type': 'vision.posture.sitting',
                'event_data': {'posture': 'sitting', 'confidence': 0.92},
                'timestamp': (datetime.now() - timedelta(minutes=30)).isoformat(),
                'source': 'vision'
            },
            {
                'event_id': 3,
                'user_id': 'test_user',
                'event_type': 'vision.posture.bad',
                'event_data': {'posture': 'slouching', 'confidence': 0.88},
                'timestamp': (datetime.now() - timedelta(minutes=20)).isoformat(),
                'source': 'vision'
            },
            {
                'event_id': 4,
                'user_id': 'test_user',
                'event_type': 'vision.posture.bad',
                'event_data': {'posture': 'slouching', 'confidence': 0.91},
                'timestamp': (datetime.now() - timedelta(minutes=15)).isoformat(),
                'source': 'vision'
            },
            {
                'event_id': 5,
                'user_id': 'test_user',
                'event_type': 'vision.posture.bad',
                'event_data': {'posture': 'slouching', 'confidence': 0.89},
                'timestamp': (datetime.now() - timedelta(minutes=10)).isoformat(),
                'source': 'vision'
            }
        ]
        
        # Process events
        detected_patterns = recognizer.process_behavioral_events('test_user')
        
        print(f"Detected {len(detected_patterns)} patterns")
        for pattern in detected_patterns:
            print(f"  - {pattern['pattern_name']} (severity: {pattern['severity']})")
        
        # Test real-time monitor
        print("\nTesting Real-Time Pattern Monitor...")
        monitor = RealTimePatternMonitor(db)
        
        # Process a new event
        new_patterns = monitor.process_event(
            user_id='test_user',
            event_type='vision.posture.sitting',
            event_data={'posture': 'sitting', 'confidence': 0.93}
        )
        
        print(f"Real-time detection found {len(new_patterns)} patterns")
        
        print("\n✅ Pattern Recognition System test completed!")
        
    finally:
        db.close()