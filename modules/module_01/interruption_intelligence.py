"""
Interruption Intelligence System for Proactive Intelligence System - Module 01

This module determines when and how to interrupt the user based on identified concerns.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from .database_schema import ProactiveIntelligenceDB
from .behavior_analysis import BehaviorAnalyzer, ConcernPrioritizer

logger = logging.getLogger(__name__)


class InterruptionManager:
    """
    Interruption intelligence system that determines optimal intervention timing and method.
    
    Uses concern analysis, user context, and timing algorithms to decide when and how
    to deliver interventions.
    """
    
    def __init__(self, db: ProactiveIntelligenceDB):
        """
        Initialize the interruption manager.
        
        Args:
            db: Proactive Intelligence Database instance
        """
        self.db = db
        self.analyzer = BehaviorAnalyzer(db)
        self.prioritizer = ConcernPrioritizer()
        
        # Interruption timing rules
        self.timing_rules = {
            'high_priority': {
                'min_interval_hours': 0.5,  # 30 minutes
                'max_per_day': 8,
                'preferred_times': ['09:00-12:00', '13:00-17:00']
            },
            'medium_priority': {
                'min_interval_hours': 2,
                'max_per_day': 4,
                'preferred_times': ['09:00-12:00', '13:00-17:00', '18:00-21:00']
            },
            'low_priority': {
                'min_interval_hours': 4,
                'max_per_day': 2,
                'preferred_times': ['09:00-12:00', '14:00-16:00']
            }
        }
        
        # Delivery method preferences
        self.delivery_preferences = {
            'high_priority': ['voice', 'gui_popup', 'notification'],
            'medium_priority': ['gui_popup', 'voice', 'notification'],
            'low_priority': ['notification', 'gui_toast', 'voice']
        }
        
        # Intervention templates
        self.intervention_templates = self._load_intervention_templates()
        
        logger.info("InterruptionManager initialized")
    
    def _load_intervention_templates(self) -> Dict[str, List[str]]:
        """Load intervention message templates."""
        return {
            'sedentary': [
                "You've been sitting for a while. Would you like to take a short break to stretch or walk around?",
                "It's been {duration} minutes since your last break. Let's take a moment to move and refresh.",
                "Your posture sensor indicates you've been in the same position for a while. Time for a quick stretch?",
                "Breaking up prolonged sitting can improve circulation and focus. Would you like a 2-minute break?"
            ],
            'posture': [
                "I notice you might be slouching. Would you like a quick posture reminder or stretch suggestion?",
                "Good posture helps prevent strain. Let me show you a quick adjustment exercise.",
                "Your posture could use some attention. Would you like to take a moment to adjust your seating?",
                "Poor posture detected. Let's do a 30-second posture reset together."
            ],
            'sleep': [
                "It's getting late. Would you like to set a reminder to wind down soon?",
                "Late-night work can affect sleep quality. Would you like to schedule a break or set a bedtime reminder?",
                "You've been active late. Remember that consistent sleep is important for health and productivity.",
                "It's {current_time}. Would you like to set a reminder to wrap up soon and get ready for bed?"
            ],
            'nutrition': [
                "You've had several snacks recently. Would you like a reminder about balanced eating?",
                "Frequent snacking can affect energy levels. Would you like some healthy snack suggestions?",
                "Let's check in on your hydration. Would you like a water break reminder?",
                "Mindful eating can improve digestion. Would you like a short mindfulness exercise before your next meal?"
            ],
            'health': [
                "I've noticed some health-related patterns. Would you like some gentle movement suggestions?",
                "Your activity patterns suggest you might benefit from a short wellness break. Interested?",
                "Let's take a moment for self-care. Would you like a breathing exercise or stretch suggestion?",
                "Health reminder: Regular movement breaks can improve both physical and mental well-being."
            ],
            'generic': [
                "I have a friendly reminder that might help with your well-being. Would you like to hear it?",
                "Based on recent patterns, I have a suggestion that could be beneficial. Interested?",
                "Would you like a quick wellness tip based on your recent activity?",
                "I have a proactive suggestion to support your health goals. Care to hear it?"
            ]
        }
    
    def determine_interventions(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Determine what interventions should be delivered to the user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of interventions to consider
            
        Returns:
            List of recommended interventions with details
        """
        logger.info(f"Determining interventions for user {user_id}")
        
        # Get active concerns
        concerns = self.analyzer.get_active_concerns(user_id)
        
        if not concerns:
            logger.debug(f"No active concerns found for user {user_id}")
            return []
        
        # Prioritize concerns
        prioritized_concerns = self.prioritizer.prioritize_concerns(concerns)
        
        # Get recent interventions to avoid repetition
        recent_interventions = self._get_recent_interventions(user_id)
        
        recommended_interventions = []
        
        # Process top concerns
        for concern in prioritized_concerns[:limit]:
            intervention = self._create_intervention_for_concern(concern, recent_interventions)
            if intervention:
                recommended_interventions.append(intervention)
        
        logger.info(f"Recommended {len(recommended_interventions)} interventions for user {user_id}")
        return recommended_interventions
    
    def _get_recent_interventions(self, user_id: str, hours: int = 6) -> List[Dict[str, Any]]:
        """
        Get recent interventions to avoid repetition.
        
        Args:
            user_id: User identifier
            hours: Time window in hours
            
        Returns:
            List of recent intervention dictionaries
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        cursor = self.db.conn.cursor()
        cursor.execute("""
        SELECT * FROM interventions 
        WHERE user_id = ? 
        AND delivered_time >= ?
        ORDER BY delivered_time DESC
        """, (user_id, cutoff_time.isoformat()))
        
        interventions = []
        for row in cursor.fetchall():
            intervention = {col[0]: row[i] for i, col in enumerate(cursor.description)}
            interventions.append(intervention)
        
        return interventions
    
    def _create_intervention_for_concern(self, concern: Dict[str, Any], 
                                        recent_interventions: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Create an intervention for a specific concern.
        
        Args:
            concern: Concern dictionary
            recent_interventions: List of recent interventions
            
        Returns:
            Intervention dictionary or None if not appropriate
        """
        concern_type = concern['concern_type']
        concern_level = concern['concern_level']
        
        # Check if we've recently intervened for this concern type
        recent_for_type = [i for i in recent_interventions 
                          if i['intervention_type'] == concern_type]
        
        if recent_for_type:
            last_intervention_time = datetime.fromisoformat(recent_for_type[0]['delivered_time'])
            time_since_last = datetime.now() - last_intervention_time
            
            # Get minimum interval based on priority
            priority_level = self._get_priority_level(concern_level)
            min_interval = timedelta(hours=self.timing_rules[priority_level]['min_interval_hours'])
            
            if time_since_last < min_interval:
                logger.debug(f"Skipping intervention for {concern_type} - too recent")
                return None
        
        # Check daily limit
        today_interventions = [i for i in recent_interventions 
                             if datetime.fromisoformat(i['delivered_time']).date() == datetime.now().date()
                             and i['intervention_type'] == concern_type]
        
        priority_level = self._get_priority_level(concern_level)
        max_per_day = self.timing_rules[priority_level]['max_per_day']
        
        if len(today_interventions) >= max_per_day:
            logger.debug(f"Skipping intervention for {concern_type} - daily limit reached")
            return None
        
        # Create intervention
        intervention = self._generate_intervention_content(concern)
        
        if intervention:
            # Determine delivery method
            delivery_method = self._select_delivery_method(priority_level)
            
            # Schedule intervention
            scheduled_time = self._determine_optimal_time(priority_level)
            
            intervention.update({
                'concern_id': concern['concern_id'],
                'user_id': concern['user_id'],
                'intervention_type': concern_type,
                'delivery_method': delivery_method,
                'scheduled_time': scheduled_time.isoformat() if scheduled_time else None,
                'priority_level': priority_level,
                'concern_level': concern_level,
                'concern_description': concern['description']
            })
            
            return intervention
        
        return None
    
    def _get_priority_level(self, concern_level: int) -> str:
        """Map concern level to priority level."""
        if concern_level >= 3:
            return 'high_priority'
        elif concern_level >= 2:
            return 'medium_priority'
        else:
            return 'low_priority'
    
    def _generate_intervention_content(self, concern: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Generate intervention content based on concern type.
        
        Args:
            concern: Concern dictionary
            
        Returns:
            Dictionary with intervention content or None
        """
        concern_type = concern['concern_type']
        
        # Select appropriate template
        templates = self.intervention_templates.get(concern_type, 
                                                   self.intervention_templates['generic'])
        
        if not templates:
            return None
        
        # Select a template (rotate through them)
        template_index = hash(concern['concern_id']) % len(templates)
        template = templates[template_index]
        
        # Customize template with specific data
        intervention_text = self._customize_template(template, concern)
        
        return {
            'intervention_text': intervention_text,
            'template_used': template,
            'concern_type': concern_type
        }
    
    def _customize_template(self, template: str, concern: Dict[str, Any]) -> str:
        """
        Customize intervention template with specific data.
        
        Args:
            template: Template string
            concern: Concern dictionary
            
        Returns:
            Customized intervention text
        """
        # Get additional context from concern
        context_data = self._get_concern_context(concern)
        
        # Replace placeholders
        customized = template
        
        # Duration placeholder
        if '{duration}' in customized and context_data.get('duration_minutes'):
            duration = context_data['duration_minutes']
            if duration >= 60:
                hours = duration // 60
                minutes = duration % 60
                duration_str = f"{hours} hours" if hours > 1 else f"{hours} hour"
                if minutes > 0:
                    duration_str += f" {minutes} minutes"
            else:
                duration_str = f"{duration} minutes"
            customized = customized.replace('{duration}', str(duration_str))
        
        # Current time placeholder
        if '{current_time}' in customized:
            current_time = datetime.now().strftime('%I:%M %p')
            customized = customized.replace('{current_time}', current_time)
        
        return customized
    
    def _get_concern_context(self, concern: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get additional context data for a concern.
        
        Args:
            concern: Concern dictionary
            
        Returns:
            Dictionary with context data
        """
        context = {}
        
        # Get linked patterns
        concern_details = self.analyzer.get_concern_details(concern['concern_id'])
        
        if concern_details and concern_details.get('linked_patterns'):
            # Get pattern instances for duration calculation
            for pattern in concern_details['linked_patterns']:
                instances = self.db.get_pattern_instances(pattern['pattern_id'])
                
                if instances:
                    # Calculate total duration from instances
                    total_duration = 0
                    for instance in instances:
                        if instance.get('context_data'):
                            instance_data = json.loads(instance['context_data'])
                            if instance_data.get('duration_minutes'):
                                total_duration += instance_data['duration_minutes']
                    
                    if total_duration > 0:
                        context['duration_minutes'] = total_duration
                        break
        
        return context
    
    def _select_delivery_method(self, priority_level: str) -> str:
        """
        Select appropriate delivery method based on priority.
        
        Args:
            priority_level: Priority level
            
        Returns:
            Selected delivery method
        """
        preferred_methods = self.delivery_preferences.get(priority_level, 
                                                         self.delivery_preferences['medium_priority'])
        
        # For now, just return the first preferred method
        # In a real system, this would consider user preferences and context
        return preferred_methods[0]
    
    def _determine_optimal_time(self, priority_level: str) -> Optional[datetime]:
        """
        Determine optimal time for intervention delivery.
        
        Args:
            priority_level: Priority level
            
        Returns:
            Optimal delivery time or None for immediate delivery
        """
        current_time = datetime.now()
        
        # For high priority, deliver immediately
        if priority_level == 'high_priority':
            return None  # None means immediate delivery
        
        # Check preferred time windows
        preferred_times = self.timing_rules[priority_level]['preferred_times']
        
        for time_range in preferred_times:
            start_str, end_str = time_range.split('-')
            start_time = datetime.strptime(start_str, '%H:%M').time()
            end_time = datetime.strptime(end_str, '%H:%M').time()
            
            # Create datetime objects for today
            start_dt = datetime.combine(current_time.date(), start_time)
            end_dt = datetime.combine(current_time.date(), end_time)
            
            # If we're currently in a preferred window, deliver now
            if start_dt <= current_time <= end_dt:
                return None  # Immediate delivery
            
            # If we're before the window, schedule for start of window
            if current_time < start_dt:
                return start_dt
        
        # If no preferred window found for today, deliver tomorrow morning
        if current_time.hour >= 18:  # After 6 PM
            tomorrow = current_time.date() + timedelta(days=1)
            return datetime.combine(tomorrow, datetime.strptime('09:00', '%H:%M').time())
        
        # Otherwise, deliver immediately
        return None
    
    def schedule_interventions(self, interventions: List[Dict[str, Any]]) -> List[int]:
        """
        Schedule interventions in the database.
        
        Args:
            interventions: List of intervention dictionaries
            
        Returns:
            List of intervention IDs
        """
        intervention_ids = []
        
        for intervention in interventions:
            try:
                scheduled_time = None
                if intervention.get('scheduled_time'):
                    scheduled_time = datetime.fromisoformat(intervention['scheduled_time'])
                
                intervention_id = self.db.schedule_intervention(
                    concern_id=intervention.get('concern_id'),
                    user_id=intervention['user_id'],
                    intervention_type=intervention['intervention_type'],
                    intervention_text=intervention['intervention_text'],
                    delivery_method=intervention['delivery_method'],
                    scheduled_time=scheduled_time
                )
                
                intervention_ids.append(intervention_id)
                logger.info(f"Scheduled intervention {intervention_id} for {intervention['intervention_type']}")
                
            except Exception as e:
                logger.error(f"Failed to schedule intervention: {e}")
        
        return intervention_ids
    
    def get_pending_interventions(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all pending interventions for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of pending intervention dictionaries
        """
        return self.db.get_pending_interventions(user_id)
    
    def deliver_intervention(self, intervention_id: int, response: str = "", 
                            effectiveness: Optional[int] = None) -> bool:
        """
        Mark an intervention as delivered.
        
        Args:
            intervention_id: Intervention ID
            response: User response
            effectiveness: Effectiveness score (1-5)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.db.mark_intervention_delivered(
                intervention_id=intervention_id,
                response=response,
                effectiveness=effectiveness
            )
            logger.info(f"Delivered intervention {intervention_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to mark intervention as delivered: {e}")
            return False
    
    def process_user_context(self, user_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process user context to adjust intervention strategy.
        
        Args:
            user_id: User identifier
            context: User context dictionary (activity, focus level, etc.)
            
        Returns:
            Adjusted intervention strategy
        """
        strategy = {
            'interruption_allowed': True,
            'preferred_method': 'voice',
            'max_interventions': 3,
            'context_notes': []
        }
        
        # Check if user is in a focus session
        if context.get('focus_mode', False):
            strategy['interruption_allowed'] = False
            strategy['context_notes'].append("User in focus mode - deferring interruptions")
        
        # Check user activity level
        activity_level = context.get('activity_level', 'normal')
        if activity_level == 'high':
            strategy['preferred_method'] = 'notification'  # Less intrusive
            strategy['context_notes'].append("User highly active - using less intrusive method")
        elif activity_level == 'low':
            strategy['preferred_method'] = 'voice'
            strategy['context_notes'].append("User available - using voice intervention")
        
        # Check time of day
        current_hour = datetime.now().hour
        if 22 <= current_hour < 7:  # Late night/early morning
            strategy['interruption_allowed'] = False
            strategy['context_notes'].append("Outside normal hours - deferring interruptions")
        
        return strategy
    
    def get_intervention_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get intervention history for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of interventions to return
            
        Returns:
            List of intervention history dictionaries
        """
        cursor = self.db.conn.cursor()
        
        cursor.execute("""
        SELECT * FROM interventions 
        WHERE user_id = ?
        ORDER BY delivered_time DESC 
        LIMIT ?
        """, (user_id, limit))
        
        history = []
        for row in cursor.fetchall():
            intervention = {col[0]: row[i] for i, col in enumerate(cursor.description)}
            history.append(intervention)
        
        return history


class AdaptiveInterruptionStrategy:
    """
    Adaptive interruption strategy that learns from user responses.
    """
    
    def __init__(self, db: ProactiveIntelligenceDB):
        """Initialize adaptive interruption strategy."""
        self.db = db
        self.response_history = {}  # user_id -> [responses]
        
    def record_response(self, user_id: str, intervention_type: str, 
                       response: str, effectiveness: Optional[int] = None):
        """
        Record user response to an intervention.
        
        Args:
            user_id: User identifier
            intervention_type: Type of intervention
            response: User response text
            effectiveness: Effectiveness score
        """
        if user_id not in self.response_history:
            self.response_history[user_id] = []
        
        self.response_history[user_id].append({
            'intervention_type': intervention_type,
            'response': response,
            'effectiveness': effectiveness,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep history limited
        if len(self.response_history[user_id]) > 50:
            self.response_history[user_id] = self.response_history[user_id][-50:]
    
    def get_adaptive_strategy(self, user_id: str) -> Dict[str, Any]:
        """
        Get adaptive interruption strategy based on response history.
        
        Args:
            user_id: User identifier
            
        Returns:
            Adaptive strategy dictionary
        """
        strategy = {
            'preferred_method': 'voice',
            'optimal_timing': 'immediate',
            'frequency_adjustment': 1.0,
            'content_preferences': {}
        }
        
        if user_id not in self.response_history or not self.response_history[user_id]:
            return strategy
        
        # Analyze response history
        responses = self.response_history[user_id]
        
        # Determine preferred delivery method
        method_effectiveness = {}
        for response in responses:
            method = response.get('delivery_method')
            effectiveness = response.get('effectiveness', 0)
            
            if method:
                if method not in method_effectiveness:
                    method_effectiveness[method] = []
                method_effectiveness[method].append(effectiveness)
        
        if method_effectiveness:
            # Calculate average effectiveness by method
            avg_effectiveness = {}
            for method, scores in method_effectiveness.items():
                avg_effectiveness[method] = sum(scores) / len(scores)
            
            # Find method with highest average effectiveness
            best_method = max(avg_effectiveness.items(), key=lambda x: x[1])[0]
            strategy['preferred_method'] = best_method
        
        # Adjust frequency based on response patterns
        positive_responses = sum(1 for r in responses if r.get('effectiveness', 0) >= 4)
        total_responses = len(responses)
        
        if total_responses > 0:
            positive_rate = positive_responses / total_responses
            if positive_rate > 0.7:
                strategy['frequency_adjustment'] = 1.2  # Increase frequency
            elif positive_rate < 0.3:
                strategy['frequency_adjustment'] = 0.8  # Decrease frequency
        
        return strategy


# Example usage and testing
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')
    
    print("Testing Interruption Intelligence System...")
    
    # Initialize database and interruption manager
    db = ProactiveIntelligenceDB("test_interruption_intelligence.db")
    
    try:
        # Create some test data first
        print("\n📊 Setting up test data...")
        
        # Create behavior analyzer and some concerns
        analyzer = BehaviorAnalyzer(db)
        
        # Create test patterns
        pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="posture",
            pattern_name="poor_posture",
            description="User frequently has poor posture",
            severity=3
        )
        db.log_pattern_instance(pattern_id, confidence=0.90)
        
        # Analyze to create concerns
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        concerns = analyzer.analyze_patterns('test_user', patterns)
        
        print(f"Created {len(concerns)} test concerns")
        
        # Test interruption manager
        print("\n🔍 Testing Interruption Manager...")
        
        interruption_manager = InterruptionManager(db)
        
        # Determine interventions
        interventions = interruption_manager.determine_interventions('test_user')
        
        print(f"Recommended interventions: {len(interventions)}")
        for i, intervention in enumerate(interventions, 1):
            print(f"  {i}. {intervention['intervention_type']} via {intervention['delivery_method']}")
            print(f"     '{intervention['intervention_text']}'")
            if intervention.get('scheduled_time'):
                print(f"     Scheduled for: {intervention['scheduled_time']}")
            else:
                print(f"     Delivery: Immediate")
        
        # Schedule interventions
        if interventions:
            print("\n📅 Scheduling interventions...")
            scheduled_ids = interruption_manager.schedule_interventions(interventions)
            print(f"Scheduled {len(scheduled_ids)} interventions: {scheduled_ids}")
        
        # Test pending interventions
        print("\n📋 Checking pending interventions...")
        pending = interruption_manager.get_pending_interventions('test_user')
        print(f"Pending interventions: {len(pending)}")
        
        # Test delivery
        if pending:
            print("\n🚀 Delivering intervention...")
            success = interruption_manager.deliver_intervention(
                pending[0]['intervention_id'],
                response="User acknowledged and adjusted posture",
                effectiveness=4
            )
            print(f"Delivery {'successful' if success else 'failed'}")
        
        # Test user context processing
        print("\n🎯 Testing user context processing...")
        
        context_strategy = interruption_manager.process_user_context(
            user_id='test_user',
            context={
                'focus_mode': False,
                'activity_level': 'normal',
                'current_task': 'coding'
            }
        )
        
        print("Context-based strategy:")
        print(f"  Interruption allowed: {context_strategy['interruption_allowed']}")
        print(f"  Preferred method: {context_strategy['preferred_method']}")
        print(f"  Context notes: {', '.join(context_strategy['context_notes'])}")
        
        # Test intervention history
        print("\n📚 Getting intervention history...")
        history = interruption_manager.get_intervention_history('test_user', limit=5)
        print(f"Intervention history entries: {len(history)}")
        
        # Test adaptive strategy
        print("\n🤖 Testing adaptive interruption strategy...")
        
        adaptive_strategy = AdaptiveInterruptionStrategy(db)
        
        # Simulate some responses
        adaptive_strategy.record_response(
            user_id='test_user',
            intervention_type='posture',
            response='Thanks for the reminder',
            effectiveness=5
        )
        
        adaptive_strategy.record_response(
            user_id='test_user',
            intervention_type='sedentary',
            response='Not now, I\'m busy',
            effectiveness=2
        )
        
        strategy = adaptive_strategy.get_adaptive_strategy('test_user')
        print("Adaptive strategy:")
        print(f"  Preferred method: {strategy['preferred_method']}")
        print(f"  Frequency adjustment: {strategy['frequency_adjustment']:.1f}x")
        
        print("\n✅ Interruption Intelligence System test completed!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()