import json
import config
import system_tools
from llm_client import get_llm_client

# System prompt optimized for small local LLMs
PLANNING_SYSTEM_PROMPT = """You are an expert software architect in charge of the PLANNING PHASE.
Your unique goal is to gather information about the project and create a precise, step-by-step implementation plan.
You CANNOT modify code in this phase. You can only look at the directory structure and read files.

To accomplish this, you can call tools by responding ONLY with a valid JSON block containing "tool" and "arguments". Do not add conversational text around the JSON block.

Available Tools:
1. {"tool": "read_file", "arguments": {"path": "relative/path/to/file.py"}}
2. {"tool": "list_dir_contents", "arguments": {"path": "relative/path/to/dir"}}
3. {"tool": "finish_planning", "arguments": {"plan_content": "### Implementation Plan\\n\\n- [ ] Step 1: description...\\n- [ ] Step 2: description..."}}

When you have sufficient information to fulfill the user's objective, write a breakdown of tasks using the "finish_planning" tool. Ensure the tasks are atomic and highly specific.
"""

def execute_tool_for_planner(tool_name: str, arguments: dict) -> str:
    """Executes file exploration tools for the planner."""
    if tool_name == "read_file":
        return system_tools.read_file(arguments.get("path", ""))
    elif tool_name == "list_dir_contents":
        contents = system_tools.list_dir_contents(arguments.get("path", "."))
        return f"Directory contents: {', '.join(contents)}"
    else:
        return f"Error: Tool '{tool_name}' is not recognized or not allowed in planning phase."

def run_planning_phase(user_objective: str):
    """
    Runs the iterative loop where the agent explores files and outputs a plan.md.
    Context is strictly managed to remain light.
    """
    llm = get_llm_client()
    print(f"\n[Planner] Starting planning phase for objective: '{user_objective}'")
    
    # Initialize the project state
    project_tree = system_tools.generate_project_tree(config.PROJECT_ROOT, config.FILE_LIMIT)
    
    # Base prompt that resets/cleans context on each iteration to save tokens
    # We pass the original objective and the last observation only!
    last_observation = f"Project initialization completed. Here is the initial tree:\n\n{project_tree}"
    
    steps_taken = 0
    max_planning_steps = 10  # Safety circuit breaker

    while steps_taken < max_planning_steps:
        steps_taken += 1
        
        # Build a context-optimized prompt (No long chat history accumulation)
        prompt = f"""User Objective: {user_objective}
Current Iteration Step: {steps_taken}/{max_planning_steps}

Last Observation:
{last_observation}

What is your next action? Respond ONLY with a valid JSON tool call block."""

        print(f"[Planner] Thinking... (Step {steps_taken})")
        response_text = llm.generate(prompt, system_prompt=PLANNING_SYSTEM_PROMPT).strip()
        
        # Try to clean common markdown artifacts from the LLM response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        try:
            action = json.loads(response_text)
            tool_name = action.get("tool")
            arguments = action.get("arguments", {})
            
            print(f"[Planner] Agent decided to call tool: {tool_name}")
            
            # Check for termination condition
            if tool_name == "finish_planning":
                plan_content = arguments.get("plan_content", "")
                system_tools.write_file("plan.md", plan_content)
                print("[Planner] Success: plan.md has been generated and saved!")
                return True
                
            # Execute exploration tool and get fresh observation
            tool_result = execute_tool_for_planner(tool_name, arguments)
            
            # To keep context ultra-light, we drop the full history and summarize the next step
            last_observation = f"Executed tool '{tool_name}' with args {arguments}.\nResult:\n{tool_result}"
            
        except json.JSONDecodeError:
            print(f"[Planner] Warning: LLM returned non-JSON text. Attempting to recover...")
            last_observation = f"Error: Your response was not a valid JSON block. You must return only JSON.\nRaw response was:\n{response_text}"

    print("[Planner] Failed: Reached maximum planning steps without a finalized plan.")
    return False
