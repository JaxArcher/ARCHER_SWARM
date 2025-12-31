"""
Test script for Database Extensions - Module 07
"""

import logging
import tempfile
import os
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

from database_extensions import DatabaseExtensions
from database_migration import DatabaseMigration


def test_database_extensions():
    """Test all database extension functionality."""
    
    # Create a temporary database for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        print("=== Testing Database Extensions ===")
        
        # First, create the complete database schema using migration
        with DatabaseMigration(db_path=db_path) as migration:
            migration.create_complete_schema()
        
        # Initialize database extensions
        with DatabaseExtensions(db_path=db_path) as db_ext:
            
            # Test 1: User Baseline Profiles
            print("\n1. Testing User Baseline Profiles...")
            
            # Get default baselines
            baselines = db_ext.get_user_baseline("default")
            print(f"   Found {len(baselines)} default baseline profiles")
            
            # Update a baseline
            profile_id = db_ext.update_user_baseline(
                user_id="test_user",
                category="sleep",
                metric="average_sleep_duration",
                typical_value="540",  # 9 hours
                confidence=0.95,
                data_source="user_input"
            )
            print(f"   Updated baseline profile ID: {profile_id}")
            
            # Get user-specific baselines
            user_baselines = db_ext.get_user_baseline("test_user", category="sleep")
            print(f"   Found {len(user_baselines)} sleep baselines for test_user")
            
            # Test 2: Agent Effectiveness Tracking
            print("\n2. Testing Agent Effectiveness Tracking...")
            
            # Log agent effectiveness
            effectiveness_id = db_ext.log_agent_effectiveness(
                agent="trainer_agent",
                user_id="test_user",
                effectiveness_score=0.85,
                context="proactive_intervention",
                user_feedback="Helpful reminder about posture"
            )
            print(f"   Logged effectiveness ID: {effectiveness_id}")
            
            # Get effectiveness measurements
            measurements = db_ext.get_agent_effectiveness(agent="trainer_agent")
            print(f"   Found {len(measurements)} effectiveness measurements for trainer_agent")
            
            # Test 3: Intervention History
            print("\n3. Testing Intervention History...")
            
            # First, we need to create an intervention in the main table
            # (This would normally be done by the proactive intelligence system)
            cursor = db_ext.conn.cursor()
            cursor.execute("""
                INSERT INTO interventions 
                (user_id, intervention_type, intervention_text, 
                 delivery_method, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                "test_user",
                "proactive",
                "Remember to take a break and stretch",
                "voice",
                "delivered",
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            intervention_id = cursor.lastrowid
            db_ext.conn.commit()
            print(f"   Created test intervention ID: {intervention_id}")
            
            # Log intervention outcome
            history_id = db_ext.log_intervention_outcome(
                intervention_id=intervention_id,
                user_id="test_user",
                response="Thanks, I'll take a break now",
                effectiveness_score=4,
                follow_up_required=False
            )
            print(f"   Logged intervention outcome ID: {history_id}")
            
            # Get intervention history
            history = db_ext.get_intervention_history("test_user")
            print(f"   Found {len(history)} intervention history records")
            
            # Test 4: System Performance Metrics
            print("\n4. Testing System Performance Metrics...")
            
            # Log system metrics
            metric_id1 = db_ext.log_system_metric(
                metric_name="pattern_detection_latency",
                metric_value=125.5,
                component="pattern_recognition",
                notes="Average detection time in milliseconds"
            )
            
            metric_id2 = db_ext.log_system_metric(
                metric_name="database_query_time",
                metric_value=45.2,
                component="database",
                notes="Average query execution time"
            )
            print(f"   Logged system metrics: {metric_id1}, {metric_id2}")
            
            # Get system metrics
            metrics = db_ext.get_system_metrics()
            print(f"   Found {len(metrics)} system performance metrics")
            
            print("\n=== All Tests Completed Successfully ===")
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        raise
    
    finally:
        # Clean up temporary database
        if os.path.exists(db_path):
            os.unlink(db_path)
            print(f"\nCleaned up temporary database: {db_path}")


if __name__ == "__main__":
    test_database_extensions()