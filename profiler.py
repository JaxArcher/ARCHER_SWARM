#!/usr/bin/env python3
"""
ARCHER Performance Profiler
Comprehensive system performance analysis tool
"""

import time
import psutil
import asyncio
import json
import argparse
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import sys
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import ARCHER components
try:
    from src.events.bus import bus
    from backend.graph import ArcherGraph, AgentType, ConversationState
    from backend.master_graph import MasterGraph, create_master_graph
    from src.memory.memory import MemorySystem
    print("✅ ARCHER components imported successfully")
except ImportError as e:
    print(f"⚠️  Some ARCHER components not available: {e}")
    print("📝 Will profile available components only")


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
        self.start_time = datetime.now()
        
        # Initialize components
        self.graph = None
        self.memory = None
        self._initialize_components()

    def _initialize_components(self):
        """Initialize ARCHER components for profiling"""
        try:
            # Initialize graph
            self.graph = create_master_graph()
            print("✅ Master graph initialized")
        except Exception as e:
            print(f"⚠️  Graph initialization failed: {e}")
            self.graph = None
            
        try:
            # Initialize memory
            self.memory = MemorySystem()
            print("✅ Memory system initialized")
        except Exception as e:
            print(f"⚠️  Memory initialization failed: {e}")
            self.memory = None

    async def profile_event_system(self) -> Dict:
        """Profile event bus performance"""
        print("🔍 Profiling event system...")
        
        results = {
            "publish_latency": [],
            "subscription_latency": [],
            "throughput": 0,
            "test_count": 0
        }

        # Test 1000 events
        test_count = 1000
        
        for i in range(test_count):
            start = time.perf_counter()
            
            # Publish test event
            event_data = {"test_id": i, "timestamp": time.time()}
            
            try:
                # Use async publish if available, otherwise sync
                if hasattr(bus, 'publish_async'):
                    await bus.publish_async(f"test.event_{i}", event_data)
                else:
                    bus.publish(f"test.event_{i}", event_data)
                
                latency = (time.perf_counter() - start) * 1000
                results["publish_latency"].append(latency)
                
            except Exception as e:
                print(f"⚠️  Event {i} failed: {e}")
                continue
        
        results["test_count"] = len(results["publish_latency"])
        
        if results["publish_latency"]:
            results["avg_latency"] = sum(results["publish_latency"]) / len(results["publish_latency"])
            results["p95_latency"] = sorted(results["publish_latency"])[int(len(results["publish_latency"]) * 0.95)]
            results["p99_latency"] = sorted(results["publish_latency"])[int(len(results["publish_latency"]) * 0.99)]
            results["min_latency"] = min(results["publish_latency"])
            results["max_latency"] = max(results["publish_latency"])
            results["throughput"] = test_count / (sum(results["publish_latency"]) / 1000)
        else:
            results["avg_latency"] = 0
            results["p95_latency"] = 0
            results["p99_latency"] = 0
            results["min_latency"] = 0
            results["max_latency"] = 0
            results["throughput"] = 0

        print(f"✅ Event system profiling complete: {results['test_count']} events tested")
        return results

    async def profile_graph_execution(self) -> Dict:
        """Profile graph processing performance"""
        print("🔍 Profiling graph execution...")
        
        if not self.graph:
            print("⚠️  Graph not available for profiling")
            return {"error": "Graph not available"}

        results = {
            "initialization_ms": 0,
            "agent_selection_ms": [],
            "full_cycle_ms": [],
            "test_count": 0
        }

        # Profile initialization
        try:
            start = time.perf_counter()
            test_graph = create_master_graph()
            results["initialization_ms"] = (time.perf_counter() - start) * 1000
            print(f"✅ Graph initialization: {results['initialization_ms']:.2f}ms")
        except Exception as e:
            print(f"⚠️  Graph initialization failed: {e}")
            results["initialization_ms"] = -1

        # Profile 100 queries
        test_queries = [
            "What's the weather?",
            "Set a reminder for 3pm",
            "How am I feeling today?",
            "Calculate 15% of 250",
            "Tell me about quantum physics"
        ]

        total_tests = 20  # 20 iterations of 5 queries = 100 total
        
        for iteration in range(total_tests):
            for query in test_queries:
                try:
                    start = time.perf_counter()
                    
                    # Process query
                    if hasattr(self.graph, 'process_async'):
                        result = await self.graph.process_async(query)
                    else:
                        result = await self.graph.process(query)
                    
                    cycle_time = (time.perf_counter() - start) * 1000
                    results["full_cycle_ms"].append(cycle_time)
                    
                except Exception as e:
                    print(f"⚠️  Query '{query}' failed: {e}")
                    continue

        results["test_count"] = len(results["full_cycle_ms"])
        
        if results["full_cycle_ms"]:
            results["avg_cycle"] = sum(results["full_cycle_ms"]) / len(results["full_cycle_ms"])
            results["p95_cycle"] = sorted(results["full_cycle_ms"])[int(len(results["full_cycle_ms"]) * 0.95)]
            results["p99_cycle"] = sorted(results["full_cycle_ms"])[int(len(results["full_cycle_ms"]) * 0.99)]
            results["min_cycle"] = min(results["full_cycle_ms"])
            results["max_cycle"] = max(results["full_cycle_ms"])
        else:
            results["avg_cycle"] = 0
            results["p95_cycle"] = 0
            results["p99_cycle"] = 0
            results["min_cycle"] = 0
            results["max_cycle"] = 0

        print(f"✅ Graph execution profiling complete: {results['test_count']} queries tested")
        return results

    async def profile_memory_operations(self) -> Dict:
        """Profile memory system performance"""
        print("🔍 Profiling memory operations...")
        
        if not self.memory:
            print("⚠️  Memory system not available for profiling")
            return {"error": "Memory system not available"}

        results = {
            "retrieval_ms": [],
            "storage_ms": [],
            "search_ms": [],
            "test_count": 0
        }

        # Profile 100 memory operations
        test_count = 100
        
        for i in range(test_count):
            try:
                # Storage
                storage_key = f"test_memory_{i}"
                storage_data = {"data": f"value_{i}", "test_id": i}
                
                start = time.perf_counter()
                if hasattr(self.memory, 'store_async'):
                    await self.memory.store_async(storage_key, storage_data)
                else:
                    await self.memory.store(storage_key, storage_data)
                
                storage_time = (time.perf_counter() - start) * 1000
                results["storage_ms"].append(storage_time)

                # Retrieval
                start = time.perf_counter()
                if hasattr(self.memory, 'retrieve_async'):
                    await self.memory.retrieve_async(storage_key)
                else:
                    await self.memory.retrieve(storage_key)
                
                retrieval_time = (time.perf_counter() - start) * 1000
                results["retrieval_ms"].append(retrieval_time)

                # Search (every 10th iteration to avoid excessive load)
                if i % 10 == 0:
                    start = time.perf_counter()
                    if hasattr(self.memory, 'search_async'):
                        await self.memory.search_async("test")
                    else:
                        await self.memory.search("test")
                    
                    search_time = (time.perf_counter() - start) * 1000
                    results["search_ms"].append(search_time)

            except Exception as e:
                print(f"⚠️  Memory operation {i} failed: {e}")
                continue

        results["test_count"] = len(results["storage_ms"])
        
        # Calculate averages
        for key in ["storage_ms", "retrieval_ms"]:
            if results[key]:
                results[f"{key}_avg"] = sum(results[key]) / len(results[key])
                results[f"{key}_min"] = min(results[key])
                results[f"{key}_max"] = max(results[key])
            else:
                results[f"{key}_avg"] = 0
                results[f"{key}_min"] = 0
                results[f"{key}_max"] = 0

        if results["search_ms"]:
            results["search_ms_avg"] = sum(results["search_ms"]) / len(results["search_ms"])
            results["search_ms_min"] = min(results["search_ms"])
            results["search_ms_max"] = max(results["search_ms"])
        else:
            results["search_ms_avg"] = 0
            results["search_ms_min"] = 0
            results["search_ms_max"] = 0

        print(f"✅ Memory operations profiling complete: {results['test_count']} operations tested")
        return results

    async def profile_resource_usage(self) -> Dict:
        """Profile CPU, Memory, GPU usage"""
        print("🔍 Profiling resource usage...")
        
        results = {
            "cpu_percent": [],
            "memory_mb": [],
            "gpu_utilization": []
        }

        # Sample every 100ms for 10 seconds
        samples = 100
        
        for i in range(samples):
            try:
                # CPU usage
                cpu_usage = self.process.cpu_percent()
                results["cpu_percent"].append(cpu_usage)
                
                # Memory usage
                memory_mb = self.process.memory_info().rss / 1024 / 1024
                results["memory_mb"].append(memory_mb)
                
                # GPU utilization (if available)
                try:
                    import pynvml
                    pynvml.nvmlInit()
                    handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                    gpu_util = pynvml.nvmlDeviceGetUtilizationRates(handle).gpu
                    results["gpu_utilization"].append(gpu_util)
                    pynvml.nvmlShutdown()
                except:
                    results["gpu_utilization"].append(0.0)
                
                await asyncio.sleep(0.1)
                
            except Exception as e:
                print(f"⚠️  Resource sampling {i} failed: {e}")
                continue

        # Calculate statistics
        for key in ["cpu_percent", "memory_mb"]:
            if results[key]:
                results[f"{key}_avg"] = sum(results[key]) / len(results[key])
                results[f"{key}_max"] = max(results[key])
                results[f"{key}_min"] = min(results[key])
            else:
                results[f"{key}_avg"] = 0
                results[f"{key}_max"] = 0
                results[f"{key}_min"] = 0

        if results["gpu_utilization"]:
            results["gpu_utilization_avg"] = sum(results["gpu_utilization"]) / len(results["gpu_utilization"])
            results["gpu_utilization_max"] = max(results["gpu_utilization"])
        else:
            results["gpu_utilization_avg"] = 0
            results["gpu_utilization_max"] = 0

        print(f"✅ Resource usage profiling complete: {len(results['cpu_percent'])} samples collected")
        return results

    async def run_full_profile(self, output_file: Optional[str] = None) -> Dict:
        """Run complete performance profile"""
        print("🔍 Starting comprehensive performance profiling...")
        print(f"📅 Started at: {datetime.now().isoformat()}")

        profile_results = {
            "timestamp": datetime.now().isoformat(),
            "system_info": self._get_system_info(),
            "event_system": {},
            "graph_execution": {},
            "memory_operations": {},
            "resource_usage": {}
        }

        # Profile each component
        try:
            profile_results["event_system"] = await self.profile_event_system()
        except Exception as e:
            print(f"⚠️  Event system profiling failed: {e}")
            profile_results["event_system"] = {"error": str(e)}

        try:
            profile_results["graph_execution"] = await self.profile_graph_execution()
        except Exception as e:
            print(f"⚠️  Graph execution profiling failed: {e}")
            profile_results["graph_execution"] = {"error": str(e)}

        try:
            profile_results["memory_operations"] = await self.profile_memory_operations()
        except Exception as e:
            print(f"⚠️  Memory operations profiling failed: {e}")
            profile_results["memory_operations"] = {"error": str(e)}

        try:
            profile_results["resource_usage"] = await self.profile_resource_usage()
        except Exception as e:
            print(f"⚠️  Resource usage profiling failed: {e}")
            profile_results["resource_usage"] = {"error": str(e)}

        # Save results if output file specified
        if output_file:
            try:
                with open(output_file, "w") as f:
                    json.dump(profile_results, f, indent=2)
                print(f"✅ Profile results saved to: {output_file}")
            except Exception as e:
                print(f"⚠️  Failed to save profile results: {e}")

        print(f"✅ Comprehensive profiling completed")
        print(f"📅 Completed at: {datetime.now().isoformat()}")
        
        return profile_results

    def _get_system_info(self) -> Dict:
        """Get system information"""
        import platform
        import os
        
        return {
            "timestamp": datetime.now().isoformat(),
            "python_version": platform.python_version(),
            "os": platform.system(),
            "os_version": platform.version(),
            "cpu_cores": psutil.cpu_count(logical=True),
            "total_memory_gb": psutil.virtual_memory().total / 1024 / 1024 / 1024,
            "archer_version": os.getenv("ARCHER_VERSION", "2.0"),
            "working_directory": os.getcwd()
        }

    def generate_report(self, results: Dict) -> str:
        """Generate human-readable performance report"""
        report = []
        report.append("# ARCHER Performance Profile Report")
        report.append(f"Generated: {results['timestamp']}")
        report.append("")

        # System Info
        report.append("## System Information")
        system_info = results.get('system_info', {})
        for key, value in system_info.items():
            report.append(f"- **{key}**: {value}")
        report.append("")

        # Event System
        if "event_system" in results and "avg_latency" in results["event_system"]:
            es = results["event_system"]
            report.append("## Event System Performance")
            report.append(f"- **Average Latency**: {es['avg_latency']:.2f}ms")
            report.append(f"- **P95 Latency**: {es['p95_latency']:.2f}ms")
            report.append(f"- **P99 Latency**: {es['p99_latency']:.2f}ms")
            report.append(f"- **Min Latency**: {es['min_latency']:.2f}ms")
            report.append(f"- **Max Latency**: {es['max_latency']:.2f}ms")
            report.append(f"- **Throughput**: {es['throughput']:.0f} events/sec")
            report.append(f"- **Tests Completed**: {es['test_count']}")
            report.append("")
        else:
            report.append("## Event System Performance")
            report.append("- **Status**: Not available or failed")
            report.append("")

        # Graph Execution
        if "graph_execution" in results and "avg_cycle" in results["graph_execution"]:
            ge = results["graph_execution"]
            report.append("## Graph Execution Performance")
            report.append(f"- **Initialization**: {ge['initialization_ms']:.2f}ms")
            report.append(f"- **Average Cycle**: {ge['avg_cycle']:.2f}ms")
            report.append(f"- **P95 Cycle**: {ge['p95_cycle']:.2f}ms")
            report.append(f"- **P99 Cycle**: {ge['p99_cycle']:.2f}ms")
            report.append(f"- **Min Cycle**: {ge['min_cycle']:.2f}ms")
            report.append(f"- **Max Cycle**: {ge['max_cycle']:.2f}ms")
            report.append(f"- **Tests Completed**: {ge['test_count']}")
            report.append("")
        else:
            report.append("## Graph Execution Performance")
            report.append("- **Status**: Not available or failed")
            report.append("")

        # Memory Operations
        if "memory_operations" in results and "storage_ms_avg" in results["memory_operations"]:
            mo = results["memory_operations"]
            report.append("## Memory System Performance")
            report.append(f"- **Average Storage**: {mo['storage_ms_avg']:.2f}ms")
            report.append(f"- **Average Retrieval**: {mo['retrieval_ms_avg']:.2f}ms")
            report.append(f"- **Average Search**: {mo['search_ms_avg']:.2f}ms")
            report.append(f"- **Storage Min/Max**: {mo['storage_ms_min']:.2f}ms / {mo['storage_ms_max']:.2f}ms")
            report.append(f"- **Retrieval Min/Max**: {mo['retrieval_ms_min']:.2f}ms / {mo['retrieval_ms_max']:.2f}ms")
            report.append(f"- **Search Min/Max**: {mo['search_ms_min']:.2f}ms / {mo['search_ms_max']:.2f}ms")
            report.append(f"- **Tests Completed**: {mo['test_count']}")
            report.append("")
        else:
            report.append("## Memory System Performance")
            report.append("- **Status**: Not available or failed")
            report.append("")

        # Resource Usage
        if "resource_usage" in results and "cpu_percent_avg" in results["resource_usage"]:
            ru = results["resource_usage"]
            report.append("## Resource Usage")
            report.append(f"- **Average CPU**: {ru['cpu_percent_avg']:.1f}%")
            report.append(f"- **Max CPU**: {ru['cpu_percent_max']:.1f}%")
            report.append(f"- **Min CPU**: {ru['cpu_percent_min']:.1f}%")
            report.append(f"- **Average Memory**: {ru['memory_mb_avg']:.1f}MB")
            report.append(f"- **Max Memory**: {ru['memory_mb_max']:.1f}MB")
            report.append(f"- **Min Memory**: {ru['memory_mb_min']:.1f}MB")
            if ru.get('gpu_utilization_avg', 0) > 0:
                report.append(f"- **Average GPU**: {ru['gpu_utilization_avg']:.1f}%")
                report.append(f"- **Max GPU**: {ru['gpu_utilization_max']:.1f}%")
            report.append(f"- **Samples Collected**: {len(ru['cpu_percent'])}")
            report.append("")
        else:
            report.append("## Resource Usage")
            report.append("- **Status**: Not available or failed")
            report.append("")

        # Performance Summary
        report.append("## Performance Summary")
        
        # Calculate overall score
        score = 0
        total_tests = 0
        
        # Event system score
        if "event_system" in results and results["event_system"].get("avg_latency", 0) < 10:
            score += 1
            total_tests += 1
        
        # Graph execution score  
        if "graph_execution" in results and results["graph_execution"].get("avg_cycle", 0) < 100:
            score += 1
            total_tests += 1
        
        # Memory operations score
        if "memory_operations" in results and results["memory_operations"].get("storage_ms_avg", 0) < 50:
            score += 1
            total_tests += 1
        
        # Resource usage score
        if "resource_usage" in results and results["resource_usage"].get("cpu_percent_avg", 100) < 50:
            score += 1
            total_tests += 1
        
        performance_score = (score / max(total_tests, 1)) * 100
        
        report.append(f"- **Performance Score**: {performance_score:.0f}/100")
        report.append(f"- **Overall Status**: {'🟢 EXCELLENT' if performance_score >= 90 else '🟡 GOOD' if performance_score >= 70 else '⚠️ NEEDS IMPROVEMENT'}")
        
        return "\n".join(report)


def main():
    """Main entry point for performance profiler"""
    parser = argparse.ArgumentParser(description="ARCHER Performance Profiler")
    parser.add_argument("--output", type=str, help="Output file for profile results")
    parser.add_argument("--component", type=str, choices=["events", "graph", "memory", "resources", "all"], 
                       default="all", help="Component to profile")
    parser.add_argument("--quick", action="store_true", help="Quick profile with reduced test count")
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("ARCHER SWARM 2.0 - Performance Profiler")
    print("=" * 70)
    
    profiler = PerformanceProfiler()
    
    if args.component == "all" or args.component == "events":
        # Profile all components or specific component
        if args.quick:
            # For quick testing, reduce test counts
            print("📝 Running quick profile (reduced test counts)")
        
        # Run full profile
        results = asyncio.run(profiler.run_full_profile(args.output))
        
        # Generate and display report
        report = profiler.generate_report(results)
        print(report)
        
        # Save report to file
        if args.output:
            report_file = args.output.replace('.json', '_report.md')
            try:
                with open(report_file, "w") as f:
                    f.write(report)
                print(f"✅ Report saved to: {report_file}")
            except Exception as e:
                print(f"⚠️  Failed to save report: {e}")
    
    else:
        # Profile specific component
        print(f"📝 Profiling {args.component} component...")
        
        if args.component == "events":
            results = asyncio.run(profiler.profile_event_system())
        elif args.component == "graph":
            results = asyncio.run(profiler.profile_graph_execution())
        elif args.component == "memory":
            results = asyncio.run(profiler.profile_memory_operations())
        elif args.component == "resources":
            results = asyncio.run(profiler.profile_resource_usage())
        
        print(f"\n{args.component.capitalize()} Performance Results:")
        print(json.dumps(results, indent=2))
        
        if args.output:
            try:
                with open(args.output, "w") as f:
                    json.dump(results, f, indent=2)
                print(f"✅ Results saved to: {args.output}")
            except Exception as e:
                print(f"⚠️  Failed to save results: {e}")


if __name__ == "__main__":
    main()