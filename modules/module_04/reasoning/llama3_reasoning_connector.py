"""
Llama 3 Reasoning Connector for ARCHER SWARM 2.0

Connector for the Llama 3 model optimized for reasoning tasks.
Provides advanced reasoning, analysis, and problem-solving capabilities.
"""

import logging
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class Llama3ReasoningConnector:
    """
    Connector for Llama 3 model optimized for reasoning.
    
    Llama 3 is a large language model capable of complex reasoning,
    multi-step problem solving, and advanced analysis tasks.
    """
    
    def __init__(self):
        """Initialize the Llama 3 reasoning connector."""
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        self.model_path = os.getenv("LLAMA3_MODEL_PATH", "meta-llama/Meta-Llama-3-8B-Instruct")
        
        # Try to load the model
        self._load_model()

    def _load_model(self):
        """Load the Llama 3 model and tokenizer."""
        try:
            # Check if transformers is available
            import transformers
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
            logger.info(f"Loading Llama 3 model from: {self.model_path}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                trust_remote_code=True
            )
            
            self.model_loaded = True
            logger.info("✓ Llama 3 model loaded successfully")
            
        except ImportError:
            logger.error("Transformers library not available. Install with: pip install transformers")
            self.model_loaded = False
            
        except Exception as e:
            logger.error(f"Failed to load Llama 3 model: {e}")
            self.model_loaded = False

    def is_available(self) -> bool:
        """Check if the Llama 3 connector is available."""
        return self.model_loaded and self.model is not None and self.tokenizer is not None

    def perform_reasoning(
        self,
        problem: str,
        reasoning_type: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Perform reasoning using Llama 3.
        
        Args:
            problem: Problem to reason about
            reasoning_type: Type of reasoning to apply
            context: Additional context
            
        Returns:
            Dictionary with reasoning results
        """
        if not self.is_available():
            raise RuntimeError("Llama 3 model not available")
        
        try:
            import torch
            from transformers import pipeline
            
            # Create reasoning pipeline
            reasoning_pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1  # Use CPU
            )
            
            # Build reasoning prompt
            reasoning_prompt = self._build_reasoning_prompt(problem, reasoning_type, context)
            
            logger.info(f"Performing reasoning: {reasoning_type or 'general'}")
            
            # Generate reasoning
            results = reasoning_pipeline(
                reasoning_prompt,
                max_length=1024,
                num_return_sequences=1,
                temperature=0.3,
                top_p=0.9
            )
            
            # Process results
            if isinstance(results, list) and len(results) > 0:
                reasoning_result = results[0]["generated_text"]
                
                # Clean up the result
                reasoning_result = self._clean_reasoning_result(reasoning_result, reasoning_prompt)
                
                return {
                    "problem": problem,
                    "reasoning_type": reasoning_type or "general",
                    "reasoning_result": reasoning_result,
                    "reasoning_method": "llama3",
                    "model_version": self.model_path,
                    "confidence": 0.8,
                    "raw_results": results
                }
            else:
                return {
                    "problem": problem,
                    "reasoning_type": reasoning_type or "general",
                    "reasoning_result": "",
                    "reasoning_method": "llama3",
                    "model_version": self.model_path,
                    "confidence": 0.2,
                    "message": "No reasoning result generated"
                }
                
        except Exception as e:
            logger.error(f"Llama 3 reasoning failed: {e}")
            raise

    def _build_reasoning_prompt(self, problem: str, reasoning_type: Optional[str], context: Optional[Dict]) -> str:
        """Build a reasoning prompt based on type and context."""
        reasoning_type = reasoning_type or "general"
        
        # Base prompt template
        base_prompt = "You are an advanced reasoning assistant. Please analyze the following problem and provide a detailed, step-by-step reasoning process."
        
        # Add reasoning type specification
        reasoning_descriptions = {
            "logical": "Apply formal logic and deductive reasoning.",
            "mathematical": "Use mathematical principles and quantitative analysis.",
            "scientific": "Apply scientific methods and empirical reasoning.",
            "ethical": "Consider ethical frameworks and moral principles.",
            "strategic": "Develop strategic approaches and long-term planning.",
            "creative": "Use creative thinking and innovative problem solving.",
            "general": "Apply general reasoning and analytical thinking."
        }
        
        reasoning_desc = reasoning_descriptions.get(reasoning_type, reasoning_descriptions["general"])
        
        # Add context if provided
        context_str = ""
        if context:
            context_str = f"\n\nAdditional context: {context}"
        
        # Build full prompt
        full_prompt = f"""{base_prompt}

Reasoning type: {reasoning_type} - {reasoning_desc}

Problem to analyze: {problem}{context_str}

Please provide your reasoning process step by step:"""
        
        return full_prompt

    def _clean_reasoning_result(self, result: str, prompt: str) -> str:
        """Clean up the reasoning result."""
        # Remove the prompt from the beginning
        if result.startswith(prompt):
            result = result[len(prompt):].strip()
        
        # Remove common artifacts
        result = result.replace("<|endoftext|>", "")
        result = result.replace("<s>", "")
        result = result.replace("</s>", "")
        
        return result.strip()

    def analyze_problem(
        self,
        problem: str,
        analysis_type: str = "swot",
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Analyze a problem using structured analysis methods.
        
        Args:
            problem: Problem to analyze
            analysis_type: Type of analysis
            context: Additional context
            
        Returns:
            Dictionary with problem analysis results
        """
        if not self.is_available():
            raise RuntimeError("Llama 3 model not available")
        
        try:
            # Build analysis prompt
            analysis_prompt = self._build_analysis_prompt(problem, analysis_type, context)
            
            # Use reasoning pipeline for analysis
            analysis_result = self.perform_reasoning(analysis_prompt, reasoning_type="analytical")
            
            return {
                "problem": problem,
                "analysis_type": analysis_type,
                "analysis_result": analysis_result["reasoning_result"],
                "analysis_method": "llama3",
                "model_version": self.model_path,
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"Llama 3 problem analysis failed: {e}")
            raise

    def _build_analysis_prompt(self, problem: str, analysis_type: str, context: Optional[Dict]) -> str:
        """Build a problem analysis prompt."""
        analysis_descriptions = {
            "swot": "Strengths, Weaknesses, Opportunities, Threats analysis",
            "pestel": "Political, Economic, Social, Technological, Environmental, Legal analysis",
            "root_cause": "Root cause analysis using the 5 Whys method",
            "cost_benefit": "Cost-benefit analysis",
            "risk": "Risk assessment and mitigation analysis"
        }
        
        analysis_desc = analysis_descriptions.get(analysis_type, analysis_descriptions["swot"])
        
        context_str = f"\n\nContext: {context}" if context else ""
        
        return f"""Perform a {analysis_type} ({analysis_desc}) on the following problem:

Problem: {problem}{context_str}

Please provide a comprehensive analysis using the {analysis_type} framework:"""

    def generate_reasoning_chain(
        self,
        problem: str,
        max_steps: int = 5,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate a step-by-step reasoning chain.
        
        Args:
            problem: Problem to reason about
            max_steps: Maximum number of steps
            context: Additional context
            
        Returns:
            Dictionary with reasoning chain
        """
        if not self.is_available():
            raise RuntimeError("Llama 3 model not available")
        
        try:
            # Build reasoning chain prompt
            chain_prompt = self._build_reasoning_chain_prompt(problem, max_steps, context)
            
            # Use reasoning pipeline for chain generation
            chain_result = self.perform_reasoning(chain_prompt, reasoning_type="logical")
            
            return {
                "problem": problem,
                "reasoning_chain": chain_result["reasoning_result"],
                "max_steps": max_steps,
                "chain_method": "llama3",
                "model_version": self.model_path,
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"Llama 3 reasoning chain generation failed: {e}")
            raise

    def _build_reasoning_chain_prompt(self, problem: str, max_steps: int, context: Optional[Dict]) -> str:
        """Build a reasoning chain prompt."""
        context_str = f"\n\nContext: {context}" if context else ""
        
        return f"""Create a detailed, step-by-step reasoning chain (maximum {max_steps} steps) to solve the following problem:

Problem: {problem}{context_str}

Please provide each step with clear logic and justification. Start each step with 'Step X:' where X is the step number."""

    def solve_math_problem(
        self,
        problem: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Solve a mathematical problem.
        
        Args:
            problem: Mathematical problem to solve
            context: Additional context
            
        Returns:
            Dictionary with math problem solution
        """
        if not self.is_available():
            raise RuntimeError("Llama 3 model not available")
        
        try:
            # Build math problem prompt
            math_prompt = self._build_math_prompt(problem, context)
            
            # Use reasoning pipeline for math solving
            math_result = self.perform_reasoning(math_prompt, reasoning_type="mathematical")
            
            return {
                "problem": problem,
                "solution": math_result["reasoning_result"],
                "solution_method": "llama3",
                "model_version": self.model_path,
                "confidence": 0.7
            }
            
        except Exception as e:
            logger.error(f"Llama 3 math problem solving failed: {e}")
            raise

    def _build_math_prompt(self, problem: str, context: Optional[Dict]) -> str:
        """Build a math problem solving prompt."""
        context_str = f"\n\nContext: {context}" if context else ""
        
        return f"""Solve the following mathematical problem step by step:

Problem: {problem}{context_str}

Please show all work, explain each step, and provide the final answer. Use proper mathematical notation and formatting."""

    def process_request(self, prompt: str, context: Optional[Dict] = None, **kwargs) -> Any:
        """
        Process a general request using Llama 3.
        
        Args:
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
            
        Returns:
            Model response
        """
        # Determine request type from context or kwargs
        request_type = kwargs.get("request_type", "reasoning")
        reasoning_type = kwargs.get("reasoning_type")
        analysis_type = kwargs.get("analysis_type", "swot")
        max_steps = kwargs.get("max_steps", 5)
        
        if request_type == "reasoning":
            return self.perform_reasoning(prompt, reasoning_type=reasoning_type, context=context)
        elif request_type == "problem_analysis":
            return self.analyze_problem(prompt, analysis_type=analysis_type, context=context)
        elif request_type == "reasoning_chain":
            return self.generate_reasoning_chain(prompt, max_steps=max_steps, context=context)
        elif request_type == "math_problem":
            return self.solve_math_problem(prompt, context=context)
        else:
            # Default to general reasoning
            return self.perform_reasoning(prompt, reasoning_type=reasoning_type, context=context)

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.is_available():
            return {"status": "not_available"}
        
        return {
            "status": "available",
            "model_path": self.model_path,
            "model_type": "llama3",
            "is_local": True,
            "requires_auth": False,
            "capabilities": [
                "logical_reasoning",
                "mathematical_reasoning",
                "scientific_reasoning",
                "ethical_reasoning",
                "strategic_reasoning",
                "creative_reasoning",
                "problem_analysis",
                "reasoning_chains",
                "math_problem_solving",
                "multi_step_reasoning",
                "complex_analysis"
            ],
            "reasoning_types": [
                "logical", "mathematical", "scientific", "ethical",
                "strategic", "creative", "analytical", "critical"
            ],
            "analysis_types": [
                "swot", "pestel", "root_cause", "cost_benefit", "risk"
            ]
        }