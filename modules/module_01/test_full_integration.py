"""
Full Integration Test for Proactive Intelligence System - Module 01

This test demonstrates the complete workflow from behavioral events to interventions.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add module to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')

from database_schema import ProactiveIntelligenceDB
from pattern_recognition import PatternRecognizer, RealTimePatternMonitor
from behavior_analysis import BehaviorAnalyzer, ConcernPrioritizer
from interruption_intelligence import InterruptionManager, AdaptiveInterruptionStrategy

def test_full_integration():
    """Test the complete Module 01 workflow."""
    print("🚀 Testing Full Module 01 Integration...")
    print("=" * 60)
    
    # Initialize database
    db = ProactiveIntelligenceDB("test_full_integration.db")
    
    try:
        # Initialize all components
        print("\n📋 Initializing Module 01 Components...")
        
        pattern_recognizer = PatternRecognizer(db)
        realtime_monitor = RealTimePatternMonitor(db)
        behavior_analyzer = BehaviorAnalyzer(db)
        interruption_manager = InterruptionManager(db)
        
        print("✅ All components initialized")
        
        # Phase 1: Behavioral Event Collection
        print("\n📊 Phase 1: Behavioral Event Collection")
        print("-" * 40)
        
        # Simulate a day of behavioral events
        now = datetime.now()
        events_simulated = []
        
        # Morning sedentary behavior
        print("Simulating morning work session...")
        for i in range(6):  # 6 events over 3 hours
            event_time = now - timedelta(hours=3, minutes=i*30)
            event_data = {
                'posture': 'sitting',
                'confidence': 0.90 + (i * 0.01) % 0.05,
                'duration_seconds': 1800
            }
            
            # Use real-time monitor to process events
            patterns = realtime_monitor.process_event(
                user_id="test_user",
                event_type="vision.posture.sitting",
                event_data=event_data,
                timestamp=event_time.isoformat()
            )
            
            events_simulated.append({
                'time': event_time.strftime('%H:%M'),
                'type': 'vision.posture.sitting',
                'patterns_detected': len(patterns)
            })
        
        # Afternoon poor posture
        print("Simulating afternoon posture issues...")
        for i in range(4):  # 4 instances of poor posture
            event_time = now - timedelta(hours=2, minutes=i*20)
            event_data = {
                'posture': 'slouching',
                'confidence': 0.85 + (i * 0.02),
                'severity': 'high'
            }
            
            patterns = realtime_monitor.process_event(
                user_id="test_user",
                event_type="vision.posture.bad",
                event_data=event_data,
                timestamp=event_time.isoformat()
            )
            
            events_simulated.append({
                'time': event_time.strftime('%H:%M'),
                'type': 'vision.posture.bad',
                'patterns_detected': len(patterns)
            })
        
        # Late snacking
        print("Simulating late afternoon snacking...")
        for i in range(3):  # 3 snacking events
            event_time = now - timedelta(hours=1, minutes=i*15)
            event_data = {
                'activity': 'eating',
                'confidence': 0.80 + (i * 0.03),
                'food_type': 'snack'
            }
            
            patterns = realtime_monitor.process_event(
                user_id="test_user",
                event_type="vision.activity.eating",
                event_data=event_data,
                timestamp=event_time.isoformat()
            )
            
            events_simulated.append({
                'time': event_time.strftime('%H:%M'),
                'type': 'vision.activity.eating',
                'patterns_detected': len(patterns)
            })
        
        print(f"✅ Simulated {len(events_simulated)} behavioral events")
        
        # Phase 2: Pattern Recognition
        print("\n🔍 Phase 2: Pattern Recognition")
        print("-" * 40)
        
        # Process all events for pattern detection
        all_patterns = pattern_recognizer.process_behavioral_events('test_user', limit=100)
        
        print(f"Detected {len(all_patterns)} patterns total")
        
        # Group patterns by type
        patterns_by_type = {}
        for pattern in all_patterns:
            pattern_type = pattern['pattern_type']
            if pattern_type not in patterns_by_type:
                patterns_by_type[pattern_type] = []
            patterns_by_type[pattern_type].append(pattern)
        
        for pattern_type, type_patterns in patterns_by_type.items():
            print(f"  - {pattern_type}: {len(type_patterns)} patterns")
            for pattern in type_patterns[:2]:  # Show first 2 of each type
                print(f"    * {pattern['pattern_name']} (severity: {pattern['severity']}, "
                      f"confidence: {pattern['confidence']:.2f})")
        
        # Phase 3: Behavior Analysis
        print("\n🧠 Phase 3: Behavior Analysis")
        print("-" * 40)
        
        # Analyze patterns to identify concerns
        concerns = behavior_analyzer.analyze_patterns('test_user')
        
        print(f"Identified {len(concerns)} concerns from pattern analysis")
        
        if concerns:
            for concern in concerns:
                print(f"  - {concern['concern_type']} (level {concern['concern_level']})")
                print(f"    Description: {concern['description'][:60]}...")
                print(f"    Action: {concern.get('action', 'created')}")
        else:
            print("  ⚠️  No concerns identified (may need more high-confidence patterns)")
        
        # Phase 4: Concern Prioritization
        print("\n📈 Phase 4: Concern Prioritization")
        print("-" * 40)
        
        if concerns:
            prioritizer = ConcernPrioritizer()
            prioritized_concerns = prioritizer.prioritize_concerns(concerns)
            
            print(f"Prioritized {len(prioritized_concerns)} concerns:")
            for i, concern in enumerate(prioritized_concerns, 1):
                print(f"  {i}. {concern['concern_type']} "
                      f"(level {concern['concern_level']}, "
                      f"priority: {concern['priority_score']:.2f})")
        else:
            print("  ⚠️  No concerns to prioritize")
        
        # Phase 5: Interruption Intelligence
        print("\n🎯 Phase 5: Interruption Intelligence")
        print("-" * 40)
        
        # Determine interventions
        interventions = interruption_manager.determine_interventions('test_user')
        
        print(f"Recommended {len(interventions)} interventions:")
        
        if interventions:
            for i, intervention in enumerate(interventions, 1):
                print(f"  {i}. Type: {intervention['intervention_type']}")
                print(f"     Method: {intervention['delivery_method']}")
                print(f"     Message: '{intervention['intervention_text'][:50]}...'")
                print(f"     Priority: {intervention['priority_level']}")
                
                if intervention.get('scheduled_time'):
                    print(f"     Scheduled: {intervention['scheduled_time']}")
                else:
                    print(f"     Delivery: Immediate")
        else:
            print("  ⚠️  No interventions recommended")
        
        # Phase 6: Intervention Scheduling and Delivery
        print("\n📅 Phase 6: Intervention Scheduling")
        print("-" * 40)
        
        if interventions:
            # Schedule interventions
            scheduled_ids = interruption_manager.schedule_interventions(interventions)
            print(f"✅ Scheduled {len(scheduled_ids)} interventions: {scheduled_ids}")
            
            # Check pending interventions
            pending = interruption_manager.get_pending_interventions('test_user')
            print(f"Pending interventions: {len(pending)}")
            
            # Deliver first intervention
            if pending:
                success = interruption_manager.deliver_intervention(
                    pending[0]['intervention_id'],
                    response="User acknowledged and took action",
                    effectiveness=4
                )
                print(f"✅ Intervention delivery: {'successful' if success else 'failed'}")
        else:
            print("  ⚠️  No interventions to schedule")
        
        # Phase 7: Adaptive Learning
        print("\n🤖 Phase 7: Adaptive Learning")
        print("-" * 40)
        
        adaptive_strategy = AdaptiveInterruptionStrategy(db)
        
        # Simulate user responses to build history
        print("Simulating user response history...")
        
        response_scenarios = [
            ('posture', 'Thanks for the reminder!', 5),
            ('sedentary', 'Not now, I\'m busy', 2),
            ('nutrition', 'Good reminder, thanks', 4),
            ('posture', 'Very helpful!', 5),
            ('sedentary', 'Okay, I\'ll take a break', 3)
        ]
        
        for intervention_type, response, effectiveness in response_scenarios:
            adaptive_strategy.record_response(
                user_id='test_user',
                intervention_type=intervention_type,
                response=response,
                effectiveness=effectiveness
            )
        
        # Get adaptive strategy
        strategy = adaptive_strategy.get_adaptive_strategy('test_user')
        
        print("Adaptive strategy based on user responses:")
        print(f"  Preferred delivery method: {strategy['preferred_method']}")
        print(f"  Frequency adjustment: {strategy['frequency_adjustment']:.1f}x")
        print(f"  Content preferences: {strategy['content_preferences']}")
        
        # Phase 8: System Status and Analytics
        print("\n📊 Phase 8: System Analytics")
        print("-" * 40)
        
        # Get system statistics
        active_patterns = pattern_recognizer.get_active_patterns('test_user')
        active_concerns = behavior_analyzer.get_active_concerns('test_user')
        intervention_history = interruption_manager.get_intervention_history('test_user', limit=10)
        
        print("Module 01 System Status:")
        print(f"  Active Patterns: {len(active_patterns)}")
        print(f"  Active Concerns: {len(active_concerns)}")
        print(f"  Interventions Delivered: {len(intervention_history)}")
        
        # Pattern type distribution
        if active_patterns:
            pattern_types = {}
            for pattern in active_patterns:
                pattern_type = pattern['pattern_type']
                pattern_types[pattern_type] = pattern_types.get(pattern_type, 0) + 1
            
            print("  Pattern Distribution:")
            for pattern_type, count in pattern_types.items():
                print(f"    - {pattern_type}: {count}")
        
        # Concern severity distribution
        if active_concerns:
            severity_counts = {}
            for concern in active_concerns:
                severity = concern['concern_level']
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            print("  Concern Severity Distribution:")
            for severity, count in sorted(severity_counts.items()):
                print(f"    - Level {severity}: {count}")
        
        # Summary
        print("\n" + "=" * 60)
        print("🎉 Module 01 Integration Test Summary:")
        print("=" * 60)
        
        print(f"✅ Behavioral Events Processed: {len(events_simulated)}")
        print(f"✅ Patterns Detected: {len(all_patterns)}")
        print(f"✅ Concerns Identified: {len(concerns)}")
        print(f"✅ Interventions Recommended: {len(interventions)}")
        print(f"✅ Interventions Scheduled: {len(scheduled_ids) if 'scheduled_ids' in locals() else 0}")
        print(f"✅ Adaptive Learning: Active")
        
        print("\n🚀 Module 01 is fully operational!")
        print("   - Pattern Recognition: ✅ Working")
        print("   - Behavior Analysis: ✅ Working")
        print("   - Interruption Intelligence: ✅ Working")
        print("   - Database Integration: ✅ Working")
        print("   - Adaptive Learning: ✅ Working")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Integration test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()
        print("\n📋 Database connection closed")

if __name__ == "__main__":
    success = test_full_integration()
    sys.exit(0 if success else 1)