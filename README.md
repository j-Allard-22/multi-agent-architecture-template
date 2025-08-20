# Multi-Agent Architecture Template

A comprehensive, reusable template for building Multi-Agent Architecture applications with Streamlit, database integration, email notifications, and modular agent systems.

## 🚀 Features

- **Multi-Agent System**: Configurable agent roles with specialized behaviors
- **Streamlit UI**: Modern web interface with chat, data views, and controls
- **Database Integration**: SQLite database with ORM-like functionality
- **Email Automation**: SMTP integration for notifications and routing
- **Modular Architecture**: Easily extensible and customizable components
- **Configuration Management**: Environment-based and YAML configuration
- **Logging System**: Comprehensive logging with UI display
- **Data Extraction**: Built-in utilities for text parsing and analysis
- **Test Coverage**: Unit tests for core functionality

## 📁 Project Structure

```
MAA-generic/
├── .github/
│   └── copilot-instructions.md          # GitHub Copilot instructions
├── src/
│   ├── agents/                          # Agent system
│   │   ├── __init__.py
│   │   ├── base_agent.py               # Base agent classes
│   │   └── specialized_agents.py       # Specialized agent implementations
│   ├── core/                           # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py                   # Configuration management
│   │   ├── database.py                 # Database operations
│   │   └── email_handler.py            # Email functionality
│   ├── ui/                             # User interface
│   │   ├── __init__.py
│   │   ├── components.py               # Reusable UI components
│   │   └── main_app.py                 # Main Streamlit application
│   ├── utils/                          # Utilities
│   │   ├── __init__.py
│   │   ├── data_extraction.py          # Data parsing utilities
│   │   └── logging.py                  # Logging system
│   └── __init__.py
├── config/
│   ├── .env.template                   # Environment variables template
│   └── settings.yaml                   # Application configuration
├── tests/
│   ├── __init__.py
│   ├── test_agents.py                  # Agent tests
│   └── test_database.py               # Database tests
├── app.py                              # Main application entry point
├── requirements.txt                    # Python dependencies
├── setup.py                           # Package setup
└── README.md                          # This file
```

## 🛠️ Quick Start

### 1. Installation

```bash
# Clone or copy the template to your project directory
cd your-project-directory

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment variables
cp config/.env.template config/.env
```

### 2. Configuration

Edit `config/.env` with your actual values:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Email (optional)
EMAIL_USER=your_email@gmail.com
EMAIL_APP_PASSWORD=your_app_password_here

# Database
DB_FILE=data.db

# Application
APP_NAME=Your App Name
DEBUG_MODE=false
```

Customize `config/settings.yaml` for your specific needs:

```yaml
app:
  name: "Your Multi-Agent App"
  description: "Description of your application"

agents:
  types:
    your_agent:
      name: "YourAgent"
      description: "Your specialized agent"
      model: "gpt-4"
```

### 3. Run the Application

```bash
# Start the Streamlit application
streamlit run app.py

# Or run directly
python app.py
```

The application will be available at `http://localhost:8501`

## 🤖 Agent System

### Creating Custom Agents

```python
from src.agents import SimpleAgent, create_custom_agent

# Method 1: Using the factory function
custom_agent = create_custom_agent(
    name="CustomAgent",
    description="My custom agent for specific tasks",
    instructions="You are a specialist in...",
    model="gpt-4"
)

# Method 2: Extending SimpleAgent
class MyCustomAgent(SimpleAgent):
    def __init__(self):
        super().__init__(
            name="MyCustomAgent",
            description="Custom agent with special functionality",
            instructions="Your custom instructions here..."
        )
    
    async def process_message(self, message, context=None):
        # Add custom logic before/after processing
        response = await super().process_message(message, context)
        # Additional custom processing
        return response
```

### Agent Handoffs

Configure agent handoffs to transfer conversations between specialists:

```python
from src.agents import create_handoff_callback

# Create condition-based handoff
def should_handoff_to_specialist(message, response, context):
    return "technical" in message.lower()

agent.add_handoff_callback(
    create_handoff_callback("TechnicalAgent", should_handoff_to_specialist)
)
```

### Agent Tools

Add custom tools to agents:

```python
from src.agents import function_tool

@function_tool
def custom_tool(param1: str, param2: int) -> str:
    """Your custom tool description."""
    # Tool implementation
    return f"Result: {param1} + {param2}"

agent.add_tool(custom_tool)
```

## 🗄️ Database Operations

### Basic Operations

```python
from src.core import db, interaction_manager

# Insert data
record_id = db.insert_record('your_table', {
    'field1': 'value1',
    'field2': 'value2'
})

# Query data
df = db.get_records('your_table', 'field1 = ?', ('value1',))

# Log interactions
interaction_manager.log_interaction(
    agent_type="YourAgent",
    user_input="User's message",
    agent_response="Agent's response",
    metadata={"custom": "data"}
)
```

### Custom Database Schema

Add your tables to `config/settings.yaml`:

```yaml
database:
  tables:
    - name: "your_custom_table"
      fields:
        - "id INTEGER PRIMARY KEY AUTOINCREMENT"
        - "name TEXT NOT NULL"
        - "data TEXT"
        - "created_at TEXT NOT NULL"
```

## 📧 Email Integration

### Basic Email Sending

```python
from src.core import email_handler, email_router

# Direct email
result = email_handler.send_email(
    to_email="recipient@example.com",
    subject="Your Subject",
    body="<h1>HTML Email Content</h1>",
    html=True
)

# Routed email
result = email_router.route_email(
    route_type="notification",
    subject="System Notification", 
    body="Notification content",
    data={"key": "value"}
)

# Template-based notification
result = email_handler.send_notification(
    notification_type="welcome",
    data={
        "name": "User Name",
        "recipient": "user@example.com"
    }
)
```

### Custom Email Routing

Configure email routing in your `.env` file:

```env
PRIMARY_EMAIL=primary@yourcompany.com
SUPPORT_EMAIL=support@yourcompany.com
SALES_EMAIL=sales@yourcompany.com
```

## 🎨 UI Customization

### Custom UI Components

```python
import streamlit as st
from src.ui.components import ChatInterface

class CustomChatInterface(ChatInterface):
    def render_custom_sidebar(self):
        with st.sidebar:
            st.header("Custom Controls")
            # Your custom UI elements
            
    def render_custom_metrics(self):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Custom Metric 1", "Value 1")
        # Add more metrics
```

### Extending the Main App

```python
from src.ui.main_app import MultiAgentApp

class CustomMultiAgentApp(MultiAgentApp):
    def render_custom_content(self):
        # Add your custom pages/content
        st.header("Custom Feature")
        # Implementation
        
    def run(self):
        # Call parent run or implement custom flow
        super().run()
        # Add custom functionality
```

## 🔧 Advanced Configuration

### Custom Data Extractors

```python
from src.utils import data_extractor

# Add custom patterns
data_extractor.add_custom_pattern('priority', r'(high|medium|low)\s+priority')

# Extract custom fields
result = data_extractor.extract_field(text, 'priority')

# Custom extraction
def extract_custom_data(text):
    custom_data = data_extractor.extract_custom_field(
        text, 
        r'project\s+(\w+)',
        flags=re.IGNORECASE
    )
    return custom_data
```

### Custom Logging

```python
from src.utils import system_logger

# Custom log events
system_logger.log_system_event(
    event_type="custom_event",
    description="Something important happened",
    user_id=123,
    additional_data="extra info"
)

# Custom metrics
from src.utils import performance_logger

performance_logger.log_response_time("CustomAgent", 1.5)
metrics = performance_logger.get_agent_metrics("CustomAgent")
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_agents.py

# Run with coverage
python -m pytest tests/ --cov=src/
```

### Writing Custom Tests

```python
import pytest
from src.agents import SimpleAgent

class TestCustomAgent:
    @pytest.mark.asyncio
    async def test_custom_functionality(self):
        agent = SimpleAgent("TestAgent", "Test", "Test instructions")
        response = await agent.process_message("test message")
        assert isinstance(response, str)
        assert len(response) > 0
```

## 🚀 Deployment

### Local Development

```bash
# Development mode with auto-reload
streamlit run app.py --server.runOnSave=true

# Custom port
streamlit run app.py --server.port=8502
```

### Production Deployment

1. **Streamlit Cloud**: Push to GitHub and deploy via Streamlit Cloud
2. **Docker**: Create a Dockerfile for containerized deployment
3. **VPS/Cloud**: Use services like AWS, Google Cloud, or DigitalOcean

Example Dockerfile:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

## 🔌 Integration Examples

### OpenAI Integration

Replace the placeholder response generation in `src/agents/base_agent.py`:

```python
import openai
from src.core import config

async def _generate_response(self, message, context=None):
    client = openai.AsyncOpenAI(api_key=config.openai_api_key)
    
    response = await client.chat.completions.create(
        model=self.model,
        messages=[
            {"role": "system", "content": self.instructions},
            *self.conversation_history,
            {"role": "user", "content": message}
        ]
    )
    
    return response.choices[0].message.content
```

### External API Integration

```python
import httpx

@function_tool
async def fetch_external_data(query: str) -> str:
    """Fetch data from external API."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.example.com/search?q={query}")
        return response.json()
```

## 📚 Best Practices

1. **Configuration**: Keep sensitive data in environment variables
2. **Error Handling**: Use try-catch blocks and proper logging
3. **Testing**: Write tests for custom functionality
4. **Documentation**: Document custom agents and tools
5. **Security**: Validate user inputs and sanitize data
6. **Performance**: Monitor agent response times and optimize
7. **Modularity**: Keep components loosely coupled and reusable

## 🆘 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed and paths are correct
2. **Database Issues**: Check file permissions and path accessibility
3. **Email Problems**: Verify SMTP settings and app passwords
4. **Agent Responses**: Check OpenAI API key and rate limits

### Debug Mode

Enable debug mode in your `.env` file:

```env
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

This will show additional information in the UI and logs.

## 🤝 Contributing

1. Fork the template repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Update documentation
6. Submit a pull request

## 📄 License

This template is provided as-is for educational and development purposes. Customize the license based on your needs.

## 🔗 Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [SQLite Documentation](https://sqlite.org/docs.html)
- [Python AsyncIO Guide](https://docs.python.org/3/library/asyncio.html)

---

Built with ❤️ for the Multi-Agent Architecture community.
