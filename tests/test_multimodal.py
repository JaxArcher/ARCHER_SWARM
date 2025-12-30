"""
Test Multimodal Agent for ARCHER

Tests vision-language model integration and functionality.
"""

import unittest
import sys
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from PIL import Image
import numpy as np
from agents.multimodal_agent import MultimodalAgent, SimpleMultimodalAgent, create_multimodal_agent


class TestMultimodalAgent(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Create test image
        self.test_image = Image.new('RGB', (224, 224), color='blue')
        
        # Create agent (will use fallback if models not available)
        self.agent = create_multimodal_agent()
        
        # Test text
        self.test_text = "a blue square"
        self.test_question = "What color is the image?"
    
    def test_initialization(self):
        """Test agent initialization."""
        self.assertIsNotNone(self.agent)
        self.assertTrue(hasattr(self.agent, 'get_capabilities'))
    
    def test_capabilities(self):
        """Test capabilities reporting."""
        caps = self.agent.get_capabilities()
        self.assertIsInstance(caps, dict)
        
        # Check required fields
        required_fields = ['clip_available', 'blip_available', 'device', 'initialized']
        for field in required_fields:
            self.assertIn(field, caps)
    
    def test_image_captioning(self):
        """Test image caption generation."""
        result = self.agent.generate_image_caption(self.test_image)
        
        self.assertIsInstance(result, dict)
        self.assertIn('caption', result)
        self.assertIn('success', result)
        self.assertIn('available', result)
        
        # If models are available, should have reasonable caption
        if result['available']:
            self.assertGreater(len(result['caption']), 5)
            self.assertIsInstance(result['caption'], str)
        else:
            # Fallback mode
            self.assertTrue(result['success'] or result['fallback'])
    
    def test_multimodal_analysis(self):
        """Test multimodal image-text analysis."""
        result = self.agent.analyze_image_text(self.test_image, self.test_text)
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('available', result)
        
        if result['available']:
            # Full functionality
            self.assertIn('similarity_score', result)
            self.assertIn('interpretation', result)
            self.assertIn('image_features', result)
            self.assertIn('text_features', result)
            
            # Check similarity score is reasonable
            score = result['similarity_score']
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 1)
        else:
            # Fallback mode
            self.assertFalse(result['success'])
            self.assertIn('error', result)
    
    def test_visual_qa(self):
        """Test visual question answering."""
        result = self.agent.visual_question_answering(self.test_image, self.test_question)
        
        self.assertIsInstance(result, dict)
        self.assertIn('answer', result)
        self.assertIn('success', result)
        self.assertIn('available', result)
        
        if result['available']:
            self.assertGreater(len(result['answer']), 3)
            self.assertIsInstance(result['answer'], str)
        else:
            self.assertFalse(result['success'])
    
    def test_multimodal_embedding(self):
        """Test multimodal embedding creation."""
        result = self.agent.create_multimodal_embedding(self.test_image, self.test_text)
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('available', result)
        
        if result['available']:
            self.assertIn('embedding', result)
            self.assertIn('image_embedding', result)
            self.assertIn('text_embedding', result)
            self.assertIn('embedding_dim', result)
            
            # Check embedding dimensions
            embedding = result['embedding']
            self.assertIsInstance(embedding, list)
            self.assertGreater(len(embedding), 0)
        else:
            self.assertFalse(result['success'])
    
    def test_scene_analysis(self):
        """Test comprehensive scene analysis."""
        result = self.agent.analyze_scene_with_context(self.test_image, self.test_text)
        
        self.assertIsInstance(result, dict)
        self.assertIn('timestamp', result)
        self.assertIn('visual_analysis', result)
        
        # Check visual analysis
        visual = result['visual_analysis']
        self.assertEqual(visual['width'], 224)
        self.assertEqual(visual['height'], 224)
    
    def test_fallback_agent(self):
        """Test fallback agent functionality."""
        fallback_agent = SimpleMultimodalAgent()
        
        # Test all methods return expected structure
        caption_result = fallback_agent.generate_image_caption(self.test_image)
        self.assertIn('fallback', caption_result)
        self.assertTrue(caption_result['fallback'])
        
        analysis_result = fallback_agent.analyze_image_text(self.test_image, self.test_text)
        self.assertIn('fallback', analysis_result)
        
        vqa_result = fallback_agent.visual_question_answering(self.test_image, self.test_question)
        self.assertIn('fallback', vqa_result)
        
        embedding_result = fallback_agent.create_multimodal_embedding(self.test_image, self.test_text)
        self.assertIn('fallback', embedding_result)
    
    def test_factory_function(self):
        """Test agent factory function."""
        # Test normal creation
        agent1 = create_multimodal_agent()
        self.assertIsNotNone(agent1)
        
        # Test fallback creation
        agent2 = create_multimodal_agent(use_fallback=True)
        self.assertIsInstance(agent2, SimpleMultimodalAgent)
        
        # Test capabilities
        caps1 = agent1.get_capabilities()
        caps2 = agent2.get_capabilities()
        
        self.assertNotEqual(caps1['fallback_mode'], caps2['fallback_mode'])


class TestMultimodalIntegration(unittest.TestCase):
    """Test multimodal integration scenarios."""
    
    def test_color_analysis(self):
        """Test color-based image analysis."""
        # Create different colored images
        colors = ['red', 'green', 'blue', 'yellow']
        results = []
        
        agent = create_multimodal_agent()
        
        for color in colors:
            img = Image.new('RGB', (224, 224), color=color)
            result = agent.analyze_image_text(img, f"a {color} square")
            results.append((color, result))
        
        # Check that we got results for all colors
        self.assertEqual(len(results), 4)
        
        # If models available, check similarity scores
        if results[0][1].get('available', False):
            for color, result in results:
                self.assertIn('similarity_score', result)
                # Similar colors should have higher similarity
                if color in ['red', 'green', 'blue']:  # Primary colors
                    self.assertGreater(result['similarity_score'], 0.3)
    
    def test_performance_metrics(self):
        """Test performance characteristics."""
        agent = create_multimodal_agent()
        
        # Test multiple operations
        start_time = time.time()
        
        for i in range(5):
            img = Image.new('RGB', (100, 100), color='white')
            agent.generate_image_caption(img)
        
        end_time = time.time()
        
        # Should complete reasonably quickly
        self.assertLess(end_time - start_time, 10)  # Less than 10 seconds for 5 operations


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)