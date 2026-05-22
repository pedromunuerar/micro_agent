import sys
import os
import git_manager
import agent_planner
import agent_executor

def main():
    print("=" * 60)
    print("        🤖 WELCOME TO MICRO-AGENT (ULTRA-LIGHT)        ")
    print("=" * 60)
    
    # Check if we are inside a git repository
    if not os.path.exists(".git"):
        print("[System Error] This agent requires a Git repository to work safely.")
        print("Please run 'git init' and make an initial commit before running the agent.")
        sys.exit(1)

    # Ask the user for the objective
    user_objective = input("\nWhat is the objective/feature you want to implement? \n> ").strip()
    if not user_objective:
        print("[System Error] Objective cannot be empty.")
        sys.exit(1)

    # Setup sandbox branch
    sandbox_branch = "agent-sandbox-session"
    print(f"\n[Git] Preparing environment...")
    branch_result = git_manager.create_and_switch_branch(sandbox_branch)
    print(f"[Git] {branch_result}")

    try:
        # Phase 1: Planning
        print("\n" + "-"*40)
        print("🚀 PHASE 1: GENERATING HIGH-EFFICIENCY PLAN")
        print("-"*40)
        planning_success = agent_planner.run_planning_phase(user_objective)
        
        if not planning_success:
            print("\n[System] Planning phase failed. Rolling back changes...")
            rollback_msg = git_manager.abort_and_rollback(sandbox_branch)
            print(f"[Git] {rollback_msg}")
            sys.exit(1)
            
        print("\n[System] Plan successfully written to 'plan.md'.")
        print("Please check the 'plan.md' file. You can modify it manually if needed.")
        input("\nPress ENTER when you are ready to start the EXECUTION PHASE...")

        # Phase 2: Execution
        print("\n" + "-"*40)
        print("🛠️ PHASE 2: ATOMIC STEP EXECUTION (CONTEXT FLUSHING)")
        print("-"*40)
        execution_success = agent_executor.run_execution_phase(sandbox_branch)
        
        if not execution_success:
            print("\n[System] Execution phase failed.")
            user_decision = input("Do you want to rollback all changes? (yes/no): ").strip().lower()
            if user_decision in ['yes', 'y']:
                rollback_msg = git_manager.abort_and_rollback(sandbox_branch)
                print(f"[Git] {rollback_msg}")
            else:
                print(f"\n[System] Left changes intact in branch '{sandbox_branch}' for your inspection.")
            sys.exit(1)

        # Final decision
        print("\n" + "="*40)
        print("🎉 ALL TASKS IN THE PLAN COMPLETED SUCCESSFULLY!")
        print("=" * 40)
        print("Review your project files and the git log in the sandbox branch.")
        
        user_approval = input("\nAre you satisfied with the changes? Merge to main? (yes/no): ").strip().lower()
        if user_approval in ['yes', 'y']:
            merge_msg = git_manager.merge_and_return(sandbox_branch, target_branch="main")
            print(f"\n[Git] {merge_msg}")
            print("[System] Agent run finished successfully. Code merged!")
        else:
            discard = input("Do you want to completely discard the changes and rollback? (yes/no): ").strip().lower()
            if discard in ['yes', 'y']:
                rollback_msg = git_manager.abort_and_rollback(sandbox_branch, target_branch="main")
                print(f"\n[Git] {rollback_msg}")
                print("[System] All changes discarded safely.")
            else:
                print(f"\n[System] Staying in branch '{sandbox_branch}'. Main remains clean.")

    except KeyboardInterrupt:
        print("\n\n[System Interrupted] Process cancelled by user. Rolling back to safety...")
        try:
            rollback_msg = git_manager.abort_and_rollback(sandbox_branch)
            print(f"[Git] {rollback_msg}")
        except Exception:
            print("[Git] Ready to restore branch manually via 'git checkout main'.")
        sys.exit(1)

if __name__ == "__main__":
    main()
