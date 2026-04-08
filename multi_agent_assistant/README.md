# Multi-Agent AI Assistant

A production-ready multi-agent AI system built with Google's Agent Development Kit (ADK) that helps users manage tasks, schedules, and information through coordinated AI agents.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ORCHESTRATOR AGENT                          │
│              (Primary Agent - Coordinates All)                  │
└─────────────────────┬───────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌───────────┐  ┌───────────┐  ┌───────────┐
│   TASK    │  │ CALENDAR  │  │   NOTES   │
│   AGENT   │  │   AGENT   │  │   AGENT   │
└─────┬─────┘  └─────┬─────┘  └─────┬─────┘
      │              │              │
      ▼              ▼              ▼
┌─────────────────────────────────────────┐
│           MCP TOOL LAYER                │
│  (Task Manager, Calendar, Notes Tools)  │
└─────────────────────┬───────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────┐
│          DATABASE LAYER                 │
│     (SQLite / AlloyDB / BigQuery)       │
└─────────────────────────────────────────┘
```

## 🚀 Features

- **Multi-Agent Coordination**: Primary orchestrator agent delegates to specialized sub-agents
- **Task Management**: Create, update, delete, and query tasks with priorities and deadlines
- **Calendar Integration**: Schedule events, check availability, manage appointments
- **Notes System**: Create, search, and organize notes with tags
- **Database Persistence**: SQLite for local dev, AlloyDB/BigQuery ready for production
- **MCP Tool Integration**: Model Context Protocol for tool connectivity
- **API-based Deployment**: FastAPI server ready for Cloud Run deployment
- **Multi-step Workflows**: Handle complex user requests across multiple agents

## 📁 Project Structure

```
multi_agent_assistant/
├── README.md
├── requirements.txt
├── setup.py
├── .env.example
├── Dockerfile
├── cloudbuild.yaml
├── config/
│   ├── __init__.py
│   └── settings.py
├── database/
│   ├── __init__.py
│   ├── models.py
│   ├── connection.py
│   └── migrations/
├── tools/
│   ├── __init__.py
│   ├── task_tools.py
│   ├── calendar_tools.py
│   ├── notes_tools.py
│   └── mcp_config.py
├── agents/
│   ├── __init__.py
│   ├── agent.py              # Main entry point (root_agent)
│   ├── task_agent.py
│   ├── calendar_agent.py
│   ├── notes_agent.py
│   └── orchestrator.py
├── api/
│   ├── __init__.py
│   ├── main.py               # FastAPI application
│   ├── routes.py
│   └── schemas.py
├── scripts/
│   ├── setup_local.py
│   ├── setup_gcp.sh
│   └── test_agents.py
└── tests/
    ├── __init__.py
    ├── test_agents.py
    └── test_tools.py
```

## 🛠️ Installation

### Prerequisites

- Python 3.10+
- Google Cloud account with billing enabled
- Google Cloud CLI installed

### Local Setup

1. Clone the repository:
```bash
cd multi_agent_assistant
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
copy .env.example .env
# Edit .env with your Google Cloud project details
```

5. Initialize the database:
```bash
python scripts/setup_local.py
```

6. Run the development server:
```bash
# Option 1: ADK Web UI
adk web agents

# Option 2: FastAPI Server
python -m api.main
```

## 🌐 Google Cloud Deployment

### Enable Required APIs

```bash
gcloud services enable \
    aiplatform.googleapis.com \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com
```

### Deploy to Cloud Run

```bash
# Using ADK CLI
adk deploy cloud_run \
    --project=$PROJECT_ID \
    --region=us-central1 \
    --service-name=multi-agent-assistant \
    agents

# Or using Cloud Build
gcloud builds submit --config=cloudbuild.yaml
```

## 📖 Usage Examples

### via ADK Terminal
```bash
adk run agents
```

### via API
```bash
# Create a task
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a task to review project proposal by Friday"}'

# Query schedule
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What meetings do I have tomorrow?"}'
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_CLOUD_PROJECT` | GCP Project ID | Required |
| `GOOGLE_CLOUD_LOCATION` | GCP Region | us-central1 |
| `GOOGLE_GENAI_USE_VERTEXAI` | Use Vertex AI | 1 |
| `MODEL_NAME` | Gemini model | gemini-2.5-flash |
| `DATABASE_URL` | Database connection | sqlite:///./data.db |

## 📚 Based on Google Cloud Codelabs

This project implements patterns from:
- [Build and deploy an ADK agent on Cloud Run](https://codelabs.developers.google.com/codelabs/production-ready-ai-with-gc/5-deploying-agents/deploy-an-adk-agent-to-cloud-run)
- [Building AI Agents with ADK Foundation](https://codelabs.developers.google.com/devsite/codelabs/build-agents-with-adk-foundation)
- [ADK with MCP for BigQuery and Maps](https://codelabs.developers.google.com/adk-mcp-bigquery-maps)
- [MCP Toolbox for Databases](https://codelabs.developers.google.com/mcp-toolbox-bigquery-dataset)

## 📝 License

MIT License
