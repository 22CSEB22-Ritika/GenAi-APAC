"""
Tests for agent functionality.
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(autouse=True)
def setup_database():
    """Initialize database before tests."""
    from database import init_db
    init_db()
    yield


class TestAgentImports:
    """Test that agents can be imported correctly."""
    
    def test_import_root_agent(self):
        """Test root agent import."""
        try:
            from agents import root_agent
            assert root_agent is not None
            assert root_agent.name == "orchestrator"
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")
    
    def test_import_task_agent(self):
        """Test task agent import."""
        try:
            from agents import task_agent
            assert task_agent is not None
            assert task_agent.name == "task_agent"
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")
    
    def test_import_calendar_agent(self):
        """Test calendar agent import."""
        try:
            from agents import calendar_agent
            assert calendar_agent is not None
            assert calendar_agent.name == "calendar_agent"
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")
    
    def test_import_notes_agent(self):
        """Test notes agent import."""
        try:
            from agents import notes_agent
            assert notes_agent is not None
            assert notes_agent.name == "notes_agent"
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")


class TestAgentConfiguration:
    """Test agent configuration."""
    
    def test_orchestrator_has_sub_agents(self):
        """Test that orchestrator has sub-agents configured."""
        try:
            from agents.orchestrator import orchestrator_agent
            assert hasattr(orchestrator_agent, 'sub_agents')
            assert len(orchestrator_agent.sub_agents) > 0
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")
    
    def test_task_agent_has_tools(self):
        """Test that task agent has tools."""
        try:
            from agents.task_agent import task_agent
            assert hasattr(task_agent, 'tools')
            assert len(task_agent.tools) > 0
        except ImportError as e:
            pytest.skip(f"ADK not installed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
