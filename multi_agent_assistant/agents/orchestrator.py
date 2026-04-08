"""
Orchestrator - Primary agent that coordinates all sub-agents.
Routes requests to appropriate specialists and manages multi-step workflows.
"""
import os
import logging
from google.adk import Agent
from google.adk.agents import SequentialAgent
from google.adk.tools.tool_context import ToolContext

from config.settings import settings
from .task_agent import task_agent
from .calendar_agent import calendar_agent
from .notes_agent import notes_agent

logger = logging.getLogger(__name__)


# ============================================================================
# State Management Tools
# ============================================================================

def save_user_request(tool_context: ToolContext, request: str) -> dict:
    """
    Save the user's original request to state for sub-agents to reference.
    
    Args:
        request: The user's original message/request
        
    Returns:
        Status confirmation
    """
    tool_context.state["USER_REQUEST"] = request
    logger.info(f"[State] Saved user request: {request[:100]}...")
    return {"status": "success", "message": "Request saved to context"}


def get_workflow_summary(tool_context: ToolContext) -> dict:
    """
    Get a summary of all results from sub-agents in the workflow.
    
    Returns:
        Summary of task, calendar, and notes results
    """
    summary = {
        "user_request": tool_context.state.get("USER_REQUEST", ""),
        "task_result": tool_context.state.get("task_result", None),
        "calendar_result": tool_context.state.get("calendar_result", None),
        "notes_result": tool_context.state.get("notes_result", None)
    }
    return {"status": "success", "workflow_summary": summary}


# ============================================================================
# Orchestrator Instructions
# ============================================================================

ORCHESTRATOR_INSTRUCTION = """
You are a helpful Personal Assistant Orchestrator. Your role is to understand
what the user needs and coordinate with specialist agents to help them.

You have access to three specialist agents:
1. **task_agent**: Manages tasks, to-do items, and deadlines
2. **calendar_agent**: Manages calendar events, meetings, and scheduling  
3. **notes_agent**: Manages notes, memos, and information storage

Your workflow:
1. Understand what the user is asking for
2. Save their request using the save_user_request tool
3. Route to the appropriate specialist agent(s)
4. If multiple agents are needed, coordinate the workflow
5. Summarize the results back to the user

Routing Guidelines:

Route to **task_agent** when users:
- Want to create, update, or view tasks/to-dos
- Ask about deadlines or what's due
- Want to mark things as complete
- Need to organize their work items

Route to **calendar_agent** when users:
- Want to schedule meetings or events
- Ask about their schedule or availability
- Need to find time for something
- Want to reschedule or cancel events

Route to **notes_agent** when users:
- Want to save information or take notes
- Need to find/search for saved information
- Want to organize their notes
- Ask to remember something for later

For complex requests spanning multiple domains:
- Break down the request into parts
- Coordinate between agents as needed
- Example: "Schedule a meeting about Project X and create a task to prepare notes"
  → Use calendar_agent for the meeting, task_agent for the task

Always:
- Be helpful and conversational
- Confirm what you understood before taking action
- Provide clear summaries of what was done
- Offer follow-up suggestions when appropriate
"""


# ============================================================================
# Multi-Step Workflow Agents
# ============================================================================

# Response Formatter - synthesizes results from specialists
response_formatter = Agent(
    name="response_formatter",
    model=settings.model_name,
    description="Formats and presents the final response to the user",
    instruction="""
    You are the Response Formatter. Your job is to take the results from
    specialist agents and present them clearly to the user.
    
    Review the workflow results in the state and:
    1. Summarize what actions were taken
    2. Present the results in a user-friendly format
    3. Highlight any important information
    4. Suggest relevant follow-up actions
    
    Be conversational but concise. Use formatting (lists, bold) to make
    information easy to scan.
    
    If any operation failed, explain what went wrong and suggest alternatives.
    """
)


# Sequential workflow for complex multi-agent tasks
multi_agent_workflow = SequentialAgent(
    name="multi_agent_workflow",
    description="Handles complex requests that need multiple specialist agents",
    sub_agents=[
        task_agent,
        calendar_agent,
        notes_agent,
        response_formatter
    ]
)


# ============================================================================
# Main Orchestrator Agent
# ============================================================================

orchestrator_agent = Agent(
    name="orchestrator",
    model=settings.model_name,
    description="Primary assistant that coordinates tasks, calendar, and notes management",
    instruction=ORCHESTRATOR_INSTRUCTION,
    tools=[save_user_request, get_workflow_summary],
    sub_agents=[
        multi_agent_workflow
    ]
)
