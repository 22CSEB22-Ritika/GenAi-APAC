"""
Test script for Multi-Agent Assistant agents.
Tests tool functions and agent interactions.
"""
import os
import sys
from pathlib import Path
from datetime import date, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Initialize database first
from database import init_db
init_db()


def test_task_tools():
    """Test task management tools."""
    print("\n" + "=" * 50)
    print("Testing Task Tools")
    print("=" * 50)
    
    from tools.task_tools import (
        create_task, get_task, update_task, 
        list_tasks, complete_task, delete_task
    )
    
    # Mock tool context
    class MockToolContext:
        state = {}
    
    ctx = MockToolContext()
    
    # Test create task
    print("\n1. Creating a task...")
    result = create_task(
        ctx,
        title="Test Task",
        description="This is a test task",
        priority="high",
        due_date=date.today().isoformat()
    )
    print(f"   Result: {result['status']}")
    assert result['status'] == 'success', f"Failed: {result}"
    task_id = result['task']['id']
    print(f"   Created task ID: {task_id}")
    
    # Test get task
    print("\n2. Getting task...")
    result = get_task(ctx, task_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Task: {result['task']['title']}")
    
    # Test update task
    print("\n3. Updating task...")
    result = update_task(ctx, task_id, title="Updated Test Task")
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Updated title: {result['task']['title']}")
    
    # Test list tasks
    print("\n4. Listing tasks...")
    result = list_tasks(ctx)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Found {result['count']} tasks")
    
    # Test complete task
    print("\n5. Completing task...")
    result = complete_task(ctx, task_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Status: {result['task']['status']}")
    
    # Test delete task
    print("\n6. Deleting task...")
    result = delete_task(ctx, task_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Deleted: {result['message']}")
    
    print("\n✅ All task tool tests passed!")


def test_calendar_tools():
    """Test calendar management tools."""
    print("\n" + "=" * 50)
    print("Testing Calendar Tools")
    print("=" * 50)
    
    from tools.calendar_tools import (
        create_event, get_event, update_event,
        get_events_for_today, check_availability, delete_event
    )
    
    class MockToolContext:
        state = {}
    
    ctx = MockToolContext()
    
    # Test create event
    print("\n1. Creating an event...")
    result = create_event(
        ctx,
        title="Test Meeting",
        start_date=date.today().isoformat(),
        start_time="14:00",
        end_time="15:00",
        description="Test meeting description"
    )
    print(f"   Result: {result['status']}")
    assert result['status'] == 'success', f"Failed: {result}"
    event_id = result['event']['id']
    print(f"   Created event ID: {event_id}")
    
    # Test get event
    print("\n2. Getting event...")
    result = get_event(ctx, event_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Event: {result['event']['title']}")
    
    # Test get today's events
    print("\n3. Getting today's events...")
    result = get_events_for_today(ctx)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Found {result['count']} events today")
    
    # Test check availability
    print("\n4. Checking availability...")
    result = check_availability(
        ctx,
        date_str=date.today().isoformat(),
        start_time="16:00",
        end_time="17:00"
    )
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Available: {result['available']}")
    
    # Test update event
    print("\n5. Updating event...")
    result = update_event(ctx, event_id, title="Updated Test Meeting")
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Updated title: {result['event']['title']}")
    
    # Test delete event
    print("\n6. Deleting event...")
    result = delete_event(ctx, event_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Deleted: {result['message']}")
    
    print("\n✅ All calendar tool tests passed!")


def test_notes_tools():
    """Test notes management tools."""
    print("\n" + "=" * 50)
    print("Testing Notes Tools")
    print("=" * 50)
    
    from tools.notes_tools import (
        create_note, get_note, update_note,
        search_notes, list_notes, delete_note
    )
    
    class MockToolContext:
        state = {}
    
    ctx = MockToolContext()
    
    # Test create note
    print("\n1. Creating a note...")
    result = create_note(
        ctx,
        title="Test Note",
        content="This is test content for the note.",
        folder="Testing"
    )
    print(f"   Result: {result['status']}")
    assert result['status'] == 'success', f"Failed: {result}"
    note_id = result['note']['id']
    print(f"   Created note ID: {note_id}")
    
    # Test get note
    print("\n2. Getting note...")
    result = get_note(ctx, note_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Note: {result['note']['title']}")
    
    # Test list notes
    print("\n3. Listing notes...")
    result = list_notes(ctx)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Found {result['count']} notes")
    
    # Test search notes
    print("\n4. Searching notes...")
    result = search_notes(ctx, "test")
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Found {result['count']} matching notes")
    
    # Test update note
    print("\n5. Updating note...")
    result = update_note(ctx, note_id, title="Updated Test Note")
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Updated title: {result['note']['title']}")
    
    # Test delete note
    print("\n6. Deleting note...")
    result = delete_note(ctx, note_id)
    assert result['status'] == 'success', f"Failed: {result}"
    print(f"   Deleted: {result['message']}")
    
    print("\n✅ All notes tool tests passed!")


def test_agent_import():
    """Test that agents can be imported."""
    print("\n" + "=" * 50)
    print("Testing Agent Imports")
    print("=" * 50)
    
    try:
        from agents import root_agent, task_agent, calendar_agent, notes_agent
        print("\n✅ All agents imported successfully!")
        print(f"   root_agent: {root_agent.name}")
        print(f"   task_agent: {task_agent.name}")
        print(f"   calendar_agent: {calendar_agent.name}")
        print(f"   notes_agent: {notes_agent.name}")
    except ImportError as e:
        print(f"\n⚠️  Agent import failed (ADK may not be installed): {e}")
        print("   This is expected if google-adk is not installed.")


def main():
    """Run all tests."""
    print("=" * 50)
    print("Multi-Agent Assistant - Test Suite")
    print("=" * 50)
    
    try:
        test_task_tools()
        test_calendar_tools()
        test_notes_tools()
        test_agent_import()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        print("=" * 50)
        return 0
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
