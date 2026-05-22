import os

# Project settings
FILE_LIMIT = 15  # The 'X' value: if project files > 15, only directories are shown
PROJECT_ROOT = os.getcwd()

# LLM Configuration
# Options: "ollama" or "llamacpp"
LLM_PROVIDER = "ollama"  

# API Endpoints (Default local ports)
OLLAMA_URL = "http://localhost:11434/api/generate"
LLAMACPP_URL = "http://localhost:8080/completion"

# Model names (Only needed for Ollama, e.g., "llama3", "mistral", "qwen2.5-coder")
OLLAMA_MODEL = "qwen2.5-coder:7b" 
