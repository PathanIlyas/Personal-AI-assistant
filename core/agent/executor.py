from typing import Generator, List, Dict, Optional
from core.ai.ai_manager import ai_manager
from core.agent.tools import get_tools_description, execute_tool
from core.agent.planner import agent_planner
from core.automation.web_tasks import direct_web_action
from config.constants import DEFAULT_SYSTEM_PROMPT
from utils.logger import get_logger

logger = get_logger("agent_executor")

class AgentExecutor:
    def run_agent_stream(
        self,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        provider_name: Optional[str] = None,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        ollama_url: Optional[str] = None,
        extra_system_prompt: Optional[str] = None,
        include_tool_traces: bool = True
    ) -> Generator[str, None, None]:
        """Runs the agent loop, executing detected tools, and streaming final user outputs."""
        try:
            direct_result = self._try_direct_tool(prompt)
            if direct_result:
                yield direct_result
                return

            # Step 1: Inject tools instructions into the system prompt
            tools_desc = get_tools_description()
            system_prompt = f"{DEFAULT_SYSTEM_PROMPT}\n\n{tools_desc}"
            if extra_system_prompt:
                system_prompt = f"{system_prompt}\n\n{extra_system_prompt}"
            
            logger.info("Step 1: Checking user request for tool triggers...")
            
            # Request response from LLM
            initial_response = ai_manager.generate_response(
                prompt=prompt,
                history=history,
                system_prompt=system_prompt,
                provider_name=provider_name,
                gemini_key=gemini_key,
                openai_key=openai_key,
                ollama_url=ollama_url
            )
            
            # Step 2: Parse for tool calls
            tool_calls = agent_planner.parse_tool_calls(initial_response)
            
            if tool_calls:
                # We have tool execution requested
                logger.info(f"Agent detected {len(tool_calls)} tool calls.")
                tool_results = []
                
                for tc in tool_calls:
                    name = tc["name"]
                    args = tc["args"]
                    
                    if include_tool_traces:
                        yield f"\n*[MJ: Executing tool '{name}' with arguments {args}...]*\n"
                    
                    # Run the tool
                    result = execute_tool(name, args)
                    tool_results.append(f"Tool '{name}' execution result: {result}")
                    
                    if include_tool_traces:
                        yield f"*[Result: {result}]*\n"

                # Step 3: Send results back to LLM to form the final conversational answer
                logger.info("Step 3: Sending tool outcomes to AI for synthesis...")
                final_prompt = (
                    f"User Request: {prompt}\n\n"
                    f"You executed tools and received the following outcomes:\n"
                    f"{chr(10).join(tool_results)}\n\n"
                    f"Synthesize the final response for the user based on these outcomes."
                )
                
                # Stream the final response
                stream = ai_manager.generate_stream(
                    prompt=final_prompt,
                    history=history,
                    system_prompt=system_prompt,
                    provider_name=provider_name,
                    gemini_key=gemini_key,
                    openai_key=openai_key,
                    ollama_url=ollama_url
                )
                for chunk in stream:
                    yield chunk
            else:
                # No tool calls detected, yield the initial response directly (simulating a stream)
                logger.info("No tool calls detected. Streaming original response.")
                yield initial_response

        except Exception as e:
            logger.exception("Error in agent execution loop")
            yield f"\n[Agent Error: {str(e)}]"

    def _try_direct_tool(self, prompt: str) -> Optional[str]:
        return direct_web_action(prompt)

# Global Instance
agent_executor = AgentExecutor()
