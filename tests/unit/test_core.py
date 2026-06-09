import pytest
from core.agent.planner import agent_planner
from core.agent.tools import TOOL_REGISTRY, execute_tool

def test_xml_tool_call_parsing():
    sample_llm_output = """
    I will search Google for the weather today.
    <tool_call name="search_google">
        <query>weather in San Francisco today</query>
    </tool_call>
    Let me know if you need anything else.
    """
    
    calls = agent_planner.parse_tool_calls(sample_llm_output)
    
    assert len(calls) == 1
    assert calls[0]["name"] == "search_google"
    assert calls[0]["args"] == {"query": "weather in San Francisco today"}

def test_tool_registry():
    assert "open_website" in TOOL_REGISTRY
    assert "search_google" in TOOL_REGISTRY
    assert "get_system_stats" in TOOL_REGISTRY
    
    # Executing an unregistered tool returns an error message
    result = execute_tool("non_existent_tool", {})
    assert "not registered" in result
