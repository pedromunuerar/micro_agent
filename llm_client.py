import json
import urllib.request
from abc import ABC, abstractmethod
import config

class LLMClient(ABC):
    """Abstract base class for LLM communication."""
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """Sends a request to the LLM and returns the text response."""
        pass

class OllamaClient(LLMClient):
    """Connector for Ollama API."""
    
    def __init__(self):
        self.url = config.OLLAMA_URL
        self.model = config.OLLAMA_MODEL

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0.1  # Low temperature for stable tool usage
            }
        }
        
        try:
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                self.url, 
                data=data, 
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req) as response:
                res_body = json.loads(response.read().decode("utf-8"))
                return res_body.get("response", "")
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

class LlamaCppClient(LLMClient):
    """Connector for llama.cpp server endpoint."""
    
    def __init__(self):
        self.url = config.LLAMACPP_URL

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        # Llama.cpp usually expects the system prompt formatted inside the main prompt
        full_prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
        
        payload = {
            "prompt": full_prompt,
            "temperature": 0.1,
            "n_predict": 1024,
            "stop": ["<|im_end|>", "User:"]
        }
        
        try:
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                self.url, 
                data=data, 
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req) as response:
                res_body = json.loads(response.read().decode("utf-8"))
                return res_body.get("content", "")
        except Exception as e:
            return f"Error connecting to llama.cpp: {str(e)}"

def get_llm_client() -> LLMClient:
    """Factory function to fetch the configured LLM client."""
    if config.LLM_PROVIDER.lower() == "ollama":
        return OllamaClient()
    elif config.LLM_PROVIDER.lower() == "llamacpp":
        return LlamaCppClient()
    else:
        raise ValueError(f"Unknown LLM provider: {config.LLM_PROVIDER}")
