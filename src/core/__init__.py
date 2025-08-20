"""
Core module for Multi-Agent Architecture template.
"""

from .config import config
from .database import db, interaction_manager, user_manager, DatabaseManager, InteractionManager, UserManager
from .email_handler import email_handler, email_router, EmailHandler, EmailRouter

__all__ = [
    'config',
    'db',
    'interaction_manager', 
    'user_manager',
    'email_handler',
    'email_router',
    'DatabaseManager',
    'InteractionManager',
    'UserManager', 
    'EmailHandler',
    'EmailRouter'
]
