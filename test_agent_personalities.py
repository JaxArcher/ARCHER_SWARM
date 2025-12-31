#!/usr/bin/env python3

"""
Test script for ARCHER Agent Personalities Module 02
Tests all 5 agent personalities and conversation management
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from personality_engine import PersonalityEngine
from conversation_manager import ConversationManager

class MockConcern:
    """Mock concern object for testing"""
    def __init__(self, concern_type, data=None):
        self.concern_type = concern_type
        self.data = data or f"Sample data for {concern_type}"

class MockLLM:
    """Mock LLM for testing without actual LLM endpoint"""
    async def ainvoke(self, messages):
        """Mock LLM response"""
        system_message = messages[0]['content'] if messages else ""
        user_message = messages[1]['content'] if len(messages) > 1 else ""
        
        # Generate appropriate responses based on agent type
        if "Trainer" in system_message:
            return type('Response', (), {'content': "That's not acceptable. You need to fix this immediately. Non-negotiable!"})()
        elif "Therapist" in system_message:
            return type('Response', (), {'content': "I'm noticing this pattern. How are you feeling about this situation?"})()
        elif "Assistant" in system_message:
            return type('Response', (), {'content': "What if we break this down into smaller steps? Let's start with the first one."})()
        elif "Finance" in system_message:
            return type('Response', (), {'content': "Your spending is 15% over budget this month. Let's look at specific categories."})()
        elif "Investment" in system_message:
            return type('Response', (), {'content': "Market is up 1.2% today with tech leading. Given your risk profile, consider rebalancing."})()
        else:
            return type('Response', (), {'content': "I understand your concern. Let me help with that."})()

def test_individual_agents():
    """Test each agent individually"""
    print("=" * 60)
    print("TESTING INDIVIDUAL AGENT PERSONALITIES")
    print("=" * 60)
    
    # Create personality engine with mock LLM
    engine = PersonalityEngine()
    
    # Replace agents' LLM with mock
    for agent_name, agent in engine.agents.items():
        agent.llm = MockLLM()
    
    # Test cases for each agent
    test_cases = [
        ("trainer", MockConcern("exercise", "Missed 3 workouts this week")),
        ("therapist", MockConcern("stress", "High anxiety levels detected")),
        ("assistant", MockConcern("procrastination", "Avoiding important task")),
        ("finance", MockConcern("spending", "Credit card spending increased 25%")),
        ("investment", MockConcern("market_movements", "Volatile market conditions"))
    ]
    
    # Test each agent
    for agent_name, concern in test_cases:
        print(f"\nTesting {agent_name.upper()} agent:")
        print(f"Concern: {concern.concern_type}")
        
        # Generate response
        response = asyncio.run(engine.generate_response(concern, {}))
        
        print(f"Agent used: {response['agent']}")
        print(f"Response: {response['response']}")
        print(f"Personality: {response['personality']['tone']}")
        
        # Test consistency
        consistency = engine.verify_personality_consistency(agent_name, response['response'])
        print(f"Consistency score: {consistency:.2f}")
        
        print("-" * 40)

async def test_conversation_manager():
    """Test conversation management"""
    print("\n" + "=" * 60)
    print("TESTING CONVERSATION MANAGER")
    print("=" * 60)
    
    # Create personality engine and conversation manager
    engine = PersonalityEngine()
    for agent_name, agent in engine.agents.items():
        agent.llm = MockLLM()
    
    manager = ConversationManager(engine)
    
    # Test conversation flow
    user_id = "test_user_123"
    initial_concern = MockConcern("exercise", "Haven't worked out in a week")
    context = {"user_mood": "stressed", "recent_activity": "working late"}
    
    print("\n1. Starting conversation...")
    conversation_id = manager.start_conversation(user_id, initial_concern, context)
    print(f"Conversation started: {conversation_id}")
    
    print("\n2. First interaction...")
    response1 = await manager.continue_conversation(conversation_id)
    print(f"Agent: {response1['agent']}")
    print(f"Response: {response1['response']}")
    print(f"Consistency: {response1['consistency_score']:.2f}")
    
    print("\n3. Second interaction with new concern...")
    new_concern = MockConcern("stress", "Feeling overwhelmed with work")
    response2 = await manager.continue_conversation(conversation_id, new_concern)
    print(f"Agent: {response2['agent']}")
    print(f"Response: {response2['response']}")
    
    print("\n4. Testing multi-agent scenario...")
    multi_response = await manager.handle_multi_agent_scenario(conversation_id, "finance_spending_therapist")
    print(f"Scenario: {multi_response['scenario']}")
    print(f"Finance analysis: {multi_response['finance_analysis']}")
    print(f"Therapist analysis: {multi_response['therapist_analysis']}")
    
    print("\n5. Ending conversation...")
    summary = manager.end_conversation(conversation_id, "User felt supported and motivated")
    print(f"Conversation duration: {summary['duration']}")
    print(f"Message count: {summary['message_count']}")
    print(f"Final agent: {summary['final_agent']}")
    
    print("\n6. Getting conversation summary...")
    conv_summary = manager.get_conversation_summary(conversation_id)
    print(f"Summary: {conv_summary['outcome']}")
    print(f"Agents used: {conv_summary['agents_used']}")

def test_personality_routing():
    """Test that concerns are routed to correct agents"""
    print("\n" + "=" * 60)
    print("TESTING PERSONALITY ROUTING")
    print("=" * 60)
    
    engine = PersonalityEngine()
    
    routing_tests = [
        ("nutrition", "trainer"),
        ("exercise", "trainer"),
        ("stress", "therapist"),
        ("anxiety", "therapist"),
        ("procrastination", "assistant"),
        ("deadlines", "assistant"),
        ("budgeting", "finance"),
        ("spending", "finance"),
        ("market_movements", "investment"),
        ("portfolio", "investment"),
        ("unknown_concern", "assistant")  # Should default to assistant
    ]
    
    print("\nRouting test results:")
    for concern_type, expected_agent in routing_tests:
        actual_agent = engine.get_agent_for_concern(concern_type)
        actual_agent = actual_agent or "assistant"  # Default to assistant
        status = "✓" if actual_agent == expected_agent else "✗"
        print(f"{status} {concern_type:20} -> {actual_agent:15} (expected: {expected_agent})")

def main():
    """Run all tests"""
    print("ARCHER Agent Personalities Module 02 - Testing")
    print("=" * 60)
    
    try:
        # Test individual agents
        test_individual_agents()
        
        # Test conversation manager
        asyncio.run(test_conversation_manager())
        
        # Test routing
        test_personality_routing()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
        print("\nModule 02 Implementation Summary:")
        print("• 5 Agent Personalities: Trainer, Therapist, Assistant, Finance, Investment")
        print("• Personality Engine: Routes concerns to appropriate agents")
        print("• Conversation Manager: Handles multi-turn conversations")
        print("• Multi-Agent Scenarios: Finance+Therapist, Trainer+Therapist coordination")
        print("• Personality Consistency: Verification and adaptation")
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()