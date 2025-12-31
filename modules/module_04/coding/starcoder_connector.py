"""
StarCoder Connector for ARCHER SWARM 2.0

Connector for the StarCoder code generation model.
Provides advanced code generation, completion, and analysis capabilities.
"""

import logging
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class StarCoderConnector:
    """
    Connector for StarCoder model.
    
    StarCoder is a large language model for code generation trained on
    multiple programming languages with GitHub data.
    """
    
    def __init__(self):
        """Initialize the StarCoder connector."""
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        self.model_path = os.getenv("STARCODER_MODEL_PATH", "bigcode/starcoderbase")
        
        # Try to load the model
        self._load_model()

    def _load_model(self):
        """Load the StarCoder model and tokenizer."""
        try:
            # Check if transformers is available
            import transformers
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
            logger.info(f"Loading StarCoder model from: {self.model_path}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                trust_remote_code=True
            )
            
            self.model_loaded = True
            logger.info("✓ StarCoder model loaded successfully")
            
        except ImportError:
            logger.error("Transformers library not available. Install with: pip install transformers")
            self.model_loaded = False
            
        except Exception as e:
            logger.error(f"Failed to load StarCoder model: {e}")
            self.model_loaded = False

    def is_available(self) -> bool:
        """Check if the StarCoder connector is available."""
        return self.model_loaded and self.model is not None and self.tokenizer is not None

    def generate_code(
        self,
        prompt: str,
        language: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate code using StarCoder.
        
        Args:
            prompt: Description of the code to generate
            language: Target programming language
            context: Additional context
            
        Returns:
            Dictionary with generated code and metadata
        """
        if not self.is_available():
            raise RuntimeError("StarCoder model not available")
        
        try:
            import torch
            from transformers import pipeline
            
            # Create code generation pipeline
            code_generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1  # Use CPU
            )
            
            # Build prompt with language specification if provided
            full_prompt = prompt
            if language:
                full_prompt = f"# Language: {language}\n# Task: {prompt}\n"
            
            # Generate code
            results = code_generator(
                full_prompt,
                max_length=512,
                num_return_sequences=1,
                temperature=0.3,
                top_p=0.95
            )
            
            # Process results
            if isinstance(results, list) and len(results) > 0:
                generated_code = results[0]["generated_text"]
                
                # Clean up the generated code
                generated_code = self._clean_generated_code(generated_code, full_prompt)
                
                return {
                    "generated_code": generated_code,
                    "language": language or "unknown",
                    "generation_method": "starcoder",
                    "model_version": self.model_path,
                    "confidence": 0.8,
                    "raw_results": results
                }
            else:
                return {
                    "generated_code": "",
                    "language": language or "unknown",
                    "generation_method": "starcoder",
                    "model_version": self.model_path,
                    "confidence": 0.2,
                    "message": "No code generated"
                }
                
        except Exception as e:
            logger.error(f"StarCoder code generation failed: {e}")
            raise

    def _clean_generated_code(self, generated_text: str, prompt: str) -> str:
        """Clean up generated code by removing prompt and fixing formatting."""
        # Remove the prompt from the beginning
        if generated_text.startswith(prompt):
            generated_text = generated_text[len(prompt):].strip()
        
        # Remove common artifacts
        generated_text = generated_text.replace("<|endoftext|>", "")
        generated_text = generated_text.strip()
        
        return generated_text

    def analyze_code(
        self,
        code: str,
        language: Optional[str] = None,
        analysis_type: str = "quality"
    ) -> Dict[str, Any]:
        """
        Analyze code using StarCoder.
        
        Args:
            code: Code to analyze
            language: Programming language
            analysis_type: Type of analysis
            
        Returns:
            Dictionary with code analysis results
        """
        if not self.is_available():
            raise RuntimeError("StarCoder model not available")
        
        try:
            # Build analysis prompt
            analysis_prompt = self._build_analysis_prompt(code, language, analysis_type)
            
            # Use code generation to get analysis
            analysis_result = self.generate_code(analysis_prompt)
            
            return {
                "analysis_type": analysis_type,
                "language": language or "unknown",
                "analysis_result": analysis_result["generated_code"],
                "analysis_method": "starcoder",
                "model_version": self.model_path,
                "confidence": 0.7
            }
            
        except Exception as e:
            logger.error(f"StarCoder code analysis failed: {e}")
            raise

    def _build_analysis_prompt(self, code: str, language: Optional[str], analysis_type: str) -> str:
        """Build prompt for code analysis."""
        lang_str = f"{language} " if language else ""
        
        prompts = {
            "quality": f"Analyze the quality of this {lang_str}code:\n\n{code}\n\nProvide a detailed analysis including:",
            "bugs": f"Find potential bugs in this {lang_str}code:\n\n{code}\n\nList any issues found:",
            "optimization": f"Suggest optimizations for this {lang_str}code:\n\n{code}\n\nProvide optimization recommendations:",
            "security": f"Analyze security issues in this {lang_str}code:\n\n{code}\n\nIdentify security vulnerabilities:"
        }
        
        return prompts.get(analysis_type, prompts["quality"])

    def explain_code(
        self,
        code: str,
        language: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Explain code using StarCoder.
        
        Args:
            code: Code to explain
            language: Programming language
            context: Additional context
            
        Returns:
            Dictionary with code explanation
        """
        if not self.is_available():
            raise RuntimeError("StarCoder model not available")
        
        try:
            # Build explanation prompt
            lang_str = f"{language} " if language else ""
            explanation_prompt = f"Explain what this {lang_str}code does:\n\n{code}\n\nProvide a clear, detailed explanation:"
            
            # Use code generation to get explanation
            explanation_result = self.generate_code(explanation_prompt)
            
            return {
                "explanation": explanation_result["generated_code"],
                "language": language or "unknown",
                "explanation_method": "starcoder",
                "model_version": self.model_path,
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"StarCoder code explanation failed: {e}")
            raise

    def process_request(self, prompt: str, context: Optional[Dict] = None, **kwargs) -> Any:
        """
        Process a general request using StarCoder.
        
        Args:
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
            
        Returns:
            Model response
        """
        # Determine request type from context or kwargs
        request_type = kwargs.get("request_type", "code_generation")
        language = kwargs.get("language")
        analysis_type = kwargs.get("analysis_type", "quality")
        
        if request_type == "code_generation":
            return self.generate_code(prompt, language=language, context=context)
        elif request_type == "code_analysis":
            return self.analyze_code(prompt, language=language, analysis_type=analysis_type)
        elif request_type == "code_explanation":
            return self.explain_code(prompt, language=language, context=context)
        else:
            # Default to code generation
            return self.generate_code(prompt, language=language, context=context)

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.is_available():
            return {"status": "not_available"}
        
        return {
            "status": "available",
            "model_path": self.model_path,
            "model_type": "starcoder",
            "is_local": True,
            "requires_auth": False,
            "capabilities": ["code_generation", "code_analysis", "code_explanation"],
            "supported_languages": [
                "python", "javascript", "java", "cpp", "csharp",
                "go", "rust", "php", "ruby", "swift", "kotlin"
            ]
        }