"""
Agent Runner for the AI Chatbot Layer.

Uses OpenRouter LLM with manual tool execution loop.
Falls back to keyword-based intent matching when LLM is unreachable.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List

from openai import AsyncOpenAI, APIConnectionError, APITimeoutError
from agents import set_default_openai_client

from ..core.config import get_settings

logger = logging.getLogger(__name__)

_client_initialized = False


async def _init_openrouter_client() -> AsyncOpenAI:
    """Initialize the OpenRouter AsyncOpenAI client."""
    global _client_initialized
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.openrouter_api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=15.0,
    )
    set_default_openai_client(client)
    _client_initialized = True
    logger.info("OpenRouter client initialized: model=%s", settings.openrouter_model)
    return client


def _build_openai_tools(tools: List[Dict[str, Any]]) -> list:
    """Build OpenAI function tool schemas from MCP tool definitions."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool.get("parameters", {}),
            },
        }
        for tool in tools
    ]


def _find_tool_handler(tool_name: str, tools: List[Dict[str, Any]]):
    """Find the handler function for a given tool name."""
    for tool in tools:
        if tool["name"] == tool_name:
            return tool.get("handler")
    return None


async def run_agent(
    user_message: str,
    history: List[Dict[str, str]],
    mcp_tools: List[Dict[str, Any]],
    session: Any,
) -> Dict[str, Any]:
    """
    Run the AI agent with conversation, tools, and fallback.
    """
    global _client_initialized
    if not _client_initialized:
        await _init_openrouter_client()

    settings = get_settings()
    from .prompts import SYSTEM_PROMPT

    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    openai_tools = _build_openai_tools(mcp_tools)
    executed_tools: List[Dict[str, Any]] = []
    max_iterations = 5

    try:
        for _ in range(max_iterations):
            client = AsyncOpenAI(
                api_key=settings.openrouter_api_key,
                base_url="https://openrouter.ai/api/v1",
                timeout=15.0,
            )

            response = await client.chat.completions.create(
                model=settings.openrouter_model,
                messages=messages,
                tools=openai_tools if openai_tools else None,
                tool_choice="auto",
                max_tokens=500,
            )

            choice = response.choices[0]
            message = choice.message

            if not message.tool_calls:
                return {
                    "response": message.content or "I processed your request.",
                    "tool_calls": executed_tools,
                }

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments or "{}")
                except json.JSONDecodeError:
                    func_args = {}

                handler = _find_tool_handler(func_name, mcp_tools)
                if handler:
                    try:
                        tool_result = await handler(**func_args)
                    except Exception as e:
                        logger.error("Tool %s error: %s", func_name, e)
                        tool_result = {"success": False, "error": str(e)}
                else:
                    tool_result = {"success": False, "error": f"Unknown tool: {func_name}"}

                executed_tools.append({"tool": func_name, "args": func_args})
                messages.append({"role": "assistant", "tool_calls": [tool_call.model_dump()]})
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result),
                })

        return {"response": "Processed but ran out of context.", "tool_calls": executed_tools}

    except (APIConnectionError, APITimeoutError) as e:
        logger.warning("LLM unreachable: %s, using fallback", e)
        return await _fallback_intent_match_async(user_message, mcp_tools)
    except Exception as e:
        logger.warning("LLM error: %s, using fallback", e)
        return await _fallback_intent_match_async(user_message, mcp_tools)


async def _fallback_intent_match_async(user_message: str, mcp_tools: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Async fallback: keyword-based intent matching with tool execution."""
    msg = user_message.lower()
    keyword_map = {
        "add": "add_task", "create": "add_task", "new task": "add_task",
        "list": "list_tasks", "show": "list_tasks", "what": "list_tasks", "my tasks": "list_tasks",
        "done": "complete_task", "complete": "complete_task", "finish": "complete_task",
        "delete": "delete_task", "remove": "delete_task",
        "update": "update_task", "change": "update_task", "rename": "update_task",
    }

    intent = None
    for keyword, tool_name in keyword_map.items():
        if keyword in msg:
            intent = tool_name
            break

    if intent is None:
        return {
            "response": "I couldn't understand your request. Try: 'add a task to...', 'show my tasks', 'complete task', or 'delete task'.",
            "tool_calls": [],
        }

    handler = _find_tool_handler(intent, mcp_tools)
    if handler is None:
        return {"response": f"Tool '{intent}' not available.", "tool_calls": []}

    # Build args from message
    args: Dict[str, Any] = {}
    if intent == "add_task":
        for pattern in ["task to ", "task: "]:
            idx = msg.find(pattern)
            if idx != -1:
                args["title"] = user_message[idx + len(pattern):].strip()
                break
        else:
            # Take everything after first verb
            for verb in ["add", "create"]:
                idx = msg.find(verb)
                if idx != -1:
                    args["title"] = user_message[idx + len(verb):].strip()
                    # Remove leading " a " or " the " or " task "
                    args["title"] = args["title"].lstrip(" aA").lstrip(" tT").lstrip(" ")
                    break
            else:
                args["title"] = user_message.strip()
        # user_id is already captured in handler closure
    elif intent == "list_tasks":
        args["status"] = "pending" if "pending" in msg else "completed" if "completed" in msg else "all"
    elif intent in ("complete_task", "delete_task"):
        # Try to find a task_id or just return guidance
        args["task_id"] = None  # handler will error gracefully
    elif intent == "update_task":
        args["task_id"] = None

    try:
        result = await handler(**{k: v for k, v in args.items() if v is not None})
    except Exception as e:
        result = {"success": False, "error": str(e)}

    response_map = {
        "add_task": "I've created the task for you.",
        "list_tasks": "Here are your tasks.",
        "complete_task": "Task marked as completed.",
        "delete_task": "Task deleted.",
        "update_task": "Task updated.",
    }
    default_response = response_map.get(intent, "Request processed.")

    if result.get("success"):
        # Enrich response with data
        if intent == "list_tasks" and "tasks" in result:
            tasks = result.get("tasks", [])
            if tasks:
                task_lines = "\n".join(f"  {'[x]' if t['completed'] else '[ ]'} {t['title']}" for t in tasks)
                return {
                    "response": f"{default_response}\n\n{task_lines}",
                    "tool_calls": [{"tool": intent, "args": args}],
                }
            else:
                return {
                    "response": "You don't have any tasks yet.",
                    "tool_calls": [{"tool": intent, "args": args}],
                }
        elif intent == "add_task" and "title" in result:
            return {
                "response": f"I've created the task: \"{result.get('title', 'Untitled')}\"",
                "tool_calls": [{"tool": intent, "args": args}],
            }
        return {
            "response": default_response,
            "tool_calls": [{"tool": intent, "args": args}],
        }
    else:
        return {
            "response": f"Error: {result.get('error', 'Unknown error')}",
            "tool_calls": [{"tool": intent, "args": args}],
        }
