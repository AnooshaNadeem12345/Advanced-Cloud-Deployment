"""
MCP Server initialization for AI Chatbot Layer.

Provides MCP server setup with tool registration.
The server exposes all 5 task management tools to the agent.
"""

import logging
from typing import Any, Callable, Dict, List

logger = logging.getLogger(__name__)

# Registry of MCP tools available to the agent
_mcp_tools: List[Dict[str, Any]] = []


def register_tool(
    name: str,
    description: str,
    parameters: Dict[str, Any],
    handler: Callable,
) -> Dict[str, Any]:
    """
    Register an MCP tool with the server.

    Args:
        name: Tool name (e.g., 'add_task').
        description: Human-readable tool description.
        parameters: JSON Schema for tool parameters.
        handler: Async callable that executes the tool logic.

    Returns:
        Dict: The registered tool definition.
    """
    tool_def = {
        "name": name,
        "description": description,
        "parameters": parameters,
        "handler": handler,
    }
    _mcp_tools.append(tool_def)
    logger.info("MCP tool registered: %s", name)
    return tool_def


def get_registered_tools() -> List[Dict[str, Any]]:
    """
    Get all registered MCP tools.

    Returns:
        List[Dict]: List of tool definitions with handlers.
    """
    return list(_mcp_tools)


def get_tool_handlers() -> Dict[str, Callable]:
    """
    Get a mapping of tool names to their handler functions.

    Returns:
        Dict[str, Callable]: Tool name → handler mapping.
    """
    return {tool["name"]: tool["handler"] for tool in _mcp_tools}


def reset_tools() -> None:
    """
    Clear all registered tools. Used primarily in tests.
    """
    _mcp_tools.clear()
