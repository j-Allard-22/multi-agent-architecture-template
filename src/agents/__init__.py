"""
Agent system for Multi-Agent Architecture template.
"""

from .base_agent import (
    BaseAgent, 
    SimpleAgent, 
    AgentRunner,
    agent_runner,
    function_tool,
    create_handoff_callback
)

from .specialized_agents import (
    CoordinatorAgent,
    PrimaryAgent, 
    SecondaryAgent,
    SupportAgent,
    create_agent_system,
    create_custom_agent
)

__all__ = [
    'BaseAgent',
    'SimpleAgent', 
    'AgentRunner',
    'agent_runner',
    'function_tool',
    'create_handoff_callback',
    'CoordinatorAgent',
    'PrimaryAgent',
    'SecondaryAgent', 
    'SupportAgent',
    'create_agent_system',
    'create_custom_agent'
]
