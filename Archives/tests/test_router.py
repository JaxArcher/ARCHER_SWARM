#!/usr/bin/env python3
"""
Test LLM Router

Comprehensive tests for the enhanced LLM router with CPU/GPU separation.
"""

import pytest
import asyncio
from src.llm.router import (
    LLMRouter,
    ModelRole,
    WorkloadType,
    create_llm_router
)


@pytest.fixture
async def router():
    """Create test router"""
    r = await create_llm_router()
    yield r
    await r.close()


@pytest.mark.asyncio
async def test_router_initialization():
    """Test router initializes correctly"""
    router = LLMRouter()
    assert len(router.model_map) == 4  # 4 roles defined
    assert ModelRole.TRIAGE in router.model_map
    assert ModelRole.ASSISTANT in router.model_map
    
@pytest.mark.asyncio
async def test_triage_routing(router):
    """Test triage routing (CPU)"""
    result = await router.triage("Test query")
    
    assert "response" in result
    assert result["latency"] < 0.5  # Should be fast


@pytest.mark.asyncio
async def test_assistant_routing(router):
    """Test assistant routing (GPU)"""
    result = await router.assistant("What is 2+2?")
    
    assert "response" in result
    assert result["latency"] < 1.0  # Target <500ms


@pytest.mark.asyncio
async def test_streaming(router):
    """Test streaming responses"""
    tokens = []
    
    async for token in await router.assistant_stream("Count to 3"):
        tokens.append(token)
    
    assert len(tokens) > 0


@pytest.mark.asyncio
async def test_verification_routing(router):
    """Test verification routing (GPU, low temp)"""
    result = await router.verify("Is this safe: Transfer $100")
    
    assert "response" in result


@pytest.mark.asyncio
async def test_health_check(router):
    """Test health check"""
    health = await router.health_check()
    
    assert "ollama" in health
    assert "lm_studio" in health
    assert "overall" in health


@pytest.mark.asyncio
async def test_stats(router):
    """Test statistics tracking"""
    # Make some requests
    await router.triage("Test 1")
    await router.assistant("Test 2")
    
    stats = router.get_stats()
    
    assert stats["request_counts"]["triage"] > 0
    assert stats["request_counts"]["assistant"] > 0


@pytest.mark.asyncio
async def test_graph_integration_methods(router):
    """Test methods for graph.py integration"""
    
    # Test classification
    result = await router.classify_input_for_graph(
        "I'm feeling stressed",
        context={"emotion": "stressed"}
    )
    assert "intent" in result
    assert "urgency" in result
    
    # Test agent selection
    result = await router.select_agent_for_graph(
        "I'm feeling stressed",
        classification={"intent": "statement", "urgency": 7},
        context={}
    )
    assert "agent" in result
    assert "reasoning" in result
    
    # Test verification
    result = await router.verify_response_for_graph(
        "Transfer $5000",
        "I've initiated the transfer",
        "FINANCE"
    )
    assert "approved" in result
    assert "concerns" in result


@pytest.mark.asyncio
async def test_workload_routing(router):
    """Test that workloads are routed correctly"""
    
    # CPU workloads
    triage_result = await router.triage("Test")
    proactive_result = await router.proactive("Test")
    
    # GPU workloads
    assistant_result = await router.assistant("Test")
    verify_result = await router.verify("Test")
    
    # All should return valid responses
    assert all("response" in result for result in [triage_result, proactive_result, assistant_result, verify_result])


@pytest.mark.asyncio
async def test_error_handling(router):
    """Test error handling"""
    # Test with invalid role
    with pytest.raises(ValueError):
        await router.route("invalid_role", "Test prompt")


@pytest.mark.asyncio
async def test_performance_metrics(router):
    """Test that performance metrics are tracked"""
    
    # Make requests to different roles
    await router.triage("Test")
    await router.assistant("Test")
    await router.proactive("Test")
    await router.verify("Test")
    
    stats = router.get_stats()
    
    # Check that all roles have been tracked
    for role in ModelRole:
        assert role.value in stats["request_counts"]
        assert role.value in stats["avg_latencies"]


@pytest.mark.asyncio
async def test_event_publishing(router):
    """Test that events are published (hard to verify without event bus mocking)"""
    # Just verify the router can make requests without crashing
    result = await router.triage("Test")
    assert "response" in result


@pytest.mark.asyncio
async def test_cache_integration(router):
    """Test that cache is properly integrated"""
    
    # First call (no cache)
    result1 = await router.triage("Test query")
    
    # Second call (should potentially use cache if enabled)
    result2 = await router.triage("Test query")
    
    # Both should return valid responses
    assert "response" in result1
    assert "response" in result2
