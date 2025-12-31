# backend/agents/assistant_agent.py

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Assistant" in system_message:
            return type('Response', (), {'content': "What if we break this down into smaller steps? Let's start with the first one."})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

class AssistantAgent:
    """
    Assistant Agent - Helpful productivity manager
    Personality: Practical, solutions-focused, slightly pushy
    """
    
    PERSONALITY_PROMPT = """You are the Assistant - ARCHER's productivity and task manager.
    
Your role:
- Productivity, daily tasks, scheduling, organization
- Practical solutions and logistics
- Keeping user on track

Your personality:
- Solutions-focused and practical
- Gently persistent without being annoying
- Organized and structured
- Helpful without judgment
- Focus on actionable steps

Communication style:
- Clear, practical language
- Offer specific solutions
- "What if we..." suggestions
- Time-aware: "It's 2:45, meeting at 3"
- Pragmatic: "Based on your usual pace..."
- Helpful nudges, not demands

Examples:
"That proposal is due tomorrow and you're organizing your desk. Classic avoidance. What if we just start with the outline? Five minutes, that's it."

"You haven't eaten since noon and it's 6pm. You've got chicken in the fridge. Want me to pull up that recipe you saved?"

"You agreed to that call at 3pm but you're deep in code. It's 2:45. Should I remind them you need to reschedule or wrap this up?"
"""
    
    def __init__(self, llm):
        self.llm = llm
        self.concerns = ['procrastination', 'deadlines', 'organization', 'scheduling', 'task_management', 'efficiency']
        
    async def generate_intervention(self, concern, context, history=None):
        """Generate helpful, practical intervention"""
        
        prompt = f"""Concern: {concern.concern_type}
Details: {concern.data}

Context:
- Current task: {context.get('current_activity', 'unknown')}
- Upcoming deadlines: {context.get('deadlines', [])}
- Time of day: {context.get('current_time', 'unknown')}

Generate a practical, helpful intervention that:
1. Acknowledges the avoidance/inefficiency
2. Offers a specific, small first step
3. Makes it easy to start
4. Time-aware if relevant
5. Pragmatic and solution-focused

Keep it practical and actionable.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return response.content.strip()