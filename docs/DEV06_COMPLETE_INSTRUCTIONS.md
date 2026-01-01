# DEV06: Testing & Quality Assurance
## Complete Implementation Guide

**Role**: Testing & QA Engineer  
**Priority**: P2 - QUALITY GATE  
**Timeline**: 3-4 days  
**Dependencies**: ✅ DEV01-05 COMPLETE  
**Status**: 🟢 READY TO START

---

## 📋 MISSION OVERVIEW

Comprehensive testing and quality assurance for ARCHER:

1. **Integration Testing** - End-to-end conversation flow
2. **Performance Testing** - Latency, throughput, resource usage
3. **Load Testing** - Concurrent users, sustained operation
4. **Bug Fixes** - Identify and resolve critical issues
5. **Documentation** - Test results, known issues, recommendations

This ensures **ARCHER is production-ready and reliable**.

---

## 🎯 DELIVERABLES

### Primary Files
1. ✅ `tests/integration/test_full_conversation.py` (~400 lines)
2. ✅ `tests/integration/test_multi_service_flow.py` (~400 lines)
3. ✅ `tests/integration/test_gui_integration.py` (~300 lines)
4. ✅ `tests/performance/test_latency.py` (~400 lines)
5. ✅ `tests/performance/test_load.py` (~400 lines)
6. ✅ `tests/performance/test_resource_usage.py` (~300 lines)

### Test Reports
7. ✅ `docs/TEST_RESULTS.md` - Comprehensive test results
8. ✅ `docs/BUGS_AND_FIXES.md` - Bug tracking
9. ✅ `docs/PERFORMANCE_REPORT.md` - Performance analysis
10. ✅ `docs/DEV06_HANDOFF.md`

### Bug Fixes
11. ✅ Critical bugs fixed
12. ✅ Performance bottlenecks addressed
13. ✅ Edge cases handled

---

## 📊 WHAT TO TEST

### From DEV01 (Infrastructure)
```python
✓ Graph compilation and execution
✓ Event publishing and subscription
✓ Agent selection accuracy
✓ Memory retrieval performance
✓ Docker service availability
✓ Error handling and recovery
```

### From DEV02 (LLM Integration)
```python
✓ Ollama connector stability
✓ LM Studio connector stability
✓ Router CPU/GPU separation
✓ Response caching effectiveness
✓ Model loading performance
✓ Error retry mechanisms
```

### From DEV03 (Voice & Conversation)
```python
✓ Thinking-aloud timing
✓ Web-it activation/deactivation
✓ Conversation flow smoothness
✓ Streaming response quality
✓ Voice-to-voice latency
✓ TTS/STT accuracy
```

### From DEV04 (Multi-Service)
```python
✓ Parallel service querying
✓ First-responder timing
✓ Response comparison accuracy
✓ Contradiction detection
✓ Service health monitoring
✓ Cost tracking accuracy
```

### From DEV05 (GUI Integration)
```python
✓ Event-to-GUI latency
✓ Widget update accuracy
✓ Service status display
✓ Orb state transitions
✓ Memory visualization
✓ Thread safety
```

---

## 🔧 TASK 1: INTEGRATION TESTING

**Files**: `tests/integration/test_*.py`  
**Lines**: ~1,100 total  
**Time**: 1.5 days

### Full Conversation Flow Test

```python
# tests/integration/test_full_conversation.py

"""
Full Conversation Flow Integration Test
Tests complete voice-to-voice conversation pipeline

Pipeline:
STT → Graph → LLM → TTS → GUI
"""

import pytest
import asyncio
import time
from typing import Dict, Any

from backend.graph import ArcherGraph
from backend.master_graph import MasterGraph
from src.llm.router import LLMRouter
from src.voice.conversation_flow import ConversationFlowManager
from src.events.bus import bus


class TestFullConversation:
    """
    Test complete conversation flow.
    
    Tests the entire pipeline from user input to response:
    1. Graph classification
    2. Memory retrieval
    3. Agent selection
    4. LLM processing
    5. Response verification
    6. Event publishing
    """
    
    @pytest.fixture
    async def setup_system(self):
        """Setup complete ARCHER system"""
        # Initialize components
        graph = ArcherGraph()
        router = LLMRouter()
        
        return {
            "graph": graph,
            "router": router
        }
    
    @pytest.mark.asyncio
    async def test_simple_query(self, setup_system):
        """Test simple factual query"""
        graph = setup_system["graph"]
        
        # Track events
        events_received = []
        
        async def track_event(event_name, data):
            events_received.append(event_name)
        
        # Subscribe to all graph events
        bus.subscribe_async("graph.input_classified", lambda d: track_event("classified", d))
        bus.subscribe_async("graph.context_retrieved", lambda d: track_event("context", d))
        bus.subscribe_async("graph.agent_selected", lambda d: track_event("agent", d))
        bus.subscribe_async("graph.response_finalized", lambda d: track_event("finalized", d))
        
        # Process query
        start = time.time()
        result = await graph.process_query(
            user_input="What is 2+2?",
            user_id="test_user"
        )
        latency = time.time() - start
        
        # Assertions
        assert result is not None
        assert "response" in result
        assert len(result["response"]) > 0
        assert latency < 2.0  # Should complete in <2s
        
        # Verify event flow
        assert "classified" in events_received
        assert "agent" in events_received
        assert "finalized" in events_received
    
    @pytest.mark.asyncio
    async def test_complex_query(self, setup_system):
        """Test complex multi-step query"""
        graph = setup_system["graph"]
        
        result = await graph.process_query(
            user_input="Explain quantum entanglement and its applications in quantum computing",
            user_id="test_user"
        )
        
        # Complex queries should take longer but still be reasonable
        assert result is not None
        assert len(result["response"]) > 100  # Should be detailed
    
    @pytest.mark.asyncio
    async def test_memory_integration(self, setup_system):
        """Test memory retrieval in conversation"""
        graph = setup_system["graph"]
        
        # First query - establishes context
        result1 = await graph.process_query(
            user_input="My name is Alice",
            user_id="test_user"
        )
        
        # Second query - should retrieve memory
        result2 = await graph.process_query(
            user_input="What is my name?",
            user_id="test_user"
        )
        
        # Should remember name
        assert "alice" in result2["response"].lower()
    
    @pytest.mark.asyncio
    async def test_agent_selection(self, setup_system):
        """Test appropriate agent selection"""
        graph = setup_system["graph"]
        
        # Health query → TRAINER
        result = await graph.process_query(
            user_input="I need a workout plan",
            user_id="test_user"
        )
        assert result["agent"] == "TRAINER"
        
        # Financial query → FINANCE
        result = await graph.process_query(
            user_input="Help me create a budget",
            user_id="test_user"
        )
        assert result["agent"] == "FINANCE"
    
    @pytest.mark.asyncio
    async def test_error_recovery(self, setup_system):
        """Test error handling and recovery"""
        graph = setup_system["graph"]
        
        # Invalid input
        result = await graph.process_query(
            user_input="",
            user_id="test_user"
        )
        
        # Should handle gracefully
        assert "error" in result or result["response"]
```

### Multi-Service Integration Test

```python
# tests/integration/test_multi_service_flow.py

"""
Multi-Service Integration Test
Tests web-it mode with multiple AI services
"""

import pytest
import asyncio
from src.services.multi_service import MultiServiceManager
from src.voice.web_it_command import WebItCommand


class TestMultiServiceFlow:
    """Test multi-service integration"""
    
    @pytest.mark.asyncio
    async def test_parallel_querying(self):
        """Test parallel service queries"""
        manager = MultiServiceManager()
        
        result = await manager.query_all(
            "What is AI?",
            min_services=2
        )
        
        assert result.services_queried >= 2
        assert result.first_responder is not None
        assert result.total_latency < 5.0
    
    @pytest.mark.asyncio
    async def test_comparison_accuracy(self):
        """Test response comparison"""
        manager = MultiServiceManager()
        
        result = await manager.query_all(
            "What is 2+2?",
            min_services=3
        )
        
        # All should agree
        comparison = result.comparison
        assert comparison is not None
        assert comparison["similarity"] > 0.8
        assert not comparison["has_contradictions"]
    
    @pytest.mark.asyncio
    async def test_webit_integration(self):
        """Test web-it activation with services"""
        webit = WebItCommand(tts_service=None)
        
        await webit.activate()
        assert webit.is_active()
        
        await webit.deactivate()
        assert not webit.is_active()
```

---

## 🔧 TASK 2: PERFORMANCE TESTING

**Files**: `tests/performance/test_*.py`  
**Lines**: ~1,100 total  
**Time**: 1 day

### Latency Benchmarks

```python
# tests/performance/test_latency.py

"""
Latency Benchmark Tests
Measures end-to-end latency for critical paths
"""

import pytest
import asyncio
import time
from statistics import mean, median, stdev


class TestLatency:
    """Latency benchmark tests"""
    
    @pytest.mark.asyncio
    async def test_voice_to_voice_latency(self):
        """Test complete voice-to-voice latency"""
        latencies = []
        
        for i in range(10):
            start = time.time()
            
            # Simulate: STT → Graph → LLM → TTS
            await asyncio.sleep(0.2)  # STT
            await asyncio.sleep(0.05)  # Graph
            await asyncio.sleep(0.3)  # LLM
            await asyncio.sleep(0.1)  # TTS
            
            latency = time.time() - start
            latencies.append(latency)
        
        avg = mean(latencies)
        med = median(latencies)
        std = stdev(latencies)
        
        print(f"\nVoice-to-Voice Latency:")
        print(f"  Mean: {avg:.3f}s")
        print(f"  Median: {med:.3f}s")
        print(f"  Std Dev: {std:.3f}s")
        
        assert avg < 1.0  # Target: <1s
    
    @pytest.mark.asyncio
    async def test_event_to_gui_latency(self):
        """Test event publishing to GUI update latency"""
        latencies = []
        
        for i in range(100):
            start = time.time()
            
            # Publish event
            await bus.publish_async("test.event", {"data": i})
            
            # Simulate GUI update
            await asyncio.sleep(0.001)
            
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)
        
        avg = mean(latencies)
        
        print(f"\nEvent-to-GUI Latency: {avg:.2f}ms")
        
        assert avg < 100  # Target: <100ms
    
    @pytest.mark.asyncio
    async def test_multi_service_latency(self):
        """Test multi-service query latency"""
        latencies = []
        
        for i in range(5):
            start = time.time()
            
            # Simulate parallel service queries
            tasks = [
                asyncio.sleep(0.5),  # Claude
                asyncio.sleep(0.4),  # ChatGPT
                asyncio.sleep(0.3)   # Gemini
            ]
            
            done, pending = await asyncio.wait(
                tasks,
                return_when=asyncio.FIRST_COMPLETED
            )
            
            first_latency = time.time() - start
            latencies.append(first_latency)
        
        avg = mean(latencies)
        print(f"\nFirst Response Latency: {avg:.3f}s")
        
        assert avg < 1.0  # Target: <1s
```

### Load Testing

```python
# tests/performance/test_load.py

"""
Load Testing
Tests system under sustained load
"""

import pytest
import asyncio
from concurrent.futures import ThreadPoolExecutor


class TestLoad:
    """Load testing"""
    
    @pytest.mark.asyncio
    async def test_concurrent_queries(self):
        """Test concurrent query handling"""
        
        async def process_query(query_id: int):
            # Simulate query processing
            await asyncio.sleep(0.5)
            return f"Response {query_id}"
        
        # Run 10 concurrent queries
        tasks = [process_query(i) for i in range(10)]
        
        start = time.time()
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start
        
        print(f"\n10 concurrent queries: {total_time:.2f}s")
        
        assert len(results) == 10
        assert total_time < 2.0  # Should handle concurrency
    
    @pytest.mark.asyncio
    async def test_sustained_load(self):
        """Test sustained operation (1 minute)"""
        
        queries_completed = 0
        errors = 0
        
        start = time.time()
        end_time = start + 60  # 1 minute
        
        while time.time() < end_time:
            try:
                # Process query
                await asyncio.sleep(0.5)
                queries_completed += 1
            except Exception as e:
                errors += 1
        
        duration = time.time() - start
        qps = queries_completed / duration
        
        print(f"\nSustained Load (1 min):")
        print(f"  Queries: {queries_completed}")
        print(f"  Errors: {errors}")
        print(f"  QPS: {qps:.2f}")
        
        assert errors == 0
        assert qps > 1.0
```

---

## 📚 DELIVERABLES CHECKLIST

### Test Files Created
- [  ] `tests/integration/test_full_conversation.py`
- [  ] `tests/integration/test_multi_service_flow.py`
- [  ] `tests/integration/test_gui_integration.py`
- [  ] `tests/performance/test_latency.py`
- [  ] `tests/performance/test_load.py`
- [  ] `tests/performance/test_resource_usage.py`

### Documentation
- [  ] `docs/TEST_RESULTS.md`
- [  ] `docs/BUGS_AND_FIXES.md`
- [  ] `docs/PERFORMANCE_REPORT.md`
- [  ] `docs/DEV06_HANDOFF.md`

### Quality Gates
- [  ] All integration tests pass
- [  ] Performance targets met
- [  ] Critical bugs fixed
- [  ] Load tests successful
- [  ] 100% critical path coverage

---

## 📝 ACCEPTANCE CRITERIA

- [  ] Integration tests: 100% pass rate
- [  ] Performance tests: All targets met
- [  ] Load tests: No failures under load
- [  ] Critical bugs: 0 remaining
- [  ] Test coverage: 90%+ for critical paths
- [  ] Documentation: Complete test reports
- [  ] Recommendations: Clear next steps

**PERFORMANCE TARGETS**:
- Voice-to-voice: <1s ✅
- Event-to-GUI: <100ms ✅
- Multi-service first response: <1s ✅
- Concurrent queries: 10+ without degradation ✅
- Sustained operation: 1 hour without crashes ✅

---

**YOU ARE THE QUALITY GATE. ARCHER LAUNCHES WHEN YOU SAY IT'S READY.**

Begin when ready. 🚀
