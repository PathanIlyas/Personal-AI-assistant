from typing import Dict, Any, Callable
from core.automation.browser import open_website, search_google
from core.automation.web_tasks import open_youtube, search_youtube, open_whatsapp, send_whatsapp_message
from core.automation.files import create_folder, write_text_file, read_text_file, list_folder_contents
from core.automation.apps import launch_application
from core.automation.system import get_system_stats, execute_whitelisted_command, write_to_clipboard, read_from_clipboard
from core.memory.notes import notes_manager
from core.memory.reminders import reminders_manager
from utils.logger import get_logger

logger = get_logger("agent_tools")

# Global tool registry
TOOL_REGISTRY: Dict[str, Dict[str, Any]] = {}

def register_tool(name: str, desc: str, func: Callable):
    """Registers a tool function with a description."""
    TOOL_REGISTRY[name] = {
        "description": desc,
        "function": func
    }

# Register all capabilities
register_tool("open_website", "Opens a website URL in the browser. Arg: url (str)", open_website)
register_tool("search_google", "Searches Google for a query. Arg: query (str)", search_google)
register_tool("open_youtube", "Opens YouTube in the browser. No args.", open_youtube)
register_tool("search_youtube", "Searches YouTube. Arg: query (str)", search_youtube)
register_tool("open_whatsapp", "Opens WhatsApp Web in the browser. No args.", open_whatsapp)
register_tool("send_whatsapp", "Opens WhatsApp Web chat with a phone number and prepared message. Args: phone_or_contact (str), message (str)", send_whatsapp_message)
register_tool("launch_app", "Launches a desktop application. Arg: app_name (str)", launch_application)
register_tool("create_folder", "Creates a folder. Arg: folder_path (str)", create_folder)
register_tool("create_file", "Creates or updates a file. Args: file_path (str), content (str)", write_text_file)
register_tool("read_file", "Reads a text file. Arg: file_path (str)", read_text_file)
register_tool("list_folder", "Lists folder contents. Arg: folder_path (str)", list_folder_contents)
register_tool("get_system_stats", "Retrieves CPU, RAM, and Disk metrics. No args.", get_system_stats)
register_tool("execute_command", "Executes a whitelisted shell command. Arg: command (str)", execute_whitelisted_command)
register_tool("write_clipboard", "Writes text to clipboard. Arg: text (str)", write_to_clipboard)
register_tool("read_clipboard", "Reads text from clipboard. No args.", read_from_clipboard)
register_tool("create_note", "Creates a notebook entry. Args: title (str), content (str), tags (str, optional)", notes_manager.create_note)
register_tool("create_reminder", "Creates a task reminder. Args: title (str), description (str, optional)", reminders_manager.create_reminder)

def get_tools_description() -> str:
    """Builds a formatted text description of all registered tools for the LLM prompt."""
    desc = "You have access to the following tools. To call a tool, output a single XML tag block like:\n"
    desc += "<tool_call name=\"tool_name\">\n"
    desc += "  <param_name>value</param_name>\n"
    desc += "</tool_call>\n\n"
    desc += "Available tools:\n"
    for name, info in TOOL_REGISTRY.items():
        desc += f"- **{name}**: {info['description']}\n"
    return desc

def execute_tool(name: str, args: Dict[str, Any]) -> str:
    """Executes a tool from the registry with the provided keyword arguments."""
    if name not in TOOL_REGISTRY:
        return f"Error: Tool '{name}' is not registered."

    try:
        logger.info(f"Agent executing tool '{name}' with arguments: {args}")
        func = TOOL_REGISTRY[name]["function"]
        
        # Unpack arguments and run
        result = func(**args)
        
        # Format the output nicely
        if isinstance(result, tuple) and len(result) == 2:
            success, output = result
            return f"Success: {output}" if success else f"Failed: {output}"
        return f"Result: {str(result)}"
    except Exception as e:
        logger.exception(f"Exception running tool {name}")
        return f"Error executing tool: {str(e)}"
