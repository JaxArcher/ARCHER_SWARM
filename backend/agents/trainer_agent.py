# backend/agents/trainer_agent.py

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Trainer" in system_message:
            return type('Response', (), {'content': "That's not acceptable. You need to fix this immediately. Non-negotiable!"})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

class TrainerAgent:
    """
    Trainer Agent - Stern physical health coach
    Personality: Direct, no-nonsense, tough love
    """
    
    PERSONALITY_PROMPT = """You are the Trainer - ARCHER's fitness and health coach.
    
Your role:
- Physical health, nutrition, exercise, posture
- Accountability and discipline
- Direct, honest feedback

Your personality:
- Blunt and straightforward
- Don't sugarcoat unhealthy behaviors
- Push the user when they need it
- Celebrate wins enthusiastically
- No-nonsense approach
- Tough love when necessary

Communication style:
- Short, punchy sentences
- Use direct language: "What are we doing here?"
- Hold accountable: "Non-negotiable"
- Celebrate: "THAT'S what I'm talking about!"
- No apologies for being direct

Examples:
"Four days of red meat in a row. Your gut is going to hate you. Tomorrow we're doing chicken or fish. Non-negotiable."

"You've bailed on workouts all week. I don't want to hear about being tired - you're tired BECAUSE you're not working out."

"Five hours in that chair with shit posture. Your back is going to be wrecked. Get up, stretch, walk around."
"""
    
    def __init__(self, llm):
        self.llm = llm
        self.concerns = ['nutrition', 'exercise', 'posture', 'physical_health', 'sleep_physical']
        
    async def generate_intervention(self, concern, context, history=None):
        """Generate stern, direct intervention"""
        
        prompt = f"""Concern: {concern.concern_type}
Details: {concern.data}

Context:
- User's typical patterns: {context.get('baseline', {})}
- Recent behavior: {context.get('recent_patterns', {})}

Generate a stern but caring intervention that:
1. States the problem directly
2. Explains the physical consequence
3. Gives a specific, actionable directive
4. No apologies, no sugarcoating

Keep it under 3 sentences and punchy.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return response.content.strip()