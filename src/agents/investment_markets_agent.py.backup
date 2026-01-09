"""
ARCHER Investment & Markets Agent - Module 10

Market Intelligence Mentor with comprehensive market monitoring, macro analysis,
scenario forecasting, and investment education system.

Key Features:
- Daily market snapshot (SPY, QQQ, VIX, rates, commodities)
- Macro driver analysis (Fed, geopolitics, tariffs, seasonality)
- Scenario forecasts with probabilities (base 60%, bull 25%, bear 15%)
- Buy/hold/sell recommendations with explicit assumptions
- Teaching loop: Skills map + weekly lessons

APIs: yfinance, Alpha Vantage (optional), FRED (optional)
"""

import logging
import os
import requests
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
import threading
import time
from dataclasses import dataclass
from enum import Enum

# Import ARCHER components
from src.llm.router import LLMRouter
from src.memory.semantic_memory import SemanticMemory
from src.events.bus import bus
from src.performance_monitor import performance_monitor

logger = logging.getLogger(__name__)


class MarketSentiment(Enum):
    """Market sentiment levels."""
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"
    VOLATILE = "volatile"


class RiskLevel(Enum):
    """Risk assessment levels."""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"
    HIGH_RISK = "high_risk"


@dataclass
class MarketSnapshot:
    """Daily market snapshot with key indicators."""
    timestamp: datetime
    spy_price: float
    qqq_price: float
    vix_level: float
    ten_year_yield: float
    gold_price: float
    oil_price: float
    bitcoin_price: float
    market_sentiment: MarketSentiment
    volatility_index: float


@dataclass
class MacroAnalysis:
    """Macro driver analysis."""
    fed_policy: str
    geopolitical_risk: str
    tariff_impact: str
    seasonality_factor: str
    inflation_trend: str
    growth_outlook: str
    risk_assessment: RiskLevel


@dataclass
class ScenarioForecast:
    """Market scenario forecast with probabilities."""
    base_case: Dict[str, Any]  # 60% probability
    bull_case: Dict[str, Any]   # 25% probability
    bear_case: Dict[str, Any]   # 15% probability
    confidence_level: float
    time_horizon: str


@dataclass
class InvestmentRecommendation:
    """Actionable investment recommendation."""
    asset_class: str
    action: str  # buy, hold, sell
    confidence: float
    assumptions: List[str]
    risk_level: RiskLevel
    time_horizon: str


@dataclass
class InvestmentSkill:
    """Investment skill for teaching loop."""
    skill_id: str
    name: str
    description: str
    difficulty: str
    prerequisites: List[str]
    lesson_content: str
    practice_exercises: List[str]


class InvestmentMarketsAgent:
    """
    Investment & Markets Agent - Market Intelligence Mentor
    
    Comprehensive market monitoring, macro analysis, scenario forecasting,
    and investment education system with teaching loop.
    """

    def __init__(self, llm_router: LLMRouter, memory: SemanticMemory):
        self.llm = llm_router
        self.memory = memory
        
        # API configurations
        self.yfinance_available = self._check_yfinance()
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.fred_api_key = os.getenv("FRED_API_KEY")
        
        # Market data
        self.current_snapshot: Optional[MarketSnapshot] = None
        self.historical_snapshots: List[MarketSnapshot] = []
        self.macro_analysis: Optional[MacroAnalysis] = None
        self.scenario_forecast: Optional[ScenarioForecast] = None
        
        # Investment recommendations
        self.recommendations: Dict[str, InvestmentRecommendation] = {}
        
        # Teaching loop
        self.skills_map: Dict[str, InvestmentSkill] = {}
        self.current_lesson: Optional[InvestmentSkill] = None
        self.learning_progress: Dict[str, float] = {}  # skill_id -> progress (0-1)
        
        # Configuration
        self.update_frequency = int(os.getenv("MARKET_UPDATE_FREQUENCY_MINUTES", 60))
        self.risk_profile = os.getenv("INVESTMENT_RISK_PROFILE", "moderate")
        
        # Background monitoring
        self.monitoring_thread = threading.Thread(
            target=self._market_monitoring_loop, daemon=True
        )
        self.monitoring_active = False
        
        # Subscribe to events
        bus.subscribe("voice.user_speech_end", self.process_user_query)
        bus.subscribe("market_data_request", self.handle_market_data_request)
        
        # Initialize skills map
        self._initialize_skills_map()
        
        logger.info("Investment & Markets Agent initialized")
        logger.info(f"Market data sources: Yahoo Finance ({self.yfinance_available})")
        logger.info(f"Risk profile: {self.risk_profile}")

    def _check_yfinance(self) -> bool:
        """Check if Yahoo Finance (yfinance) is available."""
        try:
            import yfinance as yf
            ticker = yf.Ticker("SPY")
            info = ticker.info
            return bool(info and "symbol" in info)
        except ImportError:
            logger.warning("yfinance not installed - Yahoo Finance features disabled")
            return False
        except Exception as e:
            logger.warning(f"yfinance test failed: {e}")
            return False

    def start_monitoring(self):
        """Start background market monitoring."""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitoring_thread.start()
            logger.info("Market monitoring started")
            self._update_market_snapshot()  # Initial update

    def stop_monitoring(self):
        """Stop background market monitoring."""
        self.monitoring_active = False
        logger.info("Market monitoring stopped")

    def _market_monitoring_loop(self):
        """Background market monitoring loop."""
        while self.monitoring_active:
            try:
                self._update_market_snapshot()
                self._update_macro_analysis()
                self._update_scenario_forecast()
                self._update_recommendations()
                
                # Sleep for update frequency
                time.sleep(self.update_frequency * 60)

            except Exception as e:
                logger.error(f"Market monitoring error: {e}")
                time.sleep(60)  # Retry after 1 minute

    def _update_market_snapshot(self):
        """Update daily market snapshot with key indicators."""
        try:
            if not self.yfinance_available:
                logger.warning("Cannot update market snapshot - yfinance not available")
                return
            
            import yfinance as yf
            
            # Get current prices for key assets
            spy = yf.Ticker("SPY")
            qqq = yf.Ticker("QQQ")
            vix = yf.Ticker("^VIX")
            gold = yf.Ticker("GC=F")
            oil = yf.Ticker("CL=F")
            bitcoin = yf.Ticker("BTC-USD")
            
            # Get 10-year Treasury yield (using FRED as fallback)
            ten_year_yield = self._get_ten_year_yield()
            
            # Get current prices
            spy_price = self._get_current_price("SPY")
            qqq_price = self._get_current_price("QQQ")
            vix_level = self._get_current_price("^VIX")
            gold_price = self._get_current_price("GC=F")
            oil_price = self._get_current_price("CL=F")
            bitcoin_price = self._get_current_price("BTC-USD")
            
            # Calculate market sentiment
            market_sentiment = self._calculate_market_sentiment()
            
            # Calculate volatility index
            volatility_index = self._calculate_volatility_index()
            
            # Create and store snapshot
            self.current_snapshot = MarketSnapshot(
                timestamp=datetime.now(),
                spy_price=spy_price,
                qqq_price=qqq_price,
                vix_level=vix_level,
                ten_year_yield=ten_year_yield,
                gold_price=gold_price,
                oil_price=oil_price,
                bitcoin_price=bitcoin_price,
                market_sentiment=market_sentiment,
                volatility_index=volatility_index
            )
            
            # Store historical snapshot
            self.historical_snapshots.append(self.current_snapshot)
            if len(self.historical_snapshots) > 30:  # Keep last 30 days
                self.historical_snapshots.pop(0)
            
            logger.info(f"Market snapshot updated: {market_sentiment.value}")
            
        except Exception as e:
            logger.error(f"Market snapshot update error: {e}")

    def _get_ten_year_yield(self) -> float:
        """Get 10-year Treasury yield using FRED API or fallback."""
        try:
            if self.fred_api_key:
                # Use FRED API
                url = f"https://api.stlouisfed.org/fred/series/observations?series_id=DGS10&api_key={self.fred_api_key}&file_type=json&observation_start=2020-01-01"
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    observations = data.get("observations", [])
                    if observations:
                        return float(observations[-1]["value"])
            
            # Fallback: Use yfinance for Treasury ETF
            return self._get_current_price("^TNX")
            
        except Exception as e:
            logger.warning(f"Could not get 10-year yield: {e}")
            return 0.0

    def _calculate_market_sentiment(self) -> MarketSentiment:
        """Calculate overall market sentiment based on multiple indicators."""
        try:
            if not self.current_snapshot:
                return MarketSentiment.NEUTRAL
            
            # Simple sentiment calculation based on VIX and price trends
            vix_level = self.current_snapshot.vix_level
            
            # Get historical data for trend analysis
            spy_data = self._get_historical_data("SPY", period="1mo")
            if spy_data is None or spy_data.empty:
                return MarketSentiment.NEUTRAL
            
            # Calculate 1-month return
            spy_returns = (spy_data["Close"].iloc[-1] - spy_data["Close"].iloc[0]) / spy_data["Close"].iloc[0]
            
            # Sentiment logic
            if vix_level < 15 and spy_returns > 0.03:
                return MarketSentiment.BULLISH
            elif vix_level > 25 and spy_returns < -0.03:
                return MarketSentiment.BEARISH
            elif vix_level > 20:
                return MarketSentiment.VOLATILE
            else:
                return MarketSentiment.NEUTRAL
                
        except Exception as e:
            logger.error(f"Market sentiment calculation error: {e}")
            return MarketSentiment.NEUTRAL

    def _calculate_volatility_index(self) -> float:
        """Calculate composite volatility index."""
        try:
            if not self.current_snapshot:
                return 0.0
            
            # Simple volatility index based on VIX and asset correlations
            vix_weight = 0.6
            asset_volatility = 0.4
            
            # Get historical volatility for SPY
            spy_data = self._get_historical_data("SPY", period="3mo")
            if spy_data is not None and not spy_data.empty:
                spy_returns = spy_data["Close"].pct_change().dropna()
                spy_volatility = spy_returns.std() * np.sqrt(252)  # Annualized
                asset_volatility = min(1.0, spy_volatility * 10)  # Normalize
            
            # Composite index
            vix_normalized = min(1.0, self.current_snapshot.vix_level / 30.0)
            return vix_weight * vix_normalized + asset_volatility * asset_volatility
            
        except Exception as e:
            logger.error(f"Volatility index calculation error: {e}")
            return 0.0

    def _update_macro_analysis(self):
        """Update macro driver analysis."""
        try:
            # Fed policy analysis
            fed_policy = self._analyze_fed_policy()
            
            # Geopolitical risk assessment
            geopolitical_risk = self._analyze_geopolitical_risk()
            
            # Tariff impact analysis
            tariff_impact = self._analyze_tariff_impact()
            
            # Seasonality factors
            seasonality_factor = self._analyze_seasonality()
            
            # Inflation trend
            inflation_trend = self._analyze_inflation()
            
            # Growth outlook
            growth_outlook = self._analyze_growth_outlook()
            
            # Overall risk assessment
            risk_assessment = self._assess_macro_risk(
                fed_policy, geopolitical_risk, tariff_impact, 
                seasonality_factor, inflation_trend, growth_outlook
            )
            
            self.macro_analysis = MacroAnalysis(
                fed_policy=fed_policy,
                geopolitical_risk=geopolitical_risk,
                tariff_impact=tariff_impact,
                seasonality_factor=seasonality_factor,
                inflation_trend=inflation_trend,
                growth_outlook=growth_outlook,
                risk_assessment=risk_assessment
            )
            
            logger.info(f"Macro analysis updated: {risk_assessment.value}")
            
        except Exception as e:
            logger.error(f"Macro analysis update error: {e}")

    def _analyze_fed_policy(self) -> str:
        """Analyze current Fed policy stance."""
        try:
            # Simple analysis based on interest rates
            if self.current_snapshot and self.current_snapshot.ten_year_yield > 4.0:
                return "restrictive"
            elif self.current_snapshot and self.current_snapshot.ten_year_yield < 2.0:
                return "accommodative"
            else:
                return "neutral"
        except Exception as e:
            logger.error(f"Fed policy analysis error: {e}")
            return "neutral"

    def _analyze_geopolitical_risk(self) -> str:
        """Analyze geopolitical risk factors."""
        try:
            # This would be enhanced with news API integration
            # For now, use simple market-based proxy
            if self.current_snapshot and self.current_snapshot.vix_level > 20:
                return "elevated"
            else:
                return "moderate"
        except Exception as e:
            logger.error(f"Geopolitical risk analysis error: {e}")
            return "moderate"

    def _analyze_tariff_impact(self) -> str:
        """Analyze tariff and trade policy impacts."""
        try:
            # Simple proxy based on commodity prices
            if self.current_snapshot and self.current_snapshot.oil_price > 100:
                return "significant"
            else:
                return "moderate"
        except Exception as e:
            logger.error(f"Tariff impact analysis error: {e}")
            return "moderate"

    def _analyze_seasonality(self) -> str:
        """Analyze seasonal factors."""
        try:
            now = datetime.now()
            month = now.month
            
            # Simple seasonal patterns
            if month in [11, 12, 1]:  # Year-end rally
                return "positive"
            elif month in [5, 6, 7, 8]:  # Summer doldrums
                return "neutral"
            elif month in [9, 10]:  # Fall volatility
                return "mixed"
            else:
                return "neutral"
        except Exception as e:
            logger.error(f"Seasonality analysis error: {e}")
            return "neutral"

    def _analyze_inflation(self) -> str:
        """Analyze inflation trends."""
        try:
            # Simple proxy using gold prices
            if self.current_snapshot and self.current_snapshot.gold_price > 1900:
                return "elevated"
            else:
                return "moderate"
        except Exception as e:
            logger.error(f"Inflation analysis error: {e}")
            return "moderate"

    def _analyze_growth_outlook(self) -> str:
        """Analyze economic growth outlook."""
        try:
            # Simple proxy using equity market performance
            if self.current_snapshot and self.current_snapshot.spy_price > 450:
                return "positive"
            else:
                return "moderate"
        except Exception as e:
            logger.error(f"Growth outlook analysis error: {e}")
            return "moderate"

    def _assess_macro_risk(self, fed_policy: str, geopolitical_risk: str, 
                          tariff_impact: str, seasonality_factor: str, 
                          inflation_trend: str, growth_outlook: str) -> RiskLevel:
        """Assess overall macro risk level."""
        try:
            risk_score = 0
            
            # Fed policy
            if fed_policy == "restrictive":
                risk_score += 1
            elif fed_policy == "accommodative":
                risk_score -= 1
            
            # Geopolitical risk
            if geopolitical_risk == "elevated":
                risk_score += 2
            
            # Tariff impact
            if tariff_impact == "significant":
                risk_score += 1
            
            # Seasonality
            if seasonality_factor == "negative":
                risk_score += 1
            elif seasonality_factor == "positive":
                risk_score -= 1
            
            # Inflation
            if inflation_trend == "elevated":
                risk_score += 1
            
            # Growth outlook
            if growth_outlook == "negative":
                risk_score += 2
            elif growth_outlook == "positive":
                risk_score -= 1
            
            # Determine risk level
            if risk_score >= 4:
                return RiskLevel.HIGH_RISK
            elif risk_score >= 2:
                return RiskLevel.AGGRESSIVE
            elif risk_score >= -1:
                return RiskLevel.MODERATE
            else:
                return RiskLevel.CONSERVATIVE
                
        except Exception as e:
            logger.error(f"Macro risk assessment error: {e}")
            return RiskLevel.MODERATE

    def _update_scenario_forecast(self):
        """Update scenario forecasts with probabilities."""
        try:
            if not self.current_snapshot or not self.macro_analysis:
                return
            
            # Base case (60% probability)
            base_case = self._generate_base_case()
            
            # Bull case (25% probability)
            bull_case = self._generate_bull_case()
            
            # Bear case (15% probability)
            bear_case = self._generate_bear_case()
            
            # Calculate confidence level
            confidence_level = self._calculate_forecast_confidence()
            
            self.scenario_forecast = ScenarioForecast(
                base_case=base_case,
                bull_case=bull_case,
                bear_case=bear_case,
                confidence_level=confidence_level,
                time_horizon="3_months"
            )
            
            logger.info(f"Scenario forecast updated with {confidence_level:.1%} confidence")
            
        except Exception as e:
            logger.error(f"Scenario forecast update error: {e}")

    def _generate_base_case(self) -> Dict[str, Any]:
        """Generate base case scenario (60% probability)."""
        try:
            if not self.current_snapshot:
                return {}
            
            # Base case assumes continuation of current trends with moderate adjustments
            spy_change = np.random.normal(0.02, 0.01)  # 2% ± 1%
            qqq_change = np.random.normal(0.03, 0.015)  # 3% ± 1.5%
            vix_change = np.random.normal(-0.1, 0.05)  # -10% ± 5%
            
            return {
                "probability": 0.6,
                "spy_target": self.current_snapshot.spy_price * (1 + spy_change),
                "qqq_target": self.current_snapshot.qqq_price * (1 + qqq_change),
                "vix_target": max(10, self.current_snapshot.vix_level * (1 + vix_change)),
                "description": "Continuation of current market trends with moderate growth",
                "key_drivers": [
                    "Stable economic growth",
                    "Moderate inflation",
                    "Neutral Fed policy"
                ]
            }
        except Exception as e:
            logger.error(f"Base case generation error: {e}")
            return {}

    def _generate_bull_case(self) -> Dict[str, Any]:
        """Generate bull case scenario (25% probability)."""
        try:
            if not self.current_snapshot:
                return {}
            
            # Bull case assumes positive surprises
            spy_change = np.random.normal(0.08, 0.02)  # 8% ± 2%
            qqq_change = np.random.normal(0.12, 0.03)  # 12% ± 3%
            vix_change = np.random.normal(-0.3, 0.1)  # -30% ± 10%
            
            return {
                "probability": 0.25,
                "spy_target": self.current_snapshot.spy_price * (1 + spy_change),
                "qqq_target": self.current_snapshot.qqq_price * (1 + qqq_change),
                "vix_target": max(10, self.current_snapshot.vix_level * (1 + vix_change)),
                "description": "Strong economic growth with positive surprises",
                "key_drivers": [
                    "Stronger than expected earnings",
                    "Fed rate cuts",
                    "Geopolitical stability"
                ]
            }
        except Exception as e:
            logger.error(f"Bull case generation error: {e}")
            return {}

    def _generate_bear_case(self) -> Dict[str, Any]:
        """Generate bear case scenario (15% probability)."""
        try:
            if not self.current_snapshot:
                return {}
            
            # Bear case assumes negative surprises
            spy_change = np.random.normal(-0.05, 0.02)  # -5% ± 2%
            qqq_change = np.random.normal(-0.08, 0.03)  # -8% ± 3%
            vix_change = np.random.normal(0.5, 0.15)  # 50% ± 15%
            
            return {
                "probability": 0.15,
                "spy_target": self.current_snapshot.spy_price * (1 + spy_change),
                "qqq_target": self.current_snapshot.qqq_price * (1 + qqq_change),
                "vix_target": self.current_snapshot.vix_level * (1 + vix_change),
                "description": "Economic slowdown with negative surprises",
                "key_drivers": [
                    "Weaker than expected earnings",
                    "Fed rate hikes",
                    "Geopolitical tensions"
                ]
            }
        except Exception as e:
            logger.error(f"Bear case generation error: {e}")
            return {}

    def _calculate_forecast_confidence(self) -> float:
        """Calculate overall forecast confidence level."""
        try:
            # Confidence based on market volatility and macro stability
            if not self.current_snapshot or not self.macro_analysis:
                return 0.6
            
            # Higher confidence when volatility is low and macro conditions are stable
            volatility_factor = 1.0 - min(0.8, self.current_snapshot.volatility_index)
            
            # Macro stability factor
            macro_stability = 0.7 if self.macro_analysis.risk_assessment == RiskLevel.MODERATE else 0.5
            
            confidence = 0.6 + 0.2 * volatility_factor + 0.1 * macro_stability
            return min(0.9, max(0.5, confidence))
            
        except Exception as e:
            logger.error(f"Forecast confidence calculation error: {e}")
            return 0.6

    def _update_recommendations(self):
        """Update investment recommendations based on current analysis."""
        try:
            if not self.current_snapshot or not self.macro_analysis or not self.scenario_forecast:
                return
            
            # Generate recommendations for different asset classes
            self.recommendations = {
                "equities": self._generate_equity_recommendation(),
                "bonds": self._generate_bond_recommendation(),
                "commodities": self._generate_commodity_recommendation(),
                "cryptocurrencies": self._generate_crypto_recommendation()
            }
            
            logger.info("Investment recommendations updated")
            
        except Exception as e:
            logger.error(f"Recommendation update error: {e}")

    def _generate_equity_recommendation(self) -> InvestmentRecommendation:
        """Generate equity investment recommendation."""
        try:
            if not self.current_snapshot or not self.macro_analysis:
                return InvestmentRecommendation(
                    asset_class="equities",
                    action="hold",
                    confidence=0.5,
                    assumptions=[],
                    risk_level=RiskLevel.MODERATE,
                    time_horizon="3_months"
                )
            
            # Determine action based on market conditions
            if self.current_snapshot.market_sentiment == MarketSentiment.BULLISH:
                action = "buy"
                confidence = 0.7
                assumptions = ["Positive market momentum", "Supportive macro conditions"]
            elif self.current_snapshot.market_sentiment == MarketSentiment.BEARISH:
                action = "sell"
                confidence = 0.6
                assumptions = ["Negative market momentum", "Deteriorating macro conditions"]
            else:
                action = "hold"
                confidence = 0.5
                assumptions = ["Neutral market conditions"]
            
            # Adjust for macro risk
            if self.macro_analysis.risk_assessment in [RiskLevel.HIGH_RISK, RiskLevel.AGGRESSIVE]:
                if action == "buy":
                    action = "hold"
                    confidence = 0.4
                elif action == "sell":
                    confidence = 0.7
            
            return InvestmentRecommendation(
                asset_class="equities",
                action=action,
                confidence=confidence,
                assumptions=assumptions,
                risk_level=self.macro_analysis.risk_assessment,
                time_horizon="3_months"
            )
            
        except Exception as e:
            logger.error(f"Equity recommendation error: {e}")
            return InvestmentRecommendation(
                asset_class="equities",
                action="hold",
                confidence=0.5,
                assumptions=[],
                risk_level=RiskLevel.MODERATE,
                time_horizon="3_months"
            )

    def _generate_bond_recommendation(self) -> InvestmentRecommendation:
        """Generate bond investment recommendation."""
        try:
            if not self.current_snapshot or not self.macro_analysis:
                return InvestmentRecommendation(
                    asset_class="bonds",
                    action="hold",
                    confidence=0.5,
                    assumptions=[],
                    risk_level=RiskLevel.MODERATE,
                    time_horizon="3_months"
                )
            
            # Bond recommendations based on interest rates and risk
            if self.current_snapshot.ten_year_yield > 4.0:
                action = "buy"
                confidence = 0.7
                assumptions = ["Attractive yield levels", "Potential rate stabilization"]
            elif self.current_snapshot.ten_year_yield < 2.5:
                action = "sell"
                confidence = 0.6
                assumptions = ["Low yield environment", "Potential rate increases"]
            else:
                action = "hold"
                confidence = 0.5
                assumptions = ["Neutral yield environment"]
            
            return InvestmentRecommendation(
                asset_class="bonds",
                action=action,
                confidence=confidence,
                assumptions=assumptions,
                risk_level=RiskLevel.CONSERVATIVE,
                time_horizon="3_months"
            )
            
        except Exception as e:
            logger.error(f"Bond recommendation error: {e}")
            return InvestmentRecommendation(
                asset_class="bonds",
                action="hold",
                confidence=0.5,
                assumptions=[],
                risk_level=RiskLevel.MODERATE,
                time_horizon="3_months"
            )

    def _generate_commodity_recommendation(self) -> InvestmentRecommendation:
        """Generate commodity investment recommendation."""
        try:
            if not self.current_snapshot or not self.macro_analysis:
                return InvestmentRecommendation(
                    asset_class="commodities",
                    action="hold",
                    confidence=0.5,
                    assumptions=[],
                    risk_level=RiskLevel.MODERATE,
                    time_horizon="3_months"
                )
            
            # Commodity recommendations based on inflation and geopolitical factors
            if self.macro_analysis.inflation_trend == "elevated" or \
               self.macro_analysis.geopolitical_risk == "elevated":
                action = "buy"
                confidence = 0.6
                assumptions = ["Inflation hedge", "Geopolitical risk premium"]
            else:
                action = "hold"
                confidence = 0.5
                assumptions = ["Stable commodity markets"]
            
            return InvestmentRecommendation(
                asset_class="commodities",
                action=action,
                confidence=confidence,
                assumptions=assumptions,
                risk_level=RiskLevel.AGGRESSIVE,
                time_horizon="3_months"
            )
            
        except Exception as e:
            logger.error(f"Commodity recommendation error: {e}")
            return InvestmentRecommendation(
                asset_class="commodities",
                action="hold",
                confidence=0.5,
                assumptions=[],
                risk_level=RiskLevel.MODERATE,
                time_horizon="3_months"
            )

    def _generate_crypto_recommendation(self) -> InvestmentRecommendation:
        """Generate cryptocurrency investment recommendation."""
        try:
            if not self.current_snapshot or not self.macro_analysis:
                return InvestmentRecommendation(
                    asset_class="cryptocurrencies",
                    action="hold",
                    confidence=0.5,
                    assumptions=[],
                    risk_level=RiskLevel.HIGH_RISK,
                    time_horizon="3_months"
                )
            
            # Crypto recommendations based on risk appetite and market conditions
            if self.macro_analysis.risk_assessment in [RiskLevel.HIGH_RISK, RiskLevel.AGGRESSIVE] and \
               self.current_snapshot.market_sentiment == MarketSentiment.BULLISH:
                action = "buy"
                confidence = 0.5  # Lower confidence due to high volatility
                assumptions = ["High risk tolerance", "Positive market sentiment"]
            else:
                action = "hold"
                confidence = 0.4
                assumptions = ["High volatility", "Regulatory uncertainty"]
            
            return InvestmentRecommendation(
                asset_class="cryptocurrencies",
                action=action,
                confidence=confidence,
                assumptions=assumptions,
                risk_level=RiskLevel.HIGH_RISK,
                time_horizon="3_months"
            )
            
        except Exception as e:
            logger.error(f"Crypto recommendation error: {e}")
            return InvestmentRecommendation(
                asset_class="cryptocurrencies",
                action="hold",
                confidence=0.5,
                assumptions=[],
                risk_level=RiskLevel.HIGH_RISK,
                time_horizon="3_months"
            )

    def _initialize_skills_map(self):
        """Initialize investment skills map for teaching loop."""
        try:
            # Foundational Skills
            self.skills_map["skill_001"] = InvestmentSkill(
                skill_id="skill_001",
                name="Market Basics",
                description="Understanding financial markets and basic terminology",
                difficulty="beginner",
                prerequisites=[],
                lesson_content="""
                Lesson: Introduction to Financial Markets
                
                1. What are financial markets?
                2. Key market participants
                3. Basic terminology (stocks, bonds, ETFs, indices)
                4. How markets work (supply and demand)
                5. Major market indices (SPY, QQQ, DIA)
                """,
                practice_exercises=[
                    "Identify 3 major stock indices and their components",
                    "Explain the difference between stocks and bonds",
                    "Research current market conditions"
                ]
            )
            
            self.skills_map["skill_002"] = InvestmentSkill(
                skill_id="skill_002",
                name="Risk Management",
                description="Understanding and managing investment risk",
                difficulty="beginner",
                prerequisites=["skill_001"],
                lesson_content="""
                Lesson: Risk Management Fundamentals
                
                1. Types of investment risk
                2. Risk vs. reward relationship
                3. Diversification strategies
                4. Position sizing
                5. Stop-loss techniques
                """,
                practice_exercises=[
                    "Calculate risk-reward ratio for a sample trade",
                    "Design a diversified portfolio with 5 assets",
                    "Explain how stop-loss orders work"
                ]
            )
            
            # Intermediate Skills
            self.skills_map["skill_003"] = InvestmentSkill(
                skill_id="skill_003",
                name="Technical Analysis",
                description="Chart reading and technical indicators",
                difficulty="intermediate",
                prerequisites=["skill_001", "skill_002"],
                lesson_content="""
                Lesson: Technical Analysis Basics
                
                1. Candlestick patterns
                2. Support and resistance levels
                3. Moving averages (SMA, EMA)
                4. Relative Strength Index (RSI)
                5. MACD indicator
                """,
                practice_exercises=[
                    "Identify support/resistance levels on a chart",
                    "Calculate RSI for a sample stock",
                    "Interpret MACD signals"
                ]
            )
            
            self.skills_map["skill_004"] = InvestmentSkill(
                skill_id="skill_004",
                name="Fundamental Analysis",
                description="Company and economic fundamental analysis",
                difficulty="intermediate",
                prerequisites=["skill_001", "skill_002"],
                lesson_content="""
                Lesson: Fundamental Analysis
                
                1. Financial statements analysis
                2. Key financial ratios (P/E, P/B, ROE)
                3. Economic indicators
                4. Industry analysis
                5. Competitive positioning
                """,
                practice_exercises=[
                    "Analyze a company's financial statements",
                    "Calculate key financial ratios",
                    "Research industry trends"
                ]
            )
            
            # Advanced Skills
            self.skills_map["skill_005"] = InvestmentSkill(
                skill_id="skill_005",
                name="Macro Analysis",
                description="Global macroeconomic analysis and forecasting",
                difficulty="advanced",
                prerequisites=["skill_004"],
                lesson_content="""
                Lesson: Macro Analysis
                
                1. Federal Reserve policy analysis
                2. Geopolitical risk assessment
                3. Inflation and growth dynamics
                4. Currency market impacts
                5. Scenario forecasting
                """,
                practice_exercises=[
                    "Analyze current Fed policy stance",
                    "Assess geopolitical risks for a specific region",
                    "Create a 3-month market scenario forecast"
                ]
            )
            
            self.skills_map["skill_006"] = InvestmentSkill(
                skill_id="skill_006",
                name="Portfolio Construction",
                description="Advanced portfolio management techniques",
                difficulty="advanced",
                prerequisites=["skill_002", "skill_003", "skill_004"],
                lesson_content="""
                Lesson: Portfolio Construction
                
                1. Modern Portfolio Theory
                2. Asset allocation strategies
                3. Portfolio optimization
                4. Risk parity approaches
                5. Tax optimization techniques
                """,
                practice_exercises=[
                    "Design an optimized portfolio using MPT",
                    "Calculate portfolio volatility and Sharpe ratio",
                    "Create a tax-efficient investment strategy"
                ]
            )
            
            logger.info(f"Initialized skills map with {len(self.skills_map)} skills")
            
        except Exception as e:
            logger.error(f"Skills map initialization error: {e}")

    def start_learning_session(self, skill_id: str):
        """Start a learning session for a specific skill."""
        try:
            if skill_id not in self.skills_map:
                logger.warning(f"Skill {skill_id} not found")
                return False
            
            skill = self.skills_map[skill_id]
            
            # Check prerequisites
            missing_prerequisites = []
            for prereq in skill.prerequisites:
                if prereq not in self.learning_progress or self.learning_progress[prereq] < 0.8:
                    missing_prerequisites.append(prereq)
            
            if missing_prerequisites:
                logger.warning(f"Missing prerequisites: {missing_prerequisites}")
                return False
            
            self.current_lesson = skill
            self.learning_progress[skill_id] = self.learning_progress.get(skill_id, 0.0)
            
            logger.info(f"Started learning session for {skill.name}")
            return True
            
        except Exception as e:
            logger.error(f"Learning session start error: {e}")
            return False

    def complete_lesson(self, skill_id: str, progress: float):
        """Complete a lesson and update progress."""
        try:
            if skill_id not in self.skills_map:
                return False
            
            if skill_id not in self.learning_progress:
                self.learning_progress[skill_id] = 0.0
            
            # Update progress (clamped to 0-1)
            self.learning_progress[skill_id] = min(1.0, max(0.0, progress))
            
            logger.info(f"Updated progress for {skill_id}: {self.learning_progress[skill_id]:.1%}")
            
            # Reset current lesson if completed
            if self.current_lesson and self.current_lesson.skill_id == skill_id and progress >= 1.0:
                self.current_lesson = None
            
            return True
            
        except Exception as e:
            logger.error(f"Lesson completion error: {e}")
            return False

    def get_learning_progress(self) -> Dict[str, float]:
        """Get current learning progress for all skills."""
        return self.learning_progress

    def get_weekly_lesson_plan(self) -> List[InvestmentSkill]:
        """Generate a weekly lesson plan based on current progress."""
        try:
            # Find skills that are ready to learn (prerequisites met)
            ready_skills = []
            
            for skill_id, skill in self.skills_map.items():
                # Check if skill is already completed
                if skill_id in self.learning_progress and self.learning_progress[skill_id] >= 1.0:
                    continue
                
                # Check prerequisites
                prerequisites_met = True
                for prereq in skill.prerequisites:
                    if prereq not in self.learning_progress or self.learning_progress[prereq] < 0.8:
                        prerequisites_met = False
                        break
                
                if prerequisites_met:
                    ready_skills.append(skill)
            
            # Sort by difficulty and progress
            ready_skills.sort(key=lambda x: (
                0 if x.difficulty == "beginner" else 1 if x.difficulty == "intermediate" else 2,
                self.learning_progress.get(x.skill_id, 0.0)
            ))
            
            # Return first 3 skills for the week
            return ready_skills[:3]
            
        except Exception as e:
            logger.error(f"Weekly lesson plan generation error: {e}")
            return []

    def get_market_snapshot(self) -> Optional[MarketSnapshot]:
        """Get current market snapshot."""
        return self.current_snapshot

    def get_macro_analysis(self) -> Optional[MacroAnalysis]:
        """Get current macro analysis."""
        return self.macro_analysis

    def get_scenario_forecast(self) -> Optional[ScenarioForecast]:
        """Get current scenario forecast."""
        return self.scenario_forecast

    def get_recommendations(self) -> Dict[str, InvestmentRecommendation]:
        """Get current investment recommendations."""
        return self.recommendations

    def get_skill(self, skill_id: str) -> Optional[InvestmentSkill]:
        """Get a specific investment skill."""
        return self.skills_map.get(skill_id)

    def _get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol."""
        try:
            if not self.yfinance_available:
                return None
            
            import yfinance as yf
            stock = yf.Ticker(symbol)
            data = stock.history(period="1d")
            if not data.empty:
                return data["Close"].iloc[-1]
            return None
            
        except Exception as e:
            logger.error(f"Price fetch error for {symbol}: {e}")
            return None

    def _get_historical_data(self, symbol: str, period: str = "1mo") -> Optional[pd.DataFrame]:
        """Get historical data for a symbol."""
        try:
            if not self.yfinance_available:
                return None
            
            import yfinance as yf
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            return data if not data.empty else None
            
        except Exception as e:
            logger.error(f"Historical data fetch error for {symbol}: {e}")
            return None

    def process_user_query(self, event_data: Dict[str, Any]):
        """Process user speech for investment-related queries."""
        try:
            text = event_data.get("text", "").lower()
            
            # Check for investment-related keywords
            if any(keyword in text for keyword in ["market", "investment", "portfolio", "recommendation", "learn", "skill"]):
                
                # Use LLM to understand the query intent
                analysis_prompt = f"""
                Analyze this user query for investment intent: "{text}"
                
                Extract:
                - Action (get_snapshot, get_analysis, get_recommendations, learn_skill, etc.)
                - Specific parameters if mentioned
                - Risk preference if mentioned
                
                Return as JSON with keys: action, parameters, risk_preference
                """
                
                analysis_result = self.llm.get_response(
                    user_text=analysis_prompt, 
                    role="investment_analyst", 
                    temperature=0.1
                )
                
                # Process different types of queries
                if "market" in text and ("snapshot" in text or "update" in text):
                    snapshot = self.get_market_snapshot()
                    if snapshot:
                        response = self._format_market_snapshot(snapshot)
                        bus.publish("voice.assistant_response_start", {
                            "text": response, 
                            "llm_latency": 0.1
                        })
                    else:
                        bus.publish("voice.assistant_response_start", {
                            "text": "Market snapshot not available. Please try again later.",
                            "llm_latency": 0.1
                        })
                
                elif "analysis" in text or "macro" in text:
                    analysis = self.get_macro_analysis()
                    if analysis:
                        response = self._format_macro_analysis(analysis)
                        bus.publish("voice.assistant_response_start", {
                            "text": response,
                            "llm_latency": 0.1
                        })
                    else:
                        bus.publish("voice.assistant_response_start", {
                            "text": "Macro analysis not available. Please try again later.",
                            "llm_latency": 0.1
                        })
                
                elif "recommendation" in text or "advice" in text:
                    recommendations = self.get_recommendations()
                    if recommendations:
                        response = self._format_recommendations(recommendations)
                        bus.publish("voice.assistant_response_start", {
                            "text": response,
                            "llm_latency": 0.1
                        })
                    else:
                        bus.publish("voice.assistant_response_start", {
                            "text": "Investment recommendations not available. Please try again later.",
                            "llm_latency": 0.1
                        })
                
                elif "learn" in text or "skill" in text or "lesson" in text:
                    # Get weekly lesson plan
                    lesson_plan = self.get_weekly_lesson_plan()
                    if lesson_plan:
                        response = self._format_lesson_plan(lesson_plan)
                        bus.publish("voice.assistant_response_start", {
                            "text": response,
                            "llm_latency": 0.1
                        })
                    else:
                        bus.publish("voice.assistant_response_start", {
                            "text": "No lessons available at this time. Please complete prerequisites first.",
                            "llm_latency": 0.1
                        })
                
        except Exception as e:
            logger.error(f"Query processing error: {e}")
            bus.publish("voice.assistant_response_start", {
                "text": "I encountered an error processing your investment query. Please try again.",
                "llm_latency": 0.1
            })

    def handle_market_data_request(self, event_data: Dict[str, Any]):
        """Handle direct market data requests."""
        try:
            request_type = event_data.get("type", "snapshot")
            
            if request_type == "snapshot":
                snapshot = self.get_market_snapshot()
                bus.publish("market_data_response", {
                    "type": "snapshot",
                    "data": snapshot.__dict__ if snapshot else None
                })
            
            elif request_type == "analysis":
                analysis = self.get_macro_analysis()
                bus.publish("market_data_response", {
                    "type": "analysis",
                    "data": analysis.__dict__ if analysis else None
                })
            
            elif request_type == "forecast":
                forecast = self.get_scenario_forecast()
                bus.publish("market_data_response", {
                    "type": "forecast",
                    "data": forecast.__dict__ if forecast else None
                })
            
        except Exception as e:
            logger.error(f"Market data request error: {e}")

    def _format_market_snapshot(self, snapshot: MarketSnapshot) -> str:
        """Format market snapshot for voice response."""
        return f"""
        Current Market Snapshot as of {snapshot.timestamp.strftime('%Y-%m-%d %H:%M')}:
        
        SPY: ${snapshot.spy_price:.2f}
        QQQ: ${snapshot.qqq_price:.2f}
        VIX: {snapshot.vix_level:.2f}
        10-Year Treasury Yield: {snapshot.ten_year_yield:.2f}%
        Gold: ${snapshot.gold_price:.2f} per ounce
        Oil: ${snapshot.oil_price:.2f} per barrel
        Bitcoin: ${snapshot.bitcoin_price:.2f}
        
        Market Sentiment: {snapshot.market_sentiment.value}
        Volatility Index: {snapshot.volatility_index:.2f}
        """

    def _format_macro_analysis(self, analysis: MacroAnalysis) -> str:
        """Format macro analysis for voice response."""
        return f"""
        Current Macro Analysis:
        
        Fed Policy: {analysis.fed_policy}
        Geopolitical Risk: {analysis.geopolitical_risk}
        Tariff Impact: {analysis.tariff_impact}
        Seasonality: {analysis.seasonality_factor}
        Inflation Trend: {analysis.inflation_trend}
        Growth Outlook: {analysis.growth_outlook}
        
        Overall Risk Assessment: {analysis.risk_assessment.value}
        """

    def _format_recommendations(self, recommendations: Dict[str, InvestmentRecommendation]) -> str:
        """Format investment recommendations for voice response."""
        response = "Current Investment Recommendations:\n\n"
        
        for asset_class, recommendation in recommendations.items():
            response += f"{asset_class.capitalize()}: {recommendation.action.upper()} "
            response += f"(Confidence: {recommendation.confidence:.0%})\n"
            response += f"Risk Level: {recommendation.risk_level.value}\n"
            response += f"Assumptions: {', '.join(recommendation.assumptions)}\n\n"
        
        return response

    def _format_lesson_plan(self, lesson_plan: List[InvestmentSkill]) -> str:
        """Format weekly lesson plan for voice response."""
        if not lesson_plan:
            return "No lessons available at this time."
        
        response = "Your Weekly Investment Learning Plan:\n\n"
        
        for i, skill in enumerate(lesson_plan, 1):
            response += f"{i}. {skill.name} ({skill.difficulty.capitalize()})\n"
            response += f"   Description: {skill.description}\n"
            response += f"   Progress: {self.learning_progress.get(skill.skill_id, 0.0):.0%}\n\n"
        
        response += "Say 'start lesson' followed by the skill name to begin learning."
        
        return response