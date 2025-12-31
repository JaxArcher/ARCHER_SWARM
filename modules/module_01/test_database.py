"""
Test script for Proactive Intelligence Database Schema
"""

import logging
import sys
from pathlib import Path

# Add module to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')

from database_schema import ProactiveIntelligenceDB

def test_database_schema():
    """Test the database schema functionality."""
    print("Testing Proactive Intelligence Database Schema...")
    
    # Initialize database
    db = ProactiveIntelligenceDB("test_proactive_intelligence.db")
    
    try:
        # Test 1: Log behavioral events
        print("\n1. Testing behavioral event logging...")
        event_id1 = db.log_behavioral_event(
            user_id="test_user",
            event_type="vision.posture.sitting",
            event_data={"posture": "sitting", "confidence": 0.95, "duration_seconds": 3600}
        )
        print(f"   ✓ Logged event {event_id1}")
        
        event_id2 = db.log_behavioral_event(
            user_id="test_user",
            event_type="vision.posture.bad",
            event_data={"posture": "slouching", "confidence": 0.88}
        )
        print(f"   ✓ Logged event {event_id2}")
        
        # Test 2: Retrieve behavioral events
        print("\n2. Testing behavioral event retrieval...")
        events = db.get_behavioral_events(user_id="test_user")
        print(f"   ✓ Retrieved {len(events)} events")
        for event in events:
            print(f"     - Event {event['event_id']}: {event['event_type']}")
        
        # Test 3: Create patterns
        print("\n3. Testing pattern creation...")
        pattern_id1 = db.create_pattern(
            user_id="test_user",
            pattern_type="sedentary",
            pattern_name="prolonged_sitting",
            description="User sits for extended periods",
            severity=2
        )
        print(f"   ✓ Created pattern {pattern_id1}")
        
        pattern_id2 = db.create_pattern(
            user_id="test_user",
            pattern_type="posture",
            pattern_name="poor_posture",
            description="User frequently has poor posture",
            severity=3
        )
        print(f"   ✓ Created pattern {pattern_id2}")
        
        # Test 4: Log pattern instances
        print("\n4. Testing pattern instance logging...")
        instance_id1 = db.log_pattern_instance(
            pattern_id=pattern_id1,
            event_id=event_id1,
            confidence=0.9,
            context_data={"duration_minutes": 60}
        )
        print(f"   ✓ Logged pattern instance {instance_id1}")
        
        instance_id2 = db.log_pattern_instance(
            pattern_id=pattern_id2,
            event_id=event_id2,
            confidence=0.85
        )
        print(f"   ✓ Logged pattern instance {instance_id2}")
        
        # Test 5: Create concerns
        print("\n5. Testing concern creation...")
        concern_id1 = db.create_concern(
            user_id="test_user",
            concern_type="health",
            concern_level=2,
            description="User has been sitting too long without breaks"
        )
        print(f"   ✓ Created concern {concern_id1}")
        
        # Test 6: Link concerns to patterns
        print("\n6. Testing concern-pattern linking...")
        db.link_concern_to_pattern(concern_id1, pattern_id1, relevance=0.9)
        print(f"   ✓ Linked concern {concern_id1} to pattern {pattern_id1}")
        
        # Test 7: Schedule interventions
        print("\n7. Testing intervention scheduling...")
        intervention_id1 = db.schedule_intervention(
            concern_id=concern_id1,
            user_id="test_user",
            intervention_type="reminder",
            intervention_text="It's been a while since you took a break. Would you like to stretch or walk around?",
            delivery_method="voice"
        )
        print(f"   ✓ Scheduled intervention {intervention_id1}")
        
        # Test 8: Retrieve data
        print("\n8. Testing data retrieval...")
        
        # Get patterns
        patterns = db.get_patterns(user_id="test_user")
        print(f"   ✓ Found {len(patterns)} patterns for user")
        
        # Get open concerns
        concerns = db.get_open_concerns(user_id="test_user")
        print(f"   ✓ Found {len(concerns)} open concerns for user")
        
        # Get pending interventions
        interventions = db.get_pending_interventions(user_id="test_user")
        print(f"   ✓ Found {len(interventions)} pending interventions for user")
        
        # Get detection rules
        rules = db.get_detection_rules()
        print(f"   ✓ Found {len(rules)} detection rules")
        
        # Test 9: Update and resolve
        print("\n9. Testing updates and resolution...")
        
        # Update pattern
        db.update_pattern(pattern_id1, detection_count=2, confidence=0.8)
        print(f"   ✓ Updated pattern {pattern_id1}")
        
        # Mark intervention as delivered
        db.mark_intervention_delivered(intervention_id1, response="User took a break")
        print(f"   ✓ Marked intervention {intervention_id1} as delivered")
        
        # Resolve concern
        db.resolve_concern(concern_id1, resolution_notes="User responded positively to intervention")
        print(f"   ✓ Resolved concern {concern_id1}")
        
        print("\n✅ All database tests passed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()
    
    return True

if __name__ == "__main__":
    success = test_database_schema()
    sys.exit(0 if success else 1)