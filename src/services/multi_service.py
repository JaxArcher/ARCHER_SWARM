"""
Multi-Service Integration Manager
Routes queries to multiple online AI services in parallel

Supported Services:
- Claude (Anthropic)
- ChatGPT (OpenAI)
- Gemini (Google)
- OpenCode CLI (local)
- Vibe CLI (local)
"""

import asyncio
import logging
import time
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta

from src.events.bus import bus, EventPriority

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

class ServiceType(str, Enum):
    """Available service types"""
    CLAUDE = "claude"
    CHATGPT = "chatgpt"
    GEMINI = "gemini"
    OPENCODE = "opencode"
    VIBE = "vibe"
    LOCAL = "local"  # Ollama from DEV02


@dataclass
class ServiceConfig:
    """Configuration for a service"""
    name: str
    enabled: bool = True
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    
    # Rate limiting
    requests_per_minute: int = 60
    requests_per_day: int = 10000
    
    # Performance
    timeout_seconds: int = 30
    max_retries: int = 2
    
    # Cost (relative)
    cost_per_1k_tokens: float = 0.0
    
    # Capabilities
    supports_streaming: bool = True
    supports_vision: bool = False
    supports_function_calling: bool = False
    
    # Health tracking
    consecutive_failures: int = 0
    last_failure: Optional[datetime] = None
    last_success: Optional[datetime] = None


@dataclass
class QueryResult:
    """Result from a single service"""
    service: ServiceType
    response: str
    latency: float
    tokens: int
    cost: float
    cached: bool = False
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MultiServiceResult:
    """Result from multi-service query"""
    query: str
    results: List[QueryResult]
    first_responder: Optional[QueryResult] = None
    comparison: Optional[Dict[str, Any]] = None
    total_latency: float = 0.0
    services_queried: int = 0
    services_succeeded: int = 0


# ============================================================================
# MULTI-SERVICE MANAGER
# ============================================================================

class MultiServiceManager:
    """
    Manages parallel queries to multiple AI services.
    
    Features:
    - Parallel querying (≥2 services)
    - First-responder pattern
    - Response comparison
    - Health monitoring
    - Rate limiting
    - Cost tracking
    
    Usage:
        manager = MultiServiceManager()
        
        # Add services
        manager.add_service(claude_connector, ServiceType.CLAUDE)
        manager.add_service(chatgpt_connector, ServiceType.CHATGPT)
        
        # Query all services
        result = await manager.query_all(
            "What is quantum entanglement?",
            min_services=2
        )
        
        # Get first response immediately
        first = result.first_responder
        print(first.response)
        
        # Compare all responses
        comparison = result.comparison
    """
    
    def __init__(
        self,
        min_parallel_services: int = 2,
        enable_comparison: bool = True,
        enable_code_detection: bool = True
    ):
        """
        Initialize multi-service manager.
        
        Args:
            min_parallel_services: Minimum services to query in parallel
            enable_comparison: Enable response comparison
            enable_code_detection: Detect code and route to canvas only
        """
        self.min_parallel_services = min_parallel_services
        self.enable_comparison = enable_comparison
        self.enable_code_detection = enable_code_detection
        
        # Service registry
        self._services: Dict[ServiceType, Any] = {}  # connector instances
        self._configs: Dict[ServiceType, ServiceConfig] = {}
        
        # Health tracking
        self._health_status: Dict[ServiceType, str] = {}  # "healthy" | "degraded" | "unhealthy"
        
        # Statistics
        self._total_queries = 0
        self._total_cost = 0.0
        self._service_usage: Dict[ServiceType, int] = {}
        
        logger.info("MultiServiceManager initialized")
    
    def add_service(
        self,
        connector: Any,
        service_type: ServiceType,
        config: Optional[ServiceConfig] = None
    ):
        """
        Add a service to the manager.
        
        Args:
            connector: Service connector instance
            service_type: Type of service
            config: Service configuration (optional)
        """
        if config is None:
            config = ServiceConfig(name=service_type.value)
        
        self._services[service_type] = connector
        self._configs[service_type] = config
        self._health_status[service_type] = "healthy"
        self._service_usage[service_type] = 0
        
        logger.info(f"Added service: {service_type.value}")
    
    def _get_healthy_services(self) -> List[ServiceType]:
        """
        Get list of healthy services.
        
        Returns:
            List of healthy service types
        """
        healthy = []
        
        for service_type in self._services:
            config = self._configs[service_type]
            
            # Check if enabled
            if not config.enabled:
                continue
            
            # Check health status
            if self._health_status[service_type] == "unhealthy":
                continue
            
            # Check consecutive failures
            if config.consecutive_failures >= 3:
                continue
            
            healthy.append(service_type)
        
        return healthy
    
    def _is_code_response(self, text: str) -> bool:
        """
        Detect if response contains code.
        
        Args:
            text: Response text
            
        Returns:
            True if contains code
        """
        if not self.enable_code_detection:
            return False
        
        # Simple heuristics
        code_indicators = [
            "```",           # Markdown code blocks
            "def ",          # Python functions
            "function ",     # JavaScript functions
            "class ",        # Classes
            "import ",       # Imports
            "const ",        # Constants
            "let ",          # Variables
            "var ",          # Variables
            "public ",       # Java/C# modifiers
            "private ",      # Java/C# modifiers
        ]
        
        for indicator in code_indicators:
            if indicator in text:
                return True
        
        # Check if >30% of lines start with whitespace (indentation)
        lines = text.split('\n')
        if len(lines) > 5:
            indented = sum(1 for line in lines if line.startswith((' ', '\t')))
            if indented / len(lines) > 0.3:
                return True
        
        return False
    
    async def _query_service(
        self,
        service_type: ServiceType,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """
        Query a single service.
        
        Args:
            service_type: Service to query
            query: Query text
            context: Additional context
            
        Returns:
            Query result
        """
        connector = self._services[service_type]
        config = self._configs[service_type]
        
        start_time = time.time()
        
        try:
            # Query the service
            if hasattr(connector, 'generate'):
                # Local LLM (Ollama)
                result = await connector.generate(query)
                response = result.get('response', '')
                tokens = result.get('tokens', 0)
            
            elif hasattr(connector, 'query'):
                # Online service
                result = await connector.query(query, context=context)
                response = result.get('response', '')
                tokens = result.get('tokens', 0)
            
            else:
                raise AttributeError(f"Connector for {service_type} missing query method")
            
            latency = time.time() - start_time
            
            # Calculate cost
            cost = (tokens / 1000) * config.cost_per_1k_tokens
            
            # Update health
            config.consecutive_failures = 0
            config.last_success = datetime.now()
            self._health_status[service_type] = "healthy"
            
            # Update usage
            self._service_usage[service_type] += 1
            
            return QueryResult(
                service=service_type,
                response=response,
                latency=latency,
                tokens=tokens,
                cost=cost,
                cached=result.get('cached', False)
            )
        
        except asyncio.TimeoutError:
            logger.warning(f"{service_type} query timed out after {config.timeout_seconds}s")
            
            config.consecutive_failures += 1
            config.last_failure = datetime.now()
            
            if config.consecutive_failures >= 3:
                self._health_status[service_type] = "unhealthy"
            
            return QueryResult(
                service=service_type,
                response="",
                latency=time.time() - start_time,
                tokens=0,
                cost=0.0,
                error="Timeout"
            )
        
        except Exception as e:
            logger.error(f"{service_type} query error: {e}")
            
            config.consecutive_failures += 1
            config.last_failure = datetime.now()
            
            if config.consecutive_failures >= 3:
                self._health_status[service_type] = "unhealthy"
            
            return QueryResult(
                service=service_type,
                response="",
                latency=time.time() - start_time,
                tokens=0,
                cost=0.0,
                error=str(e)
            )
    
    async def query_all(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        services: Optional[List[ServiceType]] = None,
        min_services: Optional[int] = None
    ) -> MultiServiceResult:
        """
        Query multiple services in parallel.
        
        Args:
            query: Query text
            context: Additional context
            services: Specific services to query (None = all healthy)
            min_services: Minimum services to query
            
        Returns:
            Multi-service result with all responses
            
        Example:
            result = await manager.query_all(
                "What is AI?",
                min_services=2
            )
            
            # Get first response
            print(result.first_responder.response)
            
            # Check comparison
            if result.comparison:
                print(result.comparison['contradictions'])
        """
        start_time = time.time()
        self._total_queries += 1
        
        # Determine which services to query
        if services is None:
            services = self._get_healthy_services()
        
        # Ensure minimum services
        min_svcs = min_services or self.min_parallel_services
        if len(services) < min_svcs:
            logger.warning(
                f"Only {len(services)} healthy services available, "
                f"need {min_svcs}"
            )
        
        # Publish start event
        await bus.publish_async(
            "service.query_started",
            {
                "query": query,
                "services": [s.value for s in services],
                "min_services": min_svcs,
                "timestamp": time.time()
            },
            priority=EventPriority.HIGH
        )
        
        # Query all services in parallel
        tasks = [
            self._query_service(service, query, context)
            for service in services
        ]
        
        # Wait for first response
        first_result = None
        if tasks:
            done, pending = await asyncio.wait(
                tasks,
                return_when=asyncio.FIRST_COMPLETED
            )
            
            if done:
                first_result = list(done)[0].result()
                
                # Publish first response event
                await bus.publish_async(
                    "service.first_response",
                    {
                        "service": first_result.service.value,
                        "latency": first_result.latency,
                        "has_code": self._is_code_response(first_result.response),
                        "timestamp": time.time()
                    },
                    priority=EventPriority.HIGH
                )
        
        # Wait for all remaining responses
        if tasks:
            all_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out exceptions
            valid_results = [
                r for r in all_results
                if isinstance(r, QueryResult) and not r.error
            ]
        else:
            valid_results = []
        
        # Calculate total cost
        total_cost = sum(r.cost for r in valid_results)
        self._total_cost += total_cost
        
        # Publish all responses event
        await bus.publish_async(
            "service.all_responses",
            {
                "services_queried": len(services),
                "services_succeeded": len(valid_results),
                "total_cost": total_cost,
                "timestamp": time.time()
            },
            priority=EventPriority.NORMAL
        )
        
        # Compare responses (if enabled)
        comparison = None
        if self.enable_comparison and len(valid_results) >= 2:
            from src.services.response_comparison import compare_responses
            comparison = compare_responses([r.response for r in valid_results])
            
            # Publish comparison event
            await bus.publish_async(
                "service.comparison_complete",
                {
                    "has_contradictions": bool(comparison.get('contradictions')),
                    "similarity_score": comparison.get('similarity', 0.0),
                    "timestamp": time.time()
                },
                priority=EventPriority.NORMAL
            )
        
        total_latency = time.time() - start_time
        
        return MultiServiceResult(
            query=query,
            results=valid_results,
            first_responder=first_result,
            comparison=comparison,
            total_latency=total_latency,
            services_queried=len(services),
            services_succeeded=len(valid_results)
        )
    
    def get_health_status(self) -> Dict[ServiceType, str]:
        """
        Get health status of all services.
        
        Returns:
            Dictionary mapping service types to health status
        """
        return self._health_status.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get usage statistics.
        
        Returns:
            Dictionary with usage statistics
        """
        return {
            "total_queries": self._total_queries,
            "total_cost": self._total_cost,
            "service_usage": self._service_usage.copy(),
            "service_health": self._health_status.copy()
        }
    
    def get_available_services(self) -> List[ServiceType]:
        """
        Get list of available services.
        
        Returns:
            List of available service types
        """
        return list(self._services.keys())
    
    def enable_service(self, service_type: ServiceType, enable: bool = True):
        """
        Enable or disable a service.
        
        Args:
            service_type: Service to enable/disable
            enable: Whether to enable the service
        """
        if service_type in self._configs:
            self._configs[service_type].enabled = enable
            logger.info(f"Service {service_type.value} {'enabled' if enable else 'disabled'}")
        else:
            logger.warning(f"Service {service_type.value} not found")
    
    def reset_health_status(self, service_type: ServiceType):
        """
        Reset health status for a service.
        
        Args:
            service_type: Service to reset
        """
        if service_type in self._health_status:
            self._health_status[service_type] = "healthy"
            self._configs[service_type].consecutive_failures = 0
            logger.info(f"Reset health status for {service_type.value}")
        else:
            logger.warning(f"Service {service_type.value} not found")


# ============================================================================
# CONTEXT ROUTER
# ============================================================================

class ContextRouter:
    """
    Routes queries based on context and service capabilities.
    
    Features:
    - Context-aware routing
    - Capability matching
    - Cost optimization
    - Performance optimization
    """
    
    def __init__(self, multi_service_manager: MultiServiceManager):
        """
        Initialize context router.
        
        Args:
            multi_service_manager: Multi-service manager instance
        """
        self.manager = multi_service_manager
        
        # Context rules
        self._context_rules = {
            "code": [ServiceType.CLAUDE, ServiceType.CHATGPT],
            "math": [ServiceType.CLAUDE, ServiceType.GEMINI],
            "creative": [ServiceType.CHATGPT, ServiceType.CLAUDE],
            "technical": [ServiceType.CLAUDE, ServiceType.GEMINI],
            "general": [ServiceType.CLAUDE, ServiceType.CHATGPT, ServiceType.GEMINI]
        }
        
        logger.info("ContextRouter initialized")
    
    def _detect_context(self, query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Detect query context.
        
        Args:
            query: Query text
            context: Additional context
            
        Returns:
            Detected context type
        """
        query_lower = query.lower()
        
        # Code detection
        if any(ext in query_lower for ext in ['.py', '.js', '.java', 'python', 'javascript']):
            return "code"
        
        # Math detection
        if any(symbol in query for symbol in ['+', '-', '*', '/', '=', '√', '∑', '∫']):
            return "math"
        
        # Creative detection
        creative_keywords = ['write', 'create', 'compose', 'story', 'poem', 'song']
        if any(keyword in query_lower for keyword in creative_keywords):
            return "creative"
        
        # Technical detection
        technical_keywords = ['algorithm', 'database', 'network', 'protocol', 'api']
        if any(keyword in query_lower for keyword in technical_keywords):
            return "technical"
        
        # Default to general
        return "general"
    
    def _select_services(self, context_type: str, min_services: int = 2) -> List[ServiceType]:
        """
        Select services based on context.
        
        Args:
            context_type: Query context type
            min_services: Minimum number of services to select
            
        Returns:
            List of selected service types
        """
        # Get preferred services for context
        preferred = self._context_rules.get(context_type, self._context_rules["general"])
        
        # Filter to available and healthy services
        available_services = self.manager._get_healthy_services()
        selected = [s for s in preferred if s in available_services]
        
        # Ensure minimum services
        if len(selected) < min_services:
            # Add more services from available pool
            additional_needed = min_services - len(selected)
            additional = [s for s in available_services if s not in selected][:additional_needed]
            selected.extend(additional)
        
        return selected
    
    async def route_query(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        min_services: Optional[int] = None
    ) -> MultiServiceResult:
        """
        Route query based on context.
        
        Args:
            query: Query text
            context: Additional context
            min_services: Minimum services to query
            
        Returns:
            Multi-service result
        """
        # Detect context
        context_type = self._detect_context(query, context)
        
        # Select services based on context
        services = self._select_services(context_type, min_services or 2)
        
        logger.info(f"Context: {context_type}, Services: {[s.value for s in services]}")
        
        # Query selected services
        return await self.manager.query_all(query, context, services, min_services)
    
    def get_context_rules(self) -> Dict[str, List[ServiceType]]:
        """
        Get current context rules.
        
        Returns:
            Dictionary of context rules
        """
        return self._context_rules.copy()
    
    def set_context_rules(self, rules: Dict[str, List[ServiceType]]):
        """
        Set context rules.
        
        Args:
            rules: New context rules
        """
        self._context_rules = rules
        logger.info("Context rules updated")


# ============================================================================
# SERVICE CONNECTOR BASE CLASS
# ============================================================================

class ServiceConnector:
    """
    Base class for service connectors.
    
    All service connectors should inherit from this class.
    """
    
    def __init__(self, config: ServiceConfig):
        """
        Initialize service connector.
        
        Args:
            config: Service configuration
        """
        self.config = config
        self._last_query_time = None
        
        logger.info(f"{config.name} connector initialized")
    
    async def query(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Query the service.
        
        Args:
            prompt: Query prompt
            context: Additional context
            
        Returns:
            Dictionary with response and metadata
            
        Raises:
            NotImplementedError: Must be implemented by subclass
        """
        raise NotImplementedError("query method must be implemented by subclass")
    
    def is_available(self) -> bool:
        """
        Check if service is available.
        
        Returns:
            True if service is available
        """
        return True
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get service information.
        
        Returns:
            Dictionary with service information
        """
        return {
            "name": self.config.name,
            "type": self.config.name,
            "enabled": self.config.enabled,
            "timeout": self.config.timeout_seconds,
            "max_retries": self.config.max_retries
        }


# ============================================================================
# SERVICE MANAGER FACTORY
# ============================================================================

class ServiceManagerFactory:
    """
    Factory for creating service managers.
    
    Provides convenient access to multi-service functionality.
    """
    
    @staticmethod
    def create_manager(
        min_parallel_services: int = 2,
        enable_comparison: bool = True,
        enable_code_detection: bool = True
    ) -> MultiServiceManager:
        """
        Create a multi-service manager.
        
        Args:
            min_parallel_services: Minimum services to query in parallel
            enable_comparison: Enable response comparison
            enable_code_detection: Detect code and route to canvas only
            
        Returns:
            MultiServiceManager instance
        """
        return MultiServiceManager(
            min_parallel_services=min_parallel_services,
            enable_comparison=enable_comparison,
            enable_code_detection=enable_code_detection
        )
    
    @staticmethod
    def create_context_router(manager: MultiServiceManager) -> ContextRouter:
        """
        Create a context router.
        
        Args:
            manager: Multi-service manager instance
            
        Returns:
            ContextRouter instance
        """
        return ContextRouter(manager)


# ============================================================================
# MODULE INITIALIZATION
# ============================================================================

# Global service manager instance
_service_manager = None
_context_router = None


def initialize_multi_service(
    min_parallel_services: int = 2,
    enable_comparison: bool = True,
    enable_code_detection: bool = True
) -> MultiServiceManager:
    """
    Initialize multi-service system.
    
    Args:
        min_parallel_services: Minimum services to query in parallel
        enable_comparison: Enable response comparison
        enable_code_detection: Detect code and route to canvas only
        
    Returns:
        MultiServiceManager instance
    """
    global _service_manager, _context_router
    
    _service_manager = ServiceManagerFactory.create_manager(
        min_parallel_services=min_parallel_services,
        enable_comparison=enable_comparison,
        enable_code_detection=enable_code_detection
    )
    
    _context_router = ServiceManagerFactory.create_context_router(_service_manager)
    
    # Subscribe to web-it events
    bus.subscribe_async("webit.activated", _handle_webit_activated)
    bus.subscribe_async("webit.deactivated", _handle_webit_deactivated)
    
    logger.info("Multi-service system initialized")
    
    return _service_manager


async def _handle_webit_activated(data: Dict[str, Any]):
    """
    Handle web-it activation event.
    
    Args:
        data: Event data
    """
    logger.info("Web-it activated - enabling online services")
    
    # Enable online services
    for service_type in [ServiceType.CLAUDE, ServiceType.CHATGPT, ServiceType.GEMINI]:
        if _service_manager:
            _service_manager.enable_service(service_type, True)


async def _handle_webit_deactivated(data: Dict[str, Any]):
    """
    Handle web-it deactivation event.
    
    Args:
        data: Event data
    """
    logger.info("Web-it deactivated - disabling online services")
    
    # Disable online services
    for service_type in [ServiceType.CLAUDE, ServiceType.CHATGPT, ServiceType.GEMINI]:
        if _service_manager:
            _service_manager.enable_service(service_type, False)


def get_service_manager() -> Optional[MultiServiceManager]:
    """
    Get the global service manager instance.
    
    Returns:
        MultiServiceManager instance or None
    """
    return _service_manager


def get_context_router() -> Optional[ContextRouter]:
    """
    Get the global context router instance.
    
    Returns:
        ContextRouter instance or None
    """
    return _context_router