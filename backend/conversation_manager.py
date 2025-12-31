# backend/conversation_manager.py

from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from personality_engine import PersonalityEngine

class ConversationManager:
    """
    Conversation Manager - Handles multi-turn conversations with personality consistency
    """
    
    def __init__(self, personality_engine: PersonalityEngine):
        """Initialize conversation manager with personality engine"""
        self.personality_engine = personality_engine
        self.conversations = {}  # Store active conversations
        self.conversation_history = []  # Store completed conversations
        
    def start_conversation(self, user_id: str, initial_concern: Any, context: Dict) -> str:
        """Begin a new conversation thread with initial message"""
        conversation_id = str(uuid.uuid4())
        
        # Store conversation metadata
        self.conversations[conversation_id] = {
            'conversation_id': conversation_id,
            'user_id': user_id,
            'start_time': datetime.now().isoformat(),
            'initial_concern': initial_concern,
            'context': context,
            'messages': [],
            'current_agent': None,
            'status': 'active'
        }
        
        return conversation_id
        
    async def continue_conversation(
        self, 
        conversation_id: str, 
        new_concern: Any = None,
        additional_context: Dict = None
    ) -> Dict[str, Any]:
        """Continue conversation, maintaining context and personality"""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        conversation = self.conversations[conversation_id]
        
        # Update context with additional information
        if additional_context:
            conversation['context'].update(additional_context)
        
        # Determine which concern to use
        concern = new_concern if new_concern else conversation['initial_concern']
        
        # Generate response using personality engine
        response_data = await self.personality_engine.generate_response(concern, conversation['context'])
        
        # Update conversation state
        conversation['current_agent'] = response_data['agent']
        conversation['messages'].append({
            'timestamp': datetime.now().isoformat(),
            'agent': response_data['agent'],
            'concern_type': response_data['concern_type'],
            'response': response_data['response'],
            'context': conversation['context'].copy()
        })
        
        # Check for personality consistency
        consistency_score = self.personality_engine.verify_personality_consistency(
            response_data['agent'], 
            response_data['response']
        )
        
        return {
            **response_data,
            'conversation_id': conversation_id,
            'consistency_score': consistency_score,
            'message_count': len(conversation['messages'])
        }
        
    def end_conversation(self, conversation_id: str, outcome: str) -> Dict[str, Any]:
        """End conversation and log outcome"""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        conversation = self.conversations[conversation_id]
        conversation['end_time'] = datetime.now().isoformat()
        conversation['status'] = 'completed'
        conversation['outcome'] = outcome
        
        # Move to history
        self.conversation_history.append(conversation)
        del self.conversations[conversation_id]
        
        return {
            'conversation_id': conversation_id,
            'duration': self._calculate_duration(conversation),
            'message_count': len(conversation['messages']),
            'final_agent': conversation['current_agent'],
            'outcome': outcome
        }
        
    def _calculate_duration(self, conversation: Dict) -> str:
        """Calculate conversation duration"""
        start_time = datetime.fromisoformat(conversation['start_time'])
        end_time = datetime.fromisoformat(conversation['end_time'])
        duration = end_time - start_time
        
        # Return duration in minutes
        return f"{duration.total_seconds() / 60:.1f} minutes"
        
    async def handle_multi_agent_scenario(
        self, 
        conversation_id: str,
        scenario_type: str
    ) -> Dict[str, Any]:
        """Handle complex scenarios requiring multiple agents"""
        if conversation_id not in self.conversations:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        conversation = self.conversations[conversation_id]
        
        # Different scenario types
        if scenario_type == "finance_spending_therapist":
            # Finance agent analyzes spending, then therapist explores emotional reasons
            
            # First, get finance perspective
            finance_concern = type('Concern', (), {'concern_type': 'spending', 'data': 'High discretionary spending detected'})()
            finance_response = await self.personality_engine.generate_response(finance_concern, conversation['context'])
            
            # Add finance insights to context
            conversation['context']['finance_insights'] = finance_response['response']
            
            # Then get therapist perspective
            therapist_concern = type('Concern', (), {'concern_type': 'stress', 'data': 'Possible emotional spending patterns'})()
            therapist_response = await self.personality_engine.generate_response(therapist_concern, conversation['context'])
            
            # Combine responses
            combined_response = {
                'scenario': 'finance_therapist_coordination',
                'finance_analysis': finance_response['response'],
                'therapist_analysis': therapist_response['response'],
                'recommendation': 'Address both financial habits and emotional triggers'
            }
            
            return combined_response
            
        elif scenario_type == "trainer_therapist_fatigue":
            # Trainer notices workout avoidance, therapist explores fatigue/stress
            
            # First, get trainer perspective
            trainer_concern = type('Concern', (), {'concern_type': 'exercise', 'data': 'Missed 3 consecutive workouts'})()
            trainer_response = await self.personality_engine.generate_response(trainer_concern, conversation['context'])
            
            # Add trainer insights to context
            conversation['context']['trainer_insights'] = trainer_response['response']
            
            # Then get therapist perspective
            therapist_concern = type('Concern', (), {'concern_type': 'fatigue', 'data': 'Possible burnout or stress-related avoidance'})()
            therapist_response = await self.personality_engine.generate_response(therapist_concern, conversation['context'])
            
            # Combine responses
            combined_response = {
                'scenario': 'trainer_therapist_coordination',
                'trainer_analysis': trainer_response['response'],
                'therapist_analysis': therapist_response['response'],
                'recommendation': 'Address both physical discipline and underlying stress'
            }
            
            return combined_response
            
        else:
            return {'error': f'Unknown scenario type: {scenario_type}'}
        
    def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Get summary of a completed conversation"""
        # Look in history first
        for conv in self.conversation_history:
            if conv.get('conversation_id') == conversation_id:
                return {
                    'conversation_id': conversation_id,
                    'user_id': conv['user_id'],
                    'start_time': conv['start_time'],
                    'end_time': conv['end_time'],
                    'duration': self._calculate_duration(conv),
                    'message_count': len(conv['messages']),
                    'agents_used': list({msg['agent'] for msg in conv['messages']}),
                    'initial_concern': conv['initial_concern'],
                    'outcome': conv.get('outcome', 'unknown')
                }
        
        # Check active conversations
        if conversation_id in self.conversations:
            conv = self.conversations[conversation_id]
            return {
                'conversation_id': conversation_id,
                'user_id': conv['user_id'],
                'start_time': conv['start_time'],
                'status': 'active',
                'message_count': len(conv['messages']),
                'current_agent': conv['current_agent'],
                'initial_concern': conv['initial_concern']
            }
        
        return {'error': f'Conversation {conversation_id} not found'}
        
    def list_active_conversations(self) -> List[Dict[str, Any]]:
        """List all currently active conversations"""
        return [{
            'conversation_id': conv_id,
            'user_id': conv['user_id'],
            'start_time': conv['start_time'],
            'message_count': len(conv['messages']),
            'current_agent': conv['current_agent'],
            'status': conv['status']
        } for conv_id, conv in self.conversations.items()]
        
    def list_completed_conversations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """List recently completed conversations"""
        # Sort by end time, most recent first
        completed = sorted(
            self.conversation_history, 
            key=lambda x: x['end_time'], 
            reverse=True
        )[:limit]
        
        return [{
            'conversation_id': conv['conversation_id'],
            'user_id': conv['user_id'],
            'start_time': conv['start_time'],
            'end_time': conv['end_time'],
            'duration': self._calculate_duration(conv),
            'message_count': len(conv['messages']),
            'outcome': conv.get('outcome', 'unknown')
        } for conv in completed]