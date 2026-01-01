#!/usr/bin/env python3
"""
Test script for the optimized event bus
"""

import sys
import os
from pathlib import Path
import time
import asyncio

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.events.bus_optimized import optimized_bus, EventPriority

def test_callback(data):
    """Simple test callback"""
    print(f"📥 Received event data: {data.get('test_id', 'N/A')}")

async def test_async_callback(data):
    """Simple async test callback"""
    print(f"📥 Async received event data: {data.get('test_id', 'N/A')}")

def main():
    print("=" * 60)
    print("Testing Optimized Event Bus")
    print("=" * 60)
    
    # Test 1: Basic subscription and publishing
    print("\n🧪 Test 1: Basic event publishing")
    optimized_bus.subscribe("test.event", test_callback)
    
    start_time = time.perf_counter()
    for i in range(10):
        optimized_bus.publish("test.event", {"test_id": i, "message": f"Test event {i}"})
    
    latency = (time.perf_counter() - start_time) * 1000 / 10
    print(f"✅ Average latency: {latency:.3f}ms")
    
    # Test 2: Async publishing
    print("\n🧪 Test 2: Async event publishing")
    optimized_bus.subscribe_async("test.async", test_async_callback)
    
    async def test_async_publish():
        start_time = time.perf_counter()
        for i in range(10):
            await optimized_bus.publish_async("test.async", {"test_id": i, "message": f"Async test event {i}"})
        
        latency = (time.perf_counter() - start_time) * 1000 / 10
        print(f"✅ Average async latency: {latency:.3f}ms")
        
        # Give async callbacks time to process
        await asyncio.sleep(0.1)
    
    asyncio.run(test_async_publish())
    
    # Test 3: Batch publishing
    print("\n🧪 Test 3: Batch event publishing")
    
    events = []
    for i in range(50):
        events.append(("test.batch", {"test_id": i, "batch": True}, EventPriority.NORMAL, "test"))
    
    start_time = time.perf_counter()
    optimized_bus.publish_batch(events)
    
    batch_latency = (time.perf_counter() - start_time) * 1000
    avg_latency = batch_latency / 50
    print(f"✅ Batch latency: {batch_latency:.3f}ms for 50 events")
    print(f"✅ Average per event: {avg_latency:.3f}ms")
    
    # Test 4: Metrics
    print("\n🧪 Test 4: Performance metrics")
    metrics = optimized_bus.get_metrics()
    print(f"📊 Total events: {metrics['total_events']}")
    print(f"📊 Avg latency: {metrics['avg_latency_ms']:.3f}ms")
    print(f"📊 Max latency: {metrics['max_latency_ms']:.3f}ms")
    print(f"📊 Subscribers: {metrics['subscriber_count']}")
    
    # Test 5: Performance optimization
    print("\n🧪 Test 5: Performance optimization")
    optimized_bus.optimize_for_performance()
    print("✅ Performance optimizations applied")
    
    print("\n" + "=" * 60)
    print("🎉 All tests completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()