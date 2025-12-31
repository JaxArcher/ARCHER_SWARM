"""
MentalRoBERTa Connector for ARCHER SWARM 2.0

Connector for the MentalRoBERTa mental health analysis model.
Provides emotion detection, sentiment analysis, and mental health risk assessment.
"""

import logging
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class MentalRoBERTaConnector:
    """
    Connector for MentalRoBERTa model.
    
    MentalRoBERTa is a fine-tuned RoBERTa model for mental health analysis,
    capable of emotion detection, sentiment analysis, and risk assessment.
    """
    
    def __init__(self):
        """Initialize the MentalRoBERTa connector."""
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        self.model_path = os.getenv("MENTAL_ROBERTA_MODEL_PATH", "mental/roberta-base-mental")
        
        # Try to load the model
        self._load_model()

    def _load_model(self):
        """Load the MentalRoBERTa model and tokenizer."""
        try:
            # Check if transformers is available
            import transformers
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            
            logger.info(f"Loading MentalRoBERTa model from: {self.model_path}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            
            # Load model
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_path)
            
            # Check if model has the expected configuration
            if hasattr(self.model.config, 'id2label'):
                logger.info(f"Model labels: {self.model.config.id2label}")
            
            self.model_loaded = True
            logger.info("✓ MentalRoBERTa model loaded successfully")
            
        except ImportError:
            logger.error("Transformers library not available. Install with: pip install transformers")
            self.model_loaded = False
            
        except Exception as e:
            logger.error(f"Failed to load MentalRoBERTa model: {e}")
            self.model_loaded = False

    def is_available(self) -> bool:
        """Check if the MentalRoBERTa connector is available."""
        return self.model_loaded and self.model is not None and self.tokenizer is not None

    def analyze_emotion(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze emotion in text using MentalRoBERTa.
        
        Args:
            text: Input text to analyze
            context: Additional context (not used by MentalRoBERTa)
            
        Returns:
            Dictionary with emotion analysis results
        """
        if not self.is_available():
            raise RuntimeError("MentalRoBERTa model not available")
        
        try:
            import torch
            from transformers import pipeline
            
            # Create emotion analysis pipeline
            emotion_analyzer = pipeline(
                "text-classification",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1  # Use CPU
            )
            
            # Analyze the text
            results = emotion_analyzer(text)
            
            # Process results
            if isinstance(results, list) and len(results) > 0:
                result = results[0]
                
                # Map model output to our format
                emotion_mapping = {
                    "joy": "joy",
                    "sadness": "sadness", 
                    "anger": "anger",
                    "fear": "fear",
                    "love": "joy",
                    "surprise": "surprise",
                    "neutral": "neutral"
                }
                
                # Get the predicted emotion
                predicted_emotion = result.get("label", "neutral")
                confidence = result.get("score", 0.0)
                
                # Map to our emotion types
                mapped_emotion = emotion_mapping.get(predicted_emotion.lower(), "neutral")
                
                return {
                    "dominant_emotion": mapped_emotion,
                    "confidence": confidence,
                    "analysis_method": "mental_roberta",
                    "model_version": self.model_path,
                    "raw_results": results
                }
            else:
                return {
                    "dominant_emotion": "neutral",
                    "confidence": 0.5,
                    "analysis_method": "mental_roberta",
                    "model_version": self.model_path,
                    "message": "No clear emotion detected"
                }
                
        except Exception as e:
            logger.error(f"MentalRoBERTa emotion analysis failed: {e}")
            raise

    def assess_risk(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Assess mental health risk using MentalRoBERTa.
        
        Args:
            text: Input text to analyze
            context: Additional context
            
        Returns:
            Dictionary with risk assessment results
        """
        if not self.is_available():
            raise RuntimeError("MentalRoBERTa model not available")
        
        try:
            import torch
            from transformers import pipeline
            
            # For risk assessment, we might use a different pipeline
            # or additional processing on top of emotion analysis
            
            # First, get emotion analysis
            emotion_result = self.analyze_emotion(text)
            
            # Additional risk analysis (would be enhanced in full implementation)
            text_lower = text.lower()
            
            # Check for risk indicators
            risk_indicators = {
                "suicide_risk": ["kill myself", "end my life", "suicide", "no reason to live"],
                "self_harm": ["cut myself", "hurt myself", "self harm"],
                "hopelessness": ["hopeless", "no future", "can't go on"],
                "severe_depression": ["depressed", "worthless", "no hope"],
                "severe_anxiety": ["panic attack", "can't breathe", "heart racing"]
            }
            
            detected_risks = {}
            for risk_type, indicators in risk_indicators.items():
                detected_risks[risk_type] = any(indicator in text_lower for indicator in indicators)
            
            # Calculate risk score based on emotion and indicators
            risk_score = 0.0
            
            # Emotion-based risk
            emotion_risk = {
                "depressed": 0.7,
                "anxious": 0.6,
                "anger": 0.5,
                "fear": 0.6,
                "sadness": 0.4,
                "neutral": 0.1,
                "joy": 0.0
            }
            
            risk_score += emotion_risk.get(emotion_result["dominant_emotion"], 0.0) * emotion_result["confidence"]
            
            # Add risk from detected indicators
            risk_score += sum(detected_risks.values()) * 0.15
            
            # Cap at 1.0
            risk_score = min(risk_score, 1.0)
            
            # Determine risk level
            if risk_score > 0.7:
                risk_level = "high"
            elif risk_score > 0.4:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            return {
                "risk_level": risk_level,
                "risk_score": risk_score,
                "emotion_analysis": emotion_result,
                "detected_risks": detected_risks,
                "assessment_method": "mental_roberta_risk",
                "model_version": self.model_path,
                "recommendation": self._get_risk_recommendation(risk_level)
            }
            
        except Exception as e:
            logger.error(f"MentalRoBERTa risk assessment failed: {e}")
            raise

    def _get_risk_recommendation(self, risk_level: str) -> str:
        """Get recommendation based on risk level."""
        recommendations = {
            "low": "Continue monitoring. No immediate intervention needed.",
            "medium": "Increased monitoring recommended. Consider professional consultation.",
            "high": "IMMEDIATE INTERVENTION NEEDED. Connect with mental health professional urgently."
        }
        return recommendations.get(risk_level, recommendations["low"])

    def process_request(self, prompt: str, context: Optional[Dict] = None, **kwargs) -> Any:
        """
        Process a general request using MentalRoBERTa.
        
        Args:
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
            
        Returns:
            Model response
        """
        # Determine request type from context or kwargs
        request_type = kwargs.get("request_type", "emotion_analysis")
        
        if request_type == "emotion_analysis":
            return self.analyze_emotion(prompt, context)
        elif request_type == "risk_assessment":
            return self.assess_risk(prompt, context)
        else:
            # Default to emotion analysis
            return self.analyze_emotion(prompt, context)

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.is_available():
            return {"status": "not_available"}
        
        return {
            "status": "available",
            "model_path": self.model_path,
            "model_type": "mental_roberta",
            "is_local": True,
            "requires_auth": False,
            "capabilities": ["emotion_analysis", "risk_assessment"]
        }