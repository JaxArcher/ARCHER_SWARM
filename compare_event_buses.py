#!/usr/bin/env python3
"""
Comparison test between original and optimized event buses
"""

import sys
import os
from pathlib import Path
import time
import asyncio

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import both event buses
from src.events.bus import bus as original_bus
from src.events.bus_optimized import optimized_bus as optimized_bus

def test_callback(data):
    """Simple test callback"""
    pass

def benchmark_bus(bus, name, test_count=1000):
    """Benchmark an event bus"""
    print(f"\n🧪 Benchmarking {name} ({test_count} events)")
    
    # Subscribe
    bus.subscribe("test.event", test_callback)
    
    # Test publishing
    start_time = time.perf_counter()
    for i in range(test_count):
        bus.publish("test.event", {"test_id": i, "message": f"Test event {i}"})
    
    total_time = (time.perf_counter() - start_time) * 1000
    avg_latency = total_time / test_count
    throughput = test_count / (total_time / 1000)
    
    print(f"✅ {name} Results:")
    print(f"   - Total time: {total_time:.2f}ms")
    print(f"   - Average latency: {avg_latency:.3f}ms")
    print(f"   - Throughput: {throughput:.0f} events/sec")
    
    return {
        'name': name,
        'total_time': total_time,
        'avg_latency': avg_latency,
        'throughput': throughput,
        'test_count': test_count
    }

async def main():
    print("=" * 70)
    print("ARCHER Event Bus Performance Comparison")
    print("=" * 70)
    
    # Run benchmarks
    results = []
    
    # Test different event counts
    test_counts = [100, 1000, 10000]
    
    for count in test_counts:
        print(f"\n{'='*50}")
        print(f"Testing with {count} events")
        print(f"{'='*50}")
        
        # Original bus
        original_result = benchmark_bus(original_bus, "Original Event Bus", count)
        results.append(original_result)
        
        # Optimized bus
        optimized_result = benchmark_bus(optimized_bus, "Optimized Event Bus", count)
        results.append(optimized_result)
        
        # Calculate improvement
        if original_result['avg_latency'] > 0:
            improvement = ((original_result['avg_latency'] - optimized_result['avg_latency']) / original_result['avg_latency']) * 100
            print(f"\n📊 Performance Improvement:")
            print(f"   - Latency reduction: {improvement:.1f}%")
            print(f"   - Throughput increase: {(optimized_result['throughput'] / original_result['throughput'] - 1) * 100:.1f}%")
        
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    
    for result in results:
        print(f"{result['name']} ({result['test_count']} events):")
        print(f"  - Avg Latency: {result['avg_latency']:.3f}ms")
        print(f"  - Throughput: {result['throughput']:.0f} events/sec")
    
    print(f"\n🎉 Performance comparison completed!")
    print(f"=" * 70)

if __name__ == "__main__":
    asyncio.run(main())