"""
Notes management tools for the Notes Agent.
These tools allow creating, updating, searching, and organizing notes.
"""
import logging
from datetime import datetime
from typing import Optional, List
from sqlalchemy import or_

from google.adk.tools.tool_context import ToolContext

from database import get_db_session, Note, Tag

logger = logging.getLogger(__name__)


# ============================================================================
# Note CRUD Operations
# ============================================================================

def create_note(
    tool_context: ToolContext,
    title: str,
    content: Optional[str] = None,
    folder: Optional[str] = None,
    tags: Optional[List[str]] = None,
    is_pinned: bool = False
) -> dict:
    """
    Create a new note.
    
    Args:
        title: Note title (required)
        content: Note content/body
        folder: Folder to organize the note
        tags: List of tag names
        is_pinned: Whether to pin the note
        
    Returns:
        Dictionary with status and created note details
    """
    logger.info(f"Creating note: {title}")
    
    try:
        with get_db_session() as session:
            note = Note(
                title=title,
                content=content,
                folder=folder,
                is_pinned=is_pinned
            )
            
            # Handle tags
            if tags:
                for tag_name in tags:
                    tag = session.query(Tag).filter(Tag.name == tag_name).first()
                    if not tag:
                        tag = Tag(name=tag_name)
                        session.add(tag)
                    note.tags.append(tag)
            
            session.add(note)
            session.flush()
            
            result = note.to_dict()
            logger.info(f"Note created with ID: {note.id}")
            
            return {
                "status": "success",
                "message": f"Note '{title}' created successfully",
                "note": result
            }
            
    except Exception as e:
        logger.error(f"Error creating note: {e}")
        return {"status": "error", "message": str(e)}


def get_note(tool_context: ToolContext, note_id: int) -> dict:
    """
    Get a specific note by ID.
    
    Args:
        note_id: The ID of the note to retrieve
        
    Returns:
        Dictionary with note details or error message
    """
    logger.info(f"Getting note: {note_id}")
    
    try:
        with get_db_session() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            
            if not note:
                return {"status": "error", "message": f"Note with ID {note_id} not found"}
            
            return {"status": "success", "note": note.to_dict()}
            
    except Exception as e:
        logger.error(f"Error getting note: {e}")
        return {"status": "error", "message": str(e)}


def update_note(
    tool_context: ToolContext,
    note_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    folder: Optional[str] = None,
    is_pinned: Optional[bool] = None,
    is_archived: Optional[bool] = None
) -> dict:
    """
    Update an existing note.
    
    Args:
        note_id: ID of the note to update
        title: New title
        content: New content
        folder: New folder
        is_pinned: Pin/unpin the note
        is_archived: Archive/unarchive the note
        
    Returns:
        Dictionary with status and updated note details
    """
    logger.info(f"Updating note: {note_id}")
    
    try:
        with get_db_session() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            
            if not note:
                return {"status": "error", "message": f"Note with ID {note_id} not found"}
            
            if title:
                note.title = title
            if content is not None:
                note.content = content
            if folder is not None:
                note.folder = folder
            if is_pinned is not None:
                note.is_pinned = is_pinned
            if is_archived is not None:
                note.is_archived = is_archived
            
            session.flush()
            
            return {
                "status": "success",
                "message": f"Note '{note.title}' updated successfully",
                "note": note.to_dict()
            }
            
    except Exception as e:
        logger.error(f"Error updating note: {e}")
        return {"status": "error", "message": str(e)}


def delete_note(tool_context: ToolContext, note_id: int) -> dict:
    """
    Delete a note.
    
    Args:
        note_id: ID of the note to delete
        
    Returns:
        Dictionary with status message
    """
    logger.info(f"Deleting note: {note_id}")
    
    try:
        with get_db_session() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            
            if not note:
                return {"status": "error", "message": f"Note with ID {note_id} not found"}
            
            title = note.title
            session.delete(note)
            
            return {"status": "success", "message": f"Note '{title}' deleted successfully"}
            
    except Exception as e:
        logger.error(f"Error deleting note: {e}")
        return {"status": "error", "message": str(e)}


def append_to_note(tool_context: ToolContext, note_id: int, text: str) -> dict:
    """
    Append text to an existing note.
    
    Args:
        note_id: ID of the note
        text: Text to append
        
    Returns:
        Dictionary with status and updated note
    """
    logger.info(f"Appending to note: {note_id}")
    
    try:
        with get_db_session() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            
            if not note:
                return {"status": "error", "message": f"Note with ID {note_id} not found"}
            
            if note.content:
                note.content = note.content + "\n\n" + text
            else:
                note.content = text
            
            session.flush()
            
            return {
                "status": "success",
                "message": f"Text appended to note '{note.title}'",
                "note": note.to_dict()
            }
            
    except Exception as e:
        logger.error(f"Error appending to note: {e}")
        return {"status": "error", "message": str(e)}


# ============================================================================
# Note Organization Operations
# ============================================================================

def pin_note(tool_context: ToolContext, note_id: int) -> dict:
    """Pin a note to make it appear at the top."""
    return update_note(tool_context, note_id, is_pinned=True)


def unpin_note(tool_context: ToolContext, note_id: int) -> dict:
    """Unpin a note."""
    return update_note(tool_context, note_id, is_pinned=False)


def archive_note(tool_context: ToolContext, note_id: int) -> dict:
    """Archive a note."""
    return update_note(tool_context, note_id, is_archived=True)


def unarchive_note(tool_context: ToolContext, note_id: int) -> dict:
    """Unarchive a note."""
    return update_note(tool_context, note_id, is_archived=False)


def move_note_to_folder(tool_context: ToolContext, note_id: int, folder: str) -> dict:
    """Move a note to a different folder."""
    return update_note(tool_context, note_id, folder=folder)


def add_tag_to_note(tool_context: ToolContext, note_id: int, tag_name: str) -> dict:
    """
    Add a tag to a note.
    
    Args:
        note_id: ID of the note
        tag_name: Name of the tag to add
        
    Returns:
        Dictionary with status and updated note
    """
    logger.info(f"Adding tag '{tag_name}' to note {note_id}")
    
    try:
        with get_db_session() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            
            if not note:
                return {"status": "error", "message": f"Note with ID {note_id} not found"}
            
            # Get or create tag
            tag = session.query(Tag).filter(Tag.name == tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                session.add(tag)
            
            if tag not in note.tags:
                note.tags.append(tag)
            
            session.flush()
            
            return {
                "status": "success",
                "message": f"Tag '{tag_name}' added to note",
                "note": note.to_dict()
            }
            
    except Exception as e:
        logger.error(f"Error adding tag: {e}")
        return {"status": "error", "message": str(e)}


# ============================================================================
# Note Query Operations
# ============================================================================

def list_notes(
    tool_context: ToolContext,
    folder: Optional[str] = None,
    tag: Optional[str] = None,
    include_archived: bool = False,
    limit: int = 50
) -> dict:
    """
    List notes with optional filters.
    
    Args:
        folder: Filter by folder
        tag: Filter by tag name
        include_archived: Include archived notes
        limit: Maximum number of notes to return
        
    Returns:
        Dictionary with list of notes
    """
    logger.info("Listing notes")
    
    try:
        with get_db_session() as session:
            query = session.query(Note)
            
            if not include_archived:
                query = query.filter(Note.is_archived == False)
            if folder:
                query = query.filter(Note.folder == folder)
            if tag:
                query = query.join(Note.tags).filter(Tag.name == tag)
            
            # Order by pinned first, then by updated date
            notes = query.order_by(
                Note.is_pinned.desc(),
                Note.updated_at.desc()
            ).limit(limit).all()
            
            return {
                "status": "success",
                "count": len(notes),
                "notes": [n.to_dict() for n in notes]
            }
            
    except Exception as e:
        logger.error(f"Error listing notes: {e}")
        return {"status": "error", "message": str(e)}


def search_notes(tool_context: ToolContext, query: str) -> dict:
    """
    Search notes by title or content.
    
    Args:
        query: Search query string
        
    Returns:
        Dictionary with matching notes
    """
    logger.info(f"Searching notes: {query}")
    
    try:
        with get_db_session() as session:
            notes = session.query(Note).filter(
                or_(
                    Note.title.ilike(f"%{query}%"),
                    Note.content.ilike(f"%{query}%")
                )
            ).filter(Note.is_archived == False).all()
            
            return {
                "status": "success",
                "query": query,
                "count": len(notes),
                "notes": [n.to_dict() for n in notes]
            }
            
    except Exception as e:
        logger.error(f"Error searching notes: {e}")
        return {"status": "error", "message": str(e)}


def get_pinned_notes(tool_context: ToolContext) -> dict:
    """
    Get all pinned notes.
    
    Returns:
        Dictionary with pinned notes
    """
    logger.info("Getting pinned notes")
    
    try:
        with get_db_session() as session:
            notes = session.query(Note).filter(
                Note.is_pinned == True,
                Note.is_archived == False
            ).order_by(Note.updated_at.desc()).all()
            
            return {
                "status": "success",
                "count": len(notes),
                "notes": [n.to_dict() for n in notes]
            }
            
    except Exception as e:
        logger.error(f"Error getting pinned notes: {e}")
        return {"status": "error", "message": str(e)}


def get_recent_notes(tool_context: ToolContext, limit: int = 10) -> dict:
    """
    Get recently updated notes.
    
    Args:
        limit: Maximum number of notes to return
        
    Returns:
        Dictionary with recent notes
    """
    logger.info("Getting recent notes")
    
    try:
        with get_db_session() as session:
            notes = session.query(Note).filter(
                Note.is_archived == False
            ).order_by(Note.updated_at.desc()).limit(limit).all()
            
            return {
                "status": "success",
                "count": len(notes),
                "notes": [n.to_dict() for n in notes]
            }
            
    except Exception as e:
        logger.error(f"Error getting recent notes: {e}")
        return {"status": "error", "message": str(e)}


def list_folders(tool_context: ToolContext) -> dict:
    """
    Get list of all folders with note counts.
    
    Returns:
        Dictionary with folder list
    """
    logger.info("Listing folders")
    
    try:
        with get_db_session() as session:
            from sqlalchemy import func
            
            folders = session.query(
                Note.folder,
                func.count(Note.id).label('count')
            ).filter(
                Note.is_archived == False,
                Note.folder.isnot(None)
            ).group_by(Note.folder).all()
            
            return {
                "status": "success",
                "folders": [
                    {"name": f[0], "note_count": f[1]}
                    for f in folders
                ]
            }
            
    except Exception as e:
        logger.error(f"Error listing folders: {e}")
        return {"status": "error", "message": str(e)}


# Export all tools
NOTES_TOOLS = [
    create_note,
    get_note,
    update_note,
    delete_note,
    append_to_note,
    pin_note,
    unpin_note,
    archive_note,
    unarchive_note,
    move_note_to_folder,
    add_tag_to_note,
    list_notes,
    search_notes,
    get_pinned_notes,
    get_recent_notes,
    list_folders
]
