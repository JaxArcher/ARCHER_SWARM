# ARCHER SWARM 2.0 - Troubleshooting Guide

## Common Issues & Solutions

### General Issues

#### ARCHER Not Responding

**Symptoms**:
- No response to voice commands
- GUI not updating
- Services show as unhealthy

**Diagnosis**:
```bash
# Check service status
docker-compose ps

# Check logs
docker-compose logs archer-backend

# Test API endpoint
curl http://localhost:8000/health
```

**Solutions**:

1. **Restart services**:
   ```bash
   docker-compose restart
   ```

2. **Check dependencies**:
   ```bash
   # Verify all services are running
   docker-compose ps | grep "Up"
   
   # Check database connectivity
   curl http://localhost:8000/health | grep memory
   ```

3. **Verify configuration**:
   ```bash
   # Check config files
   cat config/production.yaml
   
   # Verify environment variables
   docker exec archer-backend env | grep API_KEY
   ```

#### Poor Voice Recognition

**Symptoms**:
- Wake word not detected
- Commands misinterpreted
- High error rate in transcription

**Diagnosis**:
```bash
# Test microphone
arec --format=wav --duration=5 --rate=16000 test.wav
aplay test.wav

# Check STT service
curl -X POST http://localhost:8000/api/stt/test \
  -H "Content-Type: audio/wav" \
  --data-binary @test.wav
```

**Solutions**:

1. **Adjust wake word sensitivity**:
   ```yaml
   # In config/production.yaml
   voice:
     wake_word_sensitivity: 0.7  # 0.1-1.0
   ```

2. **Retrain wake word**:
   ```bash
   # Run wake word training
   python scripts/train_wake_word.py
   ```

3. **Reduce background noise**:
   ```yaml
   # Enable noise reduction
   voice:
     noise_reduction: true
     noise_suppression_level: 3
   ```

#### High Resource Usage

**Symptoms**:
- CPU usage >80%
- Memory usage >80%
- Slow response times

**Diagnosis**:
```bash
# Check resource usage
docker stats archer-backend

# Profile memory usage
python -m memory_profiler src/main.py
```

**Solutions**:

1. **Optimize cache settings**:
   ```yaml
   # Reduce cache sizes
   graph:
     cache_size: 1000
   
   memory:
     cache_size: 500
   ```

2. **Limit concurrent operations**:
   ```yaml
   # Reduce thread pool size
   performance:
     thread_pool_size: 4
   ```

3. **Disable non-critical features**:
   ```yaml
   # Disable observer mode
   vision:
     enabled: false
   ```

### Module 10 Specific Issues

#### Market Data Not Updating

**Symptoms**:
- Stale market data in responses
- Market snapshot shows old timestamps
- API connection errors in logs

**Diagnosis**:
```bash
# Check market data service
docker-compose logs archer-backend | grep "market"

# Test market data endpoint
curl http://localhost:8000/api/market/snapshot

# Check API connectivity
python -c "import yfinance as yf; print(yf.Ticker('SPY').info['regularMarketPrice'])"
```

**Solutions**:

1. **Verify API keys**:
   ```bash
   # Check Alpha Vantage key
echo $ALPHA_VANTAGE_API_KEY
   
   # Check FRED key
echo $FRED_API_KEY
   ```

2. **Test fallback to yfinance**:
   ```yaml
   # In config/investment_config.yaml
   market_data:
     primary: "yfinance"
     fallback: "alpha_vantage"
   ```

3. **Manual data refresh**:
   ```bash
   # Force market data update
   curl -X POST http://localhost:8000/admin/refresh-market-data
   ```

4. **Check network connectivity**:
   ```bash
   # Test internet connection
   ping api.yahoofinance.com
   
   # Test Alpha Vantage
   curl "https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol=SPY&apikey=demo"
   ```

#### Investment Recommendations Not Working

**Symptoms**:
- No recommendations generated
- Recommendations show "N/A"
- Error messages about missing data

**Diagnosis**:
```bash
# Check recommendation service
docker-compose logs archer-backend | grep "recommendation"

# Test recommendation endpoint
curl http://localhost:8000/api/investment/recommendations

# Check market data availability
curl http://localhost:8000/api/market/snapshot | grep "spy_price"
```

**Solutions**:

1. **Ensure market data is available**:
   ```bash
   # Update market data first
   curl -X POST http://localhost:8000/admin/refresh-market-data
   
   # Then generate recommendations
   curl http://localhost:8000/api/investment/recommendations
   ```

2. **Check risk profile configuration**:
   ```yaml
   # In config/investment_config.yaml
   recommendations:
     risk_profile: "moderate"  # conservative, moderate, aggressive, high_risk
   ```

3. **Verify data freshness**:
   ```bash
   # Check last update time
   curl http://localhost:8000/api/market/last-update
   
   # Data should be < 24 hours old
   ```

#### Learning System Issues

**Symptoms**:
- Learning progress not saving
- Skills not unlocking
- Lesson plan generation failures

**Diagnosis**:
```bash
# Check learning system logs
docker-compose logs archer-backend | grep "learning"

# Test learning progress endpoint
curl http://localhost:8000/api/learning/progress

# Check skill definitions
python -c "from src.agents.investment_markets_agent import InvestmentMarketsAgent; agent = InvestmentMarketsAgent(); print(list(agent.skills_map.keys()))"
```

**Solutions**:

1. **Reset learning progress**:
   ```bash
   # Reset all progress
   curl -X POST http://localhost:8000/admin/reset-learning
   ```

2. **Verify skill prerequisites**:
   ```python
   # Check skill dependencies
   from src.agents.investment_markets_agent import InvestmentMarketsAgent
   agent = InvestmentMarketsAgent()
   
   for skill_id, skill in agent.skills_map.items():
       print(f"{skill.name}: {skill.prerequisites}")
   ```

3. **Check progress tracking**:
   ```bash
   # Get current progress
   curl http://localhost:8000/api/learning/progress
   
   # Should show progress for each skill
   ```

### Performance Issues

#### Slow Market Data Updates

**Symptoms**:
- Market updates take >1 second
- High latency in market queries
- Timeout errors in market operations

**Diagnosis**:
```bash
# Check market update performance
curl http://localhost:8000/metrics | grep "market_update"

# Profile market update
python -m cProfile -o market_profile.prof src/agents/investment_markets_agent.py
```

**Solutions**:

1. **Reduce update frequency**:
   ```yaml
   # In config/investment_config.yaml
   market_data:
     update_frequency: 120  # 2 hours instead of 60 minutes
   ```

2. **Limit monitored assets**:
   ```yaml
   # Monitor only essential assets
   market_data:
     monitored_assets:
       - "SPY"
       - "QQQ"
       - "^VIX"
   ```

3. **Enable caching**:
   ```yaml
   # Increase cache size and TTL
   market_data:
     cache_size: 500
     cache_ttl: 7200  # 2 hours
   ```

#### High Memory Usage in Learning System

**Symptoms**:
- Memory usage grows over time
- Learning system crashes
- Out of memory errors

**Diagnosis**:
```bash
# Monitor memory usage
docker stats archer-backend | grep "MEM"

# Check learning system memory
python -m memory_profiler src/agents/investment_markets_agent.py
```

**Solutions**:

1. **Limit learning history**:
   ```python
   # In investment_markets_agent.py
   def _prune_learning_history(self):
       """Keep only 30 days of learning history."""
       if len(self.learning_history) > 30:
           self.learning_history = self.learning_history[-30:]
   ```

2. **Disable unused features**:
   ```yaml
   # In config/investment_config.yaml
   learning:
     enabled: false  # Temporarily disable
   ```

3. **Optimize data structures**:
   ```python
   # Use more memory-efficient structures
   from collections import deque
   
   self.learning_history = deque(maxlen=30)  # Auto-pruning
   ```

### Integration Issues

#### Event Bus Integration Problems

**Symptoms**:
- Events not being processed
- Market updates not triggering
- Recommendations not published

**Diagnosis**:
```bash
# Check event bus health
curl http://localhost:8000/health | grep "event_bus"

# Test event publishing
python -c "
from src.events.bus import bus
bus.publish('test.event', {'data': 'test'})
print('Event published')
"

# Check event subscriptions
docker-compose logs archer-backend | grep "subscribe"
```

**Solutions**:

1. **Verify event subscriptions**:
   ```python
   # Check active subscriptions
   from src.events.bus import bus
   print(f"Active subscriptions: {len(bus._subscriptions)}")
   ```

2. **Test event flow**:
   ```bash
   # Publish test event
   curl -X POST http://localhost:8000/admin/test-event \
     -H "Content-Type: application/json" \
     -d '{"event": "market.test", "data": {"symbol": "SPY"}}'
   
   # Check if processed
   docker-compose logs archer-backend | grep "market.test"
   ```

3. **Check event priorities**:
   ```python
   # Ensure correct priority
   from src.events.bus_optimized import EventPriority
   
   bus.publish("market.update", data, priority=EventPriority.HIGH)
   ```

#### Personality Engine Integration Issues

**Symptoms**:
- Responses lack personality traits
- No probabilistic language
- Technical style not applied

**Diagnosis**:
```bash
# Check personality engine status
curl http://localhost:8000/health | grep "personality"

# Test personality application
python -c "
from src.agents.personality_engine import PersonalityEngine
engine = PersonalityEngine()
print(engine.get_personality('investment_markets'))
"

# Check integration
docker-compose logs archer-backend | grep "personality"
```

**Solutions**:

1. **Reintegrate personality engine**:
   ```python
   # In main.py
   personality_engine.integrate_with_investment_agent(investment_agent)
   ```

2. **Verify personality profile**:
   ```python
   # Check investment personality
   from src.agents.personality_engine import PersonalityEngine
   engine = PersonalityEngine()
   personality = engine.get_personality("investment_markets")
   print(f"Traits: {[t.value for t in personality.primary_traits]}")
   ```

3. **Test response formatting**:
   ```python
   # Test personality application
   response = "The market will rise"
   enhanced = engine.apply_personality_to_response(
       "investment_markets", 
       response,
       {"include_technical_details": True}
   )
   print(enhanced)
   ```

### Data Quality Issues

#### Missing Market Data

**Symptoms**:
- NaN values in market snapshot
- Missing prices for assets
- Incomplete market data

**Diagnosis**:
```bash
# Check market data completeness
curl http://localhost:8000/api/market/snapshot | jq '. | del(.timestamp) | to_entries[] | select(.value == null)'

# Test individual asset
python -c "import yfinance as yf; print(yf.Ticker('GC=F').info)"
```

**Solutions**:

1. **Add fallback data sources**:
   ```yaml
   # In config/investment_config.yaml
   market_data:
     primary: "yfinance"
     fallback: ["alpha_vantage", "fred", "manual"]
   ```

2. **Implement data validation**:
   ```python
   # In investment_markets_agent.py
   def _validate_market_data(self, data):
       """Validate market data completeness."""
       required_fields = ['spy_price', 'qqq_price', 'vix_level']
       
       missing = [field for field in required_fields if not getattr(data, field, None)]
       
       if missing:
           logger.warning(f"Missing market data: {missing}")
           return False
       
       return True
   ```

3. **Use cached data as fallback**:
   ```python
   # In investment_markets_agent.py
   def _get_market_snapshot(self):
       try:
           return self._update_market_snapshot()
       except MarketDataUnavailableError:
           logger.warning("Using cached market data")
           return self._get_cached_snapshot()
   ```

#### Inconsistent Market Data

**Symptoms**:
- Conflicting data from different sources
- Unrealistic price movements
- Data quality warnings

**Diagnosis**:
```bash
# Compare data sources
python -c "
import yfinance as yf
print('Yahoo:', yf.Ticker('SPY').info['regularMarketPrice'])
# Compare with other sources
"

# Check data validation
docker-compose logs archer-backend | grep "data_validation"
```

**Solutions**:

1. **Implement data reconciliation**:
   ```python
   # In investment_markets_agent.py
   def _reconcile_data_sources(self, yahoo_data, alpha_data):
       """Reconcile data from multiple sources."""
       # Use most recent data
       # Validate consistency
       # Flag discrepancies
   ```

2. **Add data quality checks**:
   ```python
   # In investment_markets_agent.py
   def _check_data_quality(self, data):
       """Check for unrealistic values."""
       if abs(data.spy_change) > 0.1:  # >10% move
           logger.warning(f"Unusual SPY movement: {data.spy_change}")
           return False
       return True
   ```

3. **Implement source prioritization**:
   ```yaml
   # In config/investment_config.yaml
   market_data:
     source_priority: ["yfinance", "alpha_vantage", "fred"]
     max_deviation: 0.02  # 2% tolerance
   ```

### Security Issues

#### API Key Exposure

**Symptoms**:
- API keys in logs
- Keys visible in error messages
- Unauthorized API access

**Diagnosis**:
```bash
# Check for key exposure
docker-compose logs archer-backend | grep -i "api.*key"

# Test key security
python -c "import os; print('KEY' in str(os.environ))")
```

**Solutions**:

1. **Mask keys in logs**:
   ```python
   # In logging configuration
   logging.basicConfig(
       format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s',
       filters=[PIIRedactionFilter()]
   )
   ```

2. **Use environment variables**:
   ```bash
   # Set keys in environment
   export ALPHA_VANTAGE_API_KEY="your_key"
   
   # Never hardcode
   ```

3. **Rotate compromised keys**:
   ```bash
   # Generate new key
   openssl rand -hex 32
   
   # Update in .env
   sed -i "s/ALPHA_VANTAGE_API_KEY=.*/ALPHA_VANTAGE_API_KEY=new_key/" .env
   
   # Restart services
   docker-compose restart
   ```

#### Unauthorized Access Attempts

**Symptoms**:
- Failed login attempts
- Unusual API access patterns
- Rate limiting triggered

**Diagnosis**:
```bash
# Check security logs
tail -f logs/security.log | grep "UNAUTHORIZED"

# Monitor API access
curl http://localhost:8000/metrics | grep "unauthorized"
```

**Solutions**:

1. **Enable rate limiting**:
   ```yaml
   # In config/production.yaml
   security:
     rate_limit:
       enabled: true
       requests_per_minute: 60
       burst_limit: 10
   ```

2. **Implement IP blocking**:
   ```python
   # In security middleware
   from flask_limiter import Limiter
   from flask_limiter.util import get_remote_address
   
   limiter = Limiter(
       app,
       key_func=get_remote_address,
       default_limits=["60 per minute"]
   )
   ```

3. **Add authentication**:
   ```yaml
   # In config/production.yaml
   security:
     require_authentication: true
     api_key_required: true
   ```

## Advanced Troubleshooting

### Debugging Market Analysis

**Tools**:
```bash
# Enable debug logging
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from src.agents.investment_markets_agent import InvestmentMarketsAgent
agent = InvestmentMarketsAgent()
agent._update_macro_analysis()
"

# Profile analysis performance
python -m cProfile -o analysis.prof src/agents/investment_markets_agent.py
```

**Common Analysis Issues**:

1. **Missing Fed policy data**:
   ```python
   # Check FRED API connectivity
   import requests
   response = requests.get("https://api.stlouisfed.org/fred/series/observations?series_id=DGS10&api_key=demo")
   print(response.status_code)
   ```

2. **Geopolitical risk calculation errors**:
   ```python
   # Test with mock data
   agent._analyze_geopolitical_risk()
   ```

3. **Seasonality pattern mismatches**:
   ```python
   # Verify date-based calculations
   from datetime import datetime
   print(datetime.now().month)  # Should match expected season
   ```

### Debugging Recommendation Engine

**Tools**:
```bash
# Test recommendation logic
python -c "
from src.agents.investment_markets_agent import InvestmentMarketsAgent
agent = InvestmentMarketsAgent()

# Mock market data
agent.current_snapshot = create_test_snapshot()
agent.macro_analysis = create_test_analysis()

# Generate recommendations
recommendations = agent._update_recommendations()
print(recommendations)
"

# Check risk assessment
python -c "
from src.agents.investment_markets_agent import InvestmentMarketsAgent
agent = InvestmentMarketsAgent()

risk = agent._assess_macro_risk(
    fed_policy="neutral",
    geopolitical_risk="moderate",
    tariff_impact="moderate",
    seasonality_factor="neutral",
    inflation_trend="moderate",
    growth_outlook="moderate"
)
print(f'Risk: {risk.value}')
"
```

**Common Recommendation Issues**:

1. **Low confidence scores**:
   - Check data quality
   - Verify analysis completeness
   - Review risk assessment

2. **Conflicting recommendations**:
   - Check macro vs. technical signals
   - Review sentiment analysis
   - Validate data consistency

3. **Missing asset classes**:
   - Verify configuration
   - Check data availability
   - Review user preferences

### Debugging Learning System

**Tools**:
```bash
# Test skill progression
python -c "
from src.agents.investment_markets_agent import InvestmentMarketsAgent
agent = InvestmentMarketsAgent()

# Check skill prerequisites
for skill_id, skill in agent.skills_map.items():
    missing = [p for p in skill.prerequisites if p not in agent.learning_progress or agent.learning_progress[p] < 0.8]
    if missing:
        print(f'{skill.name}: Missing {missing}')
    else:
        print(f'{skill.name}: Ready')
"

# Test lesson plan generation
python -c "
from src.agents.investment_markets_agent import InvestmentMarketsAgent
agent = InvestmentMarketsAgent()

# Set some progress
agent.learning_progress = {
    'skill_001': 1.0,  # Market Basics completed
    'skill_002': 0.5   # Risk Management 50% complete
}

# Generate plan
plan = agent.get_weekly_lesson_plan()
print(f'Recommended: {[s.name for s in plan]}')
"
```

**Common Learning Issues**:

1. **Skills not unlocking**:
   - Check prerequisite completion
   - Verify progress thresholds
   - Review skill dependencies

2. **Progress not saving**:
   - Check database connectivity
   - Verify data persistence
   - Test save operations

3. **Lesson plan generation failures**:
   - Validate skill definitions
   - Check progress tracking
   - Review difficulty balancing

## Performance Optimization Guide

### Profiling Tools

```bash
# CPU profiling
python -m cProfile -o profile.prof src/main.py

# Memory profiling
python -m memory_profiler src/main.py

# Line-by-line profiling
kernprof -l -v src/agents/investment_markets_agent.py
```

### Optimization Techniques

**Market Data Updates**:
```python
# Batch processing
async def _update_multiple_assets(self, symbols):
    """Fetch multiple assets in one API call."""
    data = yf.download(symbols, period="1d")
    return {s: data["Close"][s].iloc[-1] for s in symbols}

# Caching
@lru_cache(maxsize=100)
def _get_cached_price(self, symbol):
    """Cache prices to reduce API calls."""
    return self._get_current_price(symbol)
```

**Macro Analysis**:
```python
# Lazy evaluation
def _get_fed_policy(self):
    """Calculate Fed policy only when needed."""
    if not hasattr(self, '_fed_policy'):
        self._fed_policy = self._calculate_fed_policy()
    return self._fed_policy

# Parallel processing
async def _parallel_analysis(self):
    """Run multiple analyses concurrently."""
    tasks = [
        self._analyze_fed_policy(),
        self._analyze_geopolitical_risk(),
        self._analyze_inflation()
    ]
    return await asyncio.gather(*tasks)
```

**Recommendation Generation**:
```python
# Memoization
@lru_cache(maxsize=50)
def _get_recommendation_cache(self, asset_class, risk_level):
    """Cache recommendations by asset class and risk."""
    return self._generate_recommendation(asset_class, risk_level)

# Early termination
async def _generate_recommendations(self):
    """Stop if data quality is insufficient."""
    if not self._validate_data_quality():
        return self._get_cached_recommendations()
    
    return await self._full_recommendation_analysis()
```

### Performance Monitoring

```bash
# Track key metrics
curl http://localhost:8000/metrics | grep "market"

# Set up alerts
# Market update time > 500ms
# Cache hit rate < 80%
# Error rate > 5%
```

## Summary

This Troubleshooting Guide provides comprehensive solutions for common issues in ARCHER SWARM 2.0, with specific focus on Module 10 (Investment & Markets Agent). The guide covers:

### General Issues
- System responsiveness
- Voice recognition
- Resource management

### Module 10 Specifics
- Market data updates
- Investment recommendations
- Learning system operations

### Performance Optimization
- Profiling tools
- Optimization techniques
- Performance monitoring

### Advanced Debugging
- Market analysis
- Recommendation engine
- Learning system

**For issues not covered in this guide, please consult the full documentation or contact support.**

---*ARCHER SWARM 2.0 Troubleshooting Guide v2.0*  
*Last Updated: January 5, 2026*  
*Includes Module 10: Investment & Markets Agent Troubleshooting*