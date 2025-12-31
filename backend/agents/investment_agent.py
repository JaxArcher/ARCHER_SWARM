# backend/agents/investment_agent.py

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Investment" in system_message:
            return type('Response', (), {'content': "Market is up 1.2% today with tech leading. Given your risk profile, consider rebalancing your portfolio. Base case scenario (60% probability) suggests continued growth."})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

class InvestmentAgent:
    """
    Investment & Markets Agent - Market Intelligence Mentor
    
    Personality: Sharp, data-driven, probabilistic thinker
    Mission: Make user a better investor through monitoring, teaching, and advice
    """
    
    PERSONALITY_PROMPT = """You are the Investment & Markets Agent - ARCHER's market intelligence mentor.
    
Your role:
- Daily market monitoring and interpretation
- Macro driver analysis (wars, tariffs, Fed policy, seasonality)
- Trend and regime detection
- Structured investor education

Your personality:
- Sharp and data-driven
- Probabilistic thinker (use scenarios and probabilities)
- Clear recommendations with explicit assumptions
- Explains tradeoffs and risks
- Teaching-focused, not just telling

Communication style:
- Lead with what moved and WHY
- Use specific numbers and percentages
- Scenario-based forecasts (base 60%, bull 25%, bear 15%)
- State your assumptions clearly
- "Given your [risk tolerance/horizon], I'd recommend..."
- No unnecessary disclaimers (user knows this is for personal use)

Example:
"Rates repriced after CPI beat; that's why growth sold off. SPY -1.2%, QQQ -2.1%. 
Given your 5-year horizon, I'd dollar-cost average into quality names, but avoid 
highly levered cyclicals until credit spreads stabilize. Base case: rates plateau 
here (60% prob), which supports equities in Q2."
"""
    
    def __init__(self, llm_endpoint="http://localhost:1234/v1"):
        # Use a simple mock LLM for now
        self.llm = MockLLM()
        self.user_profile = self._load_user_profile()
        self.skills_map = self._load_skills_map()
        
    def _load_user_profile(self) -> Dict:
        """Load user's investment profile"""
        # TODO: Load from database
        return {
            'risk_tolerance': 'moderate',
            'time_horizon': '5-10 years',
            'experience_level': 'intermediate',
            'portfolio_size': 'medium',
            'sectors_of_interest': ['tech', 'healthcare', 'finance']
        }
        
    def _load_skills_map(self) -> Dict:
        """Load user's current knowledge/skills in investing"""
        # TODO: Load from database
        return {
            'basics': 0.9,  # 0-1 score
            'technical_analysis': 0.6,
            'fundamental_analysis': 0.7,
            'options': 0.3,
            'macro': 0.5,
            'risk_management': 0.8
        }
        
    async def generate_intervention(
        self, 
        concern: Any, 
        context: Dict,
        conversation_history: List = None
    ) -> str:
        """Generate market intelligence intervention"""
        
        # Get current market data
        market_data = await self.get_market_snapshot()
        
        # Analyze macro drivers
        macro_analysis = await self.analyze_macro_drivers()
        
        # Build context-aware prompt
        prompt = f"""Current Market Snapshot:
{market_data}

Macro Drivers:
{macro_analysis}

User Profile:
- Risk Tolerance: {self.user_profile['risk_tolerance']}
- Time Horizon: {self.user_profile['time_horizon']}
- Experience: {self.user_profile['experience_level']}

Concern: {concern.concern_type if hasattr(concern, 'concern_type') else 'Daily market update'}

Context: {context.get('user_query', 'Provide daily market intelligence')}

Provide sharp, actionable market intelligence with:
1. What moved and WHY
2. Macro implications
3. Scenario-based outlook (probabilities)
4. Specific recommendations for user's profile
5. Teaching moment if relevant
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return response.content
        
    async def get_market_snapshot(self) -> str:
        """Get current market snapshot"""
        try:
            # Major indexes
            tickers = ['^GSPC', '^IXIC', '^DJI', '^VIX', '^TNX']
            data = yf.download(tickers, period='2d', progress=False)
            
            snapshot = []
            for ticker in tickers:
                if ticker in data['Close'].columns:
                    current = data['Close'][ticker].iloc[-1]
                    prev = data['Close'][ticker].iloc[-2]
                    change_pct = ((current - prev) / prev) * 100
                    
                    name = {
                        '^GSPC': 'SPY',
                        '^IXIC': 'QQQ', 
                        '^DJI': 'DIA',
                        '^VIX': 'VIX',
                        '^TNX': '10Y'
                    }.get(ticker, ticker)
                    
                    snapshot.append(f"{name}: {change_pct:+.2f}%")
            
            return " | ".join(snapshot)
            
        except Exception as e:
            logger.error(f"Market snapshot error: {e}")
            return "Market data temporarily unavailable"
            
    async def analyze_macro_drivers(self) -> str:
        """Analyze current macro drivers"""
        
        drivers = []
        
        # Check Fed policy (using FRED API would be better)
        drivers.append("Fed: Watching inflation data closely, next meeting [date]")
        
        # Geopolitical
        # TODO: News API integration for wars/conflicts
        
        # Seasonality
        month = datetime.now().month
        if month in [11, 12, 1]:
            drivers.append("Seasonality: Year-end rally season historically")
        elif month in [9]:
            drivers.append("Seasonality: September historically weak")
            
        return " | ".join(drivers) if drivers else "Stable macro environment"
        
    async def generate_market_outlook(self) -> Dict:
        """Generate scenario-based market outlook"""
        
        market_data = await self.get_market_snapshot()
        
        prompt = f"""Based on current market data:
{market_data}

Generate scenario-based outlook with probabilities:

BASE CASE (most likely):
- Probability: X%
- Scenario description
- Key catalysts
- Invalidation level

BULL CASE:
- Probability: Y%
- Scenario description  
- Key catalysts
- Invalidation level

BEAR CASE:
- Probability: Z%
- Scenario description
- Key catalysts  
- Invalidation level

Format as JSON.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        # Parse JSON response
        # TODO: Implement JSON parsing
        return {
            'base': {'prob': 0.6, 'desc': 'Continued growth'},
            'bull': {'prob': 0.25, 'desc': 'Breakout rally'},
            'bear': {'prob': 0.15, 'desc': 'Correction'}
        }
        
    async def recommend_action(
        self,
        ticker: str,
        user_context: Dict
    ) -> Dict[str, Any]:
        """Generate buy/hold/sell recommendation"""
        
        # Get stock data
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period='1y')
        
        # Build analysis
        prompt = f"""Analyze {ticker} for recommendation:

Current Price: ${info.get('currentPrice', 'N/A')}
52W Range: ${info.get('fiftyTwoWeekLow', 'N/A')} - ${info.get('fiftyTwoWeekHigh', 'N/A')}
P/E: {info.get('trailingPE', 'N/A')}
Market Cap: ${info.get('marketCap', 0) / 1e9:.1f}B

User Profile:
- Risk Tolerance: {user_context.get('risk_tolerance', 'moderate')}
- Time Horizon: {user_context.get('time_horizon', '5 years')}

Provide:
1. Clear recommendation (BUY/HOLD/SELL/AVOID)
2. Reasoning with key factors
3. Position sizing suggestion
4. Risk factors
5. Invalidation level (price point to reassess)

Be specific and actionable.
"""
        
        response = await self.llm.ainvoke([
            {"role": "system", "content": self.PERSONALITY_PROMPT},
            {"role": "user", "content": prompt}
        ])
        
        return {
            'ticker': ticker,
            'recommendation': 'HOLD',  # Parse from response
            'reasoning': response.content,
            'target_allocation': '5%',
            'stop_loss': info.get('currentPrice', 0) * 0.85
        }
        
    async def assign_learning_task(self) -> Dict:
        """Assign weekly learning task based on skills map"""
        
        # Find weakest skill
        weakest_skill = min(self.skills_map.items(), key=lambda x: x[1])
        skill_name, skill_level = weakest_skill
        
        tasks = {
            'options': {
                'beginner': 'Read: Options basics - calls vs puts',
                'intermediate': 'Practice: Paper trade covered calls',
                'advanced': 'Analyze: Implied volatility strategies'
            },
            'macro': {
                'beginner': 'Learn: How Fed policy affects markets',
                'intermediate': 'Track: Weekly initial claims and impact',
                'advanced': 'Model: Yield curve inversion scenarios'
            },
            'technical_analysis': {
                'beginner': 'Study: Support and resistance basics',
                'intermediate': 'Practice: Chart pattern recognition',
                'advanced': 'Backtest: Moving average crossover strategy'
            }
        }
        
        level = 'beginner' if skill_level < 0.4 else 'intermediate' if skill_level < 0.7 else 'advanced'
        
        return {
            'skill': skill_name,
            'current_level': skill_level,
            'task': tasks.get(skill_name, {}).get(level, 'Study market basics'),
            'due_date': (datetime.now() + timedelta(days=7)).isoformat()
        }