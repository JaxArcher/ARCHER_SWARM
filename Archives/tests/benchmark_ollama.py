#!/usr/bin/env python3
"""
Ollama Connector Performance Benchmark
Tests various scenarios to ensure <500ms target
"""

import asyncio
import time
from statistics import mean, median, stdev
from src.llm.connectors.ollama_connector import create_ollama_connector


async def benchmark_simple_query():
    """Benchmark simple queries (should be <200ms with cache)"""
    print("\n=== Benchmark: Simple Queries ===")
    
    connector = await create_ollama_connector()
    
    queries = [
        "What is 2+2?",
        "What color is the sky?",
        "What is the capital of France?",
    ]
    
    latencies = []
    
    for query in queries:
        result = await connector.generate(query, model="llama3.1:8b")
        latencies.append(result["latency"])
        print(f"  {query[:30]:30} -> {result['latency']:.3f}s")
    
    print(f"\n  Mean: {mean(latencies):.3f}s")
    print(f"  Median: {median(latencies):.3f}s")
    print(f"  Std Dev: {stdev(latencies):.3f}s")
    print(f"  Target: <0.500s {'✅' if mean(latencies) < 0.5 else '❌'}")
    
    await connector.close()


async def benchmark_streaming():
    """Benchmark streaming (time to first token)"""
    print("\n=== Benchmark: Streaming (Time to First Token) ===")
    
    connector = await create_ollama_connector()
    
    start = time.time()
    first_token_time = None
    
    async for token in connector.generate_stream(
        "Explain quantum physics in simple terms",
        model="llama3.1:8b"
    ):
        if first_token_time is None:
            first_token_time = time.time() - start
    
    total_time = time.time() - start
    
    print(f"  First token: {first_token_time:.3f}s")
    print(f"  Total time: {total_time:.3f}s")
    print(f"  Target: <0.200s {'✅' if first_token_time < 0.2 else '❌'}")
    
    await connector.close()


async def benchmark_cache_performance():
    """Benchmark cache hit performance"""
    print("\n=== Benchmark: Cache Performance ===")
    
    connector = await create_ollama_connector()
    
    query = "What is artificial intelligence?"
    
    # First call (no cache)
    start = time.time()
    result1 = await connector.generate(query, use_cache=True)
    time_no_cache = time.time() - start
    
    # Second call (cached)
    start = time.time()
    result2 = await connector.generate(query, use_cache=True)
    time_cached = time.time() - start
    
    speedup = time_no_cache / time_cached if time_cached > 0 else 0
    
    print(f"  No cache: {time_no_cache:.3f}s")
    print(f"  Cached: {time_cached:.3f}s")
    print(f"  Speedup: {speedup:.1f}x")
    print(f"  Cache working: {'✅' if result2.get('cached') else '❌'}")
    
    await connector.close()


async def benchmark_concurrent_requests():
    """Benchmark concurrent request handling"""
    print("\n=== Benchmark: Concurrent Requests ===")
    
    connector = await create_ollama_connector()
    
    queries = [f"What is {i}+{i}?" for i in range(1, 6)]
    
    start = time.time()
    results = await asyncio.gather(*[
        connector.generate(q, model="llama3.1:8b")
        for q in queries
    ])
    total_time = time.time() - start
    
    avg_latency = mean([r["latency"] for r in results])
    
    print(f"  Concurrent requests: {len(queries)}")
    print(f"  Total time: {total_time:.3f}s")
    print(f"  Avg latency: {avg_latency:.3f}s")
    print(f"  Throughput: {len(queries)/total_time:.2f} req/s")
    
    await connector.close()


async def run_all_benchmarks():
    """Run all benchmarks"""
    print("=" * 60)
    print("OLLAMA CONNECTOR PERFORMANCE BENCHMARK")
    print("=" * 60)
    
    await benchmark_simple_query()
    await benchmark_streaming()
    await benchmark_cache_performance()
    await benchmark_concurrent_requests()
    
    print("\n" + "=" * 60)
    print("BENCHMARK COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_benchmarks())