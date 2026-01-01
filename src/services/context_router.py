"""
Context Router for ARCHER SWARM 2.0

Routes queries based on context and service capabilities

Features:
- Context-aware routing
- Capability matching
- Cost optimization
- Performance optimization
"""

import logging
from typing import List, Dict, Any, Optional
from enum import Enum

from src.services.multi_service import MultiServiceManager, ServiceType

logger = logging.getLogger(__name__)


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
    ) -> Dict[str, Any]:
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
# MODULE INITIALIZATION
# ============================================================================

def create_context_router(manager: MultiServiceManager) -> ContextRouter:
    """
    Create a context router instance.
    
    Args:
        manager: Multi-service manager instance
        
    Returns:
        ContextRouter instance
    """
    return ContextRouter(manager)


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

__all__ = [
    'ContextRouter',
    'create_context_router'
]