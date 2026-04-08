"""
MCP (Model Context Protocol) configuration and toolset management.
Supports both local tools and remote MCP servers.
"""
import os
import logging
from typing import Optional, List, Any

import google.auth
import google.auth.transport.requests
from dotenv import load_dotenv

from config.settings import settings

logger = logging.getLogger(__name__)

# Load environment
load_dotenv()


# ============================================================================
# MCP Server URLs (Google-hosted remote servers)
# ============================================================================

BIGQUERY_MCP_URL = "https://bigquery.googleapis.com/mcp/v1"
MAPS_MCP_URL = "https://maps.googleapis.com/mcp/v1"


# ============================================================================
# MCP Toolset Configuration
# ============================================================================

def get_oauth_token() -> str:
    """Get OAuth token for Google Cloud authentication."""
    credentials, project_id = google.auth.default(
        scopes=["https://www.googleapis.com/auth/bigquery"]
    )
    credentials.refresh(google.auth.transport.requests.Request())
    return credentials.token


def get_bigquery_mcp_toolset():
    """
    Configure MCP toolset for BigQuery.
    
    This connects to Google's hosted BigQuery MCP server
    for database queries using OAuth authentication.
    
    Returns:
        MCPToolset configured for BigQuery or None if not available
    """
    try:
        from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
        from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
        
        credentials, project_id = google.auth.default(
            scopes=["https://www.googleapis.com/auth/bigquery"]
        )
        credentials.refresh(google.auth.transport.requests.Request())
        oauth_token = credentials.token
        
        headers = {
            "Authorization": f"Bearer {oauth_token}",
            "x-goog-user-project": project_id
        }
        
        tools = MCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=settings.bigquery_mcp_url or BIGQUERY_MCP_URL,
                headers=headers
            )
        )
        
        logger.info("BigQuery MCP Toolset configured successfully")
        return tools
        
    except ImportError:
        logger.warning("MCP tools not available - install google-adk with MCP support")
        return None
    except Exception as e:
        logger.error(f"Error configuring BigQuery MCP: {e}")
        return None


def get_maps_mcp_toolset():
    """
    Configure MCP toolset for Google Maps.
    
    This connects to Google's hosted Maps MCP server
    for location services using API key authentication.
    
    Returns:
        MCPToolset configured for Maps or None if not available
    """
    try:
        from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
        from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
        
        maps_api_key = settings.maps_api_key
        if not maps_api_key:
            logger.warning("MAPS_API_KEY not configured - Maps MCP will not be available")
            return None
        
        tools = MCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=settings.maps_mcp_url or MAPS_MCP_URL,
                headers={
                    "X-Goog-Api-Key": maps_api_key
                }
            )
        )
        
        logger.info("Maps MCP Toolset configured successfully")
        return tools
        
    except ImportError:
        logger.warning("MCP tools not available - install google-adk with MCP support")
        return None
    except Exception as e:
        logger.error(f"Error configuring Maps MCP: {e}")
        return None


def get_toolbox_mcp_toolset(toolbox_url: str):
    """
    Configure MCP toolset for MCP Toolbox for Databases.
    
    This connects to a self-hosted MCP Toolbox server
    that can expose database schemas as MCP tools.
    
    Args:
        toolbox_url: URL of the MCP Toolbox server
        
    Returns:
        MCPToolset configured for Toolbox or None if not available
    """
    try:
        from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
        from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
        
        tools = MCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=toolbox_url
            )
        )
        
        logger.info(f"Toolbox MCP configured for {toolbox_url}")
        return tools
        
    except ImportError:
        logger.warning("MCP tools not available")
        return None
    except Exception as e:
        logger.error(f"Error configuring Toolbox MCP: {e}")
        return None


# ============================================================================
# Tool Collection Utilities
# ============================================================================

def collect_all_mcp_tools() -> List[Any]:
    """
    Collect all available MCP tools.
    
    Returns:
        List of configured MCP toolsets
    """
    tools = []
    
    # Try to add BigQuery MCP
    bq_tools = get_bigquery_mcp_toolset()
    if bq_tools:
        tools.append(bq_tools)
    
    # Try to add Maps MCP
    maps_tools = get_maps_mcp_toolset()
    if maps_tools:
        tools.append(maps_tools)
    
    return tools


def get_mcp_status() -> dict:
    """
    Get status of MCP configurations.
    
    Returns:
        Dictionary with MCP status information
    """
    return {
        "bigquery_configured": settings.bigquery_mcp_url is not None,
        "maps_configured": settings.maps_api_key is not None,
        "google_project": settings.google_cloud_project,
        "location": settings.google_cloud_location
    }
