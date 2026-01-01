# DEV04: Multi-Service Integration
## Complete Implementation Guide

**Role**: Multi-Service Integration Specialist  
**Priority**: P1 - HIGH VALUE  
**Timeline**: 3-4 days  
**Dependencies**: ✅ DEV01 COMPLETE, ✅ DEV02 COMPLETE, ✅ DEV03 COMPLETE  
**Status**: 🟢 READY TO START

---

## 📋 MISSION OVERVIEW

Implement intelligent multi-service querying that:

1. **Routes queries** to multiple online services (Claude, ChatGPT, Gemini, etc.) when web-it is active
2. **Queries in parallel** - minimum 2 services simultaneously
3. **Compares responses** - detects contradictions and inconsistencies
4. **First-responder pattern** - responds with first completion, then compares
5. **Code handling** - displays code in canvas only (no TTS)
6. **Service health** - monitors and routes around failures

This enables **ARCHER to leverage multiple AI services** for better answers.

---

## 🎯 DELIVERABLES

### Primary Files
1. ✅ `src/services/multi_service.py` (~600-700 lines)
2. ✅ `src/services/response_comparison.py` (~400-500 lines)
3. ✅ `src/services/context_router.py` (~300-400 lines)
4. ✅ `src/services/connectors/claude_connector.py` (~400 lines)
5. ✅ `src/services/connectors/chatgpt_connector.py` (~400 lines)
6. ✅ `src/services/connectors/gemini_connector.py` (~400 lines)

### Testing & Documentation
7. ✅ `tests/test_multi_service.py`
8. ✅ `tests/test_response_comparison.py`
9. ✅ `tests/test_service_connectors.py`
10. ✅ `tests/benchmark_multi_service.py`
11. ✅ `docs/DEV04_HANDOFF.md`

### Integration
12. ✅ Subscribe to webit.* events from DEV03
13. ✅ Integrate with conversation flow from DEV03
14. ✅ Publish service.* events to bus

---

## 📊 DEV01, DEV02, DEV03 INSIGHTS

### From DEV01 (Event System)
```python
# Available events
"graph.response_finalized"  # Query completed
```

### From DEV02 (LLM Router)
```python
# For comparison baseline
router.assistant(prompt)  # Local LLM response
```

### From DEV03 (Voice & Web-It)
```python
# Critical for you!
"webit.activated"     # Route to online services
"webit.deactivated"   # Back to local only
webit.is_active()     # Check if web-it mode on
```

**Your Events to Publish**:
```python
"service.query_started"       # Multi-service query begins
"service.first_response"      # First service responds
"service.all_responses"       # All services responded
"service.comparison_complete" # Comparison done
"service.contradiction"       # Contradictions found
"service.error"              # Service error
```

---

## 🔧 TASK 1: MULTI-SERVICE MANAGER

**File**: `src/services/multi_service.py`  
**Lines**: ~600-700  
**Time**: 1.5 days

### Requirements

Core multi-service engine that:
1. **Queries ≥2 services** in parallel
2. **First-responder pattern** - return first completion
3. **Collects all responses** for comparison
4. **Routes around failures** - skip unhealthy services
5. **Manages rate limits** per service
6. **Canvas-only code** - detect code, don't TTS it

### Implementation

```python
# src/services/multi_service.py

"""
Multi-Service Integration Manager
Routes queries to multiple online AI services in parallel

Supported Services:
- Claude (Anthropic)
- ChatGPT (OpenAI)
- Gemini (Google)
- OpenCode CLI (local)
- Vibe CLI (local)
"""

import asyncio
import logging
import time
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta

from src.events.bus import bus, EventPriority

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

class ServiceType(str, Enum):
    """Available service types"""
    CLAUDE = "claude"
    CHATGPT = "chatgpt"
    GEMINI = "gemini"
    OPENCODE = "opencode"
    VIBE = "vibe"
    LOCAL = "local"  # Ollama from DEV02


@dataclass
class ServiceConfig:
    """Configuration for a service"""
    name: str
    enabled: bool = True
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    
    # Rate limiting
    requests_per_minute: int = 60
    requests_per_day: int = 10000
    
    # Performance
    timeout_seconds: int = 30
    max_retries: int = 2
    
    # Cost (relative)
    cost_per_1k_tokens: float = 0.0
    
    # Capabilities
    supports_streaming: bool = True
    supports_vision: bool = False
    supports_function_calling: bool = False
    
    # Health tracking
    consecutive_failures: int = 0
    last_failure: Optional[datetime] = None
    last_success: Optional[datetime] = None


@dataclass
class QueryResult:
    """Result from a single service"""
    service: ServiceType
    response: str
    latency: float
    tokens: int
    cost: float
    cached: bool = False
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MultiServiceResult:
    """Result from multi-service query"""
    query: str
    results: List[QueryResult]
    first_responder: Optional[QueryResult] = None
    comparison: Optional[Dict[str, Any]] = None
    total_latency: float = 0.0
    services_queried: int = 0
    services_succeeded: int = 0


# ============================================================================
# MULTI-SERVICE MANAGER
# ============================================================================

class MultiServiceManager:
    """
    Manages parallel queries to multiple AI services.
    
    Features:
    - Parallel querying (≥2 services)
    - First-responder pattern
    - Response comparison
    - Health monitoring
    - Rate limiting
    - Cost tracking
    
    Usage:
        manager = MultiServiceManager()
        
        # Add services
        manager.add_service(claude_connector, ServiceType.CLAUDE)
        manager.add_service(chatgpt_connector, ServiceType.CHATGPT)
        
        # Query all services
        result = await manager.query_all(
            "What is quantum entanglement?",
            min_services=2
        )
        
        # Get first response immediately
        first = result.first_responder
        print(first.response)
        
        # Compare all responses
        comparison = result.comparison
    """
    
    def __init__(
        self,
        min_parallel_services: int = 2,
        enable_comparison: bool = True,
        enable_code_detection: bool = True
    ):
        """
        Initialize multi-service manager.
        
        Args:
            min_parallel_services: Minimum services to query in parallel
            enable_comparison: Enable response comparison
            enable_code_detection: Detect code and route to canvas only
        """
        self.min_parallel_services = min_parallel_services
        self.enable_comparison = enable_comparison
        self.enable_code_detection = enable_code_detection
        
        # Service registry
        self._services: Dict[ServiceType, Any] = {}  # connector instances
        self._configs: Dict[ServiceType, ServiceConfig] = {}
        
        # Health tracking
        self._health_status: Dict[ServiceType, str] = {}  # "healthy" | "degraded" | "unhealthy"
        
        # Statistics
        self._total_queries = 0
        self._total_cost = 0.0
        self._service_usage: Dict[ServiceType, int] = {}
        
        logger.info("MultiServiceManager initialized")
    
    def add_service(
        self,
        connector: Any,
        service_type: ServiceType,
        config: Optional[ServiceConfig] = None
    ):
        """
        Add a service to the manager.
        
        Args:
            connector: Service connector instance
            service_type: Type of service
            config: Service configuration (optional)
        """
        if config is None:
            config = ServiceConfig(name=service_type.value)
        
        self._services[service_type] = connector
        self._configs[service_type] = config
        self._health_status[service_type] = "healthy"
        self._service_usage[service_type] = 0
        
        logger.info(f"Added service: {service_type.value}")
    
    def _get_healthy_services(self) -> List[ServiceType]:
        """
        Get list of healthy services.
        
        Returns:
            List of healthy service types
        """
        healthy = []
        
        for service_type in self._services:
            config = self._configs[service_type]
            
            # Check if enabled
            if not config.enabled:
                continue
            
            # Check health status
            if self._health_status[service_type] == "unhealthy":
                continue
            
            # Check consecutive failures
            if config.consecutive_failures >= 3:
                continue
            
            healthy.append(service_type)
        
        return healthy
    
    def _is_code_response(self, text: str) -> bool:
        """
        Detect if response contains code.
        
        Args:
            text: Response text
        
        Returns:
            True if contains code
        """
        if not self.enable_code_detection:
            return False
        
        # Simple heuristics
        code_indicators = [
            "```",           # Markdown code blocks
            "def ",          # Python functions
            "function ",     # JavaScript functions
            "class ",        # Classes
            "import ",       # Imports
            "const ",        # Constants
            "let ",          # Variables
            "var ",          # Variables
            "public ",       # Java/C# modifiers
            "private ",      # Java/C# modifiers
        ]
        
        for indicator in code_indicators:
            if indicator in text:
                return True
        
        # Check if >30% of lines start with whitespace (indentation)
        lines = text.split('\n')
        if len(lines) > 5:
            indented = sum(1 for line in lines if line.startswith((' ', '\t')))
            if indented / len(lines) > 0.3:
                return True
        
        return False
    
    async def _query_service(
        self,
        service_type: ServiceType,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """
        Query a single service.
        
        Args:
            service_type: Service to query
            query: Query text
            context: Additional context
        
        Returns:
            Query result
        """
        connector = self._services[service_type]
        config = self._configs[service_type]
        
        start_time = time.time()
        
        try:
            # Query the service
            if hasattr(connector, 'generate'):
                # Local LLM (Ollama)
                result = await connector.generate(query)
                response = result.get('response', '')
                tokens = result.get('tokens', 0)
            
            elif hasattr(connector, 'query'):
                # Online service
                result = await connector.query(query, context=context)
                response = result.get('response', '')
                tokens = result.get('tokens', 0)
            
            else:
                raise AttributeError(f"Connector for {service_type} missing query method")
            
            latency = time.time() - start_time
            
            # Calculate cost
            cost = (tokens / 1000) * config.cost_per_1k_tokens
            
            # Update health
            config.consecutive_failures = 0
            config.last_success = datetime.now()
            self._health_status[service_type] = "healthy"
            
            # Update usage
            self._service_usage[service_type] += 1
            
            return QueryResult(
                service=service_type,
                response=response,
                latency=latency,
                tokens=tokens,
                cost=cost,
                cached=result.get('cached', False)
            )
        
        except asyncio.TimeoutError:
            logger.warning(f"{service_type} query timed out after {config.timeout_seconds}s")
            
            config.consecutive_failures += 1
            config.last_failure = datetime.now()
            
            if config.consecutive_failures >= 3:
                self._health_status[service_type] = "unhealthy"
            
            return QueryResult(
                service=service_type,
                response="",
                latency=time.time() - start_time,
                tokens=0,
                cost=0.0,
                error="Timeout"
            )
        
        except Exception as e:
            logger.error(f"{service_type} query error: {e}")
            
            config.consecutive_failures += 1
            config.last_failure = datetime.now()
            
            if config.consecutive_failures >= 3:
                self._health_status[service_type] = "unhealthy"
            
            return QueryResult(
                service=service_type,
                response="",
                latency=time.time() - start_time,
                tokens=0,
                cost=0.0,
                error=str(e)
            )
    
    async def query_all(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        services: Optional[List[ServiceType]] = None,
        min_services: Optional[int] = None
    ) -> MultiServiceResult:
        """
        Query multiple services in parallel.
        
        Args:
            query: Query text
            context: Additional context
            services: Specific services to query (None = all healthy)
            min_services: Minimum services to query
        
        Returns:
            Multi-service result with all responses
        
        Example:
            result = await manager.query_all(
                "What is AI?",
                min_services=2
            )
            
            # Get first response
            print(result.first_responder.response)
            
            # Check comparison
            if result.comparison:
                print(result.comparison['contradictions'])
        """
        start_time = time.time()
        self._total_queries += 1
        
        # Determine which services to query
        if services is None:
            services = self._get_healthy_services()
        
        # Ensure minimum services
        min_svcs = min_services or self.min_parallel_services
        if len(services) < min_svcs:
            logger.warning(
                f"Only {len(services)} healthy services available, "
                f"need {min_svcs}"
            )
        
        # Publish start event
        await bus.publish_async(
            "service.query_started",
            {
                "query": query,
                "services": [s.value for s in services],
                "min_services": min_svcs,
                "timestamp": time.time()
            },
            priority=EventPriority.HIGH
        )
        
        # Query all services in parallel
        tasks = [
            self._query_service(service, query, context)
            for service in services
        ]
        
        # Wait for first response
        first_result = None
        if tasks:
            done, pending = await asyncio.wait(
                tasks,
                return_when=asyncio.FIRST_COMPLETED
            )
            
            if done:
                first_result = list(done)[0].result()
                
                # Publish first response event
                await bus.publish_async(
                    "service.first_response",
                    {
                        "service": first_result.service.value,
                        "latency": first_result.latency,
                        "has_code": self._is_code_response(first_result.response),
                        "timestamp": time.time()
                    },
                    priority=EventPriority.HIGH
                )
        
        # Wait for all remaining responses
        if tasks:
            all_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out exceptions
            valid_results = [
                r for r in all_results
                if isinstance(r, QueryResult) and not r.error
            ]
        else:
            valid_results = []
        
        # Calculate total cost
        total_cost = sum(r.cost for r in valid_results)
        self._total_cost += total_cost
        
        # Publish all responses event
        await bus.publish_async(
            "service.all_responses",
            {
                "services_queried": len(services),
                "services_succeeded": len(valid_results),
                "total_cost": total_cost,
                "timestamp": time.time()
            },
            priority=EventPriority.NORMAL
        )
        
        # Compare responses (if enabled)
        comparison = None
        if self.enable_comparison and len(valid_results) >= 2:
            from src.services.response_comparison import compare_responses
            comparison = compare_responses([r.response for r in valid_results])
            
            # Publish comparison event
            await bus.publish_async(
                "service.comparison_complete",
                {
                    "has_contradictions": bool(comparison.get('contradictions')),
                    "similarity_score": comparison.get('similarity', 0.0),
                    "timestamp": time.time()
                },
                priority=EventPriority.NORMAL
            )
        
        total_latency = time.time() - start_time
        
        return MultiServiceResult(
            query=query,
            results=valid_results,
            first_responder=first_result,
            comparison=comparison,
            total_latency=total_latency,
            services_queried=len(services),
            services_succeeded=len(valid_results)
        )
    
    async def query_with_fallback(
        self,
        query: str,
        preferred_service: ServiceType,
        fallback_services: List[ServiceType],
        context: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """
        Query with automatic fallback on failure.
        
        Args:
            query: Query text
            preferred_service: First service to try
            fallback_services: Services to try on failure
            context: Additional context
        
        Returns:
            Query result from successful service
        """
        # Try preferred service first
        result = await self._query_service(preferred_service, query, context)
        
        if not result.error:
            return result
        
        # Try fallback services
        for service in fallback_services:
            result = await self._query_service(service, query, context)
            
            if not result.error:
                return result
        
        # All failed
        logger.error("All services failed for query")
        return result
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status of all services.
        
        Returns:
            Health status dictionary
        """
        return {
            service.value: {
                "status": self._health_status[service],
                "consecutive_failures": self._configs[service].consecutive_failures,
                "last_success": self._configs[service].last_success,
                "last_failure": self._configs[service].last_failure,
                "usage_count": self._service_usage.get(service, 0)
            }
            for service in self._services
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get usage statistics.
        
        Returns:
            Statistics dictionary
        """
        return {
            "total_queries": self._total_queries,
            "total_cost": self._total_cost,
            "service_usage": {
                service.value: count
                for service, count in self._service_usage.items()
            },
            "avg_cost_per_query": (
                self._total_cost / self._total_queries
                if self._total_queries > 0 else 0
            )
        }


# ============================================================================
# SETUP FUNCTION
# ============================================================================

async def create_multi_service_manager(
    services: Dict[ServiceType, Any],
    configs: Optional[Dict[ServiceType, ServiceConfig]] = None
) -> MultiServiceManager:
    """
    Create and initialize multi-service manager.
    
    Args:
        services: Dictionary of service_type → connector
        configs: Optional service configurations
    
    Returns:
        Initialized MultiServiceManager
    """
    manager = MultiServiceManager()
    
    for service_type, connector in services.items():
        config = configs.get(service_type) if configs else None
        manager.add_service(connector, service_type, config)
    
    logger.info(f"Multi-service manager created with {len(services)} services")
    
    return manager


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_multi_service():
        """Test multi-service manager"""
        
        print("Testing Multi-Service Manager...")
        
        # Create mock connectors
        class MockConnector:
            def __init__(self, name, latency=0.2):
                self.name = name
                self.latency = latency
            
            async def query(self, text, **kwargs):
                await asyncio.sleep(self.latency)
                return {
                    "response": f"Response from {self.name}: {text}",
                    "tokens": 50
                }
        
        # Create manager
        manager = MultiServiceManager(min_parallel_services=2)
        
        # Add services
        manager.add_service(MockConnector("Claude", 0.3), ServiceType.CLAUDE)
        manager.add_service(MockConnector("ChatGPT", 0.2), ServiceType.CHATGPT)
        manager.add_service(MockConnector("Gemini", 0.25), ServiceType.GEMINI)
        
        # Test query
        print("\n1. Testing parallel query...")
        result = await manager.query_all("What is AI?")
        
        print(f"  Services queried: {result.services_queried}")
        print(f"  Services succeeded: {result.services_succeeded}")
        print(f"  First responder: {result.first_responder.service.value}")
        print(f"  Total latency: {result.total_latency:.3f}s")
        
        # Test health
        print("\n2. Health status...")
        health = manager.get_health_status()
        for service, status in health.items():
            print(f"  {service}: {status['status']}")
        
        # Stats
        print("\n3. Statistics...")
        stats = manager.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_multi_service())
```

---

## 🔧 TASK 2: RESPONSE COMPARISON

**File**: `src/services/response_comparison.py`  
**Lines**: ~400-500  
**Time**: 1 day

### Requirements

Compare multiple service responses to:
1. **Detect contradictions** - factual disagreements
2. **Calculate similarity** - semantic similarity score
3. **Identify consensus** - points of agreement
4. **Flag concerns** - potential issues for user

### Implementation

```python
# src/services/response_comparison.py

"""
Response Comparison Engine
Compares responses from multiple AI services

Features:
- Contradiction detection
- Semantic similarity
- Consensus identification
- Confidence scoring
"""

import logging
from typing import List, Dict, Any, Set, Tuple
from dataclasses import dataclass
import re

logger = logging.getLogger(__name__)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Contradiction:
    """A contradiction between responses"""
    topic: str
    responses: List[Tuple[int, str]]  # (response_index, conflicting_text)
    severity: str  # "low" | "medium" | "high"
    description: str


@dataclass
class ConsensusPoint:
    """A point of agreement across responses"""
    topic: str
    common_text: str
    response_indices: List[int]
    confidence: float  # 0.0-1.0


# ============================================================================
# COMPARISON ENGINE
# ============================================================================

def compare_responses(responses: List[str]) -> Dict[str, Any]:
    """
    Compare multiple responses for contradictions and consensus.
    
    Args:
        responses: List of response strings from different services
    
    Returns:
        Comparison result dictionary with:
        - contradictions: List of contradictions
        - consensus_points: List of consensus points
        - similarity: Overall similarity score (0.0-1.0)
        - recommendation: Which response to trust
    
    Example:
        responses = [
            "The capital of France is Paris.",
            "Paris is the capital city of France.",
            "France's capital is Lyon."  # Contradiction!
        ]
        
        result = compare_responses(responses)
        print(result['contradictions'])  # Shows Lyon vs Paris conflict
    """
    if len(responses) < 2:
        return {
            "contradictions": [],
            "consensus_points": [],
            "similarity": 1.0,
            "recommendation": 0 if responses else None
        }
    
    contradictions = _detect_contradictions(responses)
    consensus = _find_consensus(responses)
    similarity = _calculate_similarity(responses)
    recommendation = _recommend_response(responses, contradictions, consensus)
    
    return {
        "contradictions": contradictions,
        "consensus_points": consensus,
        "similarity": similarity,
        "recommendation": recommendation,
        "summary": _generate_summary(responses, contradictions, consensus)
    }


def _detect_contradictions(responses: List[str]) -> List[Contradiction]:
    """
    Detect contradictions between responses.
    
    Simple implementation: looks for numerical disagreements,
    negations, and opposite statements.
    
    Args:
        responses: List of responses
    
    Returns:
        List of detected contradictions
    """
    contradictions = []
    
    # Check for numerical contradictions
    num_contradictions = _check_numerical_contradictions(responses)
    contradictions.extend(num_contradictions)
    
    # Check for yes/no contradictions
    bool_contradictions = _check_boolean_contradictions(responses)
    contradictions.extend(bool_contradictions)
    
    # Check for negation contradictions
    neg_contradictions = _check_negation_contradictions(responses)
    contradictions.extend(neg_contradictions)
    
    return contradictions


def _check_numerical_contradictions(responses: List[str]) -> List[Contradiction]:
    """Check for conflicting numbers"""
    contradictions = []
    
    # Extract numbers from each response
    numbers_per_response = []
    for response in responses:
        # Find all numbers
        numbers = re.findall(r'\b\d+(?:,\d{3})*(?:\.\d+)?\b', response)
        numbers = [float(n.replace(',', '')) for n in numbers]
        numbers_per_response.append(numbers)
    
    # Compare numbers (simplified - in production would need context)
    if len(set(map(tuple, numbers_per_response))) > 1:
        # Different numbers found
        contradictions.append(Contradiction(
            topic="numerical_values",
            responses=[
                (i, f"Contains: {nums}")
                for i, nums in enumerate(numbers_per_response)
            ],
            severity="medium",
            description="Responses contain different numerical values"
        ))
    
    return contradictions


def _check_boolean_contradictions(responses: List[str]) -> List[Contradiction]:
    """Check for yes/no contradictions"""
    contradictions = []
    
    # Simple yes/no detection
    yes_responses = []
    no_responses = []
    
    for i, response in enumerate(responses):
        lower = response.lower()
        if any(word in lower[:100] for word in ['yes', 'true', 'correct', 'right']):
            yes_responses.append(i)
        if any(word in lower[:100] for word in ['no', 'false', 'incorrect', 'wrong']):
            no_responses.append(i)
    
    # If we have both yes and no, it's a contradiction
    if yes_responses and no_responses:
        contradictions.append(Contradiction(
            topic="yes_no_answer",
            responses=[
                (i, "Agrees") for i in yes_responses
            ] + [
                (i, "Disagrees") for i in no_responses
            ],
            severity="high",
            description="Responses disagree on yes/no question"
        ))
    
    return contradictions


def _check_negation_contradictions(responses: List[str]) -> List[Contradiction]:
    """Check for negation-based contradictions"""
    contradictions = []
    
    # Look for common negation patterns
    negation_words = ['not', "isn't", "aren't", "wasn't", "weren't", "don't", "doesn't"]
    
    # Compare sentences for negation contradictions
    # (Simplified - production would use NLP)
    
    return contradictions


def _find_consensus(responses: List[str]) -> List[ConsensusPoint]:
    """
    Find points of consensus across responses.
    
    Args:
        responses: List of responses
    
    Returns:
        List of consensus points
    """
    consensus_points = []
    
    # Simple approach: find common phrases (3+ words)
    # In production, would use semantic similarity
    
    # Extract common n-grams
    from collections import Counter
    
    all_trigrams = []
    for i, response in enumerate(responses):
        words = response.lower().split()
        for j in range(len(words) - 2):
            trigram = ' '.join(words[j:j+3])
            all_trigrams.append((i, trigram))
    
    # Count occurrences
    trigram_counts = Counter(t[1] for t in all_trigrams)
    
    # Find common trigrams (in >50% of responses)
    min_count = len(responses) // 2 + 1
    
    for trigram, count in trigram_counts.items():
        if count >= min_count:
            # Find which responses contain this
            indices = [i for i, t in all_trigrams if t == trigram]
            indices = list(set(indices))
            
            consensus_points.append(ConsensusPoint(
                topic="common_phrase",
                common_text=trigram,
                response_indices=indices,
                confidence=count / len(responses)
            ))
    
    return consensus_points


def _calculate_similarity(responses: List[str]) -> float:
    """
    Calculate overall similarity between responses.
    
    Args:
        responses: List of responses
    
    Returns:
        Similarity score (0.0-1.0)
    """
    if len(responses) < 2:
        return 1.0
    
    # Simple Jaccard similarity on word sets
    word_sets = [set(r.lower().split()) for r in responses]
    
    similarities = []
    for i in range(len(word_sets)):
        for j in range(i + 1, len(word_sets)):
            intersection = len(word_sets[i] & word_sets[j])
            union = len(word_sets[i] | word_sets[j])
            
            if union > 0:
                sim = intersection / union
                similarities.append(sim)
    
    return sum(similarities) / len(similarities) if similarities else 0.0


def _recommend_response(
    responses: List[str],
    contradictions: List[Contradiction],
    consensus: List[ConsensusPoint]
) -> int:
    """
    Recommend which response to trust most.
    
    Args:
        responses: List of responses
        contradictions: Detected contradictions
        consensus: Consensus points
    
    Returns:
        Index of recommended response
    """
    # Score each response
    scores = [0.0] * len(responses)
    
    # Penalize responses involved in contradictions
    for contradiction in contradictions:
        for idx, _ in contradiction.responses:
            scores[idx] -= 1.0
    
    # Reward responses in consensus
    for point in consensus:
        for idx in point.response_indices:
            scores[idx] += point.confidence
    
    # Reward longer, more detailed responses
    for i, response in enumerate(responses):
        scores[i] += len(response) / 1000
    
    # Return index of highest score
    return scores.index(max(scores)) if scores else 0


def _generate_summary(
    responses: List[str],
    contradictions: List[Contradiction],
    consensus: List[ConsensusPoint]
) -> str:
    """
    Generate a summary of the comparison.
    
    Args:
        responses: List of responses
        contradictions: Contradictions found
        consensus: Consensus points
    
    Returns:
        Summary string
    """
    parts = []
    
    if not contradictions and not consensus:
        return "Responses are similar with no significant contradictions."
    
    if contradictions:
        parts.append(f"Found {len(contradictions)} contradiction(s):")
        for c in contradictions:
            parts.append(f"  - {c.description}")
    
    if consensus:
        parts.append(f"Found {len(consensus)} point(s) of agreement")
    
    return "\n".join(parts)


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    def test_comparison():
        """Test response comparison"""
        
        print("Testing Response Comparison...")
        
        # Test 1: Agreement
        print("\n1. Testing agreement...")
        responses = [
            "The capital of France is Paris.",
            "Paris is the capital city of France.",
            "France's capital is Paris."
        ]
        result = compare_responses(responses)
        print(f"  Similarity: {result['similarity']:.2f}")
        print(f"  Contradictions: {len(result['contradictions'])}")
        
        # Test 2: Contradiction
        print("\n2. Testing contradiction...")
        responses = [
            "The answer is yes, this is correct.",
            "No, this is incorrect.",
            "Yes, I agree with this."
        ]
        result = compare_responses(responses)
        print(f"  Contradictions: {len(result['contradictions'])}")
        if result['contradictions']:
            print(f"  Type: {result['contradictions'][0].description}")
        
        # Test 3: Numerical
        print("\n3. Testing numerical contradiction...")
        responses = [
            "The population is 67 million.",
            "It has a population of 65 million.",
            "About 67 million people live there."
        ]
        result = compare_responses(responses)
        print(f"  Contradictions: {len(result['contradictions'])}")
        print(f"  Recommendation: Response {result['recommendation']}")
        
        print("\nAll tests completed! ✅")
    
    test_comparison()
```

---

## 🔧 TASK 3: SERVICE CONNECTORS

**File**: `src/services/connectors/claude_connector.py`  
**Lines**: ~400  
**Time**: 0.5 days (similar for ChatGPT, Gemini)

### Claude Connector Implementation

```python
# src/services/connectors/claude_connector.py

"""
Claude (Anthropic) Service Connector
Connects to Claude API for online queries
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ClaudeConnector:
    """
    Connector for Claude (Anthropic API).
    
    Usage:
        connector = ClaudeConnector(api_key="sk-ant-...")
        result = await connector.query("What is AI?")
        print(result['response'])
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        base_url: str = "https://api.anthropic.com"
    ):
        """
        Initialize Claude connector.
        
        Args:
            api_key: Anthropic API key
            model: Model to use
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip('/')
        self._session: Optional[aiohttp.ClientSession] = None
        
        logger.info(f"ClaudeConnector initialized (model: {model})")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session"""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def query(
        self,
        text: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Query Claude.
        
        Args:
            text: Query text
            context: Additional context
            max_tokens: Max response tokens
            temperature: Sampling temperature
        
        Returns:
            Response dictionary with 'response' and 'tokens'
        """
        session = await self._get_session()
        
        # Build messages
        messages = [{"role": "user", "content": text}]
        
        # Add context if provided
        system = None
        if context:
            system = f"Context: {context}"
        
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages
        }
        
        if system:
            payload["system"] = system
        
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        try:
            async with session.post(
                f"{self.base_url}/v1/messages",
                json=payload,
                headers=headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    content = data.get("content", [])
                    response_text = ""
                    
                    if content:
                        response_text = content[0].get("text", "")
                    
                    tokens = data.get("usage", {}).get("output_tokens", 0)
                    
                    return {
                        "response": response_text,
                        "tokens": tokens,
                        "model": self.model
                    }
                else:
                    error = await resp.text()
                    raise Exception(f"Claude API error ({resp.status}): {error}")
        
        except Exception as e:
            logger.error(f"Claude query error: {e}")
            raise
    
    async def close(self):
        """Close HTTP session"""
        if self._session and not self._session.closed:
            await self._session.close()


# Similar implementations for ChatGPT and Gemini...
# (Omitted for brevity - follow same pattern)
```

---

## 📚 DELIVERABLES CHECKLIST

When complete, provide:

### Files Created
- [  ] `src/services/multi_service.py` (~700 lines)
- [  ] `src/services/response_comparison.py` (~500 lines)
- [  ] `src/services/context_router.py` (~400 lines)
- [  ] `src/services/connectors/claude_connector.py` (~400 lines)
- [  ] `src/services/connectors/chatgpt_connector.py` (~400 lines)
- [  ] `src/services/connectors/gemini_connector.py` (~400 lines)
- [  ] `tests/test_multi_service.py`
- [  ] `tests/test_response_comparison.py`
- [  ] `tests/test_service_connectors.py`
- [  ] `tests/benchmark_multi_service.py`
- [  ] `docs/DEV04_HANDOFF.md`

### Integration Complete
- [  ] Connected to webit.* events from DEV03
- [  ] Integrated with conversation flow
- [  ] Code detection working (canvas-only)
- [  ] Service health monitoring operational
- [  ] Rate limiting implemented

### Performance Targets
- [  ] Parallel queries: <3s for 3 services ✅
- [  ] First response: <1s ✅
- [  ] Comparison: <500ms ✅
- [  ] Test coverage: 80%+ ✅

### Documentation
- [  ] `docs/DEV04_HANDOFF.md` with:
  - Service events published
  - Integration examples
  - Comparison algorithm details
  - Service connector APIs
  - Next steps for DEV05

---

## 📝 ACCEPTANCE CRITERIA

Your work is complete when:

- [  ] Minimum 2 services queried in parallel
- [  ] First-responder pattern working
- [  ] Response comparison detects contradictions
- [  ] Code detection routes to canvas only (no TTS)
- [  ] Service health monitoring operational
- [  ] Web-it integration working
- [  ] All tests pass (80%+ coverage)
- [  ] Events published correctly
- [  ] Documentation complete

---

**YOU MAKE ARCHER INTELLIGENT WITH MULTIPLE AI MINDS.**

Begin when ready. 🚀
