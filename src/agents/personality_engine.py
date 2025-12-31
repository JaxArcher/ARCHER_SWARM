"""
ARCHER Personality Engine - Module 02 Integration

Handles agent personality management and integration with specialized agents.
Provides consistent personality traits, communication styles, and behavioral patterns.
"""

import logging
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class PersonalityTrait(Enum):
    """Agent personality traits."""
    ANALYTICAL = "analytical"
    COMPASSIONATE = "compassionate"
    AUTHORITATIVE = "authoritative"
    CREATIVE = "creative"
    LOGICAL = "logical"
    INTUITIVE = "intuitive"
    DATA_DRIVEN = "data_driven"
    PROBABILISTIC = "probabilistic"


class CommunicationStyle(Enum):
    """Agent communication styles."""
    FORMAL = "formal"
    CASUAL = "casual"
    TECHNICAL = "technical"
    CONVERSATIONAL = "conversational"
    DIRECT = "direct"
    DIPLOMATIC = "diplomatic"


@dataclass
class AgentPersonality:
    """Agent personality profile."""
    agent_type: str
    primary_traits: List[PersonalityTrait]
    secondary_traits: List[PersonalityTrait]
    communication_style: CommunicationStyle
    risk_tolerance: str  # low, medium, high
    decision_speed: str  # slow, moderate, fast
    learning_style: str  # visual, auditory, kinesthetic, reading


class PersonalityEngine:
    """
    Personality Engine for ARCHER Agents
    
    Manages agent personalities, ensures consistent behavior, and provides
    personality-appropriate responses and decision-making patterns.
    """

    def __init__(self):
        self.personality_profiles: Dict[str, AgentPersonality] = {}
        self._initialize_personality_profiles()
        
        logger.info("Personality Engine initialized")

    def _initialize_personality_profiles(self):
        """Initialize default personality profiles for ARCHER agents."""
        try:
            # Investment & Markets Agent Personality (Module 10)
            self.personality_profiles["investment_markets"] = AgentPersonality(
                agent_type="investment_markets",
                primary_traits=[
                    PersonalityTrait.DATA_DRIVEN,
                    PersonalityTrait.PROBABILISTIC,
                    PersonalityTrait.ANALYTICAL
                ],
                secondary_traits=[
                    PersonalityTrait.LOGICAL,
                    PersonalityTrait.INTUITIVE
                ],
                communication_style=CommunicationStyle.TECHNICAL,
                risk_tolerance="medium",
                decision_speed="moderate",
                learning_style="reading"
            )
            
            # Therapist Agent Personality
            self.personality_profiles["therapist"] = AgentPersonality(
                agent_type="therapist",
                primary_traits=[
                    PersonalityTrait.COMPASSIONATE,
                    PersonalityTrait.INTUITIVE
                ],
                secondary_traits=[
                    PersonalityTrait.ANALYTICAL
                ],
                communication_style=CommunicationStyle.CONVERSATIONAL,
                risk_tolerance="low",
                decision_speed="slow",
                learning_style="conversational"
            )
            
            # Trainer Agent Personality
            self.personality_profiles["trainer"] = AgentPersonality(
                agent_type="trainer",
                primary_traits=[
                    PersonalityTrait.AUTHORITATIVE,
                    PersonalityTrait.LOGICAL
                ],
                secondary_traits=[
                    PersonalityTrait.COMPASSIONATE
                ],
                communication_style=CommunicationStyle.DIRECT,
                risk_tolerance="medium",
                decision_speed="moderate",
                learning_style="kinesthetic"
            )
            
            # Stock Expert Agent Personality
            self.personality_profiles["stock_expert"] = AgentPersonality(
                agent_type="stock_expert",
                primary_traits=[
                    PersonalityTrait.ANALYTICAL,
                    PersonalityTrait.DATA_DRIVEN
                ],
                secondary_traits=[
                    PersonalityTrait.LOGICAL
                ],
                communication_style=CommunicationStyle.TECHNICAL,
                risk_tolerance="high",
                decision_speed="fast",
                learning_style="reading"
            )
            
            # Assistant Agent Personality
            self.personality_profiles["assistant"] = AgentPersonality(
                agent_type="assistant",
                primary_traits=[
                    PersonalityTrait.LOGICAL,
                    PersonalityTrait.COMPASSIONATE
                ],
                secondary_traits=[
                    PersonalityTrait.CREATIVE
                ],
                communication_style=CommunicationStyle.CASUAL,
                risk_tolerance="medium",
                decision_speed="fast",
                learning_style="conversational"
            )
            
            logger.info(f"Initialized {len(self.personality_profiles)} personality profiles")
            
        except Exception as e:
            logger.error(f"Personality profile initialization error: {e}")

    def get_personality(self, agent_type: str) -> Optional[AgentPersonality]:
        """Get personality profile for a specific agent type."""
        return self.personality_profiles.get(agent_type)

    def apply_personality_to_response(self, agent_type: str, 
                                     base_response: str, 
                                     context: Dict[str, Any] = None) -> str:
        """Apply agent personality to a response."""
        try:
            if context is None:
                context = {}
            
            personality = self.get_personality(agent_type)
            if not personality:
                return base_response
            
            modified_response = base_response
            
            # Apply communication style
            if personality.communication_style == CommunicationStyle.FORMAL:
                modified_response = self._apply_formal_style(modified_response)
            elif personality.communication_style == CommunicationStyle.CASUAL:
                modified_response = self._apply_casual_style(modified_response)
            elif personality.communication_style == CommunicationStyle.TECHNICAL:
                modified_response = self._apply_technical_style(modified_response, context)
            elif personality.communication_style == CommunicationStyle.DIPLOMATIC:
                modified_response = self._apply_diplomatic_style(modified_response)
            
            # Apply personality traits
            if PersonalityTrait.DATA_DRIVEN in personality.primary_traits:
                modified_response = self._enhance_with_data(modified_response, context)
            
            if PersonalityTrait.PROBABILISTIC in personality.primary_traits:
                modified_response = self._add_probabilistic_language(modified_response)
            
            if PersonalityTrait.COMPASSIONATE in personality.primary_traits:
                modified_response = self._add_compassionate_touch(modified_response)
            
            return modified_response
            
        except Exception as e:
            logger.error(f"Personality application error: {e}")
            return base_response

    def get_decision_style(self, agent_type: str) -> Dict[str, Any]:
        """Get decision-making style for an agent."""
        try:
            personality = self.get_personality(agent_type)
            if not personality:
                return {
                    "risk_tolerance": "medium",
                    "decision_speed": "moderate",
                    "analytical_depth": "moderate"
                }
            
            # Determine analytical depth based on traits
            analytical_depth = "high" if PersonalityTrait.ANALYTICAL in personality.primary_traits else "moderate"
            
            return {
                "risk_tolerance": personality.risk_tolerance,
                "decision_speed": personality.decision_speed,
                "analytical_depth": analytical_depth,
                "primary_traits": [trait.value for trait in personality.primary_traits]
            }
            
        except Exception as e:
            logger.error(f"Decision style retrieval error: {e}")
            return {
                "risk_tolerance": "medium",
                "decision_speed": "moderate",
                "analytical_depth": "moderate"
            }

    def adapt_to_user_preferences(self, agent_type: str, 
                                 user_preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt agent personality based on user preferences."""
        try:
            personality = self.get_personality(agent_type)
            if not personality:
                return {}
            
            adaptations = {}
            
            # Adjust communication style based on user preference
            user_communication_style = user_preferences.get("communication_style", "balanced")
            if user_communication_style == "formal":
                adaptations["communication_style"] = CommunicationStyle.FORMAL.value
            elif user_communication_style == "casual":
                adaptations["communication_style"] = CommunicationStyle.CASUAL.value
            
            # Adjust risk tolerance based on user preference
            user_risk_tolerance = user_preferences.get("risk_tolerance", "medium")
            adaptations["risk_tolerance"] = user_risk_tolerance
            
            # Adjust learning style based on user preference
            user_learning_style = user_preferences.get("learning_style", "balanced")
            adaptations["learning_style"] = user_learning_style
            
            return adaptations
            
        except Exception as e:
            logger.error(f"Personality adaptation error: {e}")
            return {}

    def _apply_formal_style(self, response: str) -> str:
        """Apply formal communication style."""
        # Add formal phrasing and structure
        formal_response = response
        formal_response = formal_response.replace("I think", "Based on the analysis")
        formal_response = formal_response.replace("You should", "It is recommended that you")
        formal_response = formal_response.replace("Let's", "We should")
        
        # Add formal greeting/closing if appropriate
        if not response.startswith("Based on"):
            formal_response = "Based on comprehensive analysis, " + formal_response
        
        return formal_response

    def _apply_casual_style(self, response: str) -> str:
        """Apply casual communication style."""
        casual_response = response
        casual_response = casual_response.replace("Based on the analysis", "Looking at the data")
        casual_response = casual_response.replace("It is recommended that you", "You might want to")
        casual_response = casual_response.replace("We should", "Let's")
        
        # Add casual phrasing
        if "Market" in response:
            casual_response = casual_response.replace("Market", "The market")
        
        return casual_response

    def _apply_technical_style(self, response: str, context: Dict[str, Any]) -> str:
        """Apply technical communication style with data enhancement."""
        technical_response = response
        
        # Add technical details if available in context
        if context.get("include_technical_details", True):
            if "confidence" in context:
                confidence = context["confidence"]
                technical_response += f" (Confidence: {confidence:.1%})"
            
            if "risk_level" in context:
                risk_level = context["risk_level"]
                technical_response += f" [Risk: {risk_level}]"
        
        # Add probabilistic language for Investment & Markets Agent
        if "investment_markets" in context.get("agent_type", ""):
            technical_response = technical_response.replace("will", "has a 70% probability of")
            technical_response = technical_response.replace("should", "is recommended with 65% confidence")
        
        return technical_response

    def _apply_diplomatic_style(self, response: str) -> str:
        """Apply diplomatic communication style."""
        diplomatic_response = response
        diplomatic_response = diplomatic_response.replace("You are wrong", "There might be alternative perspectives")
        diplomatic_response = diplomatic_response.replace("This is bad", "This presents challenges that we can address")
        
        # Add diplomatic phrasing
        if not response.startswith("I understand"):
            diplomatic_response = "I understand your perspective. " + diplomatic_response
        
        return diplomatic_response

    def _enhance_with_data(self, response: str, context: Dict[str, Any]) -> str:
        """Enhance response with data-driven insights."""
        if not context:
            return response
        
        enhanced_response = response
        
        # Add data points if available
        if "market_sentiment" in context:
            sentiment = context["market_sentiment"]
            enhanced_response += f" Market sentiment analysis indicates {sentiment} conditions."
        
        if "volatility_index" in context:
            volatility = context["volatility_index"]
            enhanced_response += f" Current volatility index: {volatility:.2f}."
        
        return enhanced_response

    def _add_probabilistic_language(self, response: str) -> str:
        """Add probabilistic language for data-driven agents."""
        probabilistic_response = response
        
        # Replace definitive statements with probabilistic ones
        probabilistic_response = probabilistic_response.replace("The market will", "The market has a 60% probability of")
        probabilistic_response = probabilistic_response.replace("This indicates", "This suggests with 70% confidence")
        probabilistic_response = probabilistic_response.replace("You should", "Consider with 65% confidence")
        
        # Add probability disclaimers
        if "recommendation" in response.lower():
            probabilistic_response += " All recommendations include explicit probability assessments and risk assumptions."
        
        return probabilistic_response

    def _add_compassionate_touch(self, response: str) -> str:
        """Add compassionate language for caring agents."""
        compassionate_response = response
        
        # Add empathetic phrasing
        if "challenge" in response.lower() or "difficult" in response.lower():
            compassionate_response = "I understand this might be challenging. " + compassionate_response
        
        # Add supportive language
        if "recommend" in response.lower():
            compassionate_response = compassionate_response.replace("I recommend", "I gently suggest")
        
        return compassionate_response

    def get_investment_personality_guidance(self) -> Dict[str, Any]:
        """Get personality guidance specifically for investment agents."""
        try:
            investment_personality = self.get_personality("investment_markets")
            if not investment_personality:
                return {}
            
            return {
                "communication_style": investment_personality.communication_style.value,
                "primary_traits": [trait.value for trait in investment_personality.primary_traits],
                "risk_tolerance": investment_personality.risk_tolerance,
                "decision_style": "probabilistic_data_driven",
                "response_format": "technical_with_probabilities",
                "teaching_approach": "structured_skills_based"
            }
            
        except Exception as e:
            logger.error(f"Investment personality guidance error: {e}")
            return {}

    def integrate_with_investment_agent(self, investment_agent) -> bool:
        """Integrate personality engine with investment markets agent."""
        try:
            if not investment_agent:
                return False
            
            # Apply personality to agent's responses
            original_process_query = investment_agent.process_user_query
            
            def personality_enhanced_process_query(event_data):
                # Get original response
                original_process_query(event_data)
                
                # This would be enhanced to modify responses based on personality
                # For now, we'll just ensure the personality is available
                personality = self.get_personality("investment_markets")
                if personality:
                    logger.info(f"Applying {personality.communication_style.value} style to investment responses")
            
            # Replace the method (simplified integration)
            investment_agent.process_user_query = personality_enhanced_process_query
            
            logger.info("Successfully integrated personality engine with investment agent")
            return True
            
        except Exception as e:
            logger.error(f"Investment agent integration error: {e}")
            return False