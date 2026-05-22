import subprocess

def _run_git(command: list) -> str:
    """Helper function to execute git commands safely."""
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"Git Error: {e.stderr.strip()}"

def create_and_switch_branch(branch_name: str) -> str:
    """Creates a new branch and switches to it."""
    # Stash any untracked changes just in case, then checkout -b
    _run_git(["git", "stash"])
    output = _run_git(["git", "checkout", "-b", branch_name])
    return f"Switched to new branch '{branch_name}'. Details: {output}"

def commit_changes(message: str) -> str:
    """Stages all changes and creates a commit."""
    _run_git(["git", "add", "."])
    return _run_git(["git", "commit", "-m", message])

def merge_and_return(sandbox_branch: str, target_branch: str = "main") -> str:
    """Merges the sandbox branch into target branch and deletes the sandbox."""
    checkout_output = _run_git(["git", "checkout", target_branch])
    merge_output = _run_git(["git", "merge", sandbox_branch])
    delete_output = _run_git(["git", "branch", "-d", sandbox_branch])
    return f"Merged {sandbox_branch} into {target_branch}.\n{merge_output}\n{delete_output}"

def abort_and_rollback(sandbox_branch: str, target_branch: str = "main") -> str:
    """Discards all changes in the sandbox branch, returns to target, and deletes sandbox."""
    _run_git(["git", "reset", "--hard"])
    _run_git(["git", "checkout", target_branch])
    delete_output = _run_git(["git", "branch", "-D", sandbox_branch])
    return f"Aborted changes. Returned to {target_branch}. Deleted branch {sandbox_branch}.\n{delete_output}"
