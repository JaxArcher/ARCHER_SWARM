"""
Coding Tools for ARCHER SWARM 2.0

Provides specialized coding assistance, code generation, and programming support.
"""

import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class ProgrammingLanguage(Enum):
    """Enumeration of supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CPP = "cpp"
    CSHARP = "csharp"
    GO = "go"
    RUST = "rust"
    PHP = "php"
    RUBY = "ruby"
    SWIFT = "swift"
    KOTLIN = "kotlin"
    HTML = "html"
    CSS = "css"
    SQL = "sql"


class CodingTools:
    """
    Coding Tools for ARCHER SWARM.
    
    Provides specialized capabilities for:
    - Code generation and completion
    - Code analysis and optimization
    - Debugging assistance
    - Documentation generation
    - Programming language support
    """
    
    def __init__(self, connector=None):
        """Initialize the Coding Tools."""
        self.connector = connector
        self.code_history = []
        self.supported_languages = [lang.value for lang in ProgrammingLanguage]
        
        logger.info("Coding Tools initialized")
        logger.info(f"Supported languages: {', '.join(self.supported_languages)}")

    def generate_code(
        self,
        prompt: str,
        language: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate code based on a programming prompt.
        
        Args:
            prompt: Description of the code to generate
            language: Target programming language
            context: Additional context (existing code, requirements, etc.)
            
        Returns:
            Dictionary with generated code and metadata
        """
        if not self.connector:
            logger.warning("No coding connector available")
            return self._basic_code_generation(prompt, language, context)
        
        try:
            # Use the specialized model for code generation
            result = self.connector.generate_code(prompt, language=language, context=context)
            
            # Store in history
            self._store_code_history(prompt, result, language)
            
            return {
                **result,
                "generation_method": "specialized_model",
                "language": language or "unknown"
            }
            
        except Exception as e:
            logger.error(f"Specialized code generation failed: {e}")
            return self._basic_code_generation(prompt, language, context)

    def _basic_code_generation(
        self,
        prompt: str,
        language: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Basic code generation fallback when specialized models are unavailable.
        
        Args:
            prompt: Description of the code to generate
            language: Target programming language
            context: Additional context
            
        Returns:
            Dictionary with basic code generation
        """
        # Simple template-based code generation
        templates = {
            "python": {
                "function": "def {name}({params}):\n    \"\"\"{description}\"\"\"\n    {body}\n    return {result}",
                "class": "class {name}:\n    \"\"\"{description}\"\"\"\n    def __init__(self, {params}):\n        {body}",
                "script": "#!/usr/bin/env python3\n\"\"\"{description}\"\"\"\n{imports}\n\ndef main():\n    {body}\n\nif __name__ == "__main__":\n    main()"
            },
            "javascript": {
                "function": "function {name}({params}) {\n    // {description}\n    {body}\n    return {result};\n}",
                "class": "class {name} {\n    // {description}\n    constructor({params}) {\n        {body}\n    }\n}"
            },
            # Add more languages and templates as needed
        }
        
        language = language or "python"
        template_type = "function"  # Default to function
        
        # Try to determine what type of code is needed
        prompt_lower = prompt.lower()
        if "class" in prompt_lower:
            template_type = "class"
        elif "script" in prompt_lower or "program" in prompt_lower:
            template_type = "script"
        
        # Get template
        template = templates.get(language, {}).get(template_type, templates["python"][template_type])
        
        # Extract parameters from prompt (simple implementation)
        name = "my_function"
        params = ""
        description = prompt
        body = "# TODO: Implement functionality\n    pass"
        result = "None"
        imports = ""
        
        # Try to extract function/class name
        if "called" in prompt_lower:
            name_part = prompt_lower.split("called")[-1].strip()
            name = name_part.split()[0] if name_part else "my_function"
        
        # Generate code
        generated_code = template.format(
            name=name,
            params=params,
            description=description,
            body=body,
            result=result,
            imports=imports
        )
        
        return {
            "generated_code": generated_code,
            "language": language,
            "template_type": template_type,
            "generation_method": "basic_template",
            "confidence": 0.3,
            "message": "Basic code template generated - may need significant modification"
        }

    def _store_code_history(self, prompt: str, result: Dict[str, Any], language: Optional[str]):
        """Store code generation in history."""
        import time
        from datetime import datetime
        
        history_record = {
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "prompt": prompt,
            "language": language or "unknown",
            "result": result,
            "success": result.get("generation_method") != "basic_template"
        }
        
        self.code_history.append(history_record)
        
        # Keep last 50 entries
        if len(self.code_history) > 50:
            self.code_history.pop(0)

    def analyze_code(
        self,
        code: str,
        language: Optional[str] = None,
        analysis_type: str = "quality"
    ) -> Dict[str, Any]:
        """
        Analyze existing code for quality, bugs, or optimization opportunities.
        
        Args:
            code: Code to analyze
            language: Programming language
            analysis_type: Type of analysis (quality, bugs, optimization, security)
            
        Returns:
            Dictionary with code analysis results
        """
        if not self.connector:
            return self._basic_code_analysis(code, language, analysis_type)
        
        try:
            result = self.connector.analyze_code(code, language=language, analysis_type=analysis_type)
            return {
                **result,
                "analysis_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized code analysis failed: {e}")
            return self._basic_code_analysis(code, language, analysis_type)

    def _basic_code_analysis(
        self,
        code: str,
        language: Optional[str] = None,
        analysis_type: str = "quality"
    ) -> Dict[str, Any]:
        """
        Basic code analysis fallback.
        
        Args:
            code: Code to analyze
            language: Programming language
            analysis_type: Type of analysis
            
        Returns:
            Dictionary with basic code analysis
        """
        # Simple static analysis
        analysis = {
            "line_count": len(code.split('\n')),
            "char_count": len(code),
            "function_count": code.count('def ') if language == "python" else code.count('function '),
            "comment_count": code.count('#') if language == "python" else code.count('//'),
            "issues": []
        }
        
        # Basic quality checks
        if analysis_type == "quality":
            if analysis["line_count"] > 100:
                analysis["issues"].append("Function/class is too long (>100 lines)")
            
            if analysis["comment_count"] / max(analysis["line_count"], 1) < 0.1:
                analysis["issues"].append("Low comment-to-code ratio (<10%)")
            
            # Check for common anti-patterns
            if "TODO" in code or "FIXME" in code:
                analysis["issues"].append("Contains TODO/FIXME comments")
        
        elif analysis_type == "security":
            # Basic security checks
            if "password" in code.lower() and "hardcoded" not in code.lower():
                analysis["issues"].append("Potential hardcoded password")
            
            if "eval(" in code:
                analysis["issues"].append("Use of eval() - potential security risk")
        
        return {
            "analysis_type": analysis_type,
            "language": language or "unknown",
            "metrics": analysis,
            "analysis_method": "basic_static",
            "confidence": 0.4,
            "recommendations": [
                "This is a basic analysis - consider using specialized tools for comprehensive review",
                "For production code, use dedicated static analysis tools like SonarQube, Pylint, or ESLint"
            ]
        }

    def explain_code(
        self,
        code: str,
        language: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Explain what the code does in natural language.
        
        Args:
            code: Code to explain
            language: Programming language
            context: Additional context
            
        Returns:
            Dictionary with code explanation
        """
        if not self.connector:
            return self._basic_code_explanation(code, language)
        
        try:
            result = self.connector.explain_code(code, language=language, context=context)
            return {
                **result,
                "explanation_method": "specialized_model"
            }
        except Exception as e:
            logger.error(f"Specialized code explanation failed: {e}")
            return self._basic_code_explanation(code, language)

    def _basic_code_explanation(self, code: str, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Basic code explanation fallback.
        
        Args:
            code: Code to explain
            language: Programming language
            
        Returns:
            Dictionary with basic code explanation
        """
        # Simple pattern-based explanation
        language = language or "python"
        
        # Try to identify code structure
        explanation = "This code appears to be a "
        
        if language == "python":
            if "def " in code:
                explanation += "Python function that "
            elif "class " in code:
                explanation += "Python class that "
            elif "import " in code and "def " not in code:
                explanation += "Python script with imports that "
            else:
                explanation += "Python code snippet that "
        elif language == "javascript":
            if "function " in code:
                explanation += "JavaScript function that "
            elif "class " in code:
                explanation += "JavaScript class that "
            else:
                explanation += "JavaScript code that "
        else:
            explanation += f"{language} code that "
        
        # Add some basic analysis
        lines = code.split('\n')
        if len(lines) > 10:
            explanation += f"contains {len(lines)} lines of code and "
        
        # Count common operations
        operation_count = {
            "loops": code.count("for ") + code.count("while "),
            "conditionals": code.count("if ") + code.count("else"),
            "functions": code.count("def ") if language == "python" else code.count("function ")
        }
        
        operations = []
        if operation_count["loops"] > 0:
            operations.append(f"{operation_count['loops']} loop(s)")
        if operation_count["conditionals"] > 0:
            operations.append(f"{operation_count['conditionals']} conditional(s)")
        if operation_count["functions"] > 1:
            operations.append(f"{operation_count['functions']} function(s)")
        
        if operations:
            explanation += f"uses {', '.join(operations)}. "
        else:
            explanation += "performs various operations. "
        
        explanation += "\n\nNote: This is a basic explanation. A specialized coding model would provide more detailed and accurate analysis."
        
        return {
            "explanation": explanation,
            "language": language,
            "explanation_method": "basic_pattern",
            "confidence": 0.3,
            "metrics": operation_count
        }

    def get_supported_languages(self) -> List[str]:
        """Get list of supported programming languages."""
        return self.supported_languages

    def add_custom_language(self, language: str) -> bool:
        """Add support for a custom programming language."""
        if language not in self.supported_languages:
            self.supported_languages.append(language)
            logger.info(f"Added support for language: {language}")
            return True
        return False

    def get_code_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent code generation history."""
        return self.code_history[-limit:] if self.code_history else []

    def get_tool_info(self) -> Dict[str, Any]:
        """Get information about the coding tools."""
        return {
            "status": "available" if self.connector else "basic_mode",
            "supported_languages": self.supported_languages,
            "code_history_count": len(self.code_history),
            "capabilities": [
                "code_generation",
                "code_analysis", 
                "code_explanation",
                "multi_language_support"
            ],
            "connector_available": self.connector is not None and hasattr(self.connector, 'is_available') and self.connector.is_available()
        }