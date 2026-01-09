#!/usr/bin/env python3
"""
Parallel Verification System for ARCHER

Flow:
1. Query arrives
2. GPU generates response (fast, 1-3s)
3. TTS speaks GPU response immediately
4. CPU generates response in parallel (slow, 5-15s)
5. After TTS finishes, compare responses
6. If contradiction: TTS speaks correction
"""

import asyncio
from typing import Tuple, Optional, Callable, Awaitable, List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import logging

# Import existing components
from src.llm.router import LLMRouter, WorkloadType, ModelRole
from src.services.response_comparison import compare_responses, detect_contradictions
from src.llm.connectors.ollama_connector import OllamaModelConfig
from src.llm.connectors.lm_studio_connector import LMStudioConfig

logger = logging.getLogger(__name__)


class VerificationStrategy(Enum):
    """Verification strategies for different query types"""

    NONE = "none"  # No verification (commands, greetings)
    PARALLEL_CPU = "parallel_cpu"  # Run GPU + CPU in parallel
    DUAL_AGENT = "dual_agent"  # Two agents generate, third compares (coding)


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
    "mental_health": QueryCategory(
        "mental_health", VerificationStrategy.NONE, "llama3:8b"
    ),
    # Parallel GPU + CPU verification
    "factual": QueryCategory(
        "factual", VerificationStrategy.PARALLEL_CPU, "llama3:8b", "qwen2.5:3b"
    ),
    "conversation": QueryCategory(
        "conversation",
        VerificationStrategy.PARALLEL_CPU,
        "llama3:8b",
        "deepseek-r1:1.5b",
    ),
    "reasoning": QueryCategory(
        "reasoning", VerificationStrategy.PARALLEL_CPU, "deepseek-r1:8b", "qwen2.5:3b"
    ),
    # Dual agent verification (coding)
    "coding": QueryCategory(
        "coding",
        VerificationStrategy.DUAL_AGENT,
        "qwen2.5-coder:7b",
        "deepseek-coder:6.7b",
    ),
}


def categorize_query(query: str) -> QueryCategory:
    """Categorize query to determine verification strategy"""
    query_lower = query.lower()

    # Commands - no verification
    if any(
        word in query_lower
        for word in ["open", "launch", "volume", "mute", "close", "play"]
    ):
        return CATEGORY_RULES["command"]

    # Greetings - no verification
    if any(
        word in query_lower
        for word in ["hello", "hi", "hey", "thanks", "bye", "goodbye"]
    ):
        return CATEGORY_RULES["greeting"]

    # Image generation - no verification
    if any(
        word in query_lower
        for word in ["generate image", "draw", "picture of", "create image"]
    ):
        return CATEGORY_RULES["image_gen"]

    # Mental health - no verification (don't interrupt empathy flow)
    if any(
        word in query_lower
        for word in [
            "stressed",
            "anxious",
            "depressed",
            "feeling",
            "sad",
            "lonely",
            "overwhelmed",
        ]
    ):
        return CATEGORY_RULES["mental_health"]

    # Coding - dual agent verification
    if any(
        word in query_lower
        for word in ["code", "function", "debug", "script", "program", "error", "bug"]
    ):
        return CATEGORY_RULES["coding"]

    # Factual - parallel verification
    if any(
        word in query_lower
        for word in [
            "when",
            "what year",
            "who is",
            "how many",
            "what is the",
            "where is",
        ]
    ):
        return CATEGORY_RULES["factual"]

    # Reasoning - parallel verification
    if any(
        word in query_lower
        for word in ["analyze", "calculate", "prove", "explain why", "reason"]
    ):
        return CATEGORY_RULES["reasoning"]

    # Default: conversation with parallel verification
    return CATEGORY_RULES["conversation"]


@dataclass
class VerificationResult:
    """Result of parallel verification process"""

    gpu_response: str
    cpu_response: Optional[str]
    has_contradiction: bool
    correction_text: Optional[str]
    category: str


class ParallelVerifier:
    """Handles parallel GPU/CPU query execution with verification"""

    def __init__(self, router: LLMRouter):
        self.router = router
        self._pending_verification: Optional[asyncio.Task] = None

    async def query_with_verification(
        self,
        messages: List[Dict[str, str]],
        on_gpu_ready: Callable[
            [str], Awaitable[None]
        ],  # Called when GPU response is ready (start TTS)
        on_tts_complete: Optional[
            Callable[[], Awaitable[None]]
        ] = None,  # Called when TTS finishes speaking
    ) -> VerificationResult:
        """
        Execute query with parallel verification.

        Args:
            messages: Chat messages
            on_gpu_ready: Async callback when GPU response is ready (start TTS)
            on_tts_complete: Async callback when TTS finishes speaking

        Returns:
            VerificationResult with responses and contradiction status
        """
        # Get last user message for categorization
        user_query = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_query = msg.get("content", "")
                break

        # Categorize the query
        category = categorize_query(user_query)

        if category.verification == VerificationStrategy.NONE:
            # No verification needed - simple flow
            gpu_response = await self.router.ollama.chat(
                messages, model=category.gpu_model
            )
            gpu_text = (
                gpu_response.get("response", "")
                if isinstance(gpu_response, dict)
                else str(gpu_response)
            )
            await on_gpu_ready(gpu_text)
            return VerificationResult(
                gpu_response=gpu_text,
                cpu_response=None,
                has_contradiction=False,
                correction_text=None,
                category=category.category,
            )
            gpu_text = (
                gpu_response.get("response", "")
                if isinstance(gpu_response, dict)
                else str(gpu_response)
            )
            await on_gpu_ready(gpu_text)
            return VerificationResult(
                gpu_response=gpu_response,
                cpu_response=None,
                has_contradiction=False,
                correction_text=None,
                category=category.category,
            )

        elif category.verification == VerificationStrategy.PARALLEL_CPU:
            return await self._parallel_cpu_verification(
                messages, category, on_gpu_ready, on_tts_complete
            )

        elif category.verification == VerificationStrategy.DUAL_AGENT:
            return await self._dual_agent_verification(messages, category, on_gpu_ready)

        # Fallback
        gpu_response = await self.router.ollama.chat(messages, model="llama3:8b")
        gpu_text = (
            gpu_response.get("response", "")
            if isinstance(gpu_response, dict)
            else str(gpu_response)
        )
        await on_gpu_ready(gpu_text)
        return VerificationResult(
            gpu_response=gpu_text,
            cpu_response=None,
            has_contradiction=False,
            correction_text=None,
            category="unknown",
        )

    async def _parallel_cpu_verification(
        self,
        messages: List[Dict[str, str]],
        category: QueryCategory,
        on_gpu_ready: Callable[[str], Awaitable[None]],
        on_tts_complete: Optional[Callable[[], Awaitable[None]]],
    ) -> VerificationResult:
        """Run GPU and CPU in parallel, verify after TTS"""

        # Start BOTH queries simultaneously
        gpu_task = asyncio.create_task(
            self.router.ollama.chat(messages, model=category.gpu_model)
        )
        cpu_task = asyncio.create_task(
            self.router.lmstudio.chat(messages, model=category.cpu_model)
        )

        # Wait for GPU (fast) - this is what we speak
        gpu_response = await gpu_task
        gpu_text = (
            gpu_response.get("response", "")
            if isinstance(gpu_response, dict)
            else str(gpu_response)
        )

        # Trigger TTS immediately with GPU response
        await on_gpu_ready(gpu_text)

        # Wait for TTS to finish (if callback provided)
        if on_tts_complete:
            await on_tts_complete()

        # Now wait for CPU verification to complete
        cpu_response = await cpu_task

        # Extract the response text from the LM Studio response
        cpu_text = (
            cpu_response.get("choices", [{}])[0].get("message", {}).get("content", "")
        )

        # Compare the two responses
        has_contradiction, correction = self._check_contradiction(gpu_text, cpu_text)

        return VerificationResult(
            gpu_response=gpu_text,
            cpu_response=cpu_text,
            has_contradiction=has_contradiction,
            correction_text=correction,
            category=category.category,
        )

    async def _dual_agent_verification(
        self,
        messages: List[Dict[str, str]],
        category: QueryCategory,
        on_gpu_ready: Callable[[str], Awaitable[None]],
    ) -> VerificationResult:
        """Two coding agents generate, compare results"""

        # Both agents generate solutions
        agent1_task = asyncio.create_task(
            self.router.ollama.chat(messages, model=category.gpu_model)
        )
        agent2_task = asyncio.create_task(
            self.router.ollama.chat(
                messages, model=category.cpu_model or "deepseek-coder:6.7b"
            )
        )

        # Wait for both
        response1, response2 = await asyncio.gather(agent1_task, agent2_task)

        # Extract text responses
        text1 = (
            response1.get("response", "")
            if isinstance(response1, dict)
            else str(response1)
        )
        text2 = (
            response2.get("response", "")
            if isinstance(response2, dict)
            else str(response2)
        )

        # For coding, we want to compare and potentially synthesize
        comparison = compare_responses(text1, text2)

        # Use the first response but note if there are differences
        if comparison.get("consistency_score", 1.0) < 0.7:
            # Significant differences - mention both approaches
            combined = f"{text1}\n\n---\n\nAlternative approach:\n{text2}"
            await on_gpu_ready(combined)
            return VerificationResult(
                gpu_response=text1,
                cpu_response=text2,
                has_contradiction=True,
                correction_text="I generated two different approaches. Review both above.",
                category=category.category,
            )

        await on_gpu_ready(text1)
        return VerificationResult(
            gpu_response=text1,
            cpu_response=text2,
            has_contradiction=False,
            correction_text=None,
            category=category.category,
        )

    def _check_contradiction(
        self, gpu_response: str, cpu_response: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if GPU and CPU responses contradict each other.
        Uses existing response_comparison module.
        """
        # Use existing comparison module
        try:
            result = compare_responses(gpu_response, cpu_response)
        except Exception as e:
            logger.error(f"Response comparison failed: {e}")
            return False, None

        contradictions = result.get("contradictions", [])
        consistency = result.get("consistency_score", 1.0)

        if contradictions or consistency < 0.6:
            # Found contradiction - generate correction
            correction = f"Actually, I need to correct myself. {cpu_response}"
            return True, correction

        return False, None
