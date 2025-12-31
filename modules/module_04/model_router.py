"""
Specialized Model Router for ARCHER SWARM 2.0

Routes requests to appropriate specialized models based on task type and context.
Supports mental health, coding, image generation, and reasoning models.
"""

import logging
import os
from typing import Optional, Dict, Any, List, Union
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class ModelType(Enum):
    """Enumeration of supported model types."""
    MENTAL_HEALTH = "mental_health"
    CODING = "coding"
    IMAGE_GENERATION = "image_generation"
    REASONING = "reasoning"
    GENERAL = "general"


@dataclass
class ModelConfig:
    """Configuration for a specialized model."""
    model_id: str
    model_type: ModelType
    connector_class: str
    priority: int = 1
    is_local: bool = False
    requires_auth: bool = False
    max_tokens: int = 2048
    temperature: float = 0.7


class ModelRouter:
    """
    Specialized Model Router for ARCHER SWARM.
    
    Routes requests to appropriate specialized models based on:
    - Task type (mental health, coding, image generation, reasoning)
    - Context and requirements
    - Model availability and priority
    - Performance characteristics
    """
    
    def __init__(self):
        """Initialize the Model Router."""
        self.models: Dict[str, ModelConfig] = {}
        self.connectors: Dict[str, Any] = {}
        self.model_cache: Dict[str, Any] = {}
        self.cache_size_limit = 50
        
        # Load configuration
        self._load_configuration()
        self._initialize_connectors()
        
        logger.info("Specialized Model Router initialized")
        logger.info(f"Available models: {list(self.models.keys())}")

    def _load_configuration(self):
        """Load model configuration from environment and defaults."""
        # Default configurations for specialized models
        default_configs = [
            # Mental Health Models
            ModelConfig(
                model_id="mental_health_mentalroberta",
                model_type=ModelType.MENTAL_HEALTH,
                connector_class="mental_health.MentalRoBERTaConnector",
                priority=2,
                is_local=True,
                requires_auth=False,
                max_tokens=1024,
                temperature=0.5
            ),
            
            # Coding Models
            ModelConfig(
                model_id="coding_starcoder",
                model_type=ModelType.CODING,
                connector_class="coding.StarCoderConnector",
                priority=1,
                is_local=True,
                requires_auth=False,
                max_tokens=4096,
                temperature=0.3
            ),
            
            # Image Generation Models
            ModelConfig(
                model_id="image_stable_diffusion",
                model_type=ModelType.IMAGE_GENERATION,
                connector_class="image_gen.StableDiffusionConnector",
                priority=1,
                is_local=True,
                requires_auth=False,
                max_tokens=1024,
                temperature=0.8
            ),
            
            # Reasoning Models
            ModelConfig(
                model_id="reasoning_llama_3",
                model_type=ModelType.REASONING,
                connector_class="reasoning.Llama3ReasoningConnector",
                priority=1,
                is_local=True,
                requires_auth=False,
                max_tokens=8192,
                temperature=0.4
            ),
        ]
        
        # Add configurations from environment variables
        self._load_env_configurations()
        
        # Register all configurations
        for config in default_configs:
            self.models[config.model_id] = config

    def _load_env_configurations(self):
        """Load additional model configurations from environment variables."""
        # Check for custom model configurations
        env_prefix = "SPECIALIZED_MODEL_"
        
        for env_var in os.environ:
            if env_var.startswith(env_prefix):
                try:
                    # Parse environment variable format: SPECIALIZED_MODEL_{type}_{id}
                    parts = env_var[len(env_prefix):].split("_")
                    if len(parts) >= 2:
                        model_type_str = parts[0]
                        model_id = "_".join(parts[1:])
                        
                        # Try to parse as ModelType
                        try:
                            model_type = ModelType(model_type_str.lower())
                        except ValueError:
                            logger.warning(f"Unknown model type in {env_var}")
                            continue
                        
                        # Get the configuration value
                        config_value = os.getenv(env_var)
                        if config_value:
                            # This would be parsed more thoroughly in a full implementation
                            logger.info(f"Loaded custom model config: {env_var} = {config_value}")
                except Exception as e:
                    logger.warning(f"Failed to parse env config {env_var}: {e}")

    def _initialize_connectors(self):
        """Initialize connectors for all configured models."""
        # Import and initialize connectors dynamically
        for model_id, config in self.models.items():
            try:
                # Import the connector class
                module_path, class_name = config.connector_class.rsplit(".", 1)
                module = __import__(f"modules.module_04.{module_path}", fromlist=[class_name])
                connector_class = getattr(module, class_name)
                
                # Initialize connector
                connector = connector_class()
                if connector.is_available():
                    self.connectors[model_id] = connector
                    logger.info(f"✓ Connector initialized: {model_id}")
                else:
                    logger.warning(f"⚠ Connector not available: {model_id}")
                    
            except ImportError as e:
                logger.error(f"Failed to import connector for {model_id}: {e}")
            except Exception as e:
                logger.error(f"Failed to initialize connector for {model_id}: {e}")

    def route_request(
        self,
        task_type: Union[str, ModelType],
        prompt: str,
        context: Optional[Dict] = None,
        **kwargs
    ) -> Any:
        """
        Route a request to the appropriate specialized model.
        
        Args:
            task_type: Type of task (mental_health, coding, image_generation, reasoning)
            prompt: Input prompt or request
            context: Additional context for the request
            **kwargs: Additional parameters for the model
            
        Returns:
            Model response or result
        """
        # Convert string task_type to ModelType if needed
        if isinstance(task_type, str):
            try:
                task_type = ModelType(task_type.lower())
            except ValueError:
                logger.warning(f"Unknown task type: {task_type}, defaulting to GENERAL")
                task_type = ModelType.GENERAL
        
        # Generate cache key
        cache_key = self._generate_cache_key(task_type, prompt, context, kwargs)
        
        # Check cache
        if cache_key in self.model_cache:
            logger.debug(f"Using cached response for {task_type.value}")
            return self.model_cache[cache_key]
        
        # Select appropriate model
        model_id = self._select_model(task_type)
        
        if not model_id:
            logger.error(f"No available model for task type: {task_type.value}")
            return self._fallback_response(task_type, prompt, context, kwargs)
        
        # Get connector
        connector = self.connectors.get(model_id)
        if not connector:
            logger.error(f"Connector not available for model: {model_id}")
            return self._fallback_response(task_type, prompt, context, kwargs)
        
        try:
            # Get response from model
            response = connector.process_request(prompt, context=context, **kwargs)
            
            # Cache the response
            self._cache_response(cache_key, response)
            
            logger.info(f"Model {model_id} processed {task_type.value} request")
            return response
            
        except Exception as e:
            logger.error(f"Error processing request with {model_id}: {e}")
            return self._fallback_response(task_type, prompt, context, kwargs)

    def _select_model(self, task_type: ModelType) -> Optional[str]:
        """
        Select the most appropriate model for the given task type.
        
        Args:
            task_type: Type of task
            
        Returns:
            Model ID or None if no suitable model available
        """
        # Filter models by type
        suitable_models = [
            model_id for model_id, config in self.models.items()
            if config.model_type == task_type and model_id in self.connectors
        ]
        
        if not suitable_models:
            return None
        
        # Sort by priority (higher priority first)
        suitable_models.sort(
            key=lambda x: self.models[x].priority, 
            reverse=True
        )
        
        return suitable_models[0] if suitable_models else None

    def _generate_cache_key(self, task_type: ModelType, prompt: str, context: Optional[Dict], kwargs: Dict) -> str:
        """Generate a cache key for the request."""
        import hashlib
        key_data = f"{task_type.value}|{prompt}|{str(context)}|{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()

    def _cache_response(self, key: str, response: Any):
        """Cache a response, maintaining cache size limit."""
        if len(self.model_cache) >= self.cache_size_limit:
            # Remove oldest entry
            oldest_key = next(iter(self.model_cache))
            del self.model_cache[oldest_key]
        self.model_cache[key] = response

    def _fallback_response(
        self,
        task_type: ModelType,
        prompt: str,
        context: Optional[Dict] = None,
        **kwargs
    ) -> Any:
        """
        Provide a fallback response when no specialized model is available.
        
        Args:
            task_type: Type of task
            prompt: Input prompt
            context: Additional context
            **kwargs: Additional parameters
            
        Returns:
            Fallback response
        """
        fallback_responses = {
            ModelType.MENTAL_HEALTH: {
                "response": "I'm here to support you. I'm currently unable to provide specialized mental health analysis, but I can offer general support and listening.",
                "suggest_human": True
            },
            ModelType.CODING: {
                "response": "I can provide basic coding assistance. For advanced coding tasks, I recommend checking documentation or asking a human developer.",
                "suggest_human": False
            },
            ModelType.IMAGE_GENERATION: {
                "response": "I'm unable to generate images at the moment. I can describe what the image might look like or provide creative suggestions.",
                "suggest_human": False
            },
            ModelType.REASONING: {
                "response": "I can provide basic reasoning and analysis. For complex reasoning tasks, I might need more information or human assistance.",
                "suggest_human": False
            },
            ModelType.GENERAL: {
                "response": "I'm here to help with general questions and tasks.",
                "suggest_human": False
            }
        }
        
        fallback = fallback_responses.get(task_type, fallback_responses[ModelType.GENERAL])
        
        logger.warning(f"Using fallback response for {task_type.value}")
        
        return {
            "response": fallback["response"],
            "is_fallback": True,
            "suggest_human_assistance": fallback["suggest_human"],
            "task_type": task_type.value
        }

    def get_available_models(self, model_type: Optional[ModelType] = None) -> List[str]:
        """
        Get list of available models, optionally filtered by type.
        
        Args:
            model_type: Optional filter by model type
            
        Returns:
            List of available model IDs
        """
        if model_type:
            return [
                model_id for model_id, config in self.models.items()
                if config.model_type == model_type and model_id in self.connectors
            ]
        else:
            return [model_id for model_id in self.connectors.keys()]

    def get_model_info(self, model_id: str) -> Optional[Dict]:
        """
        Get information about a specific model.
        
        Args:
            model_id: Model identifier
            
        Returns:
            Dictionary with model information or None
        """
        if model_id not in self.models:
            return None
        
        config = self.models[model_id]
        is_available = model_id in self.connectors
        
        return {
            "model_id": model_id,
            "model_type": config.model_type.value,
            "priority": config.priority,
            "is_local": config.is_local,
            "requires_auth": config.requires_auth,
            "max_tokens": config.max_tokens,
            "temperature": config.temperature,
            "is_available": is_available
        }

    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on all models.
        
        Returns:
            Dictionary with health status of all models
        """
        health_status = {}
        
        for model_id, config in self.models.items():
            is_available = model_id in self.connectors
            
            health_status[model_id] = {
                "model_type": config.model_type.value,
                "is_available": is_available,
                "is_local": config.is_local,
                "priority": config.priority
            }
            
            if is_available:
                try:
                    connector = self.connectors[model_id]
                    health_status[model_id]["connector_healthy"] = connector.is_available()
                except:
                    health_status[model_id]["connector_healthy"] = False
        
        return health_status