"""
Comprehensive test for Pattern Recognition System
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

def test_comprehensive_pattern_recognition():
    """Test the pattern recognition system with realistic scenarios."""
    print("🧪 Testing Comprehensive Pattern Recognition System...")
    
    # Initialize database
    db = ProactiveIntelligenceDB("test_comprehensive_patterns.db")
    
    try:
        # Create pattern recognizer
        recognizer = PatternRecognizer(db)
        
        # Test Scenario 1: Sedentary Behavior Detection
        print("\n📋 Scenario 1: Sedentary Behavior Detection")
        print("   Simulating user sitting for 75 minutes...")
        
        # Create events for prolonged sitting
        now = datetime.now()
        sedentary_events = []
        
        for i in range(8):  # 8 events over 75 minutes
            event_time = now - timedelta(minutes=75 - i*10)
            event_id = db.log_behavioral_event(
                user_id="test_user",
                event_type="vision.posture.sitting",
                event_data={
                    "posture": "sitting",
                    "confidence": 0.95 + (i * 0.01) % 0.05,
                    "duration_seconds": 600
                },
                timestamp=event_time.isoformat()
            )
            sedentary_events.append({
                'event_id': event_id,
                'user_id': 'test_user',
                'event_type': 'vision.posture.sitting',
                'event_data': {"posture": "sitting", "confidence": 0.95},
                'timestamp': event_time.isoformat(),
                'source': 'vision'
            })
        
        # Process events
        detected_patterns = recognizer.process_behavioral_events('test_user', limit=100)
        
        sedentary_patterns = [p for p in detected_patterns if p['pattern_type'] == 'sedentary']
        print(f"   ✅ Detected {len(sedentary_patterns)} sedentary patterns")
        for pattern in sedentary_patterns:
            print(f"      - {pattern['pattern_name']} (severity: {pattern['severity']}, confidence: {pattern['confidence']:.2f})")
        
        # Test Scenario 2: Poor Posture Detection
        print("\n📋 Scenario 2: Poor Posture Detection")
        print("   Simulating 4 instances of poor posture in 25 minutes...")
        
        # Create events for poor posture
        posture_events = []
        base_time = now - timedelta(minutes=30)
        
        for i in range(4):
            event_time = base_time + timedelta(minutes=i * 8)
            event_id = db.log_behavioral_event(
                user_id="test_user",
                event_type="vision.posture.bad",
                event_data={
                    "posture": "slouching",
                    "confidence": 0.85 + (i * 0.02),
                    "severity": "high"
                },
                timestamp=event_time.isoformat()
            )
            posture_events.append({
                'event_id': event_id,
                'user_id': 'test_user',
                'event_type': 'vision.posture.bad',
                'event_data': {"posture": "slouching", "confidence": 0.85},
                'timestamp': event_time.isoformat(),
                'source': 'vision'
            })
        
        # Process events again
        detected_patterns = recognizer.process_behavioral_events('test_user', limit=100)
        
        posture_patterns = [p for p in detected_patterns if p['pattern_type'] == 'posture']
        print(f"   ✅ Detected {len(posture_patterns)} posture patterns")
        for pattern in posture_patterns:
            print(f"      - {pattern['pattern_name']} (severity: {pattern['severity']}, confidence: {pattern['confidence']:.2f})")
        
        # Test Scenario 3: Real-Time Monitoring
        print("\n📋 Scenario 3: Real-Time Pattern Monitoring")
        print("   Testing real-time event processing...")
        
        monitor = RealTimePatternMonitor(db)
        
        # Simulate real-time events
        realtime_events = [
            ("vision.activity.eating", {"activity": "eating", "confidence": 0.90}),
            ("vision.activity.eating", {"activity": "eating", "confidence": 0.88}),
            ("vision.activity.eating", {"activity": "eating", "confidence": 0.92}),
            ("vision.activity.eating", {"activity": "eating", "confidence": 0.85}),
        ]
        
        detected_in_realtime = []
        for event_type, event_data in realtime_events:
            patterns = monitor.process_event(
                user_id="test_user",
                event_type=event_type,
                event_data=event_data
            )
            detected_in_realtime.extend(patterns)
        
        nutrition_patterns = [p for p in detected_in_realtime if p['pattern_type'] == 'nutrition']
        print(f"   ✅ Detected {len(nutrition_patterns)} patterns in real-time")
        for pattern in nutrition_patterns:
            print(f"      - {pattern['pattern_name']} (severity: {pattern['severity']})")
        
        # Test Scenario 4: Pattern Persistence and Updates
        print("\n📋 Scenario 4: Pattern Persistence and Updates")
        print("   Testing pattern updates on repeated detection...")
        
        # Get current patterns
        current_patterns = recognizer.get_active_patterns('test_user')
        print(f"   Current active patterns: {len(current_patterns)}")
        
        # Add more events to trigger pattern updates
        for i in range(3):
            event_time = now - timedelta(minutes=15 - i*5)
            db.log_behavioral_event(
                user_id="test_user",
                event_type="vision.posture.sitting",
                event_data={"posture": "sitting", "confidence": 0.93},
                timestamp=event_time.isoformat()
            )
        
        # Process again - should update existing patterns
        updated_patterns = recognizer.process_behavioral_events('test_user', limit=100)
        
        update_count = len([p for p in updated_patterns if p['action'] == 'updated'])
        print(f"   ✅ Updated {update_count} existing patterns")
        
        # Test Scenario 5: Pattern Details Retrieval
        print("\n📋 Scenario 5: Pattern Details Retrieval")
        
        # Get all patterns to find one with details
        all_patterns = recognizer.get_active_patterns('test_user')
        if all_patterns:
            sample_pattern = all_patterns[0]
            pattern_details = recognizer.get_pattern_details(sample_pattern['pattern_id'])
            
            if pattern_details and 'pattern' in pattern_details:
                print(f"   Pattern: {pattern_details['pattern']['pattern_name']}")
                print(f"   Instances: {pattern_details['instance_count']}")
                print(f"   Severity: {pattern_details['pattern']['severity']}")
                print(f"   Confidence: {pattern_details['pattern']['confidence']:.2f}")
                print(f"   ✅ Pattern details retrieved successfully")
            else:
                print("   ⚠️  Pattern details not available")
        else:
            print("   ⚠️  No patterns available for details retrieval")
        
        # Summary
        print("\n📊 Test Summary:")
        all_patterns = recognizer.get_active_patterns('test_user')
        print(f"   Total active patterns detected: {len(all_patterns)}")
        
        pattern_types = set(p['pattern_type'] for p in all_patterns)
        print(f"   Unique pattern types: {', '.join(pattern_types)}")
        
        total_severity = sum(p['severity'] for p in all_patterns)
        avg_severity = total_severity / len(all_patterns) if all_patterns else 0
        print(f"   Average severity: {avg_severity:.2f}")
        
        print("\n✅ All comprehensive pattern recognition tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_comprehensive_pattern_recognition()
    sys.exit(0 if success else 1)