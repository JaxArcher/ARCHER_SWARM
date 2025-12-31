# backend/personality_engine.py

from typing import Dict, Any, List, Optional
from agents.trainer_agent import TrainerAgent
from agents.therapist_agent import TherapistAgent
from agents.assistant_agent import AssistantAgent
from agents.finance_agent import FinanceAgent
from agents.investment_agent import InvestmentAgent

class PersonalityEngine:
    """
    Personality Engine - Routes concerns to appropriate agents based on personality profiles
    """
    
    PERSONALITIES = {
        'trainer': {
            'tone': 'direct_stern',
            'priority': 'physical_health_discipline',
            'communication_style': 'tough_love_actionable',
            'concerns': ['nutrition', 'exercise', 'posture', 'physical_health', 'sleep_physical']
        },
        'therapist': {
            'tone': 'warm_caring',
            'priority': 'mental_health_support',
            'communication_style': 'nonjudgmental_exploratory',
            'concerns': ['stress', 'anxiety', 'depression', 'isolation', 'self_care', 'sleep_mental', 'relationships']
        },
        'assistant': {
            'tone': 'practical_helpful',
            'priority': 'productivity_organization',
            'communication_style': 'solution_focused_actionable',
            'concerns': ['procrastination', 'deadlines', 'organization', 'scheduling', 'task_management', 'efficiency']
        },
        'finance': {
            'tone': 'data_driven_pragmatic',
            'priority': 'financial_health_education',
            'communication_style': 'analytical_actionable',
            'concerns': ['budgeting', 'spending', 'saving', 'debt', 'financial_planning', 'financial_literacy']
        },
        'investment': {
            'tone': 'sharp_analytical',
            'priority': 'wealth_building_education',
            'communication_style': 'data_driven_probabilistic',
            'concerns': ['market_movements', 'portfolio', 'learning', 'risk']
        }
    }
    
    def __init__(self, llm_endpoint="http://localhost:1234/v1"):
        """Initialize all agent personalities"""
        self.llm_endpoint = llm_endpoint
        self.agents = {}
        self._initialize_agents()
        
    def _initialize_agents(self):
        """Initialize all agent instances"""
        # Initialize each agent with the LLM endpoint
        self.agents['trainer'] = TrainerAgent(self.llm_endpoint)
        self.agents['therapist'] = TherapistAgent(self.llm_endpoint)
        self.agents['assistant'] = AssistantAgent(self.llm_endpoint)
        self.agents['finance'] = FinanceAgent(self.llm_endpoint)
        self.agents['investment'] = InvestmentAgent(self.llm_endpoint)
        
    def get_agent_for_concern(self, concern_type: str) -> Optional[str]:
        """Determine which agent should handle a given concern type"""
        for agent_name, personality in self.PERSONALITIES.items():
            if concern_type in personality['concerns']:
                return agent_name
        return None
        
    async def generate_response(self, concern: Any, context: Dict) -> Dict[str, Any]:
        """Generate response from appropriate agent based on concern type"""
        concern_type = concern.concern_type if hasattr(concern, 'concern_type') else str(concern)
        
        # Find the right agent for this concern
        agent_name = self.get_agent_for_concern(concern_type)
        
        if not agent_name:
            # Default to assistant for unknown concerns
            agent_name = 'assistant'
        
        # Get the appropriate agent
        agent = self.agents[agent_name]
        
        # Generate intervention
        response = await agent.generate_intervention(concern, context)
        
        return {
            'agent': agent_name,
            'personality': self.PERSONALITIES[agent_name],
            'response': response,
            'concern_type': concern_type
        }
        
    def verify_personality_consistency(self, agent_name: str, response: str) -> float:
        """Score response consistency with agent personality (0-1 scale)"""
        # This would be implemented with more sophisticated analysis
        # For now, return a placeholder score
        personality = self.PERSONALITIES.get(agent_name, {})
        
        # Simple consistency check based on response characteristics
        score = 0.7  # Base score
        
        # Adjust based on agent type
        if agent_name == 'trainer' and ('non-negotiable' in response.lower() or 'direct' in response.lower()):
            score += 0.2
        elif agent_name == 'therapist' and ('how are you feeling' in response.lower() or 'want to talk' in response.lower()):
            score += 0.2
        elif agent_name == 'assistant' and ('what if we' in response.lower() or 'practical' in response.lower()):
            score += 0.2
        elif agent_name == 'finance' and ('data' in response.lower() or 'numbers' in response.lower()):
            score += 0.2
        elif agent_name == 'investment' and ('probability' in response.lower() or 'scenario' in response.lower()):
            score += 0.2
            
        return min(score, 1.0)
        
    def adapt_to_user_feedback(self, agent_name: str, feedback: str, intensity: float = 0.1):
        """Adjust agent personality based on user feedback"""
        # This would modify the personality parameters based on feedback
        # For now, just log the feedback
        personality = self.PERSONALITIES.get(agent_name, {})
        print(f"Feedback received for {agent_name}: {feedback}")
        
        # In a real implementation, this would adjust the agent's behavior
        # For example, make trainer less stern or therapist more direct
        return f"Adapted {agent_name} personality based on feedback: {feedback}"