"""
FastAPI application for Multi-Agent Assistant.
Provides REST API endpoints and serves the agent.
"""
import os
import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from database import init_db
from .routes import router, tasks_router, events_router, notes_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# Application Lifecycle
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    logger.info("Starting Multi-Agent Assistant API...")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Multi-Agent Assistant API...")


# ============================================================================
# Create FastAPI Application
# ============================================================================

app = FastAPI(
    title="Multi-Agent AI Assistant",
    description="""
    A multi-agent AI system that helps users manage tasks, schedules, and information.
    
    ## Features
    
    * **Task Management**: Create, update, and organize tasks with priorities and deadlines
    * **Calendar**: Schedule events, check availability, manage appointments
    * **Notes**: Create, search, and organize notes with tags and folders
    * **AI Chat**: Natural language interface powered by Google's ADK and Gemini
    
    ## Architecture
    
    The system uses a primary orchestrator agent that coordinates three specialist agents:
    - Task Agent: Manages tasks and to-dos
    - Calendar Agent: Handles scheduling and events
    - Notes Agent: Manages notes and information
    """,
    version="1.0.0",
    lifespan=lifespan
)


# ============================================================================
# Middleware
# ============================================================================

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Include Routers
# ============================================================================

app.include_router(router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")
app.include_router(events_router, prefix="/api/v1")
app.include_router(notes_router, prefix="/api/v1")


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Multi-Agent AI Assistant",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
        "chat": "/api/v1/chat"
    }


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """Run the API server."""
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    main()
