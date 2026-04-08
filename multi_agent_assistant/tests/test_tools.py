"""
Unit tests for agent tools.
"""
import pytest
from datetime import date, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class MockToolContext:
    """Mock tool context for testing."""
    def __init__(self):
        self.state = {}


@pytest.fixture(autouse=True)
def setup_database():
    """Initialize database before each test."""
    from database import init_db
    init_db()
    yield


@pytest.fixture
def tool_context():
    """Provide mock tool context."""
    return MockToolContext()


class TestTaskTools:
    """Tests for task management tools."""
    
    def test_create_task(self, tool_context):
        from tools.task_tools import create_task
        
        result = create_task(
            tool_context,
            title="Test Task",
            description="Test description",
            priority="high"
        )
        
        assert result['status'] == 'success'
        assert result['task']['title'] == "Test Task"
        assert result['task']['priority'] == "high"
    
    def test_create_task_with_due_date(self, tool_context):
        from tools.task_tools import create_task
        
        due = date.today().isoformat()
        result = create_task(
            tool_context,
            title="Task with Due Date",
            due_date=due
        )
        
        assert result['status'] == 'success'
        assert result['task']['due_date'] == due
    
    def test_update_task(self, tool_context):
        from tools.task_tools import create_task, update_task
        
        # Create first
        create_result = create_task(tool_context, title="Original")
        task_id = create_result['task']['id']
        
        # Update
        result = update_task(tool_context, task_id, title="Updated")
        
        assert result['status'] == 'success'
        assert result['task']['title'] == "Updated"
    
    def test_list_tasks_by_status(self, tool_context):
        from tools.task_tools import create_task, list_tasks
        
        create_task(tool_context, title="Task 1")
        create_task(tool_context, title="Task 2")
        
        result = list_tasks(tool_context, status="todo")
        
        assert result['status'] == 'success'
        assert result['count'] >= 2


class TestCalendarTools:
    """Tests for calendar management tools."""
    
    def test_create_event(self, tool_context):
        from tools.calendar_tools import create_event
        
        result = create_event(
            tool_context,
            title="Test Meeting",
            start_date=date.today().isoformat(),
            start_time="14:00"
        )
        
        assert result['status'] == 'success'
        assert result['event']['title'] == "Test Meeting"
    
    def test_check_availability(self, tool_context):
        from tools.calendar_tools import check_availability
        
        result = check_availability(
            tool_context,
            date_str=date.today().isoformat(),
            start_time="10:00",
            end_time="11:00"
        )
        
        assert result['status'] == 'success'
        assert 'available' in result
    
    def test_find_free_slots(self, tool_context):
        from tools.calendar_tools import find_free_slots
        
        result = find_free_slots(
            tool_context,
            date_str=date.today().isoformat(),
            duration_minutes=30
        )
        
        assert result['status'] == 'success'
        assert 'free_slots' in result


class TestNotesTools:
    """Tests for notes management tools."""
    
    def test_create_note(self, tool_context):
        from tools.notes_tools import create_note
        
        result = create_note(
            tool_context,
            title="Test Note",
            content="Test content"
        )
        
        assert result['status'] == 'success'
        assert result['note']['title'] == "Test Note"
    
    def test_search_notes(self, tool_context):
        from tools.notes_tools import create_note, search_notes
        
        # Create a note first
        create_note(tool_context, title="Searchable Note", content="Unique content here")
        
        result = search_notes(tool_context, "Unique")
        
        assert result['status'] == 'success'
        assert result['count'] >= 1
    
    def test_pin_note(self, tool_context):
        from tools.notes_tools import create_note, pin_note, get_note
        
        create_result = create_note(tool_context, title="To Pin")
        note_id = create_result['note']['id']
        
        pin_result = pin_note(tool_context, note_id)
        
        assert pin_result['status'] == 'success'
        assert pin_result['note']['is_pinned'] == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
