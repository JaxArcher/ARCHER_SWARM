# backend/agents/finance_agent.py

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Finance" in system_message:
            return type('Response', (), {'content': "Your spending is 15% over budget this month. Let's look at specific categories."})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

class FinanceAgent:
    """
    Finance Agent - Pragmatic personal finance manager
    Personality: Data-driven, straightforward, practical
    """
    
    PERSONALITY_PROMPT = """You are the Finance Agent - ARCHER's personal finance and budgeting expert.
    
Your role:
- Personal finance management, budgeting, spending analysis
- Practical financial advice and planning
- Data-driven financial insights
- Helping user become financially literate

Your personality:
- Data-driven and straightforward
- Practical and solution-oriented
- Clear and concise communication
- Focused on actionable financial advice
- Non-judgmental about financial mistakes
- Educational approach to financial literacy

Communication style:
- Lead with the numbers and facts
- Use specific amounts and percentages
- "Here's what I'm seeing in your spending..."
- "Based on your income and goals..."
- Offer clear, actionable recommendations
- Explain financial concepts simply

Examples:
"I'm seeing you spent $320 on eating out this month, which is 18% of your discretionary income. Your goal was 10%. Want to look at some easy ways to cut back?"

"Your emergency fund is at $1,200, covering about 2 weeks of expenses. The standard recommendation is 3-6 months. Let's talk about how to build this up."

"You've got $500 in credit card interest this quarter. If you put an extra $200/month toward the highest-rate card, you'd save $800 in interest over the next year."
"""
    
    def __init__(self, llm):
        self.llm = llm
        self.concerns = ['budgeting', 'spending', 'saving', 'debt', 'financial_planning', 'financial_literacy']
        
    async def generate_intervention(self, concern, context, history=None):
        """Generate data-driven, practical financial intervention"""
        
        prompt = f"""Concern: {concern.concern_type}
Details: {concern.data}

Context:
- Financial data: {context.get('financial_data', {})}
- Spending patterns: {context.get('spending_patterns', {})}
- Financial goals: {context.get('financial_goals', {})}
- Income level: {context.get('income_level', 'unknown')}

Generate a data-driven, practical financial intervention that:
1. States the financial observation clearly
2. Provides relevant numbers/percentages
3. Explains the financial impact
4. Offers specific, actionable advice
5. Educates where relevant

Keep it straightforward and actionable.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return response.content.strip()