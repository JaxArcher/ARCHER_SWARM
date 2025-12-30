"""
Test Federated Learning for ARCHER

Tests federated learning framework, model aggregation, and client updates.
"""

import unittest
import sys
import time
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agents.federated_learning import FederatedLearningManager, FederatedUpdate, FederatedModel


class TestFederatedLearningManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Use test config file
        self.test_config = "test_federated_config.json"
        self.test_state = "test_federated_state.json"
        
        # Clean up any existing test files
        for file in [self.test_config, self.test_state]:
            if os.path.exists(file):
                os.remove(file)
        
        # Create manager
        self.manager = FederatedLearningManager(self.test_config)
    
    def tearDown(self):
        """Clean up test files."""
        for file in [self.test_config, self.test_state]:
            if os.path.exists(file):
                os.remove(file)
    
    def test_initialization(self):
        """Test manager initialization."""
        self.assertIsNotNone(self.manager)
        self.assertIsNotNone(self.manager.config)
        self.assertFalse(self.manager.config["enabled"])  # Should be False by default
        self.assertIsNone(self.manager.current_model)
        self.assertEqual(len(self.manager.client_updates), 0)
    
    def test_enable_disable_federated_learning(self):
        """Test enabling and disabling federated learning."""
        # Enable
        success = self.manager.enable_federated_learning(True, "http://test-server.com")
        self.assertTrue(success)
        self.assertTrue(self.manager.config["enabled"])
        self.assertEqual(self.manager.config["server_url"], "http://test-server.com")
        
        # Disable
        success = self.manager.disable_federated_learning()
        self.assertTrue(success)
        self.assertFalse(self.manager.config["enabled"])
    
    def test_client_id_generation(self):
        """Test client ID generation."""
        # Client ID should be generated on init
        client_id = self.manager.config["client_id"]
        self.assertIsNotNone(client_id)
        self.assertGreater(len(client_id), 10)
        
        # Should be consistent
        manager2 = FederatedLearningManager("test_config2.json")
        self.assertNotEqual(self.manager.config["client_id"], manager2.config["client_id"])
        
        # Clean up
        if os.path.exists("test_config2.json"):
            os.remove("test_config2.json")
        if os.path.exists("federated_state.json"):
            os.remove("federated_state.json")
    
    def test_base_model_initialization(self):
        """Test base model initialization."""
        # Enable federated learning first
        self.manager.enable_federated_learning(True)
        
        # Initialize base model
        success = self.manager.initialize_base_model()
        self.assertTrue(success)
        self.assertIsNotNone(self.manager.current_model)
        self.assertEqual(self.manager.current_model.model_id, "archer_core")
        self.assertEqual(self.manager.current_model.version, "1.0")
        
        # Check parameters
        params = self.manager.current_model.parameters
        self.assertIn("learning_rate", params)
        self.assertIn("batch_size", params)
        self.assertIn("performance", params)
    
    def test_local_improvement_recording(self):
        """Test recording local improvements."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Record improvements
        success1 = self.manager.record_local_improvement(
            "learning_rate", 0.001, 0.0015, "performance", 0.05
        )
        
        success2 = self.manager.record_local_improvement(
            "batch_size", 32, 64, "memory", 0.1
        )
        
        self.assertTrue(success1)
        self.assertTrue(success2)
        self.assertEqual(len(self.manager.local_improvements), 2)
        
        # Check improvements were recorded
        self.assertIn("learning_rate", self.manager.local_improvements)
        self.assertIn("batch_size", self.manager.local_improvements)
    
    def test_federated_update_generation(self):
        """Test federated update generation."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Record some improvements
        self.manager.record_local_improvement("param1", 0.5, 0.6, "performance", 0.1)
        self.manager.record_local_improvement("param2", 10, 12, "accuracy", 0.2)
        
        # Generate update
        update = self.manager.generate_federated_update()
        
        self.assertIsNotNone(update)
        self.assertEqual(update.client_id, self.manager.config["client_id"])
        self.assertGreater(update.update_size, 0)
        self.assertGreater(len(update.model_updates), 0)
        
        # Check update content
        self.assertIn("param1", update.model_updates)
        self.assertIn("param2", update.model_updates)
        
        # Check that local improvements were cleared
        self.assertEqual(len(self.manager.local_improvements), 0)
    
    def test_update_serialization(self):
        """Test update serialization and deserialization."""
        # Create a test update
        test_update = FederatedUpdate(
            client_id="test_client",
            timestamp=time.time(),
            model_updates={"param1": {"type": "numeric", "difference": 0.1}},
            data_hash="abc123",
            update_size=100,
            metadata={"model_id": "test_model", "version": "1.0"}
        )
        
        # Serialize
        serialized = test_update.to_dict()
        
        # Deserialize
        deserialized = FederatedUpdate.from_dict(serialized)
        
        # Check equality
        self.assertEqual(test_update.client_id, deserialized.client_id)
        self.assertEqual(test_update.data_hash, deserialized.data_hash)
        self.assertEqual(test_update.model_updates, deserialized.model_updates)
        self.assertEqual(test_update.metadata, deserialized.metadata)
    
    def test_model_serialization(self):
        """Test model serialization and deserialization."""
        # Create a test model
        test_model = FederatedModel(
            model_id="test_model",
            version="1.0",
            parameters={"learning_rate": 0.001, "batch_size": 32},
            timestamp=time.time(),
            contributing_clients=1,
            metadata={"initialized_by": "test_client"}
        )
        
        # Serialize
        serialized = test_model.to_dict()
        
        # Deserialize
        deserialized = FederatedModel.from_dict(serialized)
        
        # Check equality
        self.assertEqual(test_model.model_id, deserialized.model_id)
        self.assertEqual(test_model.version, deserialized.version)
        self.assertEqual(test_model.parameters, deserialized.parameters)
        self.assertEqual(test_model.contributing_clients, deserialized.contributing_clients)
    
    def test_update_aggregation(self):
        """Test aggregating multiple client updates."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Create multiple client updates
        updates = []
        
        for i in range(3):
            # Create virtual client
            virtual_manager = FederatedLearningManager(f"virtual_config_{i}.json")
            virtual_manager.enable_federated_learning(True)
            virtual_manager.initialize_base_model()
            
            # Record improvement
            virtual_manager.record_local_improvement(
                "learning_rate", 
                0.001, 
                0.001 + (i + 1) * 0.0002,  # Different improvements
                "performance"
            )
            
            # Generate update
            update = virtual_manager.generate_federated_update()
            if update:
                updates.append(update)
            
            # Clean up virtual manager files
            for file in [f"virtual_config_{i}.json", "federated_state.json"]:
                if os.path.exists(file):
                    os.remove(file)
        
        # Should have 3 updates
        self.assertEqual(len(updates), 3)
        
        # Aggregate updates
        aggregated_model = self.manager.aggregate_updates(updates)
        
        self.assertIsNotNone(aggregated_model)
        self.assertEqual(aggregated_model.contributing_clients, 3)
        self.assertNotEqual(aggregated_model.version, "1.0")  # Should be new version
        
        # Check that aggregation produced reasonable parameters
        self.assertIn("learning_rate", aggregated_model.parameters)
        aggregated_lr = aggregated_model.parameters["learning_rate"]
        self.assertGreater(aggregated_lr, 0.001)
        self.assertLess(aggregated_lr, 0.0017)  # Should be average of improvements
    
    def test_model_application(self):
        """Test applying federated model."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Create a new model
        new_model = FederatedModel(
            model_id="archer_core",
            version="1.1",
            parameters={
                "learning_rate": 0.0015,
                "batch_size": 64,
                "new_param": "added"
            },
            timestamp=time.time(),
            contributing_clients=3,
            metadata={"aggregation_method": "fedavg"}
        )
        
        # Apply model
        success = self.manager.apply_federated_model(new_model)
        
        self.assertTrue(success)
        self.assertEqual(self.manager.current_model.version, "1.1")
        self.assertEqual(self.manager.current_model.parameters["learning_rate"], 0.0015)
        self.assertIn("new_param", self.manager.current_model.parameters)
        
        # Check model history
        self.assertEqual(len(self.manager.model_history), 2)  # Original + new
    
    def test_federated_stats(self):
        """Test federated learning statistics."""
        # Setup
        self.manager.enable_federated_learning(True, "http://example.com")
        self.manager.set_client_name("TestClient")
        self.manager.initialize_base_model()
        
        # Add some updates
        self.manager.record_local_improvement("param1", 1.0, 1.1, "test")
        update = self.manager.generate_federated_update()
        
        # Get stats
        stats = self.manager.get_federated_stats()
        
        # Verify stats
        self.assertTrue(stats["enabled"])
        self.assertEqual(stats["client_name"], "TestClient")
        self.assertTrue(stats["server_configured"])
        self.assertEqual(stats["updates_generated"], 1)
        self.assertEqual(stats["model_history_count"], 1)
        
        # Check current model info
        self.assertTrue(stats["current_model"]["available"])
        self.assertEqual(stats["current_model"]["model_id"], "archer_core")
    
    def test_model_history(self):
        """Test model history tracking."""
        # Setup
        self.manager.enable_federated_learning(True)
        
        # Initialize with version 1.0
        self.manager.initialize_base_model(version="1.0")
        
        # Apply version 1.1
        model_1_1 = FederatedModel(
            model_id="archer_core",
            version="1.1",
            parameters={"lr": 0.0015},
            timestamp=time.time(),
            contributing_clients=2,
            metadata={}
        )
        self.manager.apply_federated_model(model_1_1)
        
        # Apply version 1.2
        model_1_2 = FederatedModel(
            model_id="archer_core",
            version="1.2",
            parameters={"lr": 0.0016},
            timestamp=time.time(),
            contributing_clients=3,
            metadata={}
        )
        self.manager.apply_federated_model(model_1_2)
        
        # Get history
        history = self.manager.get_model_history()
        
        self.assertEqual(len(history), 3)
        self.assertEqual(history[0]["version"], "1.0")
        self.assertEqual(history[1]["version"], "1.1")
        self.assertEqual(history[2]["version"], "1.2")
    
    def test_model_rollback(self):
        """Test rolling back to previous model version."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model(version="1.0")
        
        # Apply version 1.1
        model_1_1 = FederatedModel(
            model_id="archer_core",
            version="1.1",
            parameters={"lr": 0.0015},
            timestamp=time.time(),
            contributing_clients=2,
            metadata={}
        )
        self.manager.apply_federated_model(model_1_1)
        
        # Apply version 1.2
        model_1_2 = FederatedModel(
            model_id="archer_core",
            version="1.2",
            parameters={"lr": 0.0016},
            timestamp=time.time(),
            contributing_clients=3,
            metadata={}
        )
        self.manager.apply_federated_model(model_1_2)
        
        # Verify current version
        self.assertEqual(self.manager.current_model.version, "1.2")
        
        # Rollback to 1.1
        success = self.manager.rollback_model("1.1")
        self.assertTrue(success)
        self.assertEqual(self.manager.current_model.version, "1.1")
        self.assertEqual(self.manager.current_model.parameters["lr"], 0.0015)
    
    def test_state_persistence(self):
        """Test state persistence across manager instances."""
        # Setup first manager
        self.manager.enable_federated_learning(True)
        self.manager.set_client_name("PersistentClient")
        self.manager.initialize_base_model()
        
        # Add improvement and generate update
        self.manager.record_local_improvement("test_param", 1.0, 1.5, "test")
        update = self.manager.generate_federated_update()
        
        # Create new manager with same config
        new_manager = FederatedLearningManager(self.test_config)
        
        # Check that state was loaded
        self.assertTrue(new_manager.config["enabled"])
        self.assertEqual(new_manager.config["client_name"], "PersistentClient")
        self.assertIsNotNone(new_manager.current_model)
        self.assertEqual(len(new_manager.client_updates), 1)
        
        # Check update content
        loaded_update = new_manager.client_updates[0]
        self.assertEqual(loaded_update.client_id, update.client_id)
    
    def test_clear_local_data(self):
        """Test clearing local federated data."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Add some data
        self.manager.record_local_improvement("param1", 1.0, 1.1, "test")
        self.manager.generate_federated_update()
        
        # Verify data exists
        self.assertGreater(len(self.manager.client_updates), 0)
        
        # Clear data
        success = self.manager.clear_local_data()
        self.assertTrue(success)
        self.assertEqual(len(self.manager.client_updates), 0)
        self.assertEqual(len(self.manager.local_improvements), 0)
    
    def test_simulate_federated_learning(self):
        """Test federated learning simulation."""
        # Setup
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Run simulation with 3 virtual clients
        result = self.manager.simulate_federated_learning(3)
        
        self.assertTrue(result["success"])
        self.assertEqual(result["virtual_clients"], 3)
        self.assertEqual(result["aggregated_model"]["contributing_clients"], 3)
        
        # Check that model was updated
        self.assertNotEqual(self.manager.current_model.version, "1.0")
        self.assertEqual(len(self.manager.model_history), 2)


class TestFederatedUpdateAggregation(unittest.TestCase):
    """Test update aggregation scenarios."""
    
    def setUp(self):
        self.manager = FederatedLearningManager("test_agg_config.json")
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Clean up
        if os.path.exists("test_agg_state.json"):
            os.remove("test_agg_state.json")
    
    def tearDown(self):
        for file in ["test_agg_config.json", "test_agg_state.json"]:
            if os.path.exists(file):
                os.remove(file)
    
    def test_numeric_parameter_aggregation(self):
        """Test aggregation of numeric parameter updates."""
        # Create updates with different numeric improvements
        updates = []
        
        for i in range(5):
            # Create virtual managers
            virtual_manager = FederatedLearningManager(f"virtual_{i}.json")
            virtual_manager.enable_federated_learning(True)
            virtual_manager.initialize_base_model()
            
            # Each client improves learning rate differently
            improvement = 0.0001 * (i + 1)
            virtual_manager.record_local_improvement(
                "learning_rate", 
                0.001, 
                0.001 + improvement,
                "performance"
            )
            
            update = virtual_manager.generate_federated_update()
            if update:
                updates.append(update)
            
            # Clean up
            for file in [f"virtual_{i}.json", "federated_state.json"]:
                if os.path.exists(file):
                    os.remove(file)
        
        # Aggregate
        aggregated_model = self.manager.aggregate_updates(updates)
        
        self.assertIsNotNone(aggregated_model)
        
        # Calculate expected average improvement
        expected_lr = 0.001 + sum(0.0001 * (i + 1) for i in range(5)) / 5
        actual_lr = aggregated_model.parameters["learning_rate"]
        
        self.assertAlmostEqual(actual_lr, expected_lr, places=6)
    
    def test_insufficient_clients_for_aggregation(self):
        """Test aggregation with insufficient clients."""
        # Create only 2 updates (need 3 by default)
        updates = []
        
        for i in range(2):
            virtual_manager = FederatedLearningManager(f"virtual_{i}.json")
            virtual_manager.enable_federated_learning(True)
            virtual_manager.initialize_base_model()
            
            virtual_manager.record_local_improvement("param1", 1.0, 1.1, "test")
            update = virtual_manager.generate_federated_update()
            if update:
                updates.append(update)
            
            # Clean up
            for file in [f"virtual_{i}.json", "federated_state.json"]:
                if os.path.exists(file):
                    os.remove(file)
        
        # Try to aggregate
        result = self.manager.aggregate_updates(updates)
        
        # Should fail due to insufficient clients
        self.assertIsNone(result)
    
    def test_model_version_mismatch(self):
        """Test aggregation with model version mismatches."""
        # Create updates with different base versions
        updates = []
        
        # First update with version 1.0
        virtual_manager1 = FederatedLearningManager("virtual_1.json")
        virtual_manager1.enable_federated_learning(True)
        virtual_manager1.initialize_base_model(version="1.0")
        virtual_manager1.record_local_improvement("param1", 1.0, 1.1, "test")
        update1 = virtual_manager1.generate_federated_update()
        
        # Second update with version 2.0 (different!)
        virtual_manager2 = FederatedLearningManager("virtual_2.json")
        virtual_manager2.enable_federated_learning(True)
        virtual_manager2.initialize_base_model(version="2.0")
        virtual_manager2.record_local_improvement("param1", 1.0, 1.2, "test")
        update2 = virtual_manager2.generate_federated_update()
        
        updates = [update1, update2] if update1 and update2 else []
        
        # Try to aggregate
        result = self.manager.aggregate_updates(updates)
        
        # Should fail due to version mismatch
        self.assertIsNone(result)
        
        # Clean up
        for file in ["virtual_1.json", "virtual_2.json", "federated_state.json"]:
            if os.path.exists(file):
                os.remove(file)


class TestFederatedLearningEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def setUp(self):
        self.manager = FederatedLearningManager("test_edge_config.json")
        
        # Clean up
        if os.path.exists("test_edge_state.json"):
            os.remove("test_edge_state.json")
    
    def tearDown(self):
        for file in ["test_edge_config.json", "test_edge_state.json"]:
            if os.path.exists(file):
                os.remove(file)
    
    def test_operations_when_disabled(self):
        """Test that operations fail gracefully when federated learning is disabled."""
        # Try operations when disabled
        success = self.manager.initialize_base_model()
        self.assertFalse(success)
        
        success = self.manager.record_local_improvement("param1", 1.0, 1.1)
        self.assertFalse(success)
        
        update = self.manager.generate_federated_update()
        self.assertIsNone(update)
    
    def test_no_base_model_operations(self):
        """Test operations when no base model is initialized."""
        # Enable but don't initialize base model
        self.manager.enable_federated_learning(True)
        
        # Try operations
        success = self.manager.record_local_improvement("param1", 1.0, 1.1)
        self.assertFalse(success)
        
        update = self.manager.generate_federated_update()
        self.assertIsNone(update)
    
    def test_empty_local_improvements(self):
        """Test generating update with no local improvements."""
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Generate update with no improvements
        update = self.manager.generate_federated_update()
        
        self.assertIsNone(update)
    
    def test_rollback_nonexistent_version(self):
        """Test rolling back to non-existent version."""
        self.manager.enable_federated_learning(True)
        self.manager.initialize_base_model()
        
        # Try to rollback to non-existent version
        success = self.manager.rollback_model("99.9")
        
        self.assertFalse(success)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)