"""
Integration Example: How to use Module 01 with ARCHER SWARM 2.0

This example shows how to integrate the Proactive Intelligence System
with the existing ARCHER components.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Add module to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')

from database_schema import ProactiveIntelligenceDB
from pattern_recognition import RealTimePatternMonitor
from behavior_analysis import BehaviorAnalyzer
from interruption_intelligence import InterruptionManager

def example_integration():
    """Example of how to integrate Module 01 with ARCHER."""
    print("🔧 Module 01 Integration Example")
    print("=" * 50)
    
    # Initialize the proactive intelligence database
    db = ProactiveIntelligenceDB()
    
    try:
        # Initialize Module 01 components
        print("\n📋 Initializing Module 01 components...")
        
        # Real-time pattern monitor for processing vision events
        pattern_monitor = RealTimePatternMonitor(db)
        
        # Behavior analyzer for identifying concerns
        behavior_analyzer = BehaviorAnalyzer(db)
        
        # Interruption manager for determining interventions
        interruption_manager = InterruptionManager(db)
        
        print("✅ Module 01 components ready")
        
        # Example 1: Processing a vision event
        print("\n📊 Example 1: Processing Vision Events")
        print("-" * 30)
        
        # Simulate receiving a vision event (e.g., from Observer)
        vision_event = {
            'user_id': 'user1',
            'event_type': 'vision.posture.sitting',
            'event_data': {
                'posture': 'sitting',
                'confidence': 0.95,
                'duration_seconds': 3600  # 1 hour
            },
            'source': 'vision',
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"Received vision event: {vision_event['event_type']}")
        
        # Process the event through Module 01
        detected_patterns = pattern_monitor.process_event(
            user_id=vision_event['user_id'],
            event_type=vision_event['event_type'],
            event_data=vision_event['event_data'],
            source=vision_event['source'],
            timestamp=vision_event['timestamp']
        )
        
        print(f"Pattern detection result: {len(detected_patterns)} patterns detected")
        
        # Example 2: Analyzing patterns for concerns
        print("\n🧠 Example 2: Analyzing Patterns for Concerns")
        print("-" * 35)
        
        # Get active patterns for the user
        active_patterns = behavior_analyzer.pattern_recognizer.get_active_patterns('user1')
        print(f"Active patterns for user: {len(active_patterns)}")
        
        # Analyze patterns to identify concerns
        concerns = behavior_analyzer.analyze_patterns('user1', active_patterns)
        print(f"Concerns identified: {len(concerns)}")
        
        for concern in concerns:
            print(f"  - {concern['concern_type']} (Level {concern['concern_level']})")
        
        # Example 3: Determining interventions
        print("\n🎯 Example 3: Determining Interventions")
        print("-" * 35)
        
        # Determine what interventions should be delivered
        interventions = interruption_manager.determine_interventions('user1')
        print(f"Recommended interventions: {len(interventions)}")
        
        for intervention in interventions:
            print(f"  - {intervention['intervention_type']} via {intervention['delivery_method']}")
            print(f"    Message: '{intervention['intervention_text'][:50]}...'")
        
        # Example 4: Scheduling and delivering interventions
        print("\n📅 Example 4: Scheduling Interventions")
        print("-" * 35)
        
        if interventions:
            # Schedule the interventions
            scheduled_ids = interruption_manager.schedule_interventions(interventions)
            print(f"Scheduled {len(scheduled_ids)} interventions")
            
            # Get pending interventions
            pending = interruption_manager.get_pending_interventions('user1')
            print(f"Pending interventions: {len(pending)}")
            
            # Deliver the first intervention
            if pending:
                success = interruption_manager.deliver_intervention(
                    pending[0]['intervention_id'],
                    response="User acknowledged the reminder",
                    effectiveness=4  # On a scale of 1-5
                )
                print(f"Intervention delivered: {'Success' if success else 'Failed'}")
        
        # Example 5: Integration with ARCHER event bus
        print("\n📡 Example 5: Event Bus Integration")
        print("-" * 30)
        
        print("To integrate with ARCHER's event bus:")
        print()
        print("1. Subscribe to vision events:")
        print("   bus.subscribe('vision.*', module_01_process_vision_event)")
        print()
        print("2. Process events in the subscriber:")
        print("   def module_01_process_vision_event(event):")
        print("       pattern_monitor.process_event(")
        print("           user_id=event.user_id,")
        print("           event_type=event.type,")
        print("           event_data=event.data")
        print("       )")
        print()
        print("3. Publish interventions as events:")
        print("   bus.publish('intervention.recommended', intervention)")
        
        # Example 6: System status and analytics
        print("\n📊 Example 6: System Analytics")
        print("-" * 30)
        
        # Get system statistics
        patterns = behavior_analyzer.pattern_recognizer.get_active_patterns('user1')
        concerns = behavior_analyzer.get_active_concerns('user1')
        history = interruption_manager.get_intervention_history('user1', limit=5)
        
        print(f"System Status for user1:")
        print(f"  Active Patterns: {len(patterns)}")
        print(f"  Active Concerns: {len(concerns)}")
        print(f"  Recent Interventions: {len(history)}")
        
        # Show how to get pattern details
        if patterns:
            sample_pattern = patterns[0]
            details = behavior_analyzer.pattern_recognizer.get_pattern_details(
                sample_pattern['pattern_id']
            )
            print(f"  Sample Pattern: {details.get('pattern', {}).get('pattern_name', 'N/A')}")
            print(f"    Instances: {details.get('instance_count', 0)}")
        
        print("\n✅ Module 01 integration examples completed!")
        print("\n🎉 Module 01 is ready to integrate with ARCHER SWARM 2.0!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Integration example failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = example_integration()
    sys.exit(0 if success else 1)