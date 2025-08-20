"""
UI components for Multi-Agent Architecture template.
"""

import streamlit as st
import pandas as pd
from typing import Dict, List, Any, Optional

from ..core import config, db, interaction_manager, email_handler
from ..utils import system_logger


class ChatInterface:
    """Chat interface component for agent interactions."""
    
    def __init__(self):
        self.init_session_state()
    
    def init_session_state(self):
        """Initialize Streamlit session state."""
        if 'messages' not in st.session_state:
            st.session_state['messages'] = []
        if 'current_agent' not in st.session_state:
            st.session_state['current_agent'] = None
        if 'conversation_history' not in st.session_state:
            st.session_state['conversation_history'] = ""
    
    def render_chat_messages(self):
        """Render chat message history."""
        for message in st.session_state['messages']:
            with st.chat_message(message["role"]):
                st.write(message["content"])
    
    def render_chat_input(self, placeholder: str = "Type your message here...") -> Optional[str]:
        """
        Render chat input and return user input.
        
        Args:
            placeholder: Input placeholder text
            
        Returns:
            User input if provided, None otherwise
        """
        return st.chat_input(placeholder)
    
    def add_message(self, role: str, content: str):
        """
        Add a message to the chat history.
        
        Args:
            role: Message role (user/assistant)
            content: Message content
        """
        st.session_state['messages'].append({
            "role": role,
            "content": content
        })
    
    def clear_chat(self):
        """Clear chat history."""
        st.session_state['messages'] = []
        st.session_state['conversation_history'] = ""
        system_logger.info("Chat history cleared")


class ConfigurationPanel:
    """Configuration panel component."""
    
    def __init__(self):
        pass
    
    def render_api_status(self):
        """Render API configuration status."""
        st.subheader("API Configuration")
        
        # OpenAI API Key
        if config.openai_api_key:
            st.success("✅ OpenAI API Key configured")
        else:
            st.error("❌ OpenAI API Key not configured")
            st.info("Add OPENAI_API_KEY to your .env file")
    
    def render_email_status(self):
        """Render email configuration status."""
        st.subheader("Email Configuration")
        
        if config.email_enabled:
            st.success(f"✅ Email enabled ({config.email_user})")
            
            # Test email button
            if st.button("📧 Send Test Email"):
                result = email_handler.send_test_email()
                if "successfully" in result:
                    st.success("✅ Test email sent successfully!")
                else:
                    st.error(f"❌ {result}")
        else:
            st.warning("⚠️ Email sending disabled")
            st.info("Configure EMAIL_USER and EMAIL_APP_PASSWORD in .env file")
    
    def render_database_status(self):
        """Render database configuration status."""
        st.subheader("Database Configuration")
        
        try:
            # Test database connection
            test_query = "SELECT name FROM sqlite_master WHERE type='table';"
            tables = db.execute_query(test_query)
            
            if tables:
                st.success(f"✅ Database connected ({config.db_file})")
                st.info(f"Tables: {', '.join([table[0] for table in tables])}")
            else:
                st.warning("⚠️ Database connected but no tables found")
        except Exception as e:
            st.error(f"❌ Database connection failed: {e}")
    
    def render_system_info(self):
        """Render system information."""
        st.subheader("System Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("App Name", config.app_name)
            st.metric("Version", config.app_version)
        
        with col2:
            st.metric("Debug Mode", "On" if config.debug_mode else "Off")
            st.metric("Database File", config.db_file)


class DataViewer:
    """Data viewing component."""
    
    def __init__(self):
        pass
    
    def render_interactions_table(self, limit: int = 50):
        """
        Render interactions data table.
        
        Args:
            limit: Maximum number of records to display
        """
        st.subheader("Recent Interactions")
        
        try:
            df = interaction_manager.get_interactions(limit=limit)
            
            if not df.empty:
                # Display metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Interactions", len(df))
                with col2:
                    unique_agents = df['agent_type'].nunique() if 'agent_type' in df.columns else 0
                    st.metric("Active Agents", unique_agents)
                with col3:
                    if 'timestamp' in df.columns:
                        latest = df['timestamp'].iloc[0] if len(df) > 0 else "N/A"
                        st.metric("Latest Interaction", latest)
                
                # Display table
                st.dataframe(df, use_container_width=True)
                
                # Export button
                if st.button("📤 Export to CSV"):
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="💾 Download CSV",
                        data=csv,
                        file_name=f"interactions_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            else:
                st.info("No interactions found in database")
                
        except Exception as e:
            st.error(f"Error loading interactions: {e}")
    
    def render_users_table(self):
        """Render users data table."""
        st.subheader("Users")
        
        try:
            # This assumes you have a users table - adjust based on your schema
            df = db.get_records('users') if hasattr(db, 'get_records') else pd.DataFrame()
            
            if not df.empty:
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No users found in database")
                
        except Exception as e:
            st.info("Users table not available or empty")
    
    def render_custom_query(self):
        """Render custom SQL query interface."""
        st.subheader("Custom Query")
        
        with st.expander("Run Custom SQL Query"):
            query = st.text_area(
                "SQL Query",
                placeholder="SELECT * FROM interactions LIMIT 10;",
                help="Enter a SELECT query to run against the database"
            )
            
            if st.button("Run Query"):
                if query.strip().upper().startswith('SELECT'):
                    try:
                        result = db.execute_query(query)
                        if result:
                            # Convert to DataFrame for display
                            st.write("Query Results:")
                            st.write(result)
                        else:
                            st.info("Query returned no results")
                    except Exception as e:
                        st.error(f"Query error: {e}")
                else:
                    st.error("Only SELECT queries are allowed for security")


class LogViewer:
    """Log viewing component."""
    
    def __init__(self):
        pass
    
    def render_system_logs(self, height: int = 400):
        """
        Render system logs.
        
        Args:
            height: Height of log container in pixels
        """
        st.subheader("System Logs")
        
        # Log controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            log_limit = st.selectbox("Show logs", [25, 50, 100, 200], index=1)
        
        with col2:
            level_filter = st.selectbox(
                "Filter by level", 
                ["All", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
            )
        
        with col3:
            if st.button("🔄 Refresh Logs"):
                st.rerun()
        
        # Get and display logs
        filter_level = None if level_filter == "All" else level_filter
        formatted_logs = system_logger.get_formatted_logs(limit=log_limit)
        
        # Filter by level if specified
        if filter_level:
            filtered_logs = [log for log in formatted_logs if filter_level in log]
            formatted_logs = filtered_logs
        
        # Display in container
        log_container = st.container(height=height)
        with log_container:
            if formatted_logs:
                for log in formatted_logs:
                    st.text(log)
            else:
                st.info("No logs found matching criteria")
        
        # Clear logs button
        if st.button("🗑️ Clear Session Logs"):
            system_logger.clear_session_logs()
            st.success("Session logs cleared")
            st.rerun()


class ControlPanel:
    """Control panel for application management."""
    
    def __init__(self):
        pass
    
    def render_agent_controls(self, agents: Dict[str, Any]):
        """
        Render agent control interface.
        
        Args:
            agents: Dictionary of available agents
        """
        st.subheader("Agent Controls")
        
        if agents:
            # Agent selection
            agent_names = list(agents.keys())
            selected_agent = st.selectbox("Select Agent", agent_names)
            
            if selected_agent:
                agent = agents[selected_agent]
                st.info(f"Current agent: {agent.description}")
                
                # Agent actions
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("📊 View Agent Stats"):
                        # Display agent statistics
                        interactions = interaction_manager.get_interactions(agent_type=selected_agent)
                        st.metric("Total Interactions", len(interactions))
                
                with col2:
                    if st.button("🔄 Reset Agent"):
                        # Reset agent conversation history
                        if hasattr(agent, 'conversation_history'):
                            agent.conversation_history = []
                        st.success(f"Agent {selected_agent} reset")
        else:
            st.info("No agents configured")
    
    def render_database_controls(self):
        """Render database control interface."""
        st.subheader("Database Controls")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔍 Test Connection"):
                try:
                    result = db.execute_query("SELECT 1")
                    if result:
                        st.success("✅ Database connection successful")
                    else:
                        st.error("❌ Database connection failed")
                except Exception as e:
                    st.error(f"❌ Database error: {e}")
        
        with col2:
            # Dangerous operations with confirmation
            with st.expander("⚠️ Dangerous Operations"):
                st.warning("These operations cannot be undone!")
                
                if st.checkbox("I understand this will delete all data"):
                    if st.button("🗑️ Clear All Interactions"):
                        try:
                            db.clear_table('interactions')
                            st.success("All interactions cleared")
                        except Exception as e:
                            st.error(f"Error clearing interactions: {e}")
    
    def render_email_controls(self):
        """Render email control interface.""" 
        st.subheader("Email Controls")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Test email routing
            if st.button("📧 Test Email Routing"):
                test_data = {
                    'agent_type': 'TestAgent',
                    'user_input': 'Test message',
                    'agent_response': 'Test response',
                    'recipient': config.email_user or config.get('PRIMARY_EMAIL')
                }
                
                result = email_handler.send_notification('notification', test_data)
                
                if "successfully" in result:
                    st.success("✅ Test email sent successfully!")
                else:
                    st.error(f"❌ {result}")
        
        with col2:
            # Email statistics
            if st.button("📊 Email Stats"):
                # This would show email sending statistics
                st.info("Email statistics not implemented yet")


# Component instances for easy import
chat_interface = ChatInterface()
config_panel = ConfigurationPanel()
data_viewer = DataViewer()
log_viewer = LogViewer()
control_panel = ControlPanel()
