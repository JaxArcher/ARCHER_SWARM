#!/usr/bin/env python3
"""
Simple test script for the optimized event bus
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
    # print(f"📥 Received event data: {data.get('test_id', 'N/A')}")
    pass

async def main():
    print("=" * 60)
    print("Testing Optimized Event Bus")
    print("=" * 60)
    
    # Test 1: Basic subscription and publishing
    print("\n🧪 Test 1: Basic event publishing")
    optimized_bus.subscribe("test.event", test_callback)
    
    start_time = time.perf_counter()
    for i in range(100):
        optimized_bus.publish("test.event", {"test_id": i, "message": f"Test event {i}"})
    
    latency = (time.perf_counter() - start_time) * 1000 / 100
    print(f"✅ Average latency: {latency:.3f}ms")
    
    # Test 2: Batch publishing
    print("\n🧪 Test 2: Batch event publishing")
    
    events = []
    for i in range(100):
        events.append(("test.batch", {"test_id": i, "batch": True}, EventPriority.NORMAL, "test"))
    
    start_time = time.perf_counter()
    optimized_bus.publish_batch(events)
    
    batch_latency = (time.perf_counter() - start_time) * 1000
    avg_latency = batch_latency / 100
    print(f"✅ Batch latency: {batch_latency:.3f}ms for 100 events")
    print(f"✅ Average per event: {avg_latency:.3f}ms")
    
    # Test 3: Metrics
    print("\n🧪 Test 3: Performance metrics")
    metrics = optimized_bus.get_metrics()
    print(f"📊 Total events: {metrics['total_events']}")
    print(f"📊 Avg latency: {metrics['avg_latency_ms']:.3f}ms")
    print(f"📊 Max latency: {metrics['max_latency_ms']:.3f}ms")
    print(f"📊 Subscribers: {metrics['subscriber_count']}")
    
    # Test 4: Performance optimization
    print("\n🧪 Test 4: Performance optimization")
    optimized_bus.optimize_for_performance()
    print("✅ Performance optimizations applied")
    
    # Test 5: High volume test
    print("\n🧪 Test 5: High volume test (1000 events)")
    start_time = time.perf_counter()
    for i in range(1000):
        optimized_bus.publish("test.volume", {"test_id": i, "high_volume": True})
    
    volume_latency = (time.perf_counter() - start_time) * 1000 / 1000
    print(f"✅ High volume average latency: {volume_latency:.3f}ms")
    
    # Final metrics
    final_metrics = optimized_bus.get_metrics()
    print(f"\n📊 Final metrics:")
    print(f"📊 Total events processed: {final_metrics['total_events']}")
    print(f"📊 Overall avg latency: {final_metrics['avg_latency_ms']:.3f}ms")
    print(f"📊 Peak latency: {final_metrics['max_latency_ms']:.3f}ms")
    
    print("\n" + "=" * 60)
    print("🎉 All tests completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())