"""
Database management for Multi-Agent Architecture template.
"""

import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

from .config import config


class DatabaseManager:
    """Generic database manager for the application."""
    
    def __init__(self, db_file: Optional[str] = None):
        self.db_file = db_file or config.db_file
        self.init_database()
    
    def init_database(self) -> bool:
        """Initialize database and create tables based on configuration."""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # Get table definitions from config
            tables = config.get_section('database').get('tables', [])
            
            for table in tables:
                table_name = table['name']
                fields = table['fields']
                
                # Create table SQL
                fields_sql = ', '.join(fields)
                sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({fields_sql})"
                
                cursor.execute(sql)
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Database initialization error: {e}")
            return False
    
    def execute_query(self, query: str, params: tuple = ()) -> Any:
        """Execute a SQL query and return results."""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
            else:
                conn.commit()
                result = cursor.lastrowid
            
            conn.close()
            return result
            
        except Exception as e:
            print(f"Database query error: {e}")
            return None
    
    def insert_record(self, table: str, data: Dict[str, Any]) -> Optional[int]:
        """Insert a record into the specified table."""
        fields = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        values = tuple(data.values())
        
        query = f"INSERT INTO {table} ({fields}) VALUES ({placeholders})"
        return self.execute_query(query, values)
    
    def get_records(self, table: str, where: str = "", params: tuple = ()) -> pd.DataFrame:
        """Retrieve records from a table as a DataFrame."""
        query = f"SELECT * FROM {table}"
        if where:
            query += f" WHERE {where}"
        query += " ORDER BY id DESC"
        
        try:
            conn = sqlite3.connect(self.db_file)
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            return df
        except Exception as e:
            print(f"Error retrieving records: {e}")
            return pd.DataFrame()
    
    def update_record(self, table: str, data: Dict[str, Any], where: str, params: tuple = ()) -> bool:
        """Update records in a table."""
        set_clause = ', '.join([f"{k} = ?" for k in data.keys()])
        values = tuple(data.values()) + params
        
        query = f"UPDATE {table} SET {set_clause} WHERE {where}"
        result = self.execute_query(query, values)
        return result is not None
    
    def delete_records(self, table: str, where: str, params: tuple = ()) -> bool:
        """Delete records from a table."""
        query = f"DELETE FROM {table} WHERE {where}"
        result = self.execute_query(query, params)
        return result is not None
    
    def clear_table(self, table: str) -> bool:
        """Clear all records from a table."""
        query = f"DELETE FROM {table}"
        result = self.execute_query(query)
        return result is not None


class InteractionManager:
    """Manager for user interactions and conversations."""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def log_interaction(self, agent_type: str, user_input: str, 
                       agent_response: str, metadata: Optional[Dict[str, Any]] = None) -> Optional[int]:
        """Log an interaction between user and agent."""
        data = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'agent_type': agent_type,
            'user_input': user_input,
            'agent_response': agent_response,
            'metadata': str(metadata or {})
        }
        
        return self.db.insert_record('interactions', data)
    
    def get_interactions(self, agent_type: Optional[str] = None, limit: int = 100) -> pd.DataFrame:
        """Retrieve interaction history."""
        if agent_type:
            return self.db.get_records('interactions', 
                                     'agent_type = ?', (agent_type,))
        else:
            return self.db.get_records('interactions')
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get recent conversation history formatted for chat display."""
        df = self.get_interactions(limit=limit)
        
        history = []
        for _, row in df.iterrows():
            history.extend([
                {'role': 'user', 'content': row['user_input']},
                {'role': 'assistant', 'content': row['agent_response']}
            ])
        
        return history[-limit*2:] if history else []


class UserManager:
    """Manager for user data and profiles."""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def create_user(self, name: str, email: Optional[str] = None) -> Optional[int]:
        """Create a new user record."""
        data = {
            'name': name,
            'email': email or '',
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'last_activity': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return self.db.insert_record('users', data)
    
    def update_user_activity(self, user_id: int):
        """Update user's last activity timestamp."""
        data = {'last_activity': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        return self.db.update_record('users', data, 'id = ?', (user_id,))
    
    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        df = self.db.get_records('users', 'id = ?', (user_id,))
        return df.iloc[0].to_dict() if not df.empty else None
    
    def get_users(self) -> pd.DataFrame:
        """Get all users."""
        return self.db.get_records('users')


# Global database instance
db = DatabaseManager()
interaction_manager = InteractionManager(db)
user_manager = UserManager(db)
