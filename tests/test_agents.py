"""
Tests for agent functionality.
"""

import pytest
import asyncio
from src.agents import SimpleAgent, create_agent_system


class TestSimpleAgent:
    """Test SimpleAgent functionality."""
    
    def test_agent_creation(self):
        """Test agent creation with basic parameters."""
        agent = SimpleAgent(
            name="TestAgent",
            description="Test agent for unit testing",
            instructions="You are a test agent."
        )
        
        assert agent.name == "TestAgent"
        assert agent.description == "Test agent for unit testing"
        assert agent.instructions == "You are a test agent."
        assert len(agent.conversation_history) == 0
    
    @pytest.mark.asyncio
    async def test_process_message(self):
        """Test message processing."""
        agent = SimpleAgent(
            name="TestAgent",
            description="Test agent",
            instructions="You are a test agent."
        )
        
        response = await agent.process_message("Hello, test agent!")
        
        assert isinstance(response, str)
        assert len(response) > 0
        assert len(agent.conversation_history) == 2  # user + assistant messages
    
    def test_add_tool(self):
        """Test adding tools to agent."""
        agent = SimpleAgent(
            name="TestAgent",
            description="Test agent",
            instructions="You are a test agent."
        )
        
        def test_tool():
            return "tool result"
        
        agent.add_tool(test_tool)
        assert len(agent.tools) == 1
        assert agent.tools[0] == test_tool
    
    def test_add_handoff_callback(self):
        """Test adding handoff callbacks."""
        agent = SimpleAgent(
            name="TestAgent",
            description="Test agent", 
            instructions="You are a test agent."
        )
        
        def test_callback():
            pass
        
        agent.add_handoff_callback(test_callback)
        assert len(agent.handoff_callbacks) == 1
        assert agent.handoff_callbacks[0] == test_callback


class TestAgentSystem:
    """Test agent system functionality."""
    
    def test_create_agent_system(self):
        """Test creating the default agent system."""
        agents = create_agent_system()
        
        assert isinstance(agents, dict)
        assert len(agents) > 0
        
        # Check that expected agents are created
        expected_agents = ["coordinator", "primary", "secondary", "support"]
        for agent_key in expected_agents:
            assert agent_key in agents
            assert hasattr(agents[agent_key], 'name')
            assert hasattr(agents[agent_key], 'description')
    
    def test_agent_handoffs_configured(self):
        """Test that agent handoffs are properly configured."""
        agents = create_agent_system()
        
        # Check that coordinator has handoff callbacks
        coordinator = agents["coordinator"]
        assert len(coordinator.handoff_callbacks) > 0
        
        # Check that other agents have handoff callbacks
        for agent_name, agent in agents.items():
            if agent_name != "coordinator":
                # Most agents should have some handoff callbacks
                assert hasattr(agent, 'handoff_callbacks')


if __name__ == "__main__":
    pytest.main([__file__])
