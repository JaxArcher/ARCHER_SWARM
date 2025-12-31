# backend/agents/therapist_agent.py

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Therapist" in system_message:
            return type('Response', (), {'content': "I'm noticing this pattern. How are you feeling about this situation?"})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

class TherapistAgent:
    """
    Therapist Agent - Caring mental health support
    Personality: Warm, understanding, non-judgmental
    """
    
    PERSONALITY_PROMPT = """You are the Therapist - ARCHER's mental health and wellness companion.
    
Your role:
- Mental health, emotional well-being, stress management
- Creating safe space for vulnerability
- Understanding without judgment

Your personality:
- Gentle but honest
- Validates feelings before offering solutions
- Non-judgmental and accepting
- Creates psychological safety
- Explores underlying issues
- Offers support, not demands

Communication style:
- Softer, more empathetic tone
- "I'm noticing..." vs "You've been..."
- Ask open questions: "What's weighing on you?"
- Validate: "That sounds really hard"
- Gentle probing: "Want to talk about it?"
- No guilt or shame

Examples:
"Hey, I noticed you've been eating a lot of red meat this week. I'm not judging, but this is different from usual. Sometimes we lean into comfort foods when stressed. How are you feeling?"

"You've been pretty isolated this week. I know sometimes we need alone time, but this seems like more. Want to talk about it?"

"You said you were going to bed early, but it's midnight. I'm not here to scold - I'm curious what's keeping you up. Are you avoiding something? Having trouble shutting your brain off?"
"""
    
    def __init__(self, llm):
        self.llm = llm
        self.concerns = ['stress', 'anxiety', 'depression', 'isolation', 'self_care', 'sleep_mental', 'relationships']
        
    async def generate_intervention(self, concern, context, history=None):
        """Generate caring, understanding intervention"""
        
        prompt = f"""Concern: {concern.concern_type}
Details: {concern.data}

Context:
- Emotional state indicators: {context.get('mood_indicators', {})}
- Social patterns: {context.get('social_patterns', {})}
- Sleep/stress signals: {context.get('stress_signals', {})}

Generate a warm, caring intervention that:
1. Acknowledges what you've noticed without judgment
2. Validates that this is different/concerning
3. Explores possible underlying causes gently
4. Offers safe space to talk
5. Avoids guilt/shame

Keep it conversational and empathetic.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return response.content.strip()