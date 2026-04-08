"""
API schemas for request/response models.
"""
from datetime import datetime, date, time
from typing import Optional, List, Any
from pydantic import BaseModel, Field


# ============================================================================
# Chat Schemas
# ============================================================================

class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., description="User's message to the assistant")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str = Field(..., description="Assistant's response")
    session_id: str = Field(..., description="Session ID for this conversation")
    agent_used: Optional[str] = Field(None, description="Name of the agent that handled the request")


# ============================================================================
# Task Schemas
# ============================================================================

class TaskCreate(BaseModel):
    """Schema for creating a task."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: str = Field("medium", pattern="^(low|medium|high|urgent)$")
    due_date: Optional[date] = None
    due_time: Optional[time] = None
    estimated_hours: Optional[int] = None
    tags: Optional[List[str]] = None


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    status: Optional[str] = Field(None, pattern="^(todo|in_progress|blocked|done|cancelled)$")
    due_date: Optional[date] = None
    due_time: Optional[time] = None


class TaskResponse(BaseModel):
    """Schema for task response."""
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    due_date: Optional[str]
    due_time: Optional[str]
    tags: List[str]
    created_at: str
    updated_at: str


# ============================================================================
# Event Schemas
# ============================================================================

class EventCreate(BaseModel):
    """Schema for creating an event."""
    title: str = Field(..., min_length=1, max_length=255)
    start_date: date
    start_time: time
    end_date: Optional[date] = None
    end_time: Optional[time] = None
    description: Optional[str] = None
    location: Optional[str] = None
    all_day: bool = False
    reminder_minutes: int = 15
    attendees: Optional[List[str]] = None


class EventUpdate(BaseModel):
    """Schema for updating an event."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    start_date: Optional[date] = None
    start_time: Optional[time] = None
    end_date: Optional[date] = None
    end_time: Optional[time] = None
    description: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(scheduled|confirmed|tentative|cancelled)$")


class EventResponse(BaseModel):
    """Schema for event response."""
    id: int
    title: str
    description: Optional[str]
    location: Optional[str]
    start_date: str
    start_time: str
    end_date: str
    end_time: str
    all_day: bool
    status: str
    created_at: str


# ============================================================================
# Note Schemas
# ============================================================================

class NoteCreate(BaseModel):
    """Schema for creating a note."""
    title: str = Field(..., min_length=1, max_length=255)
    content: Optional[str] = None
    folder: Optional[str] = None
    tags: Optional[List[str]] = None
    is_pinned: bool = False


class NoteUpdate(BaseModel):
    """Schema for updating a note."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = None
    folder: Optional[str] = None
    is_pinned: Optional[bool] = None
    is_archived: Optional[bool] = None


class NoteResponse(BaseModel):
    """Schema for note response."""
    id: int
    title: str
    content: Optional[str]
    folder: Optional[str]
    tags: List[str]
    is_pinned: bool
    is_archived: bool
    created_at: str
    updated_at: str


# ============================================================================
# Generic Schemas
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    database: str


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None


class SuccessResponse(BaseModel):
    """Generic success response."""
    status: str = "success"
    message: str
    data: Optional[Any] = None
