"""
Base agent classes for Multi-Agent Architecture template.
"""

from typing import Dict, List, Any, Optional, Callable
from abc import ABC, abstractmethod
import asyncio
from datetime import datetime

from ..core import config, interaction_manager, email_router


class BaseAgent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, name: str, description: str, model: Optional[str] = None):
        self.name = name
        self.description = description
        self.model = model or config.get('agents.default_model', 'gpt-4')
        self.conversation_history = []
        self.tools = []
        self.handoff_callbacks = []
        
    @abstractmethod
    async def process_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Process a user message and return response."""
        pass
    
    def add_tool(self, tool: Callable):
        """Add a tool function to this agent."""
        self.tools.append(tool)
    
    def add_handoff_callback(self, callback: Callable):
        """Add a handoff callback function."""
        self.handoff_callbacks.append(callback)
    
    def log_interaction(self, user_input: str, agent_response: str, metadata: Optional[Dict[str, Any]] = None):
        """Log an interaction to the database."""
        interaction_manager.log_interaction(
            agent_type=self.name,
            user_input=user_input,
            agent_response=agent_response,
            metadata=metadata or {}
        )
    
    def send_notification(self, notification_type: str, data: Dict[str, Any]) -> str:
        """Send email notification."""
        data.update({
            'agent_type': self.name,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        return email_router.route_email(notification_type, 
                                      f"New {self.name} Interaction", 
                                      "", data)


class SimpleAgent(BaseAgent):
    """Simple agent implementation for basic use cases."""
    
    def __init__(self, name: str, description: str, instructions: str, 
                 model: Optional[str] = None):
        super().__init__(name, description, model)
        self.instructions = instructions
    
    async def process_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Process message with simple response logic."""
        # Store conversation
        self.conversation_history.append({
            'role': 'user',
            'content': message
        })
        
        # Simple response (can be extended with actual AI integration)
        response = await self._generate_response(message, context)
        
        # Store response
        self.conversation_history.append({
            'role': 'assistant', 
            'content': response
        })
        
        # Log interaction
        self.log_interaction(message, response, context)
        
        # Execute handoff callbacks
        for callback in self.handoff_callbacks:
            try:
                await callback(self, message, response, context)
            except Exception as e:
                print(f"Handoff callback error: {e}")
        
        return response
    
    async def _generate_response(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate response (placeholder for AI integration)."""
        # This is a placeholder. In a real implementation, you would:
        # 1. Use OpenAI API with the agent's instructions and model
        # 2. Include conversation history and context
        # 3. Execute any available tools
        
        return f"[{self.name}] Thank you for your message: '{message}'. This is a template response. Please integrate with your preferred AI service."


class AgentRunner:
    """Runner for managing agent execution and handoffs."""
    
    def __init__(self):
        self.agents = {}
        self.current_agent = None
        self.global_context = {}
    
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the runner."""
        self.agents[agent.name] = agent
    
    def set_current_agent(self, agent_name: str):
        """Set the current active agent."""
        if agent_name in self.agents:
            self.current_agent = self.agents[agent_name]
        else:
            raise ValueError(f"Agent '{agent_name}' not registered")
    
    async def run(self, message: str, agent_name: Optional[str] = None) -> str:
        """Run a message through the specified or current agent."""
        if agent_name:
            self.set_current_agent(agent_name)
        
        if not self.current_agent:
            return "No agent selected. Please specify an agent name."
        
        try:
            response = await self.current_agent.process_message(message, self.global_context)
            return response
        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            print(error_msg)
            return error_msg
    
    def update_context(self, key: str, value: Any):
        """Update global context."""
        self.global_context[key] = value
    
    def get_agent_list(self) -> List[str]:
        """Get list of registered agent names."""
        return list(self.agents.keys())


def function_tool(func: Callable) -> Callable:
    """Decorator to mark functions as agent tools."""
    setattr(func, '_is_agent_tool', True)
    return func


def create_handoff_callback(target_agent_name: str, condition_check: Optional[Callable] = None):
    """Create a handoff callback to transfer control to another agent."""
    async def handoff_callback(current_agent: BaseAgent, message: str, 
                             response: str, context: Optional[Dict[str, Any]] = None):
        if condition_check and not condition_check(message, response, context):
            return
            
        # Log the handoff
        print(f"Handoff: {current_agent.name} -> {target_agent_name}")
        
        # You can implement additional handoff logic here
        # For example, updating context, sending notifications, etc.
        
    return handoff_callback


# Global agent runner instance
agent_runner = AgentRunner()
