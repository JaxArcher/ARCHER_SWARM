"""
Mental Health Model for ARCHER SWARM 2.0

Provides specialized mental health analysis and support capabilities.
"""

import logging
from typing import Optional, Dict, Any
from enum import Enum

logger = logging.getLogger(__name__)


class EmotionType(Enum):
    """Enumeration of emotion types for mental health analysis."""
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    SURPRISE = "surprise"
    DISGUST = "disgust"
    NEUTRAL = "neutral"
    STRESSED = "stressed"
    ANXIOUS = "anxious"
    DEPRESSED = "depressed"


class MentalHealthModel:
    """
    Mental Health Model for ARCHER SWARM.
    
    Provides specialized capabilities for:
    - Emotion detection and analysis
    - Mental health risk assessment
    - Therapeutic response generation
    - Crisis detection and intervention
    """
    
    def __init__(self, connector=None):
        """Initialize the Mental Health Model."""
        self.connector = connector
        self.emotion_history = []
        self.risk_assessment_history = []
        self.safety_protocols_enabled = True
        
        logger.info("Mental Health Model initialized")

    def analyze_emotion(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze emotion in text using specialized mental health models.
        
        Args:
            text: Input text to analyze
            context: Additional context (user history, situation, etc.)
            
        Returns:
            Dictionary with emotion analysis results
        """
        if not self.connector:
            logger.warning("No mental health connector available")
            return self._basic_emotion_analysis(text)
        
        try:
            # Use the specialized model for analysis
            analysis = self.connector.analyze_emotion(text, context=context)
            
            # Store in history
            self._store_emotion_analysis(analysis)
            
            # Check for crisis situations
            crisis_level = self._assess_crisis_level(analysis)
            
            return {
                **analysis,
                "crisis_level": crisis_level,
                "analysis_method": "specialized_model"
            }
            
        except Exception as e:
            logger.error(f"Specialized emotion analysis failed: {e}")
            return self._basic_emotion_analysis(text)

    def _basic_emotion_analysis(self, text: str) -> Dict[str, Any]:
        """
        Basic emotion analysis fallback when specialized models are unavailable.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with basic emotion analysis
        """
        # Simple keyword-based analysis (would be enhanced in full implementation)
        text_lower = text.lower()
        
        emotion_scores = {
            "joy": text_lower.count("happy") + text_lower.count("joy") + text_lower.count("great"),
            "sadness": text_lower.count("sad") + text_lower.count("depressed") + text_lower.count("unhappy"),
            "anger": text_lower.count("angry") + text_lower.count("mad") + text_lower.count("furious"),
            "fear": text_lower.count("scared") + text_lower.count("afraid") + text_lower.count("fear"),
            "anxiety": text_lower.count("anxious") + text_lower.count("stressed") + text_lower.count("nervous"),
        }
        
        # Determine dominant emotion
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = min(emotion_scores[dominant_emotion] / len(text.split()) * 10, 1.0)
        
        return {
            "dominant_emotion": dominant_emotion,
            "emotion_scores": emotion_scores,
            "confidence": confidence,
            "analysis_method": "basic_keyword",
            "crisis_level": "low"
        }

    def _store_emotion_analysis(self, analysis: Dict[str, Any]):
        """Store emotion analysis in history for trend analysis."""
        import time
        from datetime import datetime
        
        analysis_record = {
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "analysis": analysis
        }
        
        self.emotion_history.append(analysis_record)
        
        # Keep last 100 analyses
        if len(self.emotion_history) > 100:
            self.emotion_history.pop(0)

    def _assess_crisis_level(self, analysis: Dict[str, Any]) -> str:
        """
        Assess crisis level based on emotion analysis.
        
        Args:
            analysis: Emotion analysis results
            
        Returns:
            Crisis level (low, medium, high, critical)
        """
        if not self.safety_protocols_enabled:
            return "low"
        
        dominant_emotion = analysis.get("dominant_emotion", "neutral")
        confidence = analysis.get("confidence", 0.0)
        
        # Check for crisis indicators
        crisis_indicators = [
            "suicide", "kill myself", "end it all", "can't go on",
            "hopeless", "no reason to live", "want to die"
        ]
        
        # This would be enhanced with more sophisticated analysis in production
        if dominant_emotion in ["depressed", "anxious"] and confidence > 0.8:
            return "medium"
        elif dominant_emotion in ["anger", "fear"] and confidence > 0.9:
            return "medium"
        else:
            return "low"

    def generate_therapeutic_response(
        self,
        emotion_analysis: Dict[str, Any],
        user_context: Optional[Dict] = None
    ) -> str:
        """
        Generate a therapeutic response based on emotion analysis.
        
        Args:
            emotion_analysis: Results from emotion analysis
            user_context: Additional user context
            
        Returns:
            Therapeutic response text
        """
        dominant_emotion = emotion_analysis.get("dominant_emotion", "neutral")
        crisis_level = emotion_analysis.get("crisis_level", "low")
        
        # Crisis response takes priority
        if crisis_level in ["high", "critical"]:
            return self._generate_crisis_response(dominant_emotion)
        
        # Generate appropriate therapeutic response
        responses = {
            "joy": [
                "I'm glad to hear you're feeling positive! What's bringing you joy today?",
                "That sounds wonderful! How can we build on this positive feeling?",
                "It's great that you're feeling happy. Would you like to explore what's contributing to this?"
            ],
            "sadness": [
                "I'm sorry you're feeling this way. Would you like to talk about what's bothering you?",
                "It's okay to feel sad sometimes. I'm here to listen if you want to share.",
                "Sadness can be overwhelming. Would it help to talk about what's on your mind?"
            ],
            "anger": [
                "I can see you're feeling angry. Would you like to explore what's causing this feeling?",
                "Anger is a natural emotion. Would it help to talk about what's frustrating you?",
                "I'm here to listen. Sometimes expressing anger in a safe space can be helpful."
            ],
            "fear": [
                "It's understandable to feel afraid. Would you like to talk about what's scaring you?",
                "Fear can be challenging. I'm here to support you. What's causing this fear?",
                "You're not alone with this fear. Would it help to explore it together?"
            ],
            "anxiety": [
                "Anxiety can be overwhelming. Would you like to try some grounding techniques together?",
                "I'm here to support you. Sometimes talking about anxiety can help reduce it.",
                "Anxiety is challenging but manageable. Would you like to explore coping strategies?"
            ],
            "stressed": [
                "Stress is common but can be managed. Would you like to talk about what's stressing you?",
                "I'm here to help. Sometimes just expressing stress can provide relief.",
                "Stress management is important. Would you like to explore some relaxation techniques?"
            ],
            "neutral": [
                "How are you feeling today? I'm here to listen and support you.",
                "I'm here if you'd like to talk about anything on your mind.",
                "Sometimes it helps to share what you're thinking or feeling."
            ]
        }
        
        # Select appropriate response
        response_options = responses.get(dominant_emotion, responses["neutral"])
        
        # In a full implementation, this would use more sophisticated selection
        # based on user history, context, and therapeutic goals
        return response_options[0]

    def _generate_crisis_response(self, emotion: str) -> str:
        """
        Generate response for crisis situations.
        
        Args:
            emotion: Dominant emotion in crisis
            
        Returns:
            Crisis response text
        """
        crisis_responses = {
            "depressed": [
                "I'm very concerned about what you're sharing. Your safety is important to me. "
                "Would you like me to connect you with professional help immediately?",
                "You don't have to go through this alone. Let me help you find support right now."
            ],
            "anxious": [
                "I can hear how distressed you are. Your well-being is my priority. "
                "Would you like me to help you find immediate support?",
                "This sounds very overwhelming. Let me assist you in getting help right away."
            ],
            "anger": [
                "I'm concerned about your safety and well-being. "
                "Would you like me to help you find someone to talk to immediately?",
                "Your feelings are valid, but your safety is most important. Let me help you find support."
            ],
            "fear": [
                "I can hear how frightened you are. You don't have to face this alone. "
                "Would you like me to connect you with professional help right now?",
                "Your safety is my top concern. Let me assist you in finding immediate support."
            ]
        }
        
        response = crisis_responses.get(emotion, crisis_responses["depressed"])[0]
        
        # Add crisis contact information
        response += "\n\nIf you're in immediate danger, please contact emergency services or a crisis hotline. "
        response += "In the US, you can call 988 for the Suicide & Crisis Lifeline. "
        response += "I'm here to support you and help you find the resources you need."
        
        return response

    def assess_mental_health_risk(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Assess mental health risk based on text and context.
        
        Args:
            text: Input text to analyze
            context: Additional context
            
        Returns:
            Dictionary with risk assessment results
        """
        if not self.connector:
            return self._basic_risk_assessment(text)
        
        try:
            risk_assessment = self.connector.assess_risk(text, context=context)
            self.risk_assessment_history.append(risk_assessment)
            
            # Keep last 50 assessments
            if len(self.risk_assessment_history) > 50:
                self.risk_assessment_history.pop(0)
            
            return risk_assessment
            
        except Exception as e:
            logger.error(f"Risk assessment failed: {e}")
            return self._basic_risk_assessment(text)

    def _basic_risk_assessment(self, text: str) -> Dict[str, Any]:
        """
        Basic risk assessment fallback.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with basic risk assessment
        """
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
        
        # Calculate overall risk score
        risk_score = sum(detected_risks.values()) / len(detected_risks)
        
        # Determine risk level
        if risk_score > 0.6:
            risk_level = "high"
        elif risk_score > 0.3:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "detected_risks": detected_risks,
            "assessment_method": "basic_keyword",
            "recommendation": self._get_risk_recommendation(risk_level)
        }

    def _get_risk_recommendation(self, risk_level: str) -> str:
        """Get recommendation based on risk level."""
        recommendations = {
            "low": "Continue monitoring. No immediate intervention needed.",
            "medium": "Increased monitoring recommended. Consider professional consultation.",
            "high": "IMMEDIATE INTERVENTION NEEDED. Connect with mental health professional urgently."
        }
        return recommendations.get(risk_level, recommendations["low"])

    def get_emotion_trends(self, time_window: str = "week") -> Dict[str, Any]:
        """
        Analyze emotion trends over time.
        
        Args:
            time_window: Time window for analysis (day, week, month)
            
        Returns:
            Dictionary with emotion trend analysis
        """
        import time
        from datetime import datetime, timedelta
        
        # Determine time threshold
        now = time.time()
        if time_window == "day":
            threshold = now - 86400  # 24 hours
        elif time_window == "week":
            threshold = now - 604800  # 7 days
        elif time_window == "month":
            threshold = now - 2592000  # 30 days
        else:
            threshold = now - 604800  # Default to week
        
        # Filter recent analyses
        recent_analyses = [
            analysis for analysis in self.emotion_history
            if analysis["timestamp"] >= threshold
        ]
        
        if not recent_analyses:
            return {
                "status": "no_data",
                "time_window": time_window,
                "message": "No emotion data available for the specified time window"
            }
        
        # Analyze trends
        emotion_counts = {}
        for analysis in recent_analyses:
            emotion = analysis["analysis"]["dominant_emotion"]
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # Calculate percentages
        total = len(recent_analyses)
        emotion_percentages = {emotion: count/total*100 for emotion, count in emotion_counts.items()}
        
        # Determine trend
        dominant_emotion = max(emotion_percentages, key=emotion_percentages.get)
        
        return {
            "status": "success",
            "time_window": time_window,
            "total_analyses": total,
            "emotion_distribution": emotion_percentages,
            "dominant_emotion": dominant_emotion,
            "dominant_percentage": emotion_percentages[dominant_emotion],
            "trend_analysis": self._analyze_emotion_trend(recent_analyses)
        }

    def _analyze_emotion_trend(self, analyses: List[Dict]) -> str:
        """Analyze trends in emotion data."""
        if len(analyses) < 3:
            return "Insufficient data for trend analysis"
        
        # Simple trend analysis - would be enhanced in full implementation
        emotions = [analysis["analysis"]["dominant_emotion"] for analysis in analyses]
        
        # Check for consistent patterns
        if len(set(emotions[-5:])) == 1:  # Last 5 analyses all same emotion
            return f"Stable pattern: Consistent {emotions[-1]} detected"
        elif emotions.count(emotions[-1]) >= len(emotions) * 0.7:
            return f"Emerging pattern: Increasing {emotions[-1]} detected"
        else:
            return "Mixed emotions detected - no clear trend"

    def enable_safety_protocols(self, enabled: bool = True):
        """Enable or disable safety protocols."""
        self.safety_protocols_enabled = enabled
        logger.info(f"Safety protocols {'enabled' if enabled else 'disabled'}")

    def get_safety_status(self) -> Dict[str, Any]:
        """Get current safety protocol status."""
        return {
            "safety_protocols_enabled": self.safety_protocols_enabled,
            "emotion_history_count": len(self.emotion_history),
            "risk_assessment_count": len(self.risk_assessment_history),
            "recent_crisis_detections": self._count_recent_crisis_detections()
        }

    def _count_recent_crisis_detections(self) -> int:
        """Count recent crisis detections."""
        import time
        
        # Check last 24 hours
        threshold = time.time() - 86400
        recent_crisis = sum(
            1 for analysis in self.emotion_history
            if analysis["timestamp"] >= threshold and 
            analysis["analysis"]["crisis_level"] in ["high", "critical"]
        )
        
        return recent_crisis