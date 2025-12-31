"""
Reasoning Tools for ARCHER SWARM 2.0

Provides specialized reasoning, analysis, and problem-solving capabilities.
"""

import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class ReasoningType(Enum):
    """Enumeration of reasoning types."""
    LOGICAL = "logical"
    MATHEMATICAL = "mathematical"
    SCIENTIFIC = "scientific"
    ETHICAL = "ethical"
    STRATEGIC = "strategic"
    CREATIVE = "creative"
    ANALYTICAL = "analytical"
    CRITICAL = "critical"


class ReasoningTools:
    """
    Reasoning Tools for ARCHER SWARM.
    
    Provides specialized capabilities for:
    - Logical reasoning and deduction
    - Mathematical problem solving
    - Scientific analysis
    - Ethical reasoning
    - Strategic planning
    - Creative problem solving
    - Multi-step reasoning chains
    """
    
    def __init__(self, connector=None):
        """Initialize the Reasoning Tools."""
        self.connector = connector
        self.reasoning_history = []
        self.supported_reasoning_types = [reasoning.value for reasoning in ReasoningType]
        
        logger.info("Reasoning Tools initialized")
        logger.info(f"Supported reasoning types: {', '.join(self.supported_reasoning_types)}")

    def perform_reasoning(
        self,
        problem: str,
        reasoning_type: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Perform reasoning on a given problem.
        
        Args:
            problem: Problem or question to reason about
            reasoning_type: Type of reasoning to apply
            context: Additional context
            
        Returns:
            Dictionary with reasoning results
        """
        if not self.connector:
            logger.warning("No reasoning connector available")
            return self._basic_reasoning(problem, reasoning_type, context)
        
        try:
            # Use the specialized model for reasoning
            result = self.connector.perform_reasoning(problem, reasoning_type=reasoning_type, context=context)
            
            # Store in history
            self._store_reasoning_history(problem, result, reasoning_type)
            
            return {
                **result,
                "reasoning_method": "specialized_model",
                "reasoning_type": reasoning_type or "general"
            }
            
        except Exception as e:
            logger.error(f"Specialized reasoning failed: {e}")
            return self._basic_reasoning(problem, reasoning_type, context)

    def _basic_reasoning(
        self,
        problem: str,
        reasoning_type: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Basic reasoning fallback when specialized models are unavailable.
        
        Args:
            problem: Problem to reason about
            reasoning_type: Type of reasoning
            context: Additional context
            
        Returns:
            Dictionary with basic reasoning results
        """
        # Simple pattern-based reasoning
        reasoning_type = reasoning_type or "general"
        problem_lower = problem.lower()
        
        # Basic reasoning responses
        responses = {
            "logical": {
                "pattern": ["if", "then", "therefore", "implies"],
                "response": "This appears to be a logical reasoning problem. Let me break it down step by step..."
            },
            "mathematical": {
                "pattern": ["calculate", "solve", "equation", "math"],
                "response": "This is a mathematical problem. The solution involves..."
            },
            "scientific": {
                "pattern": ["science", "physics", "chemistry", "biology"],
                "response": "This scientific problem can be approached by..."
            },
            "ethical": {
                "pattern": ["ethics", "moral", "right", "wrong"],
                "response": "This ethical dilemma requires considering multiple perspectives..."
            },
            "strategic": {
                "pattern": ["strategy", "plan", "approach", "tactics"],
                "response": "A strategic approach to this problem would involve..."
            },
            "creative": {
                "pattern": ["creative", "innovative", "new", "original"],
                "response": "Creative problem solving for this issue might include..."
            },
            "general": {
                "pattern": [],
                "response": "Let me analyze this problem systematically..."
            }
        }
        
        # Try to detect reasoning type from problem
        detected_type = reasoning_type
        if reasoning_type == "general":
            for r_type, config in responses.items():
                if any(pattern in problem_lower for pattern in config["pattern"]):
                    detected_type = r_type
                    break
        
        # Get appropriate response
        response_config = responses.get(detected_type, responses["general"])
        
        # Generate a basic reasoning chain
        reasoning_steps = [
            f"Step 1: Understand the problem - {problem}",
            f"Step 2: Identify reasoning type - {detected_type}",
            "Step 3: Analyze key components and relationships",
            "Step 4: Consider possible solutions or approaches",
            "Step 5: Evaluate options and select the most appropriate"
        ]
        
        return {
            "problem": problem,
            "reasoning_type": detected_type,
            "reasoning_steps": reasoning_steps,
            "initial_analysis": response_config["response"],
            "reasoning_method": "basic_pattern",
            "confidence": 0.4,
            "recommendation": "For complex reasoning tasks, specialized models would provide more accurate and detailed analysis."
        }

    def _store_reasoning_history(self, problem: str, result: Dict[str, Any], reasoning_type: Optional[str]):
        """Store reasoning analysis in history."""
        import time
        from datetime import datetime
        
        history_record = {
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "problem": problem,
            "reasoning_type": reasoning_type or "general",
            "result": result,
            "success": result.get("reasoning_method") != "basic_pattern"
        }
        
        self.reasoning_history.append(history_record)
        
        # Keep last 30 entries
        if len(self.reasoning_history) > 30:
            self.reasoning_history.pop(0)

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
            analysis_type: Type of analysis (swot, pestel, root_cause, etc.)
            context: Additional context
            
        Returns:
            Dictionary with problem analysis results
        """
        if not self.connector:
            return self._basic_problem_analysis(problem, analysis_type)
        
        try:
            result = self.connector.analyze_problem(problem, analysis_type=analysis_type, context=context)
            return {
                **result,
                "analysis_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized problem analysis failed: {e}")
            return self._basic_problem_analysis(problem, analysis_type)

    def _basic_problem_analysis(self, problem: str, analysis_type: str = "swot") -> Dict[str, Any]:
        """
        Basic problem analysis fallback.
        
        Args:
            problem: Problem to analyze
            analysis_type: Type of analysis
            
        Returns:
            Dictionary with basic problem analysis
        """
        analysis_methods = {
            "swot": {
                "description": "Strengths, Weaknesses, Opportunities, Threats analysis",
                "template": {
                    "strengths": ["Potential strength 1", "Potential strength 2"],
                    "weaknesses": ["Potential weakness 1", "Potential weakness 2"],
                    "opportunities": ["Potential opportunity 1", "Potential opportunity 2"],
                    "threats": ["Potential threat 1", "Potential threat 2"]
                }
            },
            "pestel": {
                "description": "Political, Economic, Social, Technological, Environmental, Legal analysis",
                "template": {
                    "political": ["Relevant political factors"],
                    "economic": ["Relevant economic factors"],
                    "social": ["Relevant social factors"],
                    "technological": ["Relevant technological factors"],
                    "environmental": ["Relevant environmental factors"],
                    "legal": ["Relevant legal factors"]
                }
            },
            "root_cause": {
                "description": "Root cause analysis using 5 Whys method",
                "template": {
                    "why1": "Why does this problem occur?",
                    "why2": "Why does that happen?",
                    "why3": "Why does that happen?",
                    "why4": "Why does that happen?",
                    "why5": "Why does that happen? (Root cause)"
                }
            }
        }
        
        method_info = analysis_methods.get(analysis_type, analysis_methods["swot"])
        
        return {
            "problem": problem,
            "analysis_type": analysis_type,
            "analysis_description": method_info["description"],
            "analysis_template": method_info["template"],
            "analysis_method": "basic_template",
            "confidence": 0.3,
            "recommendation": "Specialized reasoning models would provide more comprehensive and tailored analysis."
        }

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
            max_steps: Maximum number of reasoning steps
            context: Additional context
            
        Returns:
            Dictionary with reasoning chain
        """
        if not self.connector:
            return self._basic_reasoning_chain(problem, max_steps)
        
        try:
            result = self.connector.generate_reasoning_chain(problem, max_steps=max_steps, context=context)
            return {
                **result,
                "chain_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized reasoning chain generation failed: {e}")
            return self._basic_reasoning_chain(problem, max_steps)

    def _basic_reasoning_chain(self, problem: str, max_steps: int = 5) -> Dict[str, Any]:
        """
        Basic reasoning chain fallback.
        
        Args:
            problem: Problem to reason about
            max_steps: Maximum number of steps
            
        Returns:
            Dictionary with basic reasoning chain
        """
        # Generate a generic reasoning chain
        reasoning_chain = []
        
        for i in range(1, max_steps + 1):
            if i == 1:
                step = f"Step {i}: Clearly define the problem - {problem}"
            elif i == 2:
                step = f"Step {i}: Identify key variables and constraints"
            elif i == 3:
                step = f"Step {i}: Explore potential solutions or approaches"
            elif i == 4:
                step = f"Step {i}: Evaluate each option based on criteria"
            else:
                step = f"Step {i}: Select the optimal solution and plan implementation"
            
            reasoning_chain.append(step)
        
        return {
            "problem": problem,
            "reasoning_chain": reasoning_chain,
            "max_steps": max_steps,
            "chain_method": "basic_template",
            "confidence": 0.3,
            "recommendation": "Specialized models would generate more specific and insightful reasoning chains."
        }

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
        if not self.connector:
            return self._basic_math_solution(problem)
        
        try:
            result = self.connector.solve_math_problem(problem, context=context)
            return {
                **result,
                "solution_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized math problem solving failed: {e}")
            return self._basic_math_solution(problem)

    def _basic_math_solution(self, problem: str) -> Dict[str, Any]:
        """
        Basic math problem solving fallback.
        
        Args:
            problem: Math problem to solve
            
        Returns:
            Dictionary with basic math solution
        """
        # Very simple math problem detection
        problem_lower = problem.lower()
        
        if "+" in problem or "add" in problem_lower or "sum" in problem_lower:
            solution_type = "addition"
            solution_desc = "This appears to be an addition problem. The solution involves adding the given numbers."
        elif "-" in problem or "subtract" in problem_lower or "difference" in problem_lower:
            solution_type = "subtraction"
            solution_desc = "This appears to be a subtraction problem. The solution involves subtracting the given numbers."
        elif "*" in problem or "multiply" in problem_lower or "product" in problem_lower:
            solution_type = "multiplication"
            solution_desc = "This appears to be a multiplication problem. The solution involves multiplying the given numbers."
        elif "/" in problem or "divide" in problem_lower or "quotient" in problem_lower:
            solution_type = "division"
            solution_desc = "This appears to be a division problem. The solution involves dividing the given numbers."
        else:
            solution_type = "unknown"
            solution_desc = "This appears to be a mathematical problem that would benefit from specialized solving capabilities."
        
        return {
            "problem": problem,
            "solution_type": solution_type,
            "solution_description": solution_desc,
            "solution_method": "basic_pattern",
            "confidence": 0.2,
            "recommendation": "For accurate mathematical solutions, specialized math-solving models are recommended."
        }

    def get_supported_reasoning_types(self) -> List[str]:
        """Get list of supported reasoning types."""
        return self.supported_reasoning_types

    def add_custom_reasoning_type(self, reasoning_type: str) -> bool:
        """Add support for a custom reasoning type."""
        if reasoning_type not in self.supported_reasoning_types:
            self.supported_reasoning_types.append(reasoning_type)
            logger.info(f"Added support for reasoning type: {reasoning_type}")
            return True
        return False

    def get_reasoning_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent reasoning history."""
        return self.reasoning_history[-limit:] if self.reasoning_history else []

    def get_tool_info(self) -> Dict[str, Any]:
        """Get information about the reasoning tools."""
        return {
            "status": "available" if self.connector else "basic_mode",
            "supported_reasoning_types": self.supported_reasoning_types,
            "reasoning_history_count": len(self.reasoning_history),
            "capabilities": [
                "logical_reasoning",
                "mathematical_reasoning",
                "scientific_reasoning",
                "ethical_reasoning",
                "strategic_reasoning",
                "creative_reasoning",
                "problem_analysis",
                "reasoning_chains",
                "math_problem_solving"
            ],
            "connector_available": self.connector is not None and hasattr(self.connector, 'is_available') and self.connector.is_available()
        }