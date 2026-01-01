# DEV07 Complete Instructions
## Performance Optimization Specialist

**Agent**: DEV07  
**Role**: Performance Optimization & System Tuning Engineer  
**Priority**: P2 - ENHANCEMENT  
**Duration**: 2-3 days  
**Status**: 🟢 READY TO START  
**Dependencies**: ✅ DEV01-06 Complete

---

## 📋 MISSION OVERVIEW

You are DEV07, the Performance Optimization Specialist. Your mission is to analyze the entire ARCHER system built by DEV01-06, identify performance bottlenecks, and implement optimizations to achieve production-grade performance targets.

**Core Objective**: Optimize ARCHER to handle real-world loads with sub-second response times and minimal resource usage.

---

## 🎯 PRIMARY OBJECTIVES

### 1. **Performance Profiling & Analysis** (Day 1 Morning)

**Create comprehensive performance baseline:**

```bash
# Create profiling infrastructure
mkdir -p /home/claude/archer_perf
cd /home/claude/archer_perf
```

**Files to Create:**

#### **`profiler.py`** (~400 lines)
```python
"""
ARCHER Performance Profiler
Comprehensive system performance analysis tool
"""
import time
import psutil
import asyncio
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime

@dataclass
class PerformanceMetric:
    """Single performance measurement"""
    timestamp: datetime
    operation: str
    duration_ms: float
    cpu_percent: float
    memory_mb: float
    gpu_utilization: float = 0.0
    
class PerformanceProfiler:
    """Profile ARCHER system performance"""
    
    def __init__(self):
        self.metrics: List[PerformanceMetric] = []
        self.process = psutil.Process()
        
    async def profile_event_system(self) -> Dict:
        """Profile event bus performance"""
        # Subscribe to all events and measure latency
        results = {
            "publish_latency": [],
            "subscription_latency": [],
            "throughput": 0
        }
        
        # Test 1000 events
        for i in range(1000):
            start = time.perf_counter()
            await bus.publish(f"test.event_{i}", {"data": i})
            latency = (time.perf_counter() - start) * 1000
            results["publish_latency"].append(latency)
            
        results["avg_latency"] = sum(results["publish_latency"]) / len(results["publish_latency"])
        results["p95_latency"] = sorted(results["publish_latency"])[int(len(results["publish_latency"]) * 0.95)]
        results["p99_latency"] = sorted(results["publish_latency"])[int(len(results["publish_latency"]) * 0.99)]
        
        return results
        
    async def profile_graph_execution(self) -> Dict:
        """Profile graph processing performance"""
        from backend.master_graph import create_master_graph
        
        graph = create_master_graph()
        results = {
            "initialization_ms": 0,
            "agent_selection_ms": [],
            "full_cycle_ms": []
        }
        
        # Profile initialization
        start = time.perf_counter()
        graph = create_master_graph()
        results["initialization_ms"] = (time.perf_counter() - start) * 1000
        
        # Profile 100 queries
        test_queries = [
            "What's the weather?",
            "Set a reminder for 3pm",
            "How am I feeling today?",
            "Calculate 15% of 250",
            "Tell me about quantum physics"
        ]
        
        for _ in range(20):  # 20 iterations of 5 queries = 100 total
            for query in test_queries:
                start = time.perf_counter()
                result = await graph.process(query)
                cycle_time = (time.perf_counter() - start) * 1000
                results["full_cycle_ms"].append(cycle_time)
                
        results["avg_cycle"] = sum(results["full_cycle_ms"]) / len(results["full_cycle_ms"])
        results["p95_cycle"] = sorted(results["full_cycle_ms"])[int(len(results["full_cycle_ms"]) * 0.95)]
        
        return results
        
    async def profile_memory_operations(self) -> Dict:
        """Profile memory system performance"""
        results = {
            "retrieval_ms": [],
            "storage_ms": [],
            "search_ms": []
        }
        
        # Profile 100 memory operations
        for i in range(100):
            # Storage
            start = time.perf_counter()
            await memory.store(f"test_memory_{i}", {"data": f"value_{i}"})
            results["storage_ms"].append((time.perf_counter() - start) * 1000)
            
            # Retrieval
            start = time.perf_counter()
            await memory.retrieve(f"test_memory_{i}")
            results["retrieval_ms"].append((time.perf_counter() - start) * 1000)
            
            # Search
            start = time.perf_counter()
            await memory.search("test")
            results["search_ms"].append((time.perf_counter() - start) * 1000)
            
        for key in results:
            results[f"{key}_avg"] = sum(results[key]) / len(results[key])
            results[f"{key}_p95"] = sorted(results[key])[int(len(results[key]) * 0.95)]
            
        return results
        
    async def profile_resource_usage(self) -> Dict:
        """Profile CPU, Memory, GPU usage"""
        results = {
            "cpu_percent": [],
            "memory_mb": [],
            "gpu_utilization": []
        }
        
        # Sample every 100ms for 10 seconds
        for _ in range(100):
            results["cpu_percent"].append(self.process.cpu_percent())
            results["memory_mb"].append(self.process.memory_info().rss / 1024 / 1024)
            # TODO: Add GPU monitoring if available
            await asyncio.sleep(0.1)
            
        for key in ["cpu_percent", "memory_mb"]:
            results[f"{key}_avg"] = sum(results[key]) / len(results[key])
            results[f"{key}_max"] = max(results[key])
            
        return results
        
    async def run_full_profile(self) -> Dict:
        """Run complete performance profile"""
        print("🔍 Starting comprehensive performance profiling...")
        
        profile_results = {
            "timestamp": datetime.now().isoformat(),
            "event_system": await self.profile_event_system(),
            "graph_execution": await self.profile_graph_execution(),
            "memory_operations": await self.profile_memory_operations(),
            "resource_usage": await self.profile_resource_usage()
        }
        
        return profile_results
        
    def generate_report(self, results: Dict) -> str:
        """Generate human-readable performance report"""
        report = []
        report.append("# ARCHER Performance Profile Report")
        report.append(f"Generated: {results['timestamp']}\n")
        
        # Event System
        report.append("## Event System Performance")
        report.append(f"- Average Latency: {results['event_system']['avg_latency']:.2f}ms")
        report.append(f"- P95 Latency: {results['event_system']['p95_latency']:.2f}ms")
        report.append(f"- P99 Latency: {results['event_system']['p99_latency']:.2f}ms\n")
        
        # Graph Execution
        report.append("## Graph Execution Performance")
        report.append(f"- Initialization: {results['graph_execution']['initialization_ms']:.2f}ms")
        report.append(f"- Average Cycle: {results['graph_execution']['avg_cycle']:.2f}ms")
        report.append(f"- P95 Cycle: {results['graph_execution']['p95_cycle']:.2f}ms\n")
        
        # Memory Operations
        report.append("## Memory System Performance")
        report.append(f"- Average Storage: {results['memory_operations']['storage_ms_avg']:.2f}ms")
        report.append(f"- Average Retrieval: {results['memory_operations']['retrieval_ms_avg']:.2f}ms")
        report.append(f"- Average Search: {results['memory_operations']['search_ms_avg']:.2f}ms\n")
        
        # Resource Usage
        report.append("## Resource Usage")
        report.append(f"- Average CPU: {results['resource_usage']['cpu_percent_avg']:.1f}%")
        report.append(f"- Max CPU: {results['resource_usage']['cpu_percent_max']:.1f}%")
        report.append(f"- Average Memory: {results['resource_usage']['memory_mb_avg']:.1f}MB")
        report.append(f"- Max Memory: {results['resource_usage']['memory_mb_max']:.1f}MB\n")
        
        return "\n".join(report)
```

**Run baseline profiling:**
```bash
python profiler.py --output baseline_profile.json
```

---

### 2. **Event System Optimization** (Day 1 Afternoon)

**Goal**: Reduce event latency from <10ms to <5ms, increase throughput

**Files to Optimize:**

#### **`src/events/bus.py`** (enhance existing)

**Add these optimizations:**

```python
"""
Optimized Event Bus with:
1. Connection pooling for subscribers
2. Batch publishing support
3. Priority queue optimization
4. Memory-efficient event storage
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import asyncio

class OptimizedEventBus(EventBus):
    """Performance-optimized event bus"""
    
    def __init__(self):
        super().__init__()
        self._executor = ThreadPoolExecutor(max_workers=4)
        self._batch_queue = deque(maxlen=1000)
        self._batch_size = 10
        self._batch_timeout = 0.01  # 10ms
        
    async def publish_batch(self, events: List[Event]):
        """Publish multiple events efficiently"""
        # Group events by subscribers
        subscriber_groups = {}
        for event in events:
            pattern = event.pattern
            for sub_pattern, callbacks in self._subscribers.items():
                if self._pattern_matches(pattern, sub_pattern):
                    if sub_pattern not in subscriber_groups:
                        subscriber_groups[sub_pattern] = []
                    subscriber_groups[sub_pattern].append(event)
        
        # Batch notify subscribers
        tasks = []
        for sub_pattern, batch_events in subscriber_groups.items():
            for callback in self._subscribers[sub_pattern]:
                tasks.append(self._notify_batch(callback, batch_events))
                
        await asyncio.gather(*tasks)
        
    async def _notify_batch(self, callback, events):
        """Notify callback with batch of events"""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(events)
            else:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(self._executor, callback, events)
        except Exception as e:
            logger.error(f"Batch notification error: {e}")
            
    def _optimize_subscriber_matching(self):
        """Pre-compile regex patterns for faster matching"""
        import re
        self._compiled_patterns = {}
        for pattern in self._subscribers.keys():
            regex_pattern = pattern.replace("*", ".*")
            self._compiled_patterns[pattern] = re.compile(f"^{regex_pattern}$")
            
    def _pattern_matches(self, event_pattern: str, sub_pattern: str) -> bool:
        """Optimized pattern matching using compiled regex"""
        if sub_pattern in self._compiled_patterns:
            return bool(self._compiled_patterns[sub_pattern].match(event_pattern))
        return super()._pattern_matches(event_pattern, sub_pattern)
```

**Performance Target:**
- Publish latency: <5ms (from <10ms)
- Batch throughput: 10,000 events/sec
- Pattern matching: <1ms

---

### 3. **Graph Execution Optimization** (Day 2 Morning)

**Goal**: Reduce graph initialization from <100ms to <50ms, optimize agent selection

**Files to Optimize:**

#### **`backend/graph.py`** (enhance existing)

```python
"""
Optimized ArcherGraph with:
1. Lazy agent initialization
2. Response caching
3. Parallel node execution where possible
"""
from functools import lru_cache
import asyncio

class OptimizedArcherGraph(ArcherGraph):
    """Performance-optimized graph execution"""
    
    def __init__(self):
        super().__init__()
        self._agent_cache = {}
        self._response_cache = {}
        self._cache_size = 1000
        
    @lru_cache(maxsize=100)
    def _get_agent_for_type(self, agent_type: AgentType):
        """Cache agent instances"""
        if agent_type not in self._agent_cache:
            self._agent_cache[agent_type] = self._create_agent(agent_type)
        return self._agent_cache[agent_type]
        
    async def process_parallel(self, queries: List[str]) -> List[Dict]:
        """Process multiple queries in parallel"""
        tasks = [self.process(query) for query in queries]
        results = await asyncio.gather(*tasks)
        return results
        
    def _should_use_cache(self, query: str) -> bool:
        """Determine if response should be cached"""
        # Cache factual queries, not time-sensitive ones
        cache_keywords = ["what is", "who is", "define", "explain"]
        no_cache_keywords = ["weather", "time", "current", "now", "today"]
        
        query_lower = query.lower()
        if any(kw in query_lower for kw in no_cache_keywords):
            return False
        if any(kw in query_lower for kw in cache_keywords):
            return True
        return False
        
    async def _get_cached_response(self, query: str) -> Optional[Dict]:
        """Get cached response if available"""
        import hashlib
        query_hash = hashlib.md5(query.encode()).hexdigest()
        
        if query_hash in self._response_cache:
            cached = self._response_cache[query_hash]
            # Check if cache is still valid (< 1 hour old)
            if (datetime.now() - cached["timestamp"]).seconds < 3600:
                return cached["response"]
                
        return None
```

**Performance Target:**
- Initialization: <50ms (from <100ms)
- Agent selection: <25ms (from <50ms)  
- Cache hit rate: >40% for repeat queries

---

### 4. **Memory System Optimization** (Day 2 Afternoon)

**Goal**: Faster retrieval, efficient storage, optimized search

**Files to Optimize:**

#### **`src/memory/memory.py`** (enhance existing)

```python
"""
Optimized Memory System with:
1. Connection pooling for ChromaDB
2. Batch embedding generation
3. Query result caching
"""
import chromadb
from chromadb.config import Settings

class OptimizedMemorySystem:
    """Performance-optimized memory operations"""
    
    def __init__(self):
        # Use persistent client with optimized settings
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True,
                is_persistent=True
            )
        )
        self._embedding_cache = {}
        self._query_cache = {}
        
    async def batch_store(self, items: List[Dict]):
        """Store multiple items efficiently"""
        collection = self.client.get_or_create_collection("archer_memory")
        
        # Batch generate embeddings
        texts = [item["text"] for item in items]
        embeddings = await self._generate_embeddings_batch(texts)
        
        # Batch add to collection
        collection.add(
            ids=[item["id"] for item in items],
            embeddings=embeddings,
            documents=texts,
            metadatas=[item.get("metadata", {}) for item in items]
        )
        
    async def _generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings in batch for efficiency"""
        # Use sentence-transformers for batch embedding
        from sentence_transformers import SentenceTransformer
        
        if not hasattr(self, '_embedding_model'):
            self._embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
        embeddings = self._embedding_model.encode(texts, batch_size=32)
        return embeddings.tolist()
        
    async def search_optimized(self, query: str, n_results: int = 5) -> List[Dict]:
        """Optimized semantic search with caching"""
        # Check cache first
        cache_key = f"{query}:{n_results}"
        if cache_key in self._query_cache:
            return self._query_cache[cache_key]
            
        collection = self.client.get_or_create_collection("archer_memory")
        
        # Generate query embedding
        query_embedding = await self._generate_embeddings_batch([query])
        
        # Search with pre-computed embeddings
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=n_results
        )
        
        # Cache results
        self._query_cache[cache_key] = results
        if len(self._query_cache) > 1000:
            # Clear oldest entries
            self._query_cache.pop(next(iter(self._query_cache)))
            
        return results
```

**Performance Target:**
- Storage: <15ms (from <30ms)
- Retrieval: <10ms (from <30ms)
- Search: <50ms (from <100ms)
- Batch operations: 5x faster than individual

---

### 5. **Resource Usage Optimization** (Day 3 Morning)

**Goal**: Reduce CPU usage by 20%, optimize memory footprint

**Create optimization script:**

#### **`optimizer.py`** (~300 lines)

```python
"""
System Resource Optimizer
Automatically tunes ARCHER for optimal resource usage
"""
import psutil
import gc
from typing import Dict

class ResourceOptimizer:
    """Optimize system resource usage"""
    
    def __init__(self):
        self.process = psutil.Process()
        self.baseline_memory = 0
        
    def optimize_memory(self):
        """Reduce memory footprint"""
        # Force garbage collection
        gc.collect()
        
        # Clear unused caches
        self._clear_stale_caches()
        
        # Optimize data structures
        self._optimize_data_structures()
        
        current_memory = self.process.memory_info().rss / 1024 / 1024
        saved = self.baseline_memory - current_memory
        
        return {
            "memory_saved_mb": saved,
            "current_usage_mb": current_memory
        }
        
    def _clear_stale_caches(self):
        """Clear caches older than 1 hour"""
        from datetime import datetime, timedelta
        cutoff = datetime.now() - timedelta(hours=1)
        
        # Clear event history
        bus._event_history = [e for e in bus._event_history if e.timestamp > cutoff]
        
        # Clear response cache
        graph._response_cache = {
            k: v for k, v in graph._response_cache.items()
            if v["timestamp"] > cutoff
        }
        
    def optimize_cpu(self) -> Dict:
        """Optimize CPU usage"""
        # Reduce thread pool sizes during low activity
        if self._is_low_activity():
            self._reduce_thread_pools()
            
        # Enable CPU affinity for critical threads
        self._set_cpu_affinity()
        
        return {
            "thread_pools_optimized": True,
            "cpu_affinity_set": True
        }
        
    def _is_low_activity(self) -> bool:
        """Detect low system activity"""
        cpu_usage = self.process.cpu_percent(interval=1.0)
        return cpu_usage < 10.0
```

**Performance Target:**
- Memory reduction: 20% lower footprint
- CPU usage: 15-20% reduction during idle
- Startup time: <3 seconds (from <5 seconds)

---

### 6. **Load Testing & Stress Testing** (Day 3 Afternoon)

**Goal**: Verify system handles production loads

**Create load testing framework:**

#### **`load_tester.py`** (~500 lines)

```python
"""
ARCHER Load Testing Framework
Simulates production loads to identify breaking points
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import time

class LoadTester:
    """Comprehensive load testing"""
    
    async def test_concurrent_queries(self, num_concurrent: int = 50):
        """Test handling multiple simultaneous queries"""
        queries = [
            "What's the weather?",
            "Set a reminder",
            "How am I doing?",
            "Calculate something",
            "Tell me a fact"
        ] * (num_concurrent // 5)
        
        start = time.perf_counter()
        tasks = [graph.process(q) for q in queries]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        duration = time.perf_counter() - start
        
        # Analyze results
        successes = sum(1 for r in results if not isinstance(r, Exception))
        failures = num_concurrent - successes
        
        return {
            "total_queries": num_concurrent,
            "successes": successes,
            "failures": failures,
            "duration_sec": duration,
            "queries_per_sec": num_concurrent / duration
        }
        
    async def test_sustained_load(self, duration_sec: int = 300):
        """Test system under sustained load"""
        results = {
            "total_queries": 0,
            "failures": 0,
            "avg_latency_ms": 0
        }
        
        start_time = time.time()
        latencies = []
        
        while time.time() - start_time < duration_sec:
            query_start = time.perf_counter()
            try:
                await graph.process("Test query")
                latency = (time.perf_counter() - query_start) * 1000
                latencies.append(latency)
                results["total_queries"] += 1
            except Exception:
                results["failures"] += 1
                
            # Maintain ~10 QPS
            await asyncio.sleep(0.1)
            
        results["avg_latency_ms"] = sum(latencies) / len(latencies) if latencies else 0
        results["p95_latency_ms"] = sorted(latencies)[int(len(latencies) * 0.95)] if latencies else 0
        
        return results
```

**Run load tests:**
```bash
# Test concurrent load
python load_tester.py --test concurrent --num 100

# Test sustained load (5 minutes)
python load_tester.py --test sustained --duration 300

# Test stress (find breaking point)
python load_tester.py --test stress --max 500
```

**Performance Targets:**
- Concurrent: 100+ queries without failures
- Sustained: 5 minutes at 10 QPS, <100ms avg latency
- Stress: Graceful degradation beyond 200 concurrent

---

## 📊 DELIVERABLES

### **Day 1 EOD:**
1. ✅ Baseline performance profile (JSON + report)
2. ✅ Event system optimizations implemented
3. ✅ Initial optimization results documented

### **Day 2 EOD:**
1. ✅ Graph execution optimizations complete
2. ✅ Memory system optimizations complete
3. ✅ Performance comparison report (before/after)

### **Day 3 EOD:**
1. ✅ Resource optimization implemented
2. ✅ Load testing complete
3. ✅ Final performance report
4. ✅ `docs/DEV07_HANDOFF.md` created

---

## 📈 SUCCESS CRITERIA

### **Performance Improvements Required:**

| Metric | Before | Target | Minimum |
|--------|--------|--------|---------|
| Event latency | <10ms | <5ms | <7ms |
| Graph init | <100ms | <50ms | <75ms |
| Memory search | <100ms | <50ms | <75ms |
| Concurrent queries | 10 | 100 | 50 |
| Memory usage | Baseline | -20% | -10% |
| CPU usage (idle) | Baseline | -20% | -10% |

### **Test Requirements:**
- ✅ All original tests still pass
- ✅ Performance tests show improvements
- ✅ Load tests complete without crashes
- ✅ Resource usage within targets

---

## 🔗 INTEGRATION WITH OTHER DEVS

### **From DEV06:**
- Use existing test framework
- Build on integration tests
- Maintain test coverage

### **For DEV08:**
- Provide optimized codebase
- Document performance characteristics
- Include deployment recommendations

---

## 📝 DOCUMENTATION REQUIREMENTS

### **docs/PERFORMANCE_OPTIMIZATION.md**

Include:
1. Baseline vs optimized metrics
2. Optimization techniques used
3. Performance tuning guide
4. Resource usage recommendations

### **docs/DEV07_HANDOFF.md**

Include:
1. All optimizations implemented
2. Performance test results
3. Recommendations for DEV08
4. Known limitations

---

## ⚠️ IMPORTANT NOTES

1. **Don't break existing functionality** - All DEV01-06 features must still work
2. **Measure everything** - Profile before and after each optimization
3. **Document trade-offs** - Note any compromises made for performance
4. **Test thoroughly** - Run full test suite after each optimization

---

## 🎯 OPTIMIZATION PRIORITIES

**Priority 1 (Must Have):**
- Event system optimization
- Graph execution caching
- Memory search optimization

**Priority 2 (Should Have):**
- Resource usage reduction
- Concurrent query handling
- Startup time improvement

**Priority 3 (Nice to Have):**
- Advanced caching strategies
- Predictive pre-loading
- Auto-tuning based on usage patterns

---

**READY TO OPTIMIZE! LET'S MAKE ARCHER FAST! ⚡**
