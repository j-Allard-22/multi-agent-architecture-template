"""
Multi-Agent Architecture Template Application

This is the main entry point for the Multi-Agent Architecture template.
It provides a generic, reusable framework for building multi-agent systems
with Streamlit UI, database integration, and email notifications.

Usage:
    streamlit run app.py

Configuration:
    Copy config/.env.template to config/.env and fill in your values.
    Modify config/settings.yaml for application-specific settings.

Customization:
    - Create custom agents in src/agents/specialized_agents.py
    - Modify UI components in src/ui/components.py
    - Add custom tools and functions to agent classes
    - Extend database schema in config/settings.yaml
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import and run the main application
from src.ui.main_app import main

if __name__ == "__main__":
    main()
