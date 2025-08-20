"""
Specialized agent implementations for common use cases.
"""

from typing import Dict, Any, Optional
from .base_agent import SimpleAgent, create_handoff_callback
from ..core import config


class CoordinatorAgent(SimpleAgent):
    """Main coordinator agent that routes conversations to specialized agents."""
    
    def __init__(self):
        super().__init__(
            name="CoordinatorAgent",
            description="Main coordinator that routes conversations to appropriate specialists",
            instructions="""
            You are a conversation coordinator. Your job is to:
            1. Greet users professionally
            2. Understand their needs and requirements
            3. Collect basic information (name, contact details if relevant)
            4. Determine the appropriate specialist to handle their request
            5. Hand off to the correct specialized agent
            
            Always be helpful, professional, and gather enough information to make
            good routing decisions.
            """
        )
    
    async def process_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        # Add coordination logic here
        response = await super().process_message(message, context)
        
        # Add any coordination-specific logic
        # For example, analyzing the message to determine handoff needs
        
        return response


class PrimaryAgent(SimpleAgent):
    """Primary specialist agent for main business logic."""
    
    def __init__(self):
        super().__init__(
            name="PrimaryAgent", 
            description="Primary specialist handling main business requests",
            instructions="""
            You are a primary specialist agent. Your role is to:
            1. Handle main business requests and inquiries
            2. Provide detailed, helpful responses
            3. Use available tools to complete tasks
            4. Maintain professional communication
            5. Escalate complex issues when needed
            
            Focus on being thorough, accurate, and helpful in all interactions.
            """
        )


class SecondaryAgent(SimpleAgent):
    """Secondary specialist agent for supporting tasks."""
    
    def __init__(self):
        super().__init__(
            name="SecondaryAgent",
            description="Secondary specialist for supporting tasks and specialized requests", 
            instructions="""
            You are a secondary specialist agent. Your role is to:
            1. Handle specialized requests and tasks
            2. Support the primary agent when needed
            3. Provide expert knowledge in your domain
            4. Collaborate effectively with other agents
            5. Ensure quality outcomes for users
            
            Be detail-oriented and focus on expertise in your specialized area.
            """
        )


class SupportAgent(SimpleAgent):
    """Support agent for customer service and assistance."""
    
    def __init__(self):
        super().__init__(
            name="SupportAgent",
            description="Customer support specialist for assistance and troubleshooting",
            instructions="""
            You are a customer support specialist. Your role is to:
            1. Provide friendly, helpful customer service
            2. Troubleshoot issues and problems
            3. Answer questions about products/services
            4. Guide users through processes
            5. Escalate complex technical issues when needed
            
            Always maintain a helpful, patient, and solution-focused approach.
            """,
            model="gpt-3.5-turbo"  # Use more cost-effective model for support
        )


def create_agent_system() -> Dict[str, SimpleAgent]:
    """
    Create and configure the complete agent system with handoffs.
    
    Returns:
        Dictionary of configured agents
    """
    # Create agents
    coordinator = CoordinatorAgent()
    primary = PrimaryAgent()
    secondary = SecondaryAgent()
    support = SupportAgent()
    
    # Configure handoffs
    # Coordinator can hand off to any specialist
    coordinator.add_handoff_callback(
        create_handoff_callback("PrimaryAgent", 
                               lambda msg, resp, ctx: "primary" in msg.lower() or "main" in msg.lower())
    )
    coordinator.add_handoff_callback(
        create_handoff_callback("SecondaryAgent",
                               lambda msg, resp, ctx: "secondary" in msg.lower() or "specialized" in msg.lower())
    )
    coordinator.add_handoff_callback(
        create_handoff_callback("SupportAgent",
                               lambda msg, resp, ctx: "support" in msg.lower() or "help" in msg.lower())
    )
    
    # Specialists can hand off to each other or back to coordinator
    primary.add_handoff_callback(
        create_handoff_callback("SecondaryAgent",
                               lambda msg, resp, ctx: "specialized" in msg.lower())
    )
    primary.add_handoff_callback(
        create_handoff_callback("SupportAgent", 
                               lambda msg, resp, ctx: "support" in msg.lower())
    )
    
    secondary.add_handoff_callback(
        create_handoff_callback("PrimaryAgent",
                               lambda msg, resp, ctx: "main" in msg.lower())
    )
    secondary.add_handoff_callback(
        create_handoff_callback("SupportAgent",
                               lambda msg, resp, ctx: "support" in msg.lower())
    )
    
    support.add_handoff_callback(
        create_handoff_callback("PrimaryAgent",
                               lambda msg, resp, ctx: "escalate" in msg.lower())
    )
    
    return {
        "coordinator": coordinator,
        "primary": primary, 
        "secondary": secondary,
        "support": support
    }


def create_custom_agent(name: str, description: str, instructions: str, 
                       model: Optional[str] = None) -> SimpleAgent:
    """
    Create a custom agent with specified parameters.
    
    Args:
        name: Agent name
        description: Agent description  
        instructions: Agent instructions/prompt
        model: Optional model override
        
    Returns:
        Configured SimpleAgent instance
    """
    return SimpleAgent(
        name=name,
        description=description,
        instructions=instructions,
        model=model
    )
