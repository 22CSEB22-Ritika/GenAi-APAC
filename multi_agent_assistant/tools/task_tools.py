"""
Task management tools for the Task Agent.
These tools allow creating, updating, querying, and managing tasks.
"""
import logging
from datetime import datetime, date, timedelta
from typing import Optional, List
from sqlalchemy import or_, and_

from google.adk.tools.tool_context import ToolContext

from database import get_db_session, Task, Tag, TaskPriority, TaskStatus

logger = logging.getLogger(__name__)


# ============================================================================
# Task CRUD Operations
# ============================================================================

def create_task(
    tool_context: ToolContext,
    title: str,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None,
    due_time: Optional[str] = None,
    estimated_hours: Optional[int] = None,
    tags: Optional[List[str]] = None
) -> dict:
    """
    Create a new task.
    
    Args:
        title: Task title (required)
        description: Detailed description of the task
        priority: Priority level - low, medium, high, or urgent
        due_date: Due date in YYYY-MM-DD format
        due_time: Due time in HH:MM format
        estimated_hours: Estimated hours to complete
        tags: List of tag names to associate with the task
        
    Returns:
        Dictionary with status and created task details
    """
    logger.info(f"Creating task: {title}")
    
    try:
        with get_db_session() as session:
            # Parse priority
            task_priority = TaskPriority(priority.lower()) if priority else TaskPriority.MEDIUM
            
            # Parse due date
            parsed_due_date = None
            if due_date:
                parsed_due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
            
            # Parse due time
            parsed_due_time = None
            if due_time:
                parsed_due_time = datetime.strptime(due_time, "%H:%M").time()
            
            # Create task
            task = Task(
                title=title,
                description=description,
                priority=task_priority,
                status=TaskStatus.TODO,
                due_date=parsed_due_date,
                due_time=parsed_due_time,
                estimated_hours=estimated_hours
            )
            
            # Handle tags
            if tags:
                for tag_name in tags:
                    tag = session.query(Tag).filter(Tag.name == tag_name).first()
                    if not tag:
                        tag = Tag(name=tag_name)
                        session.add(tag)
                    task.tags.append(tag)
            
            session.add(task)
            session.flush()
            
            result = task.to_dict()
            logger.info(f"Task created with ID: {task.id}")
            
            return {
                "status": "success",
                "message": f"Task '{title}' created successfully",
                "task": result
            }
            
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        return {"status": "error", "message": str(e)}


def get_task(tool_context: ToolContext, task_id: int) -> dict:
    """
    Get a specific task by ID.
    
    Args:
        task_id: The ID of the task to retrieve
        
    Returns:
        Dictionary with task details or error message
    """
    logger.info(f"Getting task: {task_id}")
    
    try:
        with get_db_session() as session:
            task = session.query(Task).filter(Task.id == task_id).first()
            
            if not task:
                return {"status": "error", "message": f"Task with ID {task_id} not found"}
            
            return {"status": "success", "task": task.to_dict()}
            
    except Exception as e:
        logger.error(f"Error getting task: {e}")
        return {"status": "error", "message": str(e)}


def update_task(
    tool_context: ToolContext,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    due_date: Optional[str] = None,
    due_time: Optional[str] = None
) -> dict:
    """
    Update an existing task.
    
    Args:
        task_id: ID of the task to update
        title: New title
        description: New description
        priority: New priority (low, medium, high, urgent)
        status: New status (todo, in_progress, blocked, done, cancelled)
        due_date: New due date (YYYY-MM-DD)
        due_time: New due time (HH:MM)
        
    Returns:
        Dictionary with status and updated task details
    """
    logger.info(f"Updating task: {task_id}")
    
    try:
        with get_db_session() as session:
            task = session.query(Task).filter(Task.id == task_id).first()
            
            if not task:
                return {"status": "error", "message": f"Task with ID {task_id} not found"}
            
            if title:
                task.title = title
            if description is not None:
                task.description = description
            if priority:
                task.priority = TaskPriority(priority.lower())
            if status:
                task.status = TaskStatus(status.lower())
                if status.lower() == "done":
                    task.completed_at = datetime.now()
            if due_date:
                task.due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
            if due_time:
                task.due_time = datetime.strptime(due_time, "%H:%M").time()
            
            session.flush()
            
            return {
                "status": "success",
                "message": f"Task '{task.title}' updated successfully",
                "task": task.to_dict()
            }
            
    except Exception as e:
        logger.error(f"Error updating task: {e}")
        return {"status": "error", "message": str(e)}


def delete_task(tool_context: ToolContext, task_id: int) -> dict:
    """
    Delete a task.
    
    Args:
        task_id: ID of the task to delete
        
    Returns:
        Dictionary with status message
    """
    logger.info(f"Deleting task: {task_id}")
    
    try:
        with get_db_session() as session:
            task = session.query(Task).filter(Task.id == task_id).first()
            
            if not task:
                return {"status": "error", "message": f"Task with ID {task_id} not found"}
            
            title = task.title
            session.delete(task)
            
            return {"status": "success", "message": f"Task '{title}' deleted successfully"}
            
    except Exception as e:
        logger.error(f"Error deleting task: {e}")
        return {"status": "error", "message": str(e)}


def complete_task(tool_context: ToolContext, task_id: int) -> dict:
    """
    Mark a task as completed.
    
    Args:
        task_id: ID of the task to complete
        
    Returns:
        Dictionary with status and updated task details
    """
    return update_task(tool_context, task_id, status="done")


# ============================================================================
# Task Query Operations
# ============================================================================

def list_tasks(
    tool_context: ToolContext,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_before: Optional[str] = None,
    due_after: Optional[str] = None,
    tag: Optional[str] = None,
    limit: int = 50
) -> dict:
    """
    List tasks with optional filters.
    
    Args:
        status: Filter by status (todo, in_progress, blocked, done, cancelled)
        priority: Filter by priority (low, medium, high, urgent)
        due_before: Filter tasks due before this date (YYYY-MM-DD)
        due_after: Filter tasks due after this date (YYYY-MM-DD)
        tag: Filter by tag name
        limit: Maximum number of tasks to return
        
    Returns:
        Dictionary with list of tasks
    """
    logger.info("Listing tasks with filters")
    
    try:
        with get_db_session() as session:
            query = session.query(Task)
            
            if status:
                query = query.filter(Task.status == TaskStatus(status.lower()))
            if priority:
                query = query.filter(Task.priority == TaskPriority(priority.lower()))
            if due_before:
                before_date = datetime.strptime(due_before, "%Y-%m-%d").date()
                query = query.filter(Task.due_date <= before_date)
            if due_after:
                after_date = datetime.strptime(due_after, "%Y-%m-%d").date()
                query = query.filter(Task.due_date >= after_date)
            if tag:
                query = query.join(Task.tags).filter(Tag.name == tag)
            
            # Order by due date, then priority
            tasks = query.order_by(Task.due_date.asc(), Task.priority.desc()).limit(limit).all()
            
            return {
                "status": "success",
                "count": len(tasks),
                "tasks": [t.to_dict() for t in tasks]
            }
            
    except Exception as e:
        logger.error(f"Error listing tasks: {e}")
        return {"status": "error", "message": str(e)}


def get_tasks_due_today(tool_context: ToolContext) -> dict:
    """
    Get all tasks due today.
    
    Returns:
        Dictionary with today's tasks
    """
    today = date.today().isoformat()
    return list_tasks(tool_context, due_after=today, due_before=today)


def get_overdue_tasks(tool_context: ToolContext) -> dict:
    """
    Get all overdue tasks (past due date and not completed).
    
    Returns:
        Dictionary with overdue tasks
    """
    today = date.today()
    
    try:
        with get_db_session() as session:
            tasks = session.query(Task).filter(
                and_(
                    Task.due_date < today,
                    Task.status.not_in([TaskStatus.DONE, TaskStatus.CANCELLED])
                )
            ).order_by(Task.due_date.asc()).all()
            
            return {
                "status": "success",
                "count": len(tasks),
                "tasks": [t.to_dict() for t in tasks]
            }
            
    except Exception as e:
        logger.error(f"Error getting overdue tasks: {e}")
        return {"status": "error", "message": str(e)}


def get_upcoming_tasks(tool_context: ToolContext, days: int = 7) -> dict:
    """
    Get tasks due in the next N days.
    
    Args:
        days: Number of days to look ahead (default: 7)
        
    Returns:
        Dictionary with upcoming tasks
    """
    today = date.today()
    end_date = today + timedelta(days=days)
    
    return list_tasks(
        tool_context,
        due_after=today.isoformat(),
        due_before=end_date.isoformat()
    )


def search_tasks(tool_context: ToolContext, query: str) -> dict:
    """
    Search tasks by title or description.
    
    Args:
        query: Search query string
        
    Returns:
        Dictionary with matching tasks
    """
    logger.info(f"Searching tasks: {query}")
    
    try:
        with get_db_session() as session:
            tasks = session.query(Task).filter(
                or_(
                    Task.title.ilike(f"%{query}%"),
                    Task.description.ilike(f"%{query}%")
                )
            ).all()
            
            return {
                "status": "success",
                "count": len(tasks),
                "tasks": [t.to_dict() for t in tasks]
            }
            
    except Exception as e:
        logger.error(f"Error searching tasks: {e}")
        return {"status": "error", "message": str(e)}


# Export all tools
TASK_TOOLS = [
    create_task,
    get_task,
    update_task,
    delete_task,
    complete_task,
    list_tasks,
    get_tasks_due_today,
    get_overdue_tasks,
    get_upcoming_tasks,
    search_tasks
]
