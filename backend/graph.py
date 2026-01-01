# ARCHER SWARM 2.0 - LangGraph MCP (Master Control Program)
# DEV01: Critical Infrastructure - Multi-Agent Coordination System

from langgraph.graph import StateGraph, END
from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum, IntEnum
import logging
from src.events.bus import bus

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Supported agent types for routing"""
    ASSISTANT = "assistant"
    THERAPIST = "therapist"
    TRAINER = "trainer"
    FINANCE = "finance"
    INVESTMENT = "investment"
    RND = "rnd"
    OBSERVER = "observer"
    SUPERVISOR = "supervisor"


class ConversationState(Enum):
    """Conversation state tracking"""
    NEW = "new"
    ACTIVE = "active"
    VERIFICATION_REQUIRED = "verification_required"
    COMPLETED = "completed"
    ERROR = "error"


class EventPriority(IntEnum):
    """Event priority levels"""
    CRITICAL = 0   # System errors
    HIGH = 1       # User interactions
    NORMAL = 2     # General events
    LOW = 3        # Background tasks


@dataclass
class GraphState:
    """State object for LangGraph workflow"""
    user_input: str
    user_id: str
    timestamp: datetime
    conversation_history: List[Dict[str, Any]]
    relevant_memories: List[Dict[str, Any]]
    selected_agent: Optional[AgentType]
    agent_response: Optional[str]
    final_response: Optional[str]
    conversation_state: ConversationState
    intent: Optional[str]
    urgency: Optional[int]
    verification_required: bool
    verification_result: Optional[bool]
    error: Optional[str]
    metadata: Dict[str, Any]


class ArcherGraph:
    """
    LangGraph-based Multi-Agent Coordination System
    
    Responsibilities:
    - Route queries to appropriate agents
    - Manage conversation state
    - Handle verification for critical actions
    - Integrate with memory and LLM router
    """
    
    def __init__(self, llm_router, semantic_memory, episodic_memory):
        """
        Initialize the Archer Graph
        
        Args:
            llm_router: LLM router for agent selection and verification
            semantic_memory: Semantic memory for context retrieval
            episodic_memory: Episodic memory for user history
        """
        self.llm_router = llm_router
        self.semantic_memory = semantic_memory
        self.episodic_memory = episodic_memory
        self.graph = self._build_graph()
        
        logger.info("ArcherGraph initialized - LangGraph MCP ready")
        
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(GraphState)
        
        # Add nodes to the graph
        workflow.add_node("classify_input", self.classify_input)
        workflow.add_node("retrieve_context", self.retrieve_context)
        workflow.add_node("select_agent", self.select_agent)
        workflow.add_node("execute_agent", self.execute_agent)
        workflow.add_node("verify_response", self.verify_response)
        workflow.add_node("finalize", self.finalize_response)
        workflow.add_node("handle_error", self.handle_error)
        
        # Define the workflow edges
        workflow.add_edge("classify_input", "retrieve_context")
        workflow.add_edge("retrieve_context", "select_agent")
        workflow.add_edge("select_agent", "execute_agent")
        
        # Conditional edge for verification
        workflow.add_conditional_edges(
            "execute_agent",
            self.should_verify,
            {
                "verify": "verify_response",
                "finalize": "finalize"
            }
        )
        
        workflow.add_edge("verify_response", "finalize")
        workflow.add_edge("finalize", END)
        
        # Error handling
        workflow.add_edge("handle_error", END)
        
        # Set entry point
        workflow.set_entry_point("classify_input")
        
        return workflow.compile()
    
    def classify_input(self, state: GraphState) -> GraphState:
        """
        Classify user input to determine intent and urgency
        
        Args:
            state: Current graph state
            
        Returns:
            Updated state with intent and urgency
        """
        logger.debug(f"Classifying input: {state.user_input}")
        
        try:
            # Use LLM router for intent classification
            classification = self.llm_router.classify_input(state.user_input)
            
            # Update state
            state.intent = classification.get("intent", "general")
            state.urgency = classification.get("urgency", 1)
            state.conversation_state = ConversationState.ACTIVE
            
            # Publish event
            bus.publish("graph.input_classified", {
                "user_id": state.user_id,
                "intent": state.intent,
                "urgency": state.urgency,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Input classified: intent={state.intent}, urgency={state.urgency}")
            
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def retrieve_context(self, state: GraphState) -> GraphState:
        """
        Retrieve relevant context from memory systems
        
        Args:
            state: Current graph state
            
        Returns:
            Updated state with relevant memories
        """
        logger.debug("Retrieving context from memory")
        
        try:
            # Get semantic memories (general knowledge)
            semantic_memories = self.semantic_memory.retrieve(state.user_input, limit=5)
            
            # Get episodic memories (user-specific)
            episodic_memories = self.episodic_memory.retrieve(state.user_id, state.user_input, limit=3)
            
            # Combine memories
            state.relevant_memories = semantic_memories + episodic_memories
            
            # Publish event
            bus.publish("graph.context_retrieved", {
                "user_id": state.user_id,
                "memory_count": len(state.relevant_memories),
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Retrieved {len(state.relevant_memories)} relevant memories")
            
        except Exception as e:
            logger.error(f"Context retrieval failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def select_agent(self, state: GraphState) -> GraphState:
        """
        Select the most appropriate agent for the task
        
        Args:
            state: Current graph state
            
        Returns:
            Updated state with selected agent
        """
        logger.debug(f"Selecting agent for intent: {state.intent}")
        
        try:
            # Use LLM router for agent selection
            agent_selection = self.llm_router.select_agent(state.intent, state.relevant_memories)
            
            # Map agent name to AgentType enum
            agent_name = agent_selection.get("agent", "assistant")
            state.selected_agent = AgentType(agent_name.upper())
            
            # Determine if verification is needed
            state.verification_required = agent_selection.get("verification_required", False)
            
            # Publish event
            bus.publish("graph.agent_selected", {
                "user_id": state.user_id,
                "agent": state.selected_agent.value,
                "verification_required": state.verification_required,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Selected agent: {state.selected_agent.value}, verification: {state.verification_required}")
            
        except Exception as e:
            logger.error(f"Agent selection failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def execute_agent(self, state: GraphState) -> GraphState:
        """
        Execute the selected agent
        
        Args:
            state: Current graph state
            
        Returns:
            Updated state with agent response
        """
        logger.debug(f"Executing agent: {state.selected_agent}")
        
        try:
            # Get the appropriate agent instance
            agent = self._get_agent_instance(state.selected_agent)
            
            # Prepare agent input
            agent_input = {
                "user_input": state.user_input,
                "user_id": state.user_id,
                "conversation_history": state.conversation_history,
                "relevant_memories": state.relevant_memories,
                "intent": state.intent
            }
            
            # Execute agent
            agent_response = agent.process(agent_input)
            
            # Update state
            state.agent_response = agent_response.get("response")
            state.metadata["agent_processing_time"] = agent_response.get("processing_time", 0)
            
            # Publish event
            bus.publish("graph.agent_executed", {
                "user_id": state.user_id,
                "agent": state.selected_agent.value,
                "response_length": len(state.agent_response) if state.agent_response else 0,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Agent executed: {state.selected_agent.value}, response length: {len(state.agent_response) if state.agent_response else 0}")
            
        except Exception as e:
            logger.error(f"Agent execution failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def _get_agent_instance(self, agent_type: AgentType):
        """Get agent instance based on type"""
        from src.agents import (
            AssistantAgent, TherapistAgent, TrainerAgent,
            FinanceAgent, InvestmentAgent, RndAgent,
            ObserverAgent, SupervisorAgent
        )
        
        agent_map = {
            AgentType.ASSISTANT: AssistantAgent(),
            AgentType.THERAPIST: TherapistAgent(),
            AgentType.TRAINER: TrainerAgent(),
            AgentType.FINANCE: FinanceAgent(),
            AgentType.INVESTMENT: InvestmentAgent(),
            AgentType.RND: RndAgent(),
            AgentType.OBSERVER: ObserverAgent(),
            AgentType.SUPERVISOR: SupervisorAgent()
        }
        
        return agent_map.get(agent_type, AssistantAgent())
    
    def should_verify(self, state: GraphState) -> str:
        """
        Determine if verification is required
        
        Args:
            state: Current graph state
            
        Returns:
            "verify" if verification needed, "finalize" otherwise
        """
        if state.verification_required:
            logger.debug("Verification required for response")
            return "verify"
        else:
            logger.debug("No verification required")
            return "finalize"
    
    def verify_response(self, state: GraphState) -> GraphState:
        """
        Verify critical responses using verification model
        
        Args:
            state: Current graph state
            
        Returns:
            Updated state with verification result
        """
        logger.debug("Verifying agent response")
        
        try:
            # Use LLM router for verification
            verification = self.llm_router.verify_response(
                state.user_input,
                state.agent_response,
                state.intent
            )
            
            # Update state
            state.verification_result = verification.get("safe", False)
            state.conversation_state = ConversationState.VERIFICATION_REQUIRED
            
            if not state.verification_result:
                # If verification fails, modify response
                state.agent_response = verification.get("safe_response", "I cannot assist with that request.")
            
            # Publish event
            bus.publish("graph.response_verified", {
                "user_id": state.user_id,
                "agent": state.selected_agent.value,
                "verification_passed": state.verification_result,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Response verification: {'PASSED' if state.verification_result else 'FAILED'}")
            
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def finalize_response(self, state: GraphState) -> GraphState:
        """
        Finalize the response and store in memory
        
        Args:
            state: Current graph state
            
        Returns:
            Finalized state with complete response
        """
        logger.debug("Finalizing response")
        
        try:
            # Prepare final response
            state.final_response = state.agent_response
            state.conversation_state = ConversationState.COMPLETED
            
            # Store conversation in memory
            conversation_entry = {
                "user_id": state.user_id,
                "timestamp": state.timestamp.isoformat(),
                "user_input": state.user_input,
                "agent": state.selected_agent.value if state.selected_agent else "unknown",
                "response": state.final_response,
                "intent": state.intent,
                "verification_required": state.verification_required,
                "verification_passed": state.verification_result
            }
            
            self.episodic_memory.store_conversation(conversation_entry)
            
            # Publish final event
            bus.publish("graph.response_finalized", {
                "user_id": state.user_id,
                "response": state.final_response,
                "agent": state.selected_agent.value if state.selected_agent else "unknown",
                "processing_time": state.metadata.get("agent_processing_time", 0),
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info("Response finalized and stored")
            
        except Exception as e:
            logger.error(f"Finalization failed: {e}")
            state.error = str(e)
            state.conversation_state = ConversationState.ERROR
            return "handle_error"
        
        return state
    
    def handle_error(self, state: GraphState) -> GraphState:
        """
        Handle errors gracefully
        
        Args:
            state: Current graph state
            
        Returns:
            State with error handling completed
        """
        logger.error(f"Graph error: {state.error}")
        
        # Set error response
        state.final_response = "I encountered an error processing your request. Please try again."
        state.conversation_state = ConversationState.ERROR
        
        # Publish error event
        bus.publish("graph.error", {
            "user_id": state.user_id,
            "error": state.error,
            "timestamp": datetime.now().isoformat()
        })
        
        return state
    
    async def process_query(self, user_input: str, user_id: str) -> Dict[str, Any]:
        """
        Process a user query through the graph
        
        Args:
            user_input: User's input text
            user_id: User identifier
            
        Returns:
            Dictionary with response and metadata
        """
        logger.info(f"Processing query for user {user_id}")
        
        # Create initial state
        initial_state = GraphState(
            user_input=user_input,
            user_id=user_id,
            timestamp=datetime.now(),
            conversation_history=[],
            relevant_memories=[],
            selected_agent=None,
            agent_response=None,
            final_response=None,
            conversation_state=ConversationState.NEW,
            intent=None,
            urgency=None,
            verification_required=False,
            verification_result=None,
            error=None,
            metadata={}
        )
        
        # Execute the graph
        start_time = datetime.now()
        final_state = await self.graph.ainvoke(initial_state)
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Prepare response
        response = {
            "response": final_state.final_response,
            "agent": final_state.selected_agent.value if final_state.selected_agent else "unknown",
            "intent": final_state.intent,
            "verification_required": final_state.verification_required,
            "verification_passed": final_state.verification_result,
            "conversation_state": final_state.conversation_state.value,
            "processing_time": processing_time,
            "error": final_state.error
        }
        
        logger.info(f"Query processed in {processing_time:.3f}s")
        
        return response
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the graph"""
        return {
            "graph_status": "operational",
            "supported_agents": [agent.value for agent in AgentType],
            "conversation_states": [state.value for state in ConversationState]
        }


# Master Graph Wrapper for easy integration
class MasterGraph:
    """
    Wrapper class for easy integration with the main system
    """
    
    def __init__(self, llm_router, semantic_memory, episodic_memory):
        self.graph = ArcherGraph(llm_router, semantic_memory, episodic_memory)
    
    async def process(self, user_input: str, user_id: str) -> Dict[str, Any]:
        """Process user input through the graph"""
        return await self.graph.process_query(user_input, user_id)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get graph metrics"""
        return self.graph.get_metrics()


# Factory function for easy instantiation
def create_archer_graph(llm_router, semantic_memory, episodic_memory) -> MasterGraph:
    """Create and return a MasterGraph instance"""
    return MasterGraph(llm_router, semantic_memory, episodic_memory)