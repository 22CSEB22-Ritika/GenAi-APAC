"""
Main agent module entry point.
This file exports the root_agent for ADK discovery.
"""
import os
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Import the orchestrator as the root agent
from .orchestrator import orchestrator_agent

# The root_agent is what ADK looks for as the entry point
root_agent = orchestrator_agent

logger.info(f"Multi-Agent Assistant initialized with model: {os.getenv('MODEL_NAME', 'gemini-2.5-flash')}")
