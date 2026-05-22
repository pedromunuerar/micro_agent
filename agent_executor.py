import json
import config
import system_tools
import git_manager
from llm_client import get_llm_client

# System prompt optimized for small local LLMs during execution phase
EXECUTION_SYSTEM_PROMPT = """You are an expert software developer in charge of the EXECUTION PHASE.
Your single goal is to execute the CURRENT STEP provided by the user using the available tools.
Do not attempt to do more than what the current step specifies.

To interact with the project, you must respond ONLY with a valid JSON block containing "tool" and "arguments". Do not write markdown text or explanations outside the JSON block.

Available Tools:
1. {"tool": "read_file", "arguments": {"path": "relative/path/to/file.py"}}
2. {"tool": "patch_file", "arguments": {"path": "relative/path/to/file.py", "search_text": "exact code block to find", "replace_text": "new code block to insert"}}
3. {"tool": "write_file", "arguments": {"path": "relative/path/to/file.py", "content": "full text content for new/overwritten file"}}
4. {"tool": "finish_step", "arguments": {"summary": "Brief explanation of changes made"}}

When you have successfully implemented and verified the requirement for the current step, call "finish_step".
"""

def execute_tool_for_executor(tool_name: str, arguments: dict) -> str:
    """Executes code modification and read tools for the executor."""
    if tool_name == "read_file":
        return system_tools.read_file(arguments.get("path", ""))
    elif tool_name == "write_file":
        return system_tools.write_file(arguments.get("path", ""), arguments.get("content", ""))
    elif tool_name == "patch_file":
        return system_tools.patch_file(arguments.get("path", ""), arguments.get("search_text", ""), arguments.get("replace_text", ""))
    else:
        return f"Error: Tool '{tool_name}' is not recognized or not allowed in execution phase."

def parse_next_step(plan_path: str) -> tuple:
    """Reads plan.md and returns the first unchecked line and its index, or None."""
    try:
        with open(plan_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for idx, line in enumerate(lines):
            if "- [ ]" in line:
                return line.strip(), idx, lines
        return None, -1, lines
    except Exception as e:
        print(f"[Executor] Error parsing plan: {str(e)}")
        return None, -1, []

def mark_step_completed(plan_path: str, lines: list, idx: int):
    """Updates plan.md setting the completed step to [x]."""
    lines[idx] = lines[idx].replace("- [ ]", "- [x]")
    with open(plan_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)

def run_execution_phase(sandbox_branch: str) -> bool:
    """
    Sequentially processes each task in plan.md.
    FLUSHES the LLM context completely after every single step.
    """
    llm = get_llm_client()
    plan_file = "plan.md"
    
    print("\n[Executor] Starting execution phase...")

    while True:
        # Step 1: Identify the next task to work on
        next_step_data = parse_next_step(plan_file)
        current_step_text, step_idx, all_lines = next_step_data
        
        if not current_step_text:
            print("[Executor] All steps completed in plan.md!")
            return True
            
        print(f"\n[Executor] Processing current step: '{current_step_text}'")
        
        # Reset observation for this specific task
        project_tree = system_tools.generate_project_tree(config.PROJECT_ROOT, config.FILE_LIMIT)
        last_observation = f"Project status tree:\n{project_tree}\n\nYour task is to complete this step: {current_step_text}"
        
        step_done = False
        task_attempts = 0
        max_task_attempts = 8  # Safety circuit breaker per atomic task
        
        # Inner loop to solve the individual task
        while not step_done and task_attempts < max_task_attempts:
            task_attempts += 1
            
            # Context Optimization: The prompt strictly contains only the current objective and latest outcome
            prompt = f"""Current Step Objective: {current_step_text}
Task Step Iteration: {task_attempts}/{max_task_attempts}

Last System Feedback:
{last_observation}

Provide your action in JSON format:"""
            
            print(f"[Executor] Thinking... (Attempt {task_attempts} for this step)")
            response_text = llm.generate(prompt, system_prompt=EXECUTION_SYSTEM_PROMPT).strip()
            
            # Normalize response format if model includes markdown code blocks
            if response_text.startswith("```"):
                lines = response_text.splitlines()
                if len(lines) >= 2 and lines[0].startswith("```"):
                    response_text = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])
            
            try:
                action = json.loads(response_text)
                tool_name = action.get("tool")
                arguments = action.get("arguments", {})
                
                print(f"[Executor] Calling tool: {tool_name}")
                
                if tool_name == "finish_step":
                    summary = arguments.get("summary", "Step finished.")
                    print(f"[Executor] Step approved by agent: {summary}")
                    
                    # Persist changes in Git and save state in markdown file
                    mark_step_completed(plan_file, all_lines, step_idx)
                    git_manager.commit_changes(f"Agent finished step: {current_step_text}")
                    
                    step_done = True
                    print("[Context Flush] --- Context destroyed and reset for the next task ---")
                    
                else:
                    # Run standard file editing tool
                    tool_result = execute_tool_for_executor(tool_name, arguments)
                    last_observation = f"Executed tool '{tool_name}'. Result:\n{tool_result}"
                    
            except json.JSONDecodeError:
                print("[Executor] Warning: Response was not valid JSON.")
                last_observation = f"Error: Invalid JSON response. Output raw JSON ONLY.\nReceived:\n{response_text}"
        
        if not step_done:
            print(f"[Executor] Critical Error: Agent failed to resolve step: {current_step_text}")
            return False
