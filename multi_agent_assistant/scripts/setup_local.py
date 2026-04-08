"""
Local setup script for Multi-Agent Assistant.
Initializes the database and creates sample data.
"""
import os
import sys
from datetime import datetime, date, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import init_db, get_db_session, Task, Event, Note, Tag
from database.models import TaskPriority, TaskStatus, EventStatus


def create_sample_data():
    """Create sample tasks, events, and notes for testing."""
    print("Creating sample data...")
    
    with get_db_session() as session:
        # Create tags
        tags = {
            "work": Tag(name="work", color="#FF5722"),
            "personal": Tag(name="personal", color="#4CAF50"),
            "urgent": Tag(name="urgent", color="#F44336"),
            "meeting": Tag(name="meeting", color="#2196F3"),
            "project": Tag(name="project", color="#9C27B0")
        }
        for tag in tags.values():
            session.add(tag)
        
        # Create sample tasks
        today = date.today()
        tasks = [
            Task(
                title="Review project proposal",
                description="Go through the Q2 project proposal and provide feedback",
                priority=TaskPriority.HIGH,
                status=TaskStatus.TODO,
                due_date=today + timedelta(days=2),
                estimated_hours=2
            ),
            Task(
                title="Prepare presentation slides",
                description="Create slides for the team meeting on Friday",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.IN_PROGRESS,
                due_date=today + timedelta(days=4),
                estimated_hours=3
            ),
            Task(
                title="Update documentation",
                description="Update the API documentation with new endpoints",
                priority=TaskPriority.LOW,
                status=TaskStatus.TODO,
                due_date=today + timedelta(days=7)
            ),
            Task(
                title="Fix login bug",
                description="Users are getting logged out unexpectedly",
                priority=TaskPriority.URGENT,
                status=TaskStatus.TODO,
                due_date=today
            ),
            Task(
                title="Team retrospective action items",
                description="Complete action items from last sprint retrospective",
                priority=TaskPriority.MEDIUM,
                status=TaskStatus.TODO,
                due_date=today + timedelta(days=3)
            )
        ]
        
        # Add tags to tasks
        tasks[0].tags.append(tags["work"])
        tasks[0].tags.append(tags["project"])
        tasks[1].tags.append(tags["work"])
        tasks[1].tags.append(tags["meeting"])
        tasks[3].tags.append(tags["urgent"])
        tasks[3].tags.append(tags["work"])
        
        for task in tasks:
            session.add(task)
        
        # Create sample events
        events = [
            Event(
                title="Team Standup",
                description="Daily standup meeting",
                location="Conference Room A",
                start_date=today,
                start_time=datetime.strptime("09:30", "%H:%M").time(),
                end_date=today,
                end_time=datetime.strptime("09:45", "%H:%M").time(),
                status=EventStatus.SCHEDULED,
                reminder_minutes=10
            ),
            Event(
                title="Project Review Meeting",
                description="Review Q2 project progress with stakeholders",
                location="Main Conference Room",
                start_date=today + timedelta(days=1),
                start_time=datetime.strptime("14:00", "%H:%M").time(),
                end_date=today + timedelta(days=1),
                end_time=datetime.strptime("15:30", "%H:%M").time(),
                status=EventStatus.CONFIRMED,
                reminder_minutes=30,
                attendees="john@company.com,jane@company.com"
            ),
            Event(
                title="1:1 with Manager",
                description="Weekly sync with manager",
                start_date=today + timedelta(days=2),
                start_time=datetime.strptime("10:00", "%H:%M").time(),
                end_date=today + timedelta(days=2),
                end_time=datetime.strptime("10:30", "%H:%M").time(),
                status=EventStatus.SCHEDULED
            ),
            Event(
                title="Team Lunch",
                description="Team building lunch at Italian restaurant",
                location="Olive Garden",
                start_date=today + timedelta(days=5),
                start_time=datetime.strptime("12:00", "%H:%M").time(),
                end_date=today + timedelta(days=5),
                end_time=datetime.strptime("13:30", "%H:%M").time(),
                status=EventStatus.TENTATIVE
            )
        ]
        
        for event in events:
            session.add(event)
        
        # Create sample notes
        notes = [
            Note(
                title="Meeting Notes - Product Roadmap",
                content="""# Product Roadmap Discussion
                
## Attendees
- Product Manager
- Engineering Lead
- Design Lead

## Key Topics

### Q2 Priorities
1. User authentication improvements
2. Mobile app launch
3. API v2 development

### Decisions Made
- Mobile app MVP targeted for June
- Will hire 2 more frontend developers

### Action Items
- [ ] Create technical spec for auth improvements
- [ ] Set up mobile app repository
- [ ] Schedule design review
""",
                folder="Work",
                is_pinned=True
            ),
            Note(
                title="API Documentation Notes",
                content="""# API Documentation Updates

## New Endpoints to Document
- POST /api/v1/chat
- GET /api/v1/tasks
- POST /api/v1/events

## Changes
- Authentication header format changed
- New query parameters for filtering
""",
                folder="Work"
            ),
            Note(
                title="Quick Ideas",
                content="""- Implement dark mode
- Add keyboard shortcuts
- Consider WebSocket for real-time updates
- Look into caching strategies
""",
                folder="Ideas"
            ),
            Note(
                title="Weekly Goals",
                content="""# This Week's Goals

1. Complete API refactoring
2. Write tests for new features
3. Review PRs from team
4. Prepare demo for stakeholders
""",
                is_pinned=True
            )
        ]
        
        # Add tags to notes
        notes[0].tags.append(tags["meeting"])
        notes[0].tags.append(tags["project"])
        notes[1].tags.append(tags["work"])
        
        for note in notes:
            session.add(note)
        
        session.commit()
    
    print("Sample data created successfully!")


def main():
    """Main setup function."""
    print("=" * 50)
    print("Multi-Agent Assistant - Local Setup")
    print("=" * 50)
    
    # Check for .env file
    env_path = Path(__file__).parent.parent / ".env"
    env_example_path = Path(__file__).parent.parent / ".env.example"
    
    if not env_path.exists():
        if env_example_path.exists():
            print("\n⚠️  No .env file found. Creating from .env.example...")
            import shutil
            shutil.copy(env_example_path, env_path)
            print("   Created .env file. Please edit it with your configuration.")
        else:
            print("\n⚠️  No .env file found. Please create one from .env.example")
    
    # Initialize database
    print("\n📦 Initializing database...")
    try:
        init_db()
        print("   Database initialized successfully!")
    except Exception as e:
        print(f"   Error: {e}")
        return 1
    
    # Ask about sample data
    print("\n📊 Would you like to create sample data? (y/n)")
    response = input().strip().lower()
    
    if response == 'y':
        try:
            create_sample_data()
        except Exception as e:
            print(f"   Error creating sample data: {e}")
    
    print("\n✅ Setup complete!")
    print("\nTo run the application:")
    print("  1. ADK Web UI:     adk web agents")
    print("  2. ADK Terminal:   adk run agents")
    print("  3. FastAPI Server: python -m api.main")
    print("\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
