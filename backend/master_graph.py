# ARCHER SWARM 2.0 - Master Graph Wrapper
# DEV01: Critical Infrastructure - Easy Integration Interface

from backend.graph import ArcherGraph, AgentType, ConversationState
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class MasterGraph:
    """
    Master Graph Wrapper for easy integration with the main system
    
    This wrapper provides a simplified interface to the ArcherGraph,
    making it easier to integrate with other components.
    """
    
    def __init__(self, llm_router, semantic_memory, episodic_memory):
        """
        Initialize the Master Graph
        
        Args:
            llm_router: LLM router for agent selection and verification
            semantic_memory: Semantic memory for context retrieval
            episodic_memory: Episodic memory for user history
        """
        self.graph = ArcherGraph(llm_router, semantic_memory, episodic_memory)
        logger.info("MasterGraph initialized - Ready for system integration")
    
    async def process(self, user_input: str, user_id: str) -> Dict[str, Any]:
        """
        Process user input through the graph
        
        Args:
            user_input: User's input text
            user_id: User identifier
            
        Returns:
            Dictionary with response and metadata:
            {
                "response": str,
                "agent": str,
                "intent": str,
                "verification_required": bool,
                "verification_passed": bool,
                "conversation_state": str,
                "processing_time": float,
                "error": str (if any)
            }
        """
        logger.debug(f"MasterGraph processing: user={user_id}, input={user_input[:50]}...")
        return await self.graph.process_query(user_input, user_id)
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get graph metrics and status
        
        Returns:
            Dictionary with graph metrics:
            {
                "graph_status": str,
                "supported_agents": List[str],
                "conversation_states": List[str]
            }
        """
        return self.graph.get_metrics()
    
    def get_supported_agents(self) -> Dict[str, str]:
        """
        Get information about supported agents
        
        Returns:
            Dictionary mapping agent names to descriptions
        """
        agent_info = {
            AgentType.ASSISTANT.value: "General conversational assistant",
            AgentType.THERAPIST.value: "Mental health and emotional support",
            AgentType.TRAINER.value: "Physical health and fitness coaching",
            AgentType.FINANCE.value: "Financial management and advice",
            AgentType.INVESTMENT.value: "Investment strategy and market analysis",
            AgentType.RND.value: "Research and development tasks",
            AgentType.OBSERVER.value: "Vision and environmental observation",
            AgentType.SUPERVISOR.value: "System supervision and governance"
        }
        return agent_info
    
    def get_conversation_states(self) -> Dict[str, str]:
        """
        Get information about conversation states
        
        Returns:
            Dictionary mapping state names to descriptions
        """
        state_info = {
            ConversationState.NEW.value: "New conversation started",
            ConversationState.ACTIVE.value: "Conversation in progress",
            ConversationState.VERIFICATION_REQUIRED.value: "Awaiting verification",
            ConversationState.COMPLETED.value: "Conversation completed successfully",
            ConversationState.ERROR.value: "Conversation encountered error"
        }
        return state_info


# Factory function for easy instantiation
def create_master_graph(llm_router, semantic_memory, episodic_memory) -> MasterGraph:
    """
    Create and return a MasterGraph instance
    
    Args:
        llm_router: LLM router instance
        semantic_memory: Semantic memory instance
        episodic_memory: Episodic memory instance
        
    Returns:
        Configured MasterGraph instance
    """
    return MasterGraph(llm_router, semantic_memory, episodic_memory)


# Integration helper functions
def integrate_with_main_system(main_app, master_graph):
    """
    Helper function to integrate MasterGraph with main application
    
    Args:
        main_app: Main application instance
        master_graph: MasterGraph instance
        
    Returns:
        None (modifies main_app in place)
    """
    # Register the graph with the main application
    main_app.graph = master_graph
    
    # Set up event handlers
    from src.events.bus import bus
    
    # Subscribe to user query events
    bus.subscribe("user.query", lambda data: handle_user_query(main_app, data))
    
    logger.info("MasterGraph integrated with main system")


async def handle_user_query(main_app, query_data):
    """
    Handle user queries by processing them through the graph
    
    Args:
        main_app: Main application instance
        query_data: Query data dictionary
    """
    try:
        user_input = query_data.get("query", "")
        user_id = query_data.get("user_id", "unknown")
        
        if user_input and main_app.graph:
            # Process through graph
            result = await main_app.graph.process(user_input, user_id)
            
            # Publish response event
            from src.events.bus import bus
            bus.publish("system.response", {
                "user_id": user_id,
                "response": result.get("response", ""),
                "agent": result.get("agent", "unknown"),
                "processing_time": result.get("processing_time", 0)
            })
        
    except Exception as e:
        logger.error(f"Query handling failed: {e}")
        bus.publish("system.error", {
            "error": str(e),
            "context": "user_query_processing"
        })


# Health check function
def check_graph_health(master_graph) -> Dict[str, Any]:
    """
    Check the health and readiness of the graph system
    
    Args:
        master_graph: MasterGraph instance
        
    Returns:
        Health status dictionary
    """
    try:
        metrics = master_graph.get_metrics()
        
        health_status = {
            "status": "healthy",
            "graph_operational": True,
            "supported_agents": len(metrics.get("supported_agents", [])),
            "conversation_states": len(metrics.get("conversation_states", [])),
            "error": None
        }
        
        return health_status
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "graph_operational": False,
            "error": str(e)
        }