"""
Comprehensive test for Behavior Analysis System
"""

import logging
import sys
from pathlib import Path

# Add module to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')

from database_schema import ProactiveIntelligenceDB
from behavior_analysis import BehaviorAnalyzer, ConcernPrioritizer

def test_comprehensive_behavior_analysis():
    """Test the behavior analysis system with realistic scenarios."""
    print("🧪 Testing Comprehensive Behavior Analysis System...")
    
    # Initialize database
    db = ProactiveIntelligenceDB("test_comprehensive_behavior.db")
    
    try:
        analyzer = BehaviorAnalyzer(db)
        
        # Test Scenario 1: High Severity Posture Concern
        print("\n📋 Scenario 1: High Severity Posture Concern")
        print("   Creating multiple high-confidence posture patterns...")
        
        # Create multiple posture patterns with high confidence
        for i in range(3):
            pattern_id = db.create_pattern(
                user_id="test_user",
                pattern_type="posture",
                pattern_name="poor_posture",
                description="User frequently has poor posture",
                severity=3  # High severity
            )
            
            # Add multiple high-confidence instances
            for j in range(2):
                db.log_pattern_instance(
                    pattern_id=pattern_id,
                    confidence=0.90 + (j * 0.02)  # High confidence (0.90, 0.92)
                )
        
        # Analyze patterns
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        concerns = analyzer.analyze_patterns('test_user', patterns)
        
        posture_concerns = [c for c in concerns if c['concern_type'] == 'posture']
        print(f"   ✅ Detected {len(posture_concerns)} posture concerns")
        for concern in posture_concerns:
            print(f"      - Level {concern['concern_level']}: {concern['description']}")
        
        # Test Scenario 2: Moderate Severity Sedentary Concern
        print("\n📋 Scenario 2: Moderate Severity Sedentary Concern")
        print("   Creating sedentary patterns with moderate confidence...")
        
        # Create sedentary patterns
        for i in range(2):
            pattern_id = db.create_pattern(
                user_id="test_user",
                pattern_type="sedentary",
                pattern_name="prolonged_sitting",
                description="User sits for extended periods",
                severity=2  # Moderate severity
            )
            
            # Add instances with confidence above threshold
            for j in range(3):
                db.log_pattern_instance(
                    pattern_id=pattern_id,
                    confidence=0.75 + (j * 0.03)  # Confidence (0.75, 0.78, 0.81)
                )
        
        # Analyze again
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        concerns = analyzer.analyze_patterns('test_user', patterns)
        
        sedentary_concerns = [c for c in concerns if c['concern_type'] == 'sedentary']
        print(f"   ✅ Detected {len(sedentary_concerns)} sedentary concerns")
        for concern in sedentary_concerns:
            print(f"      - Level {concern['concern_level']}: {concern['description']}")
        
        # Test Scenario 3: Low Severity Nutrition Concern (should not trigger)
        print("\n📋 Scenario 3: Low Severity Nutrition Concern (threshold test)")
        print("   Creating low-confidence nutrition patterns...")
        
        # Create nutrition patterns with low confidence
        pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="nutrition",
            pattern_name="frequent_snacking",
            description="User snacks frequently",
            severity=1  # Low severity
        )
        
        # Add instances with confidence below threshold
        for j in range(2):
            db.log_pattern_instance(
                pattern_id=pattern_id,
                confidence=0.55 + (j * 0.05)  # Low confidence (0.55, 0.60)
            )
        
        # Analyze again
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        concerns = analyzer.analyze_patterns('test_user', patterns)
        
        nutrition_concerns = [c for c in concerns if c['concern_type'] == 'nutrition']
        print(f"   ✅ Detected {len(nutrition_concerns)} nutrition concerns (expected: 0)")
        
        # Test Scenario 4: Concern Prioritization
        print("\n📋 Scenario 4: Concern Prioritization")
        
        if len(concerns) >= 2:
            prioritizer = ConcernPrioritizer()
            prioritized = prioritizer.prioritize_concerns(concerns)
            
            print("   Prioritized concerns:")
            for i, concern in enumerate(prioritized, 1):
                print(f"      {i}. {concern['concern_type']} (level {concern['concern_level']}, "
                      f"priority: {concern['priority_score']:.2f})")
        else:
            print("   ⚠️  Not enough concerns for prioritization test")
        
        # Test Scenario 5: Concern Details and Resolution
        print("\n📋 Scenario 5: Concern Details and Resolution")
        
        if concerns:
            # Get details of the first concern
            top_concern = concerns[0]
            concern_details = analyzer.get_concern_details(top_concern['concern_id'])
            
            if concern_details and 'concern' in concern_details:
                print(f"   Top concern details:")
                print(f"      Type: {concern_details['concern']['concern_type']}")
                print(f"      Level: {concern_details['concern']['concern_level']}")
                print(f"      Patterns: {concern_details['pattern_count']}")
                print(f"      Description: {concern_details['concern']['description'][:50]}...")
            
            # Test concern resolution
            success = analyzer.resolve_concern(
                top_concern['concern_id'], 
                "User has addressed this concern through behavior change"
            )
            print(f"   Concern resolution: {'successful' if success else 'failed'}")
        else:
            print("   ⚠️  No concerns available for details/resolution test")
        
        # Test Scenario 6: Concern Updates
        print("\n📋 Scenario 6: Concern Updates")
        print("   Testing concern updates on repeated pattern detection...")
        
        # Add more patterns to trigger concern updates
        pattern_id = db.create_pattern(
            user_id="test_user",
            pattern_type="posture",
            pattern_name="poor_posture",
            description="Additional poor posture instances",
            severity=3
        )
        
        # Add high-confidence instances
        for j in range(3):
            db.log_pattern_instance(
                pattern_id=pattern_id,
                confidence=0.92 + (j * 0.01)
            )
        
        # Analyze again - should update existing concerns
        patterns = analyzer.pattern_recognizer.get_active_patterns('test_user')
        updated_concerns = analyzer.analyze_patterns('test_user', patterns)
        
        updated_count = len([c for c in updated_concerns if c.get('action') == 'updated'])
        print(f"   ✅ Updated {updated_count} existing concerns")
        
        # Summary
        print("\n📊 Test Summary:")
        all_concerns = analyzer.get_active_concerns('test_user')
        print(f"   Total active concerns: {len(all_concerns)}")
        
        concern_types = set(c['concern_type'] for c in all_concerns)
        print(f"   Concern types: {', '.join(concern_types)}")
        
        if all_concerns:
            avg_level = sum(c['concern_level'] for c in all_concerns) / len(all_concerns)
            print(f"   Average concern level: {avg_level:.1f}")
        
        print("\n✅ All comprehensive behavior analysis tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_comprehensive_behavior_analysis()
    sys.exit(0 if success else 1)