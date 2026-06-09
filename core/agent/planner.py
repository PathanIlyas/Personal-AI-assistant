import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger("agent_planner")

class AgentPlanner:
    def parse_tool_calls(self, text: str) -> List[Dict[str, Any]]:
        """Parses LLM output text for XML tool calls of the form:
        <tool_call name="tool_name">
            <param1>value1</param1>
        </tool_call>
        """
        tool_calls = []
        
        # Regex to find all <tool_call ...>...</tool_call> blocks
        pattern = re.compile(r'(<tool_call\s+name="[^"]+">.*?</tool_call>)', re.DOTALL)
        matches = pattern.findall(text)
        
        for match in matches:
            try:
                # Wrap in root to make it valid XML if needed, but match itself is self-contained
                # We replace & with &amp; to avoid XML parser breaking on URLs
                safe_xml = match.replace("&", "&amp;")
                
                root = ET.fromstring(safe_xml)
                tool_name = root.attrib.get("name")
                
                if not tool_name:
                    continue
                
                args = {}
                for child in root:
                    # Parameter tag name is the parameter name, text is the value
                    args[child.tag] = child.text.strip() if child.text else ""
                
                tool_calls.append({
                    "name": tool_name,
                    "args": args
                })
            except Exception as e:
                logger.error(f"Failed to parse tool call block: {match}. Error: {e}")
                
        return tool_calls

# Global Instance
agent_planner = AgentPlanner()
