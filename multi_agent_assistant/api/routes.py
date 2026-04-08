"""
API routes for the Multi-Agent Assistant.
"""
import uuid
import logging
from typing import Optional
from datetime import date

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from database import get_db, Task, Event, Note, init_db
from .schemas import (
    ChatRequest, ChatResponse,
    TaskCreate, TaskUpdate, TaskResponse,
    EventCreate, EventUpdate, EventResponse,
    NoteCreate, NoteUpdate, NoteResponse,
    HealthResponse, SuccessResponse
)

logger = logging.getLogger(__name__)

# Create routers
router = APIRouter()
tasks_router = APIRouter(prefix="/tasks", tags=["Tasks"])
events_router = APIRouter(prefix="/events", tags=["Events"])
notes_router = APIRouter(prefix="/notes", tags=["Notes"])


# ============================================================================
# Health Check
# ============================================================================

@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Check if the API is running and database is connected."""
    try:
        # Try to initialize/verify database connection
        init_db()
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database error: {e}")
        db_status = f"error: {str(e)}"
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        database=db_status
    )


# ============================================================================
# Chat Endpoint (Main Agent Interface)
# ============================================================================

@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Send a message to the multi-agent assistant.
    
    This is the main interface for interacting with the AI assistant.
    The orchestrator will route your request to the appropriate specialist agent.
    """
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Import agent here to avoid circular imports
        from agents import root_agent
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        
        # Create session service and runner
        session_service = InMemorySessionService()
        runner = Runner(
            agent=root_agent,
            app_name="multi_agent_assistant",
            session_service=session_service
        )
        
        # Run the agent
        session = session_service.get_session(
            app_name="multi_agent_assistant",
            user_id="api_user",
            session_id=session_id
        )
        
        if not session:
            session = session_service.create_session(
                app_name="multi_agent_assistant",
                user_id="api_user",
                session_id=session_id
            )
        
        # Execute the message
        response_text = ""
        async for event in runner.run_async(
            user_id="api_user",
            session_id=session_id,
            new_message=request.message
        ):
            if hasattr(event, 'text') and event.text:
                response_text += event.text
        
        return ChatResponse(
            response=response_text or "I processed your request.",
            session_id=session_id,
            agent_used=root_agent.name
        )
        
    except ImportError as e:
        # Fallback if ADK not available - return mock response
        logger.warning(f"ADK not available: {e}")
        return ChatResponse(
            response=f"Received your message: '{request.message}'. (ADK not configured - this is a mock response)",
            session_id=request.session_id or str(uuid.uuid4()),
            agent_used="mock"
        )
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Tasks CRUD API
# ============================================================================

@tasks_router.get("/", response_model=list[dict])
def list_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_before: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """List all tasks with optional filters."""
    query = db.query(Task)
    
    if status:
        from database.models import TaskStatus
        query = query.filter(Task.status == TaskStatus(status))
    if priority:
        from database.models import TaskPriority
        query = query.filter(Task.priority == TaskPriority(priority))
    if due_before:
        query = query.filter(Task.due_date <= due_before)
    
    tasks = query.order_by(Task.due_date.asc()).all()
    return [t.to_dict() for t in tasks]


@tasks_router.post("/", response_model=dict)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task."""
    from database.models import TaskPriority, TaskStatus
    
    db_task = Task(
        title=task.title,
        description=task.description,
        priority=TaskPriority(task.priority),
        status=TaskStatus.TODO,
        due_date=task.due_date,
        due_time=task.due_time,
        estimated_hours=task.estimated_hours
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task.to_dict()


@tasks_router.get("/{task_id}", response_model=dict)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a specific task by ID."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()


@tasks_router.put("/{task_id}", response_model=dict)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    """Update a task."""
    from database.models import TaskPriority, TaskStatus
    
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task_update.title:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.priority:
        task.priority = TaskPriority(task_update.priority)
    if task_update.status:
        task.status = TaskStatus(task_update.status)
    if task_update.due_date:
        task.due_date = task_update.due_date
    if task_update.due_time:
        task.due_time = task_update.due_time
    
    db.commit()
    db.refresh(task)
    return task.to_dict()


@tasks_router.delete("/{task_id}", response_model=SuccessResponse)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    return SuccessResponse(message=f"Task {task_id} deleted")


# ============================================================================
# Events CRUD API
# ============================================================================

@events_router.get("/", response_model=list[dict])
def list_events(
    date_str: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """List all events, optionally filtered by date."""
    query = db.query(Event)
    
    if date_str:
        query = query.filter(Event.start_date == date_str)
    
    events = query.order_by(Event.start_date, Event.start_time).all()
    return [e.to_dict() for e in events]


@events_router.post("/", response_model=dict)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Create a new event."""
    from database.models import EventStatus
    
    db_event = Event(
        title=event.title,
        description=event.description,
        location=event.location,
        start_date=event.start_date,
        start_time=event.start_time,
        end_date=event.end_date or event.start_date,
        end_time=event.end_time or event.start_time,
        all_day=event.all_day,
        status=EventStatus.SCHEDULED,
        reminder_minutes=event.reminder_minutes,
        attendees=",".join(event.attendees) if event.attendees else None
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event.to_dict()


@events_router.get("/{event_id}", response_model=dict)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific event by ID."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event.to_dict()


@events_router.put("/{event_id}", response_model=dict)
def update_event(event_id: int, event_update: EventUpdate, db: Session = Depends(get_db)):
    """Update an event."""
    from database.models import EventStatus
    
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if event_update.title:
        event.title = event_update.title
    if event_update.start_date:
        event.start_date = event_update.start_date
    if event_update.start_time:
        event.start_time = event_update.start_time
    if event_update.end_date:
        event.end_date = event_update.end_date
    if event_update.end_time:
        event.end_time = event_update.end_time
    if event_update.description is not None:
        event.description = event_update.description
    if event_update.location is not None:
        event.location = event_update.location
    if event_update.status:
        event.status = EventStatus(event_update.status)
    
    db.commit()
    db.refresh(event)
    return event.to_dict()


@events_router.delete("/{event_id}", response_model=SuccessResponse)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(event)
    db.commit()
    return SuccessResponse(message=f"Event {event_id} deleted")


# ============================================================================
# Notes CRUD API
# ============================================================================

@notes_router.get("/", response_model=list[dict])
def list_notes(
    folder: Optional[str] = None,
    include_archived: bool = False,
    db: Session = Depends(get_db)
):
    """List all notes with optional filters."""
    query = db.query(Note)
    
    if not include_archived:
        query = query.filter(Note.is_archived == False)
    if folder:
        query = query.filter(Note.folder == folder)
    
    notes = query.order_by(Note.is_pinned.desc(), Note.updated_at.desc()).all()
    return [n.to_dict() for n in notes]


@notes_router.post("/", response_model=dict)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    """Create a new note."""
    db_note = Note(
        title=note.title,
        content=note.content,
        folder=note.folder,
        is_pinned=note.is_pinned
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note.to_dict()


@notes_router.get("/{note_id}", response_model=dict)
def get_note(note_id: int, db: Session = Depends(get_db)):
    """Get a specific note by ID."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note.to_dict()


@notes_router.put("/{note_id}", response_model=dict)
def update_note(note_id: int, note_update: NoteUpdate, db: Session = Depends(get_db)):
    """Update a note."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    if note_update.title:
        note.title = note_update.title
    if note_update.content is not None:
        note.content = note_update.content
    if note_update.folder is not None:
        note.folder = note_update.folder
    if note_update.is_pinned is not None:
        note.is_pinned = note_update.is_pinned
    if note_update.is_archived is not None:
        note.is_archived = note_update.is_archived
    
    db.commit()
    db.refresh(note)
    return note.to_dict()


@notes_router.delete("/{note_id}", response_model=SuccessResponse)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    db.delete(note)
    db.commit()
    return SuccessResponse(message=f"Note {note_id} deleted")


@notes_router.get("/search/{query}")
def search_notes(query: str, db: Session = Depends(get_db)):
    """Search notes by title or content."""
    from sqlalchemy import or_
    
    notes = db.query(Note).filter(
        or_(
            Note.title.ilike(f"%{query}%"),
            Note.content.ilike(f"%{query}%")
        )
    ).all()
    return [n.to_dict() for n in notes]
