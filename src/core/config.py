"""
Core configuration management for Multi-Agent Architecture template.
"""

import os
import yaml
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from pathlib import Path

class Config:
    """Configuration manager for the application."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self._settings = {}
        self._env_vars = {}
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment and YAML files."""
        # Load environment variables
        env_file = self.config_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file, override=True)
        
        # Load YAML settings
        settings_file = self.config_dir / "settings.yaml"
        if settings_file.exists():
            with open(settings_file, 'r') as f:
                self._settings = yaml.safe_load(f) or {}
        
        # Store environment variables
        self._env_vars = dict(os.environ)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        First checks environment variables, then YAML settings.
        
        Args:
            key: Configuration key (supports dot notation for nested values)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        # Check environment variables first
        env_key = key.upper().replace('.', '_')
        if env_key in self._env_vars:
            return self._env_vars[env_key]
        
        # Check YAML settings with dot notation support
        value = self._settings
        for part in key.split('.'):
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default
        
        return value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get an entire configuration section."""
        return self._settings.get(section, {})
    
    def set(self, key: str, value: Any):
        """Set a configuration value (runtime only)."""
        keys = key.split('.')
        current = self._settings
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    @property
    def app_name(self) -> str:
        """Get application name."""
        return self.get('app.name', 'Multi-Agent App')
    
    @property
    def app_version(self) -> str:
        """Get application version."""
        return self.get('app.version', '1.0.0')
    
    @property
    def openai_api_key(self) -> Optional[str]:
        """Get OpenAI API key."""
        return self.get('OPENAI_API_KEY')
    
    @property
    def email_user(self) -> Optional[str]:
        """Get email user."""
        return self.get('EMAIL_USER')
    
    @property
    def email_password(self) -> Optional[str]:
        """Get email password."""
        return self.get('EMAIL_APP_PASSWORD')
    
    @property
    def email_enabled(self) -> bool:
        """Check if email is enabled."""
        return bool(self.email_user and self.email_password)
    
    @property
    def db_file(self) -> str:
        """Get database file path."""
        return self.get('DB_FILE', 'data.db')
    
    @property
    def debug_mode(self) -> bool:
        """Check if debug mode is enabled."""
        debug = self.get('DEBUG_MODE', 'false')
        return str(debug).lower() in ('true', '1', 'yes', 'on')

# Global configuration instance
config = Config()
