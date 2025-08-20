"""
Logging utilities for Multi-Agent Architecture template.
"""

import logging
import sys
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from ..core import config


class SystemLogger:
    """Enhanced logging system for the application."""
    
    def __init__(self, name: str = "MAA"):
        self.name = name
        self.logger = logging.getLogger(name)
        self.session_logs = []
        self.setup_logging()
    
    def setup_logging(self):
        """Configure logging based on configuration."""
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Set level
        log_level = config.get('logging.level', 'INFO')
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_format = config.get('logging.formatters.console', 
                                   '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(logging.Formatter(console_format))
        self.logger.addHandler(console_handler)
        
        # File handler (if configured)
        log_file = config.get('logging.file')
        if log_file:
            try:
                # Create logs directory if needed
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.FileHandler(log_file)
                file_format = config.get('logging.formatters.file',
                                       '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s')
                file_handler.setFormatter(logging.Formatter(file_format))
                self.logger.addHandler(file_handler)
            except Exception as e:
                self.logger.warning(f"Could not setup file logging: {e}")
    
    def log_message(self, level: str, message: str, extra: Optional[Dict[str, Any]] = None):
        """
        Log a message with optional extra data.
        
        Args:
            level: Log level (debug, info, warning, error, critical)
            message: Log message
            extra: Optional extra data to include
        """
        # Add to session logs
        log_entry = {
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'level': level.upper(),
            'message': message,
            'extra': extra or {}
        }
        self.session_logs.append(log_entry)
        
        # Log with standard logger
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        
        if extra:
            formatted_extra = ' | '.join([f"{k}={v}" for k, v in extra.items()])
            log_method(f"{message} | {formatted_extra}")
        else:
            log_method(message)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.log_message('debug', message, kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.log_message('info', message, kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.log_message('warning', message, kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.log_message('error', message, kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.log_message('critical', message, kwargs)
    
    def log_agent_interaction(self, agent_name: str, user_input: str, 
                             agent_response: str, metadata: Optional[Dict[str, Any]] = None):
        """Log an agent interaction."""
        self.info(
            f"Agent interaction: {agent_name}",
            user_input=user_input[:100] + "..." if len(user_input) > 100 else user_input,
            response_length=len(agent_response),
            metadata=metadata or {}
        )
    
    def log_email_sent(self, recipient: str, subject: str, success: bool):
        """Log email sending attempt."""
        level = 'info' if success else 'error'
        status = 'sent' if success else 'failed'
        self.log_message(level, f"Email {status}: {subject}", {'recipient': recipient})
    
    def log_database_operation(self, operation: str, table: str, success: bool, 
                              details: Optional[str] = None):
        """Log database operations."""
        level = 'info' if success else 'error'
        status = 'success' if success else 'failed'
        message = f"Database {operation} on {table}: {status}"
        extra = {'operation': operation, 'table': table}
        if details:
            extra['details'] = details
        self.log_message(level, message, extra)
    
    def log_system_event(self, event_type: str, description: str, **kwargs):
        """Log system events."""
        self.info(f"System event: {event_type} - {description}", **kwargs)
    
    def get_session_logs(self, level_filter: Optional[str] = None, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get session logs with optional filtering.
        
        Args:
            level_filter: Optional level to filter by
            limit: Optional limit on number of logs returned
            
        Returns:
            List of log entries
        """
        logs = self.session_logs
        
        if level_filter:
            logs = [log for log in logs if log['level'] == level_filter.upper()]
        
        if limit:
            logs = logs[-limit:]
        
        return logs
    
    def clear_session_logs(self):
        """Clear session logs."""
        self.session_logs.clear()
        self.info("Session logs cleared")
    
    def get_formatted_logs(self, limit: int = 50) -> List[str]:
        """
        Get formatted log strings for UI display.
        
        Args:
            limit: Maximum number of logs to return
            
        Returns:
            List of formatted log strings
        """
        logs = self.get_session_logs(limit=limit)
        formatted = []
        
        for log in logs:
            timestamp = log['timestamp']
            level = log['level']
            message = log['message']
            
            # Add level emoji
            level_emoji = {
                'DEBUG': '🔍',
                'INFO': 'ℹ️',
                'WARNING': '⚠️',
                'ERROR': '❌',
                'CRITICAL': '🚨'
            }.get(level, 'ℹ️')
            
            formatted.append(f"[{timestamp}] {level_emoji} {message}")
        
        return formatted


class PerformanceLogger:
    """Logger for performance metrics and analytics."""
    
    def __init__(self, logger: SystemLogger):
        self.logger = logger
        self.metrics = {}
    
    def log_response_time(self, agent_name: str, response_time: float):
        """Log agent response time."""
        self.logger.debug(f"Response time: {agent_name}", time=response_time)
        
        # Track metrics
        if agent_name not in self.metrics:
            self.metrics[agent_name] = {'response_times': [], 'total_interactions': 0}
        
        self.metrics[agent_name]['response_times'].append(response_time)
        self.metrics[agent_name]['total_interactions'] += 1
    
    def log_database_query_time(self, query_type: str, execution_time: float):
        """Log database query performance."""
        self.logger.debug(f"Database query: {query_type}", execution_time=execution_time)
    
    def log_email_send_time(self, send_time: float, success: bool):
        """Log email sending performance."""
        self.logger.debug("Email send performance", time=send_time, success=success)
    
    def get_agent_metrics(self, agent_name: str) -> Dict[str, Any]:
        """Get performance metrics for an agent."""
        if agent_name not in self.metrics:
            return {}
        
        response_times = self.metrics[agent_name]['response_times']
        
        if not response_times:
            return self.metrics[agent_name]
        
        return {
            **self.metrics[agent_name],
            'avg_response_time': sum(response_times) / len(response_times),
            'min_response_time': min(response_times),
            'max_response_time': max(response_times)
        }
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get all performance metrics."""
        return {agent: self.get_agent_metrics(agent) for agent in self.metrics.keys()}


# Global logger instances
system_logger = SystemLogger()
performance_logger = PerformanceLogger(system_logger)
