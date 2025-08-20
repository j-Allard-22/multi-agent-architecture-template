"""
UI module for Multi-Agent Architecture template.
"""

from .components import (
    ChatInterface,
    ConfigurationPanel,
    DataViewer,
    LogViewer,
    ControlPanel,
    chat_interface,
    config_panel,
    data_viewer,
    log_viewer,
    control_panel
)

from .main_app import MultiAgentApp, main

__all__ = [
    'ChatInterface',
    'ConfigurationPanel', 
    'DataViewer',
    'LogViewer',
    'ControlPanel',
    'chat_interface',
    'config_panel',
    'data_viewer',
    'log_viewer',
    'control_panel',
    'MultiAgentApp',
    'main'
]
