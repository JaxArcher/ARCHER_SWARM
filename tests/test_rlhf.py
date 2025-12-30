"""
Test RLHF Feedback System for ARCHER

Tests feedback collection, management, and RLHF dataset generation.
"""

import unittest
import sys
import time
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agents.feedback_manager import FeedbackManager, UserFeedback


class TestFeedbackManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Use test file to avoid interfering with real data
        self.test_file = "test_feedback_data.json"
        self.manager = FeedbackManager(self.test_file)
        
        # Clean up any existing test file
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
    
    def tearDown(self):
        """Clean up test files."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
    
    def test_initialization(self):
        """Test manager initialization."""
        self.assertIsNotNone(self.manager)
        self.assertEqual(len(self.manager.feedback_store), 0)
        self.assertTrue(self.manager.feedback_enabled)
    
    def test_feedback_collection(self):
        """Test complete feedback collection workflow."""
        # Start interaction
        self.manager.start_interaction("test_1", "What is the weather today?")
        
        # Record response
        self.manager.record_response("The weather is sunny and 75 degrees.")
        
        # Collect explicit feedback
        feedback = self.manager.collect_explicit_feedback(
            score=0.9, 
            text="Very helpful and accurate!",
            tags=["weather", "helpful"]
        )
        
        # Verify feedback
        self.assertIsNotNone(feedback)
        self.assertEqual(feedback.feedback_score, 0.9)
        self.assertEqual(feedback.feedback_text, "Very helpful and accurate!")
        self.assertIn("weather", feedback.tags)
        self.assertIn("helpful", feedback.tags)
        
        # Check that feedback was stored
        self.assertEqual(len(self.manager.feedback_store), 1)
        
        # Verify file was created
        self.assertTrue(os.path.exists(self.test_file))
    
    def test_multiple_feedback_entries(self):
        """Test collecting multiple feedback entries."""
        # Add several feedback entries
        for i in range(5):
            self.manager.start_interaction(f"test_{i}", f"Question {i}?")
            self.manager.record_response(f"Answer {i}")
            
            score = 0.5 + i * 0.1  # Varying scores
            self.manager.collect_explicit_feedback(score, f"Feedback {i}")
        
        # Check count
        self.assertEqual(len(self.manager.feedback_store), 5)
        
        # Check stats
        stats = self.manager.get_feedback_stats()
        self.assertEqual(stats["count"], 5)
        self.assertGreater(stats["average_score"], 0.7)  # Average of 0.5 to 0.9
    
    def test_feedback_stats(self):
        """Test feedback statistics calculation."""
        # Add mixed feedback
        self.manager.start_interaction("pos1", "Good question")
        self.manager.record_response("Good answer")
        self.manager.collect_explicit_feedback(0.8, "Great!", ["positive"])
        
        self.manager.start_interaction("neg1", "Bad question")
        self.manager.record_response("Bad answer")
        self.manager.collect_explicit_feedback(-0.6, "Terrible!", ["negative"])
        
        self.manager.start_interaction("neut1", "Normal question")
        self.manager.record_response("Normal answer")
        self.manager.collect_explicit_feedback(0.1, "OK", ["neutral"])
        
        # Get stats
        stats = self.manager.get_feedback_stats()
        
        # Verify stats
        self.assertEqual(stats["count"], 3)
        self.assertEqual(stats["positive"], 1)
        self.assertEqual(stats["negative"], 1)
        self.assertEqual(stats["neutral"], 1)
        
        # Check averages
        self.assertAlmostEqual(stats["average_score"], (0.8 - 0.6 + 0.1) / 3, places=2)
        self.assertAlmostEqual(stats["average_positive_score"], 0.8, places=1)
        self.assertAlmostEqual(stats["average_negative_score"], -0.6, places=1)
    
    def test_rlhf_dataset_generation(self):
        """Test RLHF dataset generation."""
        # Add several feedback entries
        for i in range(10):
            self.manager.start_interaction(f"train_{i}", f"Input {i}")
            self.manager.record_response(f"Output {i}")
            score = -0.3 + i * 0.1  # Scores from -0.3 to 0.7
            self.manager.collect_explicit_feedback(score, f"Feedback {i}")
        
        # Generate dataset
        dataset = self.manager.generate_rlhf_dataset(min_score=-0.2)
        
        # Check dataset
        self.assertGreater(len(dataset), 0)
        self.assertLess(len(dataset), 10)  # Some filtered out by min_score
        
        # Check dataset structure
        for item in dataset:
            self.assertIn("prompt", item)
            self.assertIn("response", item)
            self.assertIn("reward", item)
            self.assertIn("feedback_text", item)
            self.assertIn("tags", item)
            self.assertIn("metadata", item)
            
            # Check that low scores were filtered
            self.assertGreaterEqual(item["reward"], -0.2)
    
    def test_recent_feedback(self):
        """Test getting recent feedback."""
        # Add several entries
        for i in range(15):
            self.manager.start_interaction(f"recent_{i}", f"Q{i}")
            self.manager.record_response(f"A{i}")
            self.manager.collect_explicit_feedback(0.5 + i * 0.05)
        
        # Get recent feedback
        recent = self.manager.get_recent_feedback(5)
        
        self.assertEqual(len(recent), 5)
        
        # Check that they're the most recent (highest IDs)
        for i, feedback in enumerate(recent):
            expected_id = f"fb_{14 - i}_14"  # Should be in reverse order
            self.assertTrue(feedback.feedback_id.startswith("fb_"))
    
    def test_feedback_by_interaction(self):
        """Test getting feedback by interaction ID."""
        # Add feedback for specific interactions
        interaction_ids = ["test_a", "test_b", "test_a"]  # test_a has 2 entries
        
        for i, int_id in enumerate(interaction_ids):
            self.manager.start_interaction(int_id, f"Question {i}")
            self.manager.record_response(f"Answer {i}")
            self.manager.collect_explicit_feedback(0.5 + i * 0.1)
        
        # Get feedback for test_a
        test_a_feedback = self.manager.get_feedback_by_interaction("test_a")
        
        self.assertEqual(len(test_a_feedback), 2)
        
        # Get feedback for test_b
        test_b_feedback = self.manager.get_feedback_by_interaction("test_b")
        
        self.assertEqual(len(test_b_feedback), 1)
    
    def test_feedback_serialization(self):
        """Test feedback serialization and deserialization."""
        # Create a feedback object
        feedback = UserFeedback(
            feedback_id="test_123",
            timestamp=time.time(),
            interaction_id="test_interaction",
            user_input="Test input",
            archer_response="Test response",
            feedback_score=0.8,
            feedback_text="Test feedback",
            tags=["test", "unit"],
            metadata={"test": "data"}
        )
        
        # Serialize
        serialized = feedback.to_dict()
        
        # Deserialize
        deserialized = UserFeedback.from_dict(serialized)
        
        # Check equality
        self.assertEqual(feedback.feedback_id, deserialized.feedback_id)
        self.assertEqual(feedback.feedback_score, deserialized.feedback_score)
        self.assertEqual(feedback.feedback_text, deserialized.feedback_text)
        self.assertEqual(feedback.tags, deserialized.tags)
        self.assertEqual(feedback.metadata, deserialized.metadata)
    
    def test_feedback_persistence(self):
        """Test feedback persistence across manager instances."""
        # Add feedback with first manager
        self.manager.start_interaction("persist_test", "Persistent question")
        self.manager.record_response("Persistent answer")
        self.manager.collect_explicit_feedback(0.95, "Persistent feedback")
        
        # Create new manager with same file
        new_manager = FeedbackManager(self.test_file)
        
        # Check that feedback was loaded
        self.assertEqual(len(new_manager.feedback_store), 1)
        
        feedback = new_manager.feedback_store[0]
        self.assertEqual(feedback.feedback_score, 0.95)
        self.assertEqual(feedback.feedback_text, "Persistent feedback")
    
    def test_feedback_disabled(self):
        """Test behavior when feedback collection is disabled."""
        # Disable feedback
        self.manager.enable_feedback_collection(False)
        
        # Try to collect feedback
        self.manager.start_interaction("disabled_test", "Test")
        self.manager.record_response("Test response")
        
        feedback = self.manager.collect_explicit_feedback(0.8, "Test feedback")
        
        # Should return None when disabled
        self.assertIsNone(feedback)
        
        # Should not have been stored
        self.assertEqual(len(self.manager.feedback_store), 0)
        
        # Re-enable
        self.manager.enable_feedback_collection(True)
        
        # Now should work
        self.manager.start_interaction("reenabled_test", "Test")
        self.manager.record_response("Test response")
        
        feedback = self.manager.collect_explicit_feedback(0.8, "Test feedback")
        
        self.assertIsNotNone(feedback)
        self.assertEqual(len(self.manager.feedback_store), 1)
    
    def test_export_feedback(self):
        """Test feedback export functionality."""
        # Add some feedback
        for i in range(3):
            self.manager.start_interaction(f"export_{i}", f"Q{i}")
            self.manager.record_response(f"A{i}")
            self.manager.collect_explicit_feedback(0.7 + i * 0.1)
        
        # Export to specific file
        export_file = "exported_feedback.json"
        result = self.manager.export_feedback("json", export_file)
        
        self.assertTrue(result["success"])
        self.assertEqual(result["format"], "json")
        self.assertEqual(result["feedback_count"], 3)
        
        # Check file exists
        self.assertTrue(os.path.exists(export_file))
        
        # Clean up
        os.remove(export_file)
    
    def test_clear_feedback(self):
        """Test clearing all feedback."""
        # Add feedback
        for i in range(5):
            self.manager.start_interaction(f"clear_{i}", f"Q{i}")
            self.manager.record_response(f"A{i}")
            self.manager.collect_explicit_feedback(0.6 + i * 0.1)
        
        # Verify added
        self.assertEqual(len(self.manager.feedback_store), 5)
        
        # Clear
        success = self.manager.clear_feedback()
        
        self.assertTrue(success)
        self.assertEqual(len(self.manager.feedback_store), 0)
        
        # Verify file is empty or reset
        if os.path.exists(self.test_file):
            with open(self.test_file, 'r') as f:
                content = f.read()
                self.assertEqual(content, "[]")


class TestImplicitFeedback(unittest.TestCase):
    """Test implicit feedback collection and analysis."""
    
    def setUp(self):
        self.manager = FeedbackManager("test_implicit_feedback.json")
        
        # Clean up
        if os.path.exists("test_implicit_feedback.json"):
            os.remove("test_implicit_feedback.json")
    
    def tearDown(self):
        if os.path.exists("test_implicit_feedback.json"):
            os.remove("test_implicit_feedback.json")
    
    def test_positive_implicit_feedback(self):
        """Test detection of positive implicit feedback."""
        # Test data with positive signals
        test_data = {
            "interaction_id": "implicit_pos",
            "user_input": "What's the weather?",
            "response": "It's sunny today.",
            "user_followup": "Thanks! That's great to hear. Perfect weather for a walk."
        }
        
        # Collect implicit feedback
        feedback = self.manager.collect_implicit_feedback(test_data)
        
        self.assertIsNotNone(feedback)
        self.assertGreater(feedback.feedback_score, 0)
        self.assertLessEqual(feedback.feedback_score, 0.5)  # Capped at 0.5
        self.assertIn("implicit", feedback.tags)
    
    def test_negative_implicit_feedback(self):
        """Test detection of negative implicit feedback."""
        # Test data with negative signals
        test_data = {
            "interaction_id": "implicit_neg",
            "user_input": "What's the weather?",
            "response": "It's rainy today.",
            "user_followup": "No, that's wrong. The weather is terrible and awful."
        }
        
        # Collect implicit feedback
        feedback = self.manager.collect_implicit_feedback(test_data)
        
        self.assertIsNotNone(feedback)
        self.assertLess(feedback.feedback_score, 0)
        self.assertGreaterEqual(feedback.feedback_score, -0.5)  # Capped at -0.5
        self.assertIn("implicit", feedback.tags)
    
    def test_neutral_implicit_feedback(self):
        """Test neutral feedback (no clear signal)."""
        # Test data with no clear signals
        test_data = {
            "interaction_id": "implicit_neutral",
            "user_input": "What's the weather?",
            "response": "It's cloudy today.",
            "user_followup": "I see. What about tomorrow?"
        }
        
        # Collect implicit feedback
        feedback = self.manager.collect_implicit_feedback(test_data)
        
        # Should return None for neutral
        self.assertIsNone(feedback)
    
    def test_implicit_feedback_sensitivity(self):
        """Test sensitivity of implicit feedback detection."""
        test_cases = [
            # (followup, expected_score_range)
            ("Thanks!", (0.05, 0.5)),
            ("Thank you very much!", (0.1, 0.5)),
            ("Great job!", (0.08, 0.5)),
            ("Perfect!", (0.08, 0.5)),
            ("That's correct", (0.07, 0.5)),
            ("No, that's wrong", (-0.5, -0.05)),
            ("Incorrect!", (-0.5, -0.05)),
            ("I hate this", (-0.5, -0.05)),
            ("This is terrible", (-0.5, -0.05)),
        ]
        
        for followup, expected_range in test_cases:
            test_data = {
                "interaction_id": f"sensitivity_{followup}",
                "user_input": "Test question",
                "response": "Test answer",
                "user_followup": followup
            }
            
            feedback = self.manager.collect_implicit_feedback(test_data)
            
            if feedback:
                score = feedback.feedback_score
                if expected_range[0] > 0:  # Positive
                    self.assertGreater(score, 0)
                    self.assertGreaterEqual(score, expected_range[0])
                    self.assertLessEqual(score, expected_range[1])
                else:  # Negative
                    self.assertLess(score, 0)
                    self.assertGreaterEqual(score, expected_range[0])
                    self.assertLessEqual(score, expected_range[1])


class TestFeedbackQualityMetrics(unittest.TestCase):
    """Test quality metrics and trend analysis."""
    
    def setUp(self):
        self.manager = FeedbackManager("test_quality_metrics.json")
        
        # Clean up
        if os.path.exists("test_quality_metrics.json"):
            os.remove("test_quality_metrics.json")
    
    def tearDown(self):
        if os.path.exists("test_quality_metrics.json"):
            os.remove("test_quality_metrics.json")
    
    def test_quality_metrics(self):
        """Test quality metrics calculation."""
        # Add varied feedback
        scores = [0.9, 0.8, 0.7, 0.6, 0.5, -0.3, -0.5, -0.2, 0.1, 0.2]
        
        for i, score in enumerate(scores):
            self.manager.start_interaction(f"quality_{i}", f"Q{i}")
            self.manager.record_response(f"A{i}")
            self.manager.collect_explicit_feedback(score, f"Feedback {i}")
        
        # Get quality metrics
        metrics = self.manager.get_quality_metrics()
        
        # Check calculations
        expected_avg = sum(scores) / len(scores)
        self.assertAlmostEqual(metrics["overall_quality_score"], expected_avg * 100, places=1)
        
        high_quality = sum(1 for s in scores if s >= 0.7)
        self.assertEqual(metrics["high_quality_responses"], high_quality)
        
        low_quality = sum(1 for s in scores if s <= -0.5)
        self.assertEqual(metrics["low_quality_responses"], low_quality)
        
        # Check quality assessment
        if metrics["overall_quality_score"] >= 60:
            self.assertEqual(metrics["quality_assessment"], "good")
    
    def test_feedback_trends(self):
        """Test feedback trend analysis."""
        # Add feedback over multiple days (simulated)
        base_time = time.time()
        
        for day in range(7):
            for i in range(3):  # 3 entries per day
                # Vary scores by day to create trend
                score = 0.5 + (day * 0.05) - (i * 0.1)
                
                # Set timestamp to different days
                day_time = base_time - (6 - day) * 24 * 60 * 60
                
                self.manager.start_interaction(f"trend_{day}_{i}", f"Q{day}_{i}")
                self.manager.record_response(f"A{day}_{i}")
                
                # Manually create feedback with specific timestamp
                feedback = UserFeedback(
                    feedback_id=f"fb_{day_time}_{i}",
                    timestamp=day_time,
                    interaction_id=f"trend_{day}_{i}",
                    user_input=f"Q{day}_{i}",
                    archer_response=f"A{day}_{i}",
                    feedback_score=score,
                    feedback_text=f"Feedback {day}_{i}"
                )
                self.manager.feedback_store.append(feedback)
        
        # Save to file
        self.manager._save_feedback()
        
        # Get trends for last 7 days
        trends = self.manager.get_feedback_trends(days=7)
        
        self.assertEqual(trends["days"], 7)
        self.assertEqual(trends["total_feedback"], 21)
        
        # Check trend data structure
        self.assertEqual(len(trends["trend_data"]), 7)
        
        for day_data in trends["trend_data"]:
            self.assertIn("day", day_data)
            self.assertIn("count", day_data)
            self.assertIn("avg_score", day_data)
            self.assertIn("positive", day_data)
            self.assertIn("negative", day_data)
            self.assertIn("positive_pct", day_data)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)