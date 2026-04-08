"""
Calendar management tools for the Calendar Agent.
These tools allow creating, updating, querying calendar events.
"""
import logging
from datetime import datetime, date, time, timedelta
from typing import Optional, List
from sqlalchemy import and_, or_

from google.adk.tools.tool_context import ToolContext

from database import get_db_session, Event, EventStatus

logger = logging.getLogger(__name__)


# ============================================================================
# Event CRUD Operations
# ============================================================================

def create_event(
    tool_context: ToolContext,
    title: str,
    start_date: str,
    start_time: str,
    end_date: Optional[str] = None,
    end_time: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    all_day: bool = False,
    reminder_minutes: int = 15,
    attendees: Optional[List[str]] = None
) -> dict:
    """
    Create a new calendar event.
    
    Args:
        title: Event title (required)
        start_date: Start date in YYYY-MM-DD format (required)
        start_time: Start time in HH:MM format (required unless all_day)
        end_date: End date in YYYY-MM-DD format (defaults to start_date)
        end_time: End time in HH:MM format (defaults to start_time + 1 hour)
        description: Event description
        location: Event location
        all_day: Whether this is an all-day event
        reminder_minutes: Minutes before event to send reminder
        attendees: List of attendee email addresses
        
    Returns:
        Dictionary with status and created event details
    """
    logger.info(f"Creating event: {title}")
    
    try:
        with get_db_session() as session:
            # Parse dates and times
            parsed_start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            parsed_end_date = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else parsed_start_date
            
            if all_day:
                parsed_start_time = time(0, 0)
                parsed_end_time = time(23, 59)
            else:
                parsed_start_time = datetime.strptime(start_time, "%H:%M").time()
                if end_time:
                    parsed_end_time = datetime.strptime(end_time, "%H:%M").time()
                else:
                    # Default to 1 hour duration
                    start_dt = datetime.combine(parsed_start_date, parsed_start_time)
                    end_dt = start_dt + timedelta(hours=1)
                    parsed_end_time = end_dt.time()
            
            # Create event
            event = Event(
                title=title,
                description=description,
                location=location,
                start_date=parsed_start_date,
                start_time=parsed_start_time,
                end_date=parsed_end_date,
                end_time=parsed_end_time,
                all_day=all_day,
                status=EventStatus.SCHEDULED,
                reminder_minutes=reminder_minutes,
                attendees=",".join(attendees) if attendees else None
            )
            
            session.add(event)
            session.flush()
            
            result = event.to_dict()
            logger.info(f"Event created with ID: {event.id}")
            
            return {
                "status": "success",
                "message": f"Event '{title}' created for {start_date} at {start_time}",
                "event": result
            }
            
    except Exception as e:
        logger.error(f"Error creating event: {e}")
        return {"status": "error", "message": str(e)}


def get_event(tool_context: ToolContext, event_id: int) -> dict:
    """
    Get a specific event by ID.
    
    Args:
        event_id: The ID of the event to retrieve
        
    Returns:
        Dictionary with event details or error message
    """
    logger.info(f"Getting event: {event_id}")
    
    try:
        with get_db_session() as session:
            event = session.query(Event).filter(Event.id == event_id).first()
            
            if not event:
                return {"status": "error", "message": f"Event with ID {event_id} not found"}
            
            return {"status": "success", "event": event.to_dict()}
            
    except Exception as e:
        logger.error(f"Error getting event: {e}")
        return {"status": "error", "message": str(e)}


def update_event(
    tool_context: ToolContext,
    event_id: int,
    title: Optional[str] = None,
    start_date: Optional[str] = None,
    start_time: Optional[str] = None,
    end_date: Optional[str] = None,
    end_time: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    status: Optional[str] = None
) -> dict:
    """
    Update an existing event.
    
    Args:
        event_id: ID of the event to update
        title: New title
        start_date: New start date (YYYY-MM-DD)
        start_time: New start time (HH:MM)
        end_date: New end date (YYYY-MM-DD)
        end_time: New end time (HH:MM)
        description: New description
        location: New location
        status: New status (scheduled, confirmed, tentative, cancelled)
        
    Returns:
        Dictionary with status and updated event details
    """
    logger.info(f"Updating event: {event_id}")
    
    try:
        with get_db_session() as session:
            event = session.query(Event).filter(Event.id == event_id).first()
            
            if not event:
                return {"status": "error", "message": f"Event with ID {event_id} not found"}
            
            if title:
                event.title = title
            if start_date:
                event.start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            if start_time:
                event.start_time = datetime.strptime(start_time, "%H:%M").time()
            if end_date:
                event.end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
            if end_time:
                event.end_time = datetime.strptime(end_time, "%H:%M").time()
            if description is not None:
                event.description = description
            if location is not None:
                event.location = location
            if status:
                event.status = EventStatus(status.lower())
            
            session.flush()
            
            return {
                "status": "success",
                "message": f"Event '{event.title}' updated successfully",
                "event": event.to_dict()
            }
            
    except Exception as e:
        logger.error(f"Error updating event: {e}")
        return {"status": "error", "message": str(e)}


def delete_event(tool_context: ToolContext, event_id: int) -> dict:
    """
    Delete an event.
    
    Args:
        event_id: ID of the event to delete
        
    Returns:
        Dictionary with status message
    """
    logger.info(f"Deleting event: {event_id}")
    
    try:
        with get_db_session() as session:
            event = session.query(Event).filter(Event.id == event_id).first()
            
            if not event:
                return {"status": "error", "message": f"Event with ID {event_id} not found"}
            
            title = event.title
            session.delete(event)
            
            return {"status": "success", "message": f"Event '{title}' deleted successfully"}
            
    except Exception as e:
        logger.error(f"Error deleting event: {e}")
        return {"status": "error", "message": str(e)}


def cancel_event(tool_context: ToolContext, event_id: int) -> dict:
    """
    Cancel an event (sets status to cancelled but keeps the record).
    
    Args:
        event_id: ID of the event to cancel
        
    Returns:
        Dictionary with status and updated event details
    """
    return update_event(tool_context, event_id, status="cancelled")


# ============================================================================
# Event Query Operations
# ============================================================================

def get_events_for_date(tool_context: ToolContext, date_str: str) -> dict:
    """
    Get all events for a specific date.
    
    Args:
        date_str: Date in YYYY-MM-DD format
        
    Returns:
        Dictionary with events for that date
    """
    logger.info(f"Getting events for date: {date_str}")
    
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        with get_db_session() as session:
            events = session.query(Event).filter(
                and_(
                    Event.start_date <= target_date,
                    Event.end_date >= target_date,
                    Event.status != EventStatus.CANCELLED
                )
            ).order_by(Event.start_time).all()
            
            return {
                "status": "success",
                "date": date_str,
                "count": len(events),
                "events": [e.to_dict() for e in events]
            }
            
    except Exception as e:
        logger.error(f"Error getting events: {e}")
        return {"status": "error", "message": str(e)}


def get_events_for_today(tool_context: ToolContext) -> dict:
    """
    Get all events for today.
    
    Returns:
        Dictionary with today's events
    """
    today = date.today().isoformat()
    return get_events_for_date(tool_context, today)


def get_events_for_week(tool_context: ToolContext, start_date: Optional[str] = None) -> dict:
    """
    Get events for a week starting from a specific date.
    
    Args:
        start_date: Start date in YYYY-MM-DD format (defaults to today)
        
    Returns:
        Dictionary with week's events grouped by day
    """
    logger.info("Getting events for week")
    
    try:
        if start_date:
            week_start = datetime.strptime(start_date, "%Y-%m-%d").date()
        else:
            week_start = date.today()
        
        week_end = week_start + timedelta(days=6)
        
        with get_db_session() as session:
            events = session.query(Event).filter(
                and_(
                    Event.start_date <= week_end,
                    Event.end_date >= week_start,
                    Event.status != EventStatus.CANCELLED
                )
            ).order_by(Event.start_date, Event.start_time).all()
            
            # Group by date
            events_by_date = {}
            current = week_start
            while current <= week_end:
                date_str = current.isoformat()
                events_by_date[date_str] = []
                current += timedelta(days=1)
            
            for event in events:
                date_str = event.start_date.isoformat()
                if date_str in events_by_date:
                    events_by_date[date_str].append(event.to_dict())
            
            return {
                "status": "success",
                "week_start": week_start.isoformat(),
                "week_end": week_end.isoformat(),
                "total_events": len(events),
                "events_by_date": events_by_date
            }
            
    except Exception as e:
        logger.error(f"Error getting events for week: {e}")
        return {"status": "error", "message": str(e)}


def check_availability(
    tool_context: ToolContext,
    date_str: str,
    start_time: str,
    end_time: str
) -> dict:
    """
    Check if a time slot is available (no conflicting events).
    
    Args:
        date_str: Date in YYYY-MM-DD format
        start_time: Start time in HH:MM format
        end_time: End time in HH:MM format
        
    Returns:
        Dictionary with availability status and any conflicts
    """
    logger.info(f"Checking availability for {date_str} {start_time}-{end_time}")
    
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        check_start = datetime.strptime(start_time, "%H:%M").time()
        check_end = datetime.strptime(end_time, "%H:%M").time()
        
        with get_db_session() as session:
            # Find conflicting events
            conflicts = session.query(Event).filter(
                and_(
                    Event.start_date == target_date,
                    Event.status != EventStatus.CANCELLED,
                    or_(
                        # New event starts during existing event
                        and_(Event.start_time <= check_start, Event.end_time > check_start),
                        # New event ends during existing event
                        and_(Event.start_time < check_end, Event.end_time >= check_end),
                        # New event contains existing event
                        and_(Event.start_time >= check_start, Event.end_time <= check_end)
                    )
                )
            ).all()
            
            is_available = len(conflicts) == 0
            
            return {
                "status": "success",
                "available": is_available,
                "date": date_str,
                "time_slot": f"{start_time} - {end_time}",
                "conflicts": [c.to_dict() for c in conflicts] if conflicts else []
            }
            
    except Exception as e:
        logger.error(f"Error checking availability: {e}")
        return {"status": "error", "message": str(e)}


def find_free_slots(
    tool_context: ToolContext,
    date_str: str,
    duration_minutes: int = 60,
    work_start: str = "09:00",
    work_end: str = "17:00"
) -> dict:
    """
    Find available time slots for a given date.
    
    Args:
        date_str: Date in YYYY-MM-DD format
        duration_minutes: Required duration in minutes
        work_start: Start of working hours (HH:MM)
        work_end: End of working hours (HH:MM)
        
    Returns:
        Dictionary with available time slots
    """
    logger.info(f"Finding free slots for {date_str}")
    
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        work_start_time = datetime.strptime(work_start, "%H:%M").time()
        work_end_time = datetime.strptime(work_end, "%H:%M").time()
        
        with get_db_session() as session:
            # Get all events for the day
            events = session.query(Event).filter(
                and_(
                    Event.start_date == target_date,
                    Event.status != EventStatus.CANCELLED
                )
            ).order_by(Event.start_time).all()
            
            free_slots = []
            current_time = datetime.combine(target_date, work_start_time)
            end_of_day = datetime.combine(target_date, work_end_time)
            
            for event in events:
                event_start = datetime.combine(target_date, event.start_time)
                event_end = datetime.combine(target_date, event.end_time)
                
                # Check if there's free time before this event
                if event_start > current_time:
                    slot_duration = (event_start - current_time).seconds // 60
                    if slot_duration >= duration_minutes:
                        free_slots.append({
                            "start": current_time.strftime("%H:%M"),
                            "end": event_start.strftime("%H:%M"),
                            "duration_minutes": slot_duration
                        })
                
                # Move current time to after this event
                if event_end > current_time:
                    current_time = event_end
            
            # Check for free time at end of day
            if current_time < end_of_day:
                slot_duration = (end_of_day - current_time).seconds // 60
                if slot_duration >= duration_minutes:
                    free_slots.append({
                        "start": current_time.strftime("%H:%M"),
                        "end": end_of_day.strftime("%H:%M"),
                        "duration_minutes": slot_duration
                    })
            
            return {
                "status": "success",
                "date": date_str,
                "required_duration": duration_minutes,
                "free_slots": free_slots
            }
            
    except Exception as e:
        logger.error(f"Error finding free slots: {e}")
        return {"status": "error", "message": str(e)}


# Export all tools
CALENDAR_TOOLS = [
    create_event,
    get_event,
    update_event,
    delete_event,
    cancel_event,
    get_events_for_date,
    get_events_for_today,
    get_events_for_week,
    check_availability,
    find_free_slots
]
