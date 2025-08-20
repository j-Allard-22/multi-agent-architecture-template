"""
Main Streamlit application for Multi-Agent Architecture template.
"""

import streamlit as st
import asyncio
from typing import Dict, Any

from ..agents import create_agent_system, agent_runner
from ..core import config, db
from ..utils import system_logger
from .components import (
    chat_interface,
    config_panel, 
    data_viewer,
    log_viewer,
    control_panel
)


class MultiAgentApp:
    """Main application class."""
    
    def __init__(self):
        self.agents = {}
        self.setup_page_config()
        self.init_app()
    
    def setup_page_config(self):
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title=config.app_name,
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def init_app(self):
        """Initialize the application."""
        # Initialize database
        if not db.init_database():
            st.error("Failed to initialize database. Check configuration.")
            return
        
        # Create agent system
        self.agents = create_agent_system()
        
        # Register agents with runner
        for agent in self.agents.values():
            agent_runner.register_agent(agent)
        
        # Set default agent
        if self.agents:
            default_agent = list(self.agents.keys())[0]
            agent_runner.set_current_agent(default_agent)
        
        system_logger.info("Application initialized", 
                          agents=list(self.agents.keys()),
                          database=config.db_file)
    
    def render_header(self):
        """Render application header."""
        st.title(f"🤖 {config.app_name}")
        st.markdown(f"*Version {config.app_version}*")
        
        if config.debug_mode:
            st.warning("⚠️ Running in debug mode")
    
    def render_sidebar(self):
        """Render application sidebar."""
        with st.sidebar:
            st.header("Configuration")
            
            # Configuration status
            with st.expander("📋 System Status", expanded=True):
                config_panel.render_api_status()
                config_panel.render_email_status()
                config_panel.render_database_status()
            
            # Agent selection
            st.header("Agent Control")
            if self.agents:
                agent_names = list(self.agents.keys())
                selected_agent = st.selectbox(
                    "Active Agent",
                    agent_names,
                    index=0,
                    help="Select which agent to use for conversations"
                )
                
                if selected_agent:
                    agent_runner.set_current_agent(selected_agent)
                    agent = self.agents[selected_agent]
                    st.info(f"**{agent.name}**\n\n{agent.description}")
            else:
                st.error("No agents available")
            
            # Control buttons
            st.header("Controls")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔄 Reset Chat"):
                    chat_interface.clear_chat()
                    st.success("Chat cleared")
                    st.rerun()
            
            with col2:
                if st.button("📊 View Data"):
                    st.session_state['show_data'] = True
                    st.rerun()
    
    def render_main_content(self):
        """Render main content area."""
        # Check if showing data view
        if st.session_state.get('show_data', False):
            self.render_data_view()
            return
        
        # Main chat interface
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.header("💬 Chat Interface")
            
            # Display chat messages
            chat_interface.render_chat_messages()
            
            # Chat input
            user_input = chat_interface.render_chat_input(
                "Ask me anything or describe what you need help with..."
            )
            
            if user_input:
                asyncio.run(self.process_user_message(user_input))
                st.rerun()
        
        with col2:
            st.header("📊 System Info")
            
            # System information
            with st.expander("System Status", expanded=True):
                config_panel.render_system_info()
            
            # Recent activity
            with st.expander("Recent Activity"):
                try:
                    recent_interactions = data_viewer.render_interactions_table(limit=5)
                except:
                    st.info("No recent activity")
    
    def render_data_view(self):
        """Render data management view."""
        col1, col2 = st.columns([3, 1])
        
        with col2:
            if st.button("🔙 Back to Chat"):
                st.session_state['show_data'] = False
                st.rerun()
        
        with col1:
            st.header("📊 Data Management")
        
        # Create tabs for different data views
        tab1, tab2, tab3, tab4 = st.tabs(["Interactions", "Logs", "Controls", "Query"])
        
        with tab1:
            data_viewer.render_interactions_table()
        
        with tab2:
            log_viewer.render_system_logs()
        
        with tab3:
            control_panel.render_agent_controls(self.agents)
            control_panel.render_database_controls()
            control_panel.render_email_controls()
        
        with tab4:
            data_viewer.render_custom_query()
    
    async def process_user_message(self, user_input: str):
        """
        Process user message through agent system.
        
        Args:
            user_input: User's input message
        """
        try:
            # Add user message to chat
            chat_interface.add_message("user", user_input)
            
            # Show processing indicator
            with st.spinner('Processing your message...'):
                # Process through agent runner
                response = await agent_runner.run(user_input)
            
            # Add agent response to chat
            chat_interface.add_message("assistant", response)
            
            # Log the interaction
            system_logger.log_agent_interaction(
                agent_runner.current_agent.name if agent_runner.current_agent else "Unknown",
                user_input,
                response
            )
            
        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            system_logger.error(error_msg)
            
            # Show error to user
            chat_interface.add_message("assistant", 
                                     "I apologize, but I encountered an error processing your message. Please try again.")
    
    def run(self):
        """Run the main application."""
        try:
            self.render_header()
            self.render_sidebar()
            self.render_main_content()
            
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            system_logger.critical(f"Application error: {str(e)}")
            
            # Show debug info if in debug mode
            if config.debug_mode:
                st.exception(e)


def main():
    """Main application entry point."""
    app = MultiAgentApp()
    app.run()


if __name__ == "__main__":
    main()
