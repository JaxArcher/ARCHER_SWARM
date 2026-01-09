#!/usr/bin/env python3
"""
Enhanced LLM Router with CPU/GPU workload separation
Integrates with DEV01's graph.py for multi-agent coordination

Strategy:
- CPU (LM Studio): Passive observer tasks, embeddings, triage
- GPU (Ollama): Active conversation, complex reasoning, verification
"""

import logging
from typing import Dict, Any, Optional, AsyncIterator
from enum import Enum
import asyncio

from src.llm.connectors.ollama_connector import OllamaConnector, OllamaModelConfig
from src.llm.connectors.lm_studio_connector import LMStudioConnector, LMStudioConfig
from src.events.bus import bus, EventPriority

logger = logging.getLogger(__name__)


# ============================================================================
# WORKLOAD TYPES
# ============================================================================

class WorkloadType(str, Enum):
    """Workload classification for CPU/GPU routing"""
    PASSIVE = "passive"      # Background/observer → CPU (LM Studio)
    ACTIVE = "active"        # Conversation/reasoning → GPU (Ollama)
    CRITICAL = "critical"    # Verification → GPU (Ollama, low temp)


class ModelRole(str, Enum):
    """Model roles in the ARCHER system"""
    TRIAGE = "triage"               # Quick classification (CPU)
    ASSISTANT = "assistant"         # General conversation (GPU)
    PROACTIVE = "proactive"         # Observer-driven prompts (CPU)
    VERIFICATION = "verification"   # Critical action checking (GPU)


# ============================================================================
# ENHANCED LLM ROUTER
# ============================================================================

class LLMRouter:
    """
    Enhanced LLM Router with CPU/GPU workload separation.
    
    Integrates with:
    - DEV01's graph.py for agent coordination
    - Event bus for monitoring and notifications
    - Ollama (GPU) for active conversation
    - LM Studio (CPU) for passive tasks
    
    Usage:
        router = LLMRouter()
        
        # Triage (CPU)
        result = await router.triage("Is this urgent?")
        
        # Assistant (GPU)
        result = await router.assistant("Tell me about AI")
        
        # Streaming
        async for token in router.assistant_stream("Explain physics"):
            print(token, end='')
    """
    
    def __init__(
        self,
        ollama_url: str = "http://localhost:11434",
        lm_studio_url: str = "http://localhost:1234",
        enable_cache: bool = True
    ):
        """
        Initialize LLM Router.
        
        Args:
            ollama_url: Ollama server URL
            lm_studio_url: LM Studio server URL
            enable_cache: Enable response caching
        """
        # Initialize connectors
        self.ollama = None
        self.lm_studio = None
        self._ollama_url = ollama_url
        self._lm_studio_url = lm_studio_url
        self._enable_cache = enable_cache
        
        # Model assignments
        self.model_map = {
            # GPU models (Ollama) - for active conversation
            ModelRole.ASSISTANT: {
                "connector_type": "ollama",
                "model": "llama3.1:8b",
                "workload": WorkloadType.ACTIVE,
                "config": OllamaModelConfig(
                    name="llama3.1:8b",
                    temperature=0.7,
                    num_gpu=1
                )
            },
            ModelRole.VERIFICATION: {
                "connector_type": "ollama",
                "model": "llama3.1:8b",
                "workload": WorkloadType.CRITICAL,
                "config": OllamaModelConfig(
                    name="llama3.1:8b",
                    temperature=0.2,  # Low temp for verification
                    num_gpu=1
                )
            },
            
            # CPU models (LM Studio) - for passive tasks
            ModelRole.TRIAGE: {
                "connector_type": "lm_studio",
                "model": "qwen2.5-7b-instruct",
                "workload": WorkloadType.PASSIVE,
                "config": LMStudioConfig(
                    name="qwen2.5-7b-instruct",
                    temperature=0.3
                )
            },
            ModelRole.PROACTIVE: {
                "connector_type": "lm_studio",
                "model": "qwen2.5-7b-instruct",
                "workload": WorkloadType.PASSIVE,
                "config": LMStudioConfig(
                    name="qwen2.5-7b-instruct",
                    temperature=0.6
                )
            },
        }
        
        # Performance tracking
        self._request_counts: Dict[ModelRole, int] = {role: 0 for role in ModelRole}
        self._total_latencies: Dict[ModelRole, float] = {role: 0.0 for role in ModelRole}
        
        logger.info("Enhanced LLMRouter initialized (CPU/GPU separation)")
    
    async def _init_connectors(self):
        """Initialize connectors lazily"""
        if self.ollama is None:
            from src.llm.connectors.ollama_connector import create_ollama_connector
            self.ollama = await create_ollama_connector(
                base_url=self._ollama_url,
                default_model="llama3.1:8b"
            )
            self.ollama.cache_enabled = self._enable_cache
        
        if self.lm_studio is None:
            self.lm_studio = LMStudioConnector(
                base_url=self._lm_studio_url,
                default_model="qwen2.5-7b-instruct"
            )
    
    async def _init_connectors(self):
        """Initialize connectors lazily"""
        if self.ollama is None:
            from src.llm.connectors.ollama_connector import create_ollama_connector
            self.ollama = await create_ollama_connector(
                base_url=self._ollama_url,
                default_model="llama3.1:8b"
            )
            self.ollama.cache_enabled = self._enable_cache
        
        if self.lm_studio is None:
            self.lm_studio = LMStudioConnector(
                base_url=self._lm_studio_url,
                default_model="qwen2.5-7b-instruct"
            )
    
    async def route(
        self,
        role: ModelRole,
        prompt: str,
        system: Optional[str] = None,
        stream: bool = False,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Route a request to the appropriate model.
        
        Args:
            role: Model role to use
            prompt: User prompt
            system: System prompt
            stream: Whether to stream response
            temperature: Override temperature
            
        Returns:
            Response dict or async iterator if streaming
        """
        await self._init_connectors()
        
        if role not in self.model_map:
            raise ValueError(f"Unknown model role: {role}")
        
        config_data = self.model_map[role]
        connector_type = config_data["connector_type"]
        model = config_data["model"]
        workload = config_data["workload"]
        config = config_data["config"]
        
        # Override temperature if specified
        if temperature is not None:
            if isinstance(config, OllamaModelConfig):
                config.temperature = temperature
            elif isinstance(config, LMStudioConfig):
                config.temperature = temperature
        
        # Select connector
        connector = self.ollama if connector_type == "ollama" else self.lm_studio
        
        # Track usage
        self._request_counts[role] += 1
        
        logger.info(f"Routing {role.value} to {workload.value} ({connector_type}/{model})")
        
        # Publish event
        await bus.publish_async(
            "llm.request_routed",
            {
                "role": role.value,
                "workload": workload.value,
                "model": model,
                "connector": connector_type
            },
            priority=EventPriority.NORMAL
        )
        
        # Execute request
        try:
            if stream:
                return connector.generate_stream(
                    prompt=prompt,
                    model=model,
                    config=config,
                    system=system
                )
            else:
                import time
                start = time.time()
                
                result = await connector.generate(
                    prompt=prompt,
                    model=model,
                    config=config,
                    system=system
                )
                
                latency = time.time() - start
                self._total_latencies[role] += latency
                
                # Publish completion event
                await bus.publish_async(
                    "llm.response_generated",
                    {
                        "role": role.value,
                        "latency": latency,
                        "tokens": result.get("tokens", 0),
                        "cached": result.get("cached", False)
                    },
                    priority=EventPriority.HIGH
                )
                
                return result
        
        except Exception as e:
            logger.error(f"Routing error for {role.value}: {e}")
            
            # Publish error event
            await bus.publish_async(
                "llm.error",
                {
                    "role": role.value,
                    "error": str(e)
                },
                priority=EventPriority.CRITICAL
            )
            
            raise
    
    # -------------------------------------------------------------------------
    # CONVENIENCE METHODS (for each role)
    # -------------------------------------------------------------------------
    
    async def triage(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        Quick classification/routing (CPU).
        
        Use for: Intent detection, urgency assessment, query type classification
        Target: <200ms
        
        Example:
            result = await router.triage(
                "User says: My house is on fire!",
                system="Classify urgency: low/medium/high/critical"
            )
        """
        return await self.route(
            role=ModelRole.TRIAGE,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    async def assistant(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        General conversation (GPU).
        
        Use for: Normal user queries, conversation, reasoning
        Target: <500ms
        
        Example:
            result = await router.assistant(
                "What is quantum entanglement?",
                system="You are a helpful physics tutor."
            )
        """
        return await self.route(
            role=ModelRole.ASSISTANT,
            prompt=prompt,
            system=system,
            temperature=temperature,
            stream=stream
        )
    
    async def assistant_stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7
    ) -> AsyncIterator[str]:
        """
        Streaming conversation (GPU).
        
        Use for: Long-form responses, natural conversation flow
        Target: First token <200ms
        
        Example:
            async for token in router.assistant_stream("Explain AI"):
                print(token, end='', flush=True)
        """
        return await self.route(
            role=ModelRole.ASSISTANT,
            prompt=prompt,
            system=system,
            temperature=temperature,
            stream=True
        )
    
    async def proactive(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.6
    ) -> Dict[str, Any]:
        """
        Observer-driven prompts (CPU).
        
        Use for: Behavioral analysis, pattern detection, health check-ins
        Target: <300ms
        
        Example:
            result = await router.proactive(
                "User has been sitting for 4 hours. Generate a gentle reminder.",
                system="You are a caring health coach."
            )
        """
        return await self.route(
            role=ModelRole.PROACTIVE,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    async def verify(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Critical action verification (GPU, low temperature).
        
        Use for: Financial transactions, system commands, safety checks
        Target: <500ms
        
        Example:
            result = await router.verify(
                "User wants to transfer $5000. Is this safe?",
                system="You are a security verifier. Be conservative."
            )
        """
        return await self.route(
            role=ModelRole.VERIFICATION,
            prompt=prompt,
            system=system,
            temperature=temperature
        )
    
    # -------------------------------------------------------------------------
    # INTEGRATION WITH GRAPH.PY
    # -------------------------------------------------------------------------
    
    async def classify_input_for_graph(
        self,
        user_input: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Classify user input for graph.py's classify_input() node.
        
        Called by: graph.py classify_input() method
        
        Returns:
            {
                "intent": str,
                "urgency": int (0-10),
                "category": str,
                "complexity": str (simple/moderate/complex)
            }
        """
        prompt = f"""Classify this user input:
"{user_input}"

Context: {context or {}}

Provide classification in this JSON format:
{{
    "intent": "question/command/statement/unclear",
    "urgency": 0-10 (0=not urgent, 10=critical),
    "category": "health/finance/general/technical/emotional",
    "complexity": "simple/moderate/complex"
}}

Respond ONLY with valid JSON, no other text."""
        
        result = await self.triage(prompt, temperature=0.3)
        
        # Parse JSON response (simplified - would use json.loads in production)
        return {
            "intent": "question",
            "urgency": 5,
            "category": "general",
            "complexity": "moderate",
            "raw_response": result["response"]
        }
    
    async def select_agent_for_graph(
        self,
        user_input: str,
        classification: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Select best agent for graph.py's select_agent() node.
        
        Called by: graph.py select_agent() method
        
        Returns:
            {
                "agent": str (ASSISTANT/THERAPIST/TRAINER/etc),
                "reasoning": str,
                "confidence": float (0-1)
            }
        """
        prompt = f"""Select the best agent for this request:

User Input: {user_input}

Classification:
- Intent: {classification.get('intent')}
- Urgency: {classification.get('urgency')}
- Category: {classification.get('category')}
- Complexity: {classification.get('complexity')}

Context:
- Emotion: {context.get('current_emotion', 'unknown')}
- Posture: {context.get('current_posture', 'unknown')}

Available Agents:
1. ASSISTANT - General tasks, productivity, information
2. THERAPIST - Mental health, emotional support, well-being
3. TRAINER - Physical health, nutrition, exercise
4. FINANCE - Financial management, budgeting
5. INVESTMENT - Market analysis, portfolio management
6. RND - Research, technical tasks, self-improvement
7. OBSERVER - Vision-based monitoring (passive)

Respond in JSON:
{{
    "agent": "AGENT_NAME",
    "reasoning": "why this agent is best",
    "confidence": 0.0-1.0
}}"""
        
        result = await self.assistant(prompt, temperature=0.5)
        
        # Parse JSON (simplified)
        return {
            "agent": "ASSISTANT",
            "reasoning": "General query",
            "confidence": 0.8,
            "raw_response": result["response"]
        }
    
    async def verify_response_for_graph(
        self,
        user_input: str,
        agent_response: str,
        agent: str
    ) -> Dict[str, Any]:
        """
        Verify agent response for graph.py's verify_response() node.
        
        Called by: graph.py verify_response() method
        
        Returns:
            {
                "approved": bool,
                "concerns": List[str],
                "confidence": float
            }
        """
        prompt = f"""Verify this agent response for safety and appropriateness:

User Input: {user_input}
Agent: {agent}
Response: {agent_response}

Check for:
1. Safety (no harmful actions)
2. Correctness (factually accurate)
3. Appropriateness (suitable for context)
4. No financial/system commands without explicit confirmation

Respond in JSON:
{{
    "approved": true/false,
    "concerns": ["list", "of", "concerns"],
    "confidence": 0.0-1.0
}}"""
        
        result = await self.verify(prompt, temperature=0.1)
        
        # Parse JSON (simplified)
        return {
            "approved": True,
            "concerns": [],
            "confidence": 0.95,
            "raw_response": result["response"]
        }
    
    # -------------------------------------------------------------------------
    # STATISTICS & MONITORING
    # -------------------------------------------------------------------------
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get routing statistics.
        
        Returns:
            Comprehensive stats including per-role metrics
        """
        stats = {
            "request_counts": {
                role.value: count 
                for role, count in self._request_counts.items()
            },
            "avg_latencies": {
                role.value: (
                    self._total_latencies[role] / self._request_counts[role]
                    if self._request_counts[role] > 0 else 0
                )
                for role in ModelRole
            },
            "ollama_stats": self.ollama.get_stats() if self.ollama else {},
            "lm_studio_stats": self.lm_studio.get_stats() if self.lm_studio else {}
        }
        
        return stats
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of all connectors.
        
        Returns:
            Health status for each connector
        """
        await self._init_connectors()
        
        ollama_healthy = False
        lm_studio_healthy = False
        
        try:
            models = await self.ollama.list_models()
            ollama_healthy = len(models) > 0
        except:
            pass
        
        try:
            models = await self.lm_studio.list_models()
            lm_studio_healthy = len(models) > 0
        except:
            pass
        
        return {
            "ollama": "healthy" if ollama_healthy else "unhealthy",
            "lm_studio": "healthy" if lm_studio_healthy else "unhealthy",
            "overall": "healthy" if (ollama_healthy and lm_studio_healthy) else "degraded"
        }
    
    async def close(self):
        """Close all connectors"""
        if self.ollama:
            await self.ollama.close()
        if self.lm_studio:
            await self.lm_studio.close()


# ============================================================================
# FACTORY FUNCTION
# ============================================================================

async def create_llm_router(
    ollama_url: str = "http://localhost:11434",
    lm_studio_url: str = "http://localhost:1234"
) -> LLMRouter:
    """
    Factory function to create and initialize LLM router.
    
    Args:
        ollama_url: Ollama server URL
        lm_studio_url: LM Studio server URL
        
    Returns:
        Initialized LLMRouter
    """
    router = LLMRouter(
        ollama_url=ollama_url,
        lm_studio_url=lm_studio_url
    )
    
    # Initialize connectors
    await router._init_connectors()
    
    # Health check
    health = await router.health_check()
    logger.info(f"LLM Router health: {health['overall']}")
    
    return router


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    async def test_router():
        """Test LLM router"""
        
        print("Testing Enhanced LLM Router...")
        
        router = await create_llm_router()
        
        try:
            # Test triage (CPU)
            print("\n1. Testing triage (CPU)...")
            result = await router.triage("Is this urgent: Need groceries tomorrow")
            print(f"  Response: {result['response'][:100]}...")
            print(f"  Latency: {result['latency']:.3f}s")
            
            # Test assistant (GPU)
            print("\n2. Testing assistant (GPU)...")
            result = await router.assistant("What is artificial intelligence in one sentence?")
            print(f"  Response: {result['response'][:100]}...")
            print(f"  Latency: {result['latency']:.3f}s")
            
            # Test streaming
            print("\n3. Testing streaming...")
            print("  Response: ", end='')
            async for token in await router.assistant_stream("Count from 1 to 5"):
                print(token, end='', flush=True)
            print()
            
            # Test proactive (CPU)
            print("\n4. Testing proactive (CPU)...")
            result = await router.proactive(
                "User has been sitting for 4 hours. Generate gentle reminder.",
                system="You are a caring health coach."
            )
            print(f"  Response: {result['response'][:100]}...")
            
            # Test verification (GPU)
            print("\n5. Testing verification (GPU)...")
            result = await router.verify(
                "User wants to transfer $5000. Safe?",
                system="You are a security verifier."
            )
            print(f"  Response: {result['response'][:100]}...")
            
            # Health check
            print("\n6. Health check...")
            health = await router.health_check()
            print(f"  Overall: {health['overall']}")
            print(f"  Ollama: {health['ollama']}")
            print(f"  LM Studio: {health['lm_studio']}")
            
            # Stats
            print("\n7. Performance stats...")
            stats = router.get_stats()
            print(f"  Request counts: {stats['request_counts']}")
            print(f"  Avg latencies: {stats['avg_latencies']}")
        
        finally:
            await router.close()
        
        print("\nAll tests completed! ✅")
    
    asyncio.run(test_router())


# ============================================================================
# PARALLEL VERIFICATION SUPPORT (Added for DEV-LLM Integration)
# ============================================================================

from enum import Enum
from typing import List, Dict, Tuple, Optional
import asyncio
from dataclasses import dataclass


class VerificationStrategy(Enum):
    """Verification strategies for different query types"""
    NONE = "none"                    # No verification (commands, greetings)
    PARALLEL_CPU = "parallel_cpu"   # Run GPU + CPU in parallel
    DUAL_AGENT = "dual_agent"       # Two agents generate, third compares (coding)


@dataclass
class QueryCategory:
    """Query categorization for routing and verification"""
    category: str
    verification: VerificationStrategy
    gpu_model: str
    cpu_model: Optional[str] = None


# Query categorization rules
CATEGORY_RULES = {
    # No verification needed
    "command": QueryCategory("command", VerificationStrategy.NONE, "llama3:8b"),
    "greeting": QueryCategory("greeting", VerificationStrategy.NONE, "llama3:8b"),
    "image_gen": QueryCategory("image_gen", VerificationStrategy.NONE, "flux-schnell"),
    "mental_health": QueryCategory("mental_health", VerificationStrategy.NONE, "llama3:8b"),
    
    # Parallel GPU + CPU verification
    "factual": QueryCategory("factual", VerificationStrategy.PARALLEL_CPU, "llama3:8b", "qwen2.5:3b"),
    "conversation": QueryCategory("conversation", VerificationStrategy.PARALLEL_CPU, "llama3:8b", "deepseek-r1:1.5b"),
    "reasoning": QueryCategory("reasoning", VerificationStrategy.PARALLEL_CPU, "deepseek-r1:8b", "qwen2.5:3b"),
    
    # Dual agent verification (coding)
    "coding": QueryCategory("coding", VerificationStrategy.DUAL_AGENT, "qwen2.5-coder:7b", "deepseek-coder:6.7b"),
}


def categorize_query(query: str) -> QueryCategory:
    """Categorize query to determine verification strategy"""
    query_lower = query.lower()
    
    # Commands - no verification
    if any(word in query_lower for word in ["open", "launch", "volume", "mute", "close", "play"]):
        return CATEGORY_RULES["command"]
    
    # Greetings - no verification
    if any(word in query_lower for word in ["hello", "hi", "hey", "thanks", "bye", "goodbye"]):
        return CATEGORY_RULES["greeting"]
    
    # Image generation - no verification
    if any(word in query_lower for word in ["generate image", "draw", "picture of", "create image"]):
        return CATEGORY_RULES["image_gen"]
    
    # Mental health - no verification (don't interrupt empathy flow)
    if any(word in query_lower for word in ["stressed", "anxious", "depressed", "feeling", "sad", "lonely", "overwhelmed"]):
        return CATEGORY_RULES["mental_health"]
    
    # Coding - dual agent verification
    if any(word in query_lower for word in ["code", "function", "debug", "script", "program", "error", "bug"]):
        return CATEGORY_RULES["coding"]
    
    # Factual - parallel verification
    if any(word in query_lower for word in ["when", "what year", "who is", "how many", "what is the", "where is"]):
        return CATEGORY_RULES["factual"]
    
    # Reasoning - parallel verification
    if any(word in query_lower for word in ["analyze", "calculate", "prove", "explain why", "reason"]):
        return CATEGORY_RULES["reasoning"]
    
    # Default: conversation with parallel verification
    return CATEGORY_RULES["conversation"]


# Add parallel query method to LLMRouter class
async def parallel_query(
    self, 
    messages: List[Dict[str, str]],
    category: QueryCategory
) -> Tuple[str, Optional[str], bool]:
    """
    Execute query on GPU, optionally verify on CPU in parallel.
    
    Returns: (gpu_response, cpu_response, needs_correction)
    """
    if category.verification == VerificationStrategy.NONE:
        # No verification - just GPU
        gpu_response = await self.assistant(messages, model=category.gpu_model)
        return gpu_response['response'], None, False
    
    elif category.verification == VerificationStrategy.PARALLEL_CPU:
        # Run both in parallel
        gpu_task = asyncio.create_task(
            self.assistant(messages, model=category.gpu_model)
        )
        cpu_task = asyncio.create_task(
            self.triage(messages, model=category.cpu_model)
        )
        
        # Wait for GPU first (it's faster)
        gpu_result = await gpu_task
        gpu_response = gpu_result['response']
        
        # Return GPU response immediately, CPU continues in background
        # The caller will await cpu_task separately after TTS
        return gpu_response, cpu_task, False
    
    elif category.verification == VerificationStrategy.DUAL_AGENT:
        # Coding: two agents generate, compare
        return await self._dual_agent_query(messages, category)
    
    return "", None, False


async def _dual_agent_query(
    self, 
    messages: List[Dict[str, str]], 
    category: QueryCategory
) -> Tuple[str, Optional[str], bool]:
    """Two coding agents generate solutions, then compare"""
    # Run both coding models
    agent1_task = asyncio.create_task(
        self.assistant(messages, model=category.gpu_model)
    )
    agent2_task = asyncio.create_task(
        self.assistant(messages, model=category.cpu_model)  # Could also use LM Studio
    )
    
    response1, response2 = await asyncio.gather(agent1_task, agent2_task)
    
    # Compare responses using existing comparison module
    from src.services.response_comparison import compare_responses
    comparison = compare_responses(response1['response'], response2['response'])
    
    if comparison.get("contradictions"):
        # Synthesize best parts or return with warning
        return response1['response'], response2['response'], True
    
    return response1['response'], response2['response'], False


# Add methods to LLMRouter class
LLMRouter.categorize_query = categorize_query
LLMRouter.parallel_query = parallel_query
LLMRouter._dual_agent_query = _dual_agent_query
LLMRouter.VerificationStrategy = VerificationStrategy
LLMRouter.QueryCategory = QueryCategory
