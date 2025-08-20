"""
Tests for database functionality.
"""

import pytest
import tempfile
import os
from src.core.database import DatabaseManager, InteractionManager, UserManager


class TestDatabaseManager:
    """Test DatabaseManager functionality."""
    
    def setup_method(self):
        """Set up test database for each test."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db_path = self.temp_db.name
        
        # Create test database manager
        self.db = DatabaseManager(self.db_path)
    
    def teardown_method(self):
        """Clean up after each test."""
        # Remove temporary database file
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_database_initialization(self):
        """Test database initialization."""
        assert os.path.exists(self.db_path)
        
        # Test that we can execute a simple query
        result = self.db.execute_query("SELECT 1")
        assert result == [(1,)]
    
    def test_insert_record(self):
        """Test inserting records."""
        # First ensure the interactions table exists
        self.db.execute_query("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                value TEXT
            )
        """)
        
        # Insert a record
        data = {'name': 'test', 'value': 'test_value'}
        record_id = self.db.insert_record('test_table', data)
        
        assert record_id is not None
        assert isinstance(record_id, int)
    
    def test_get_records(self):
        """Test retrieving records."""
        # Create test table and insert data
        self.db.execute_query("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                value TEXT
            )
        """)
        
        # Insert test data
        self.db.insert_record('test_table', {'name': 'test1', 'value': 'value1'})
        self.db.insert_record('test_table', {'name': 'test2', 'value': 'value2'})
        
        # Retrieve records
        df = self.db.get_records('test_table')
        
        assert len(df) == 2
        assert 'name' in df.columns
        assert 'value' in df.columns
    
    def test_update_record(self):
        """Test updating records."""
        # Create test table and insert data
        self.db.execute_query("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                value TEXT
            )
        """)
        
        record_id = self.db.insert_record('test_table', {'name': 'test', 'value': 'original'})
        
        # Update the record
        result = self.db.update_record(
            'test_table',
            {'value': 'updated'},
            'id = ?',
            (record_id,)
        )
        
        assert result is True
        
        # Verify update
        df = self.db.get_records('test_table', 'id = ?', (record_id,))
        assert df.iloc[0]['value'] == 'updated'
    
    def test_delete_records(self):
        """Test deleting records."""
        # Create test table and insert data
        self.db.execute_query("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                value TEXT
            )
        """)
        
        record_id = self.db.insert_record('test_table', {'name': 'test', 'value': 'to_delete'})
        
        # Delete the record
        result = self.db.delete_records('test_table', 'id = ?', (record_id,))
        
        assert result is True
        
        # Verify deletion
        df = self.db.get_records('test_table', 'id = ?', (record_id,))
        assert len(df) == 0


class TestInteractionManager:
    """Test InteractionManager functionality."""
    
    def setup_method(self):
        """Set up test database for each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db_path = self.temp_db.name
        
        self.db = DatabaseManager(self.db_path)
        self.interaction_manager = InteractionManager(self.db)
        
        # Create interactions table
        self.db.execute_query("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                agent_type TEXT NOT NULL,
                user_input TEXT,
                agent_response TEXT,
                metadata TEXT
            )
        """)
    
    def teardown_method(self):
        """Clean up after each test."""
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_log_interaction(self):
        """Test logging interactions."""
        interaction_id = self.interaction_manager.log_interaction(
            agent_type="TestAgent",
            user_input="Hello",
            agent_response="Hi there!",
            metadata={"test": "value"}
        )
        
        assert interaction_id is not None
        
        # Verify the interaction was logged
        df = self.interaction_manager.get_interactions()
        assert len(df) == 1
        assert df.iloc[0]['agent_type'] == 'TestAgent'
        assert df.iloc[0]['user_input'] == 'Hello'
        assert df.iloc[0]['agent_response'] == 'Hi there!'
    
    def test_get_interactions_filtered(self):
        """Test getting filtered interactions."""
        # Log multiple interactions
        self.interaction_manager.log_interaction("Agent1", "Input1", "Response1")
        self.interaction_manager.log_interaction("Agent2", "Input2", "Response2")
        self.interaction_manager.log_interaction("Agent1", "Input3", "Response3")
        
        # Get interactions for specific agent
        df = self.interaction_manager.get_interactions(agent_type="Agent1")
        assert len(df) == 2
        
        # Get all interactions
        df_all = self.interaction_manager.get_interactions()
        assert len(df_all) == 3
    
    def test_get_conversation_history(self):
        """Test getting conversation history."""
        # Log some interactions
        self.interaction_manager.log_interaction("TestAgent", "Hello", "Hi!")
        self.interaction_manager.log_interaction("TestAgent", "How are you?", "I'm good!")
        
        history = self.interaction_manager.get_conversation_history(limit=10)
        
        assert isinstance(history, list)
        assert len(history) == 4  # 2 interactions = 4 messages (user + assistant each)
        
        # Check message format
        assert history[0]['role'] == 'user'
        assert history[1]['role'] == 'assistant'


if __name__ == "__main__":
    pytest.main([__file__])
