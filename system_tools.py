import os
from pathlib import Path

def count_files(root_dir: str) -> int:
    """Counts all files in the project, ignoring hidden folders like .git."""
    count = 0
    for root, dirs, files in os.walk(root_dir):
        # Ignore hidden directories like .git
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        count += len(files)
    return count

def generate_project_tree(root_dir: str, file_limit: int) -> str:
    """
    Generates a string representation of the project tree.
    If total files > file_limit, it only shows directories.
    Otherwise, it shows directories and files.
    """
    total_files = count_files(root_dir)
    show_files = total_files <= file_limit
    tree_lines = [f"Project Root: {os.path.basename(os.path.abspath(root_dir))} (Total files: {total_files})"]
    
    def _build_tree(current_dir: Path, prefix: str = ""):
        # Sort directories and files for consistent output
        try:
            entries = sorted(current_dir.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
        except PermissionError:
            return

        # Filter out hidden files/dirs (like .git)
        entries = [e for e in entries if not e.name.startswith('.')]

        for i, entry in enumerate(entries):
            is_last = (i == len(entries) - 1)
            connector = "└── " if is_last else "├── "
            
            if entry.is_dir():
                tree_lines.append(f"{prefix}{connector}{entry.name}/")
                new_prefix = prefix + ("    " if is_last else "│   ")
                _build_tree(entry, new_prefix)
            elif entry.is_file() and show_files:
                tree_lines.append(f"{prefix}{connector}{entry.name}")

    _build_tree(Path(root_dir))
    return "\n".join(tree_lines)

def list_dir_contents(path: str) -> list:
    """Lists the contents of a specific directory (names only)."""
    try:
        return sorted([entry.name for entry in Path(path).iterdir() if not entry.name.startswith('.')])
    except Exception as e:
        return [f"Error listing directory: {str(e)}"]

def read_file(path: str) -> str:
    """Reads and returns the full content of a file."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_file(path: str, content: str) -> str:
    """Overwrites or creates a file with the provided content."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"File written successfully at {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def patch_file(path: str, search_text: str, replace_text: str) -> str:
    """
    Partially modifies a file by replacing a specific block of text.
    Safe and token-efficient.
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if search_text not in content:
            return f"Error: The target text to replace was not found in {path}"
        
        updated_content = content.replace(search_text, replace_text, 1) # Only replace first occurrence for safety
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        return f"File {path} successfully patched."
    except Exception as e:
        return f"Error patching file: {str(e)}"
