"""
LLM Client Module - Support for LM Studio and Ollama
"""
import requests
import json
from typing import Optional, Dict, Any, List


class LLMClient:
    """Base class for LLM clients"""
    
    def __init__(self, base_url: str, model: str = None):
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.enabled = True
    
    def is_available(self) -> bool:
        """Check if the LLM service is available"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            return response.status_code == 200
        except:
            try:
                # Try alternative health endpoint
                response = requests.get(f"{self.base_url}", timeout=2)
                return response.status_code < 500
            except:
                return False
    
    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        """Generate text from the LLM"""
        raise NotImplementedError


class LMStudioClient(LLMClient):
    """Client for LM Studio local LLM server"""
    
    def __init__(self, base_url: str = "http://localhost:1234", model: str = None):
        super().__init__(base_url, model)
        self.name = "LM Studio"
    
    def is_available(self) -> bool:
        """Check if LM Studio is running"""
        try:
            response = requests.get(f"{self.base_url}/v1/models", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_models(self) -> List[str]:
        """Get list of available models"""
        try:
            response = requests.get(f"{self.base_url}/v1/models", timeout=2)
            if response.status_code == 200:
                data = response.json()
                return [m.get('id', m) for m in data.get('data', [])]
        except:
            pass
        return []
    
    def generate(self, prompt: str, system_prompt: str = None, 
                 temperature: float = 0.7, max_tokens: int = 2000,
                 **kwargs) -> str:
        """Generate text using LM Studio API"""
        if not self.enabled:
            raise RuntimeError("LM Studio client is disabled")
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }
        
        if self.model:
            payload["model"] = self.model
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            return result.get('choices', [{}])[0].get('message', {}).get('content', '')
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f"Cannot connect to LM Studio at {self.base_url}")
        except Exception as e:
            raise RuntimeError(f"LM Studio generation failed: {str(e)}")


class OllamaClient(LLMClient):
    """Client for Ollama local LLM server"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2"):
        super().__init__(base_url, model)
        self.name = "Ollama"
    
    def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_models(self) -> List[str]:
        """Get list of available models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                data = response.json()
                return [m.get('name', m) for m in data.get('models', [])]
        except:
            pass
        return []
    
    def generate(self, prompt: str, system_prompt: str = None,
                 temperature: float = 0.7, max_tokens: int = 2000,
                 **kwargs) -> str:
        """Generate text using Ollama API"""
        if not self.enabled:
            raise RuntimeError("Ollama client is disabled")
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model or "llama3.2",
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            return result.get('message', {}).get('content', '')
        except requests.exceptions.ConnectionError:
            raise ConnectionError(f"Cannot connect to Ollama at {self.base_url}")
        except Exception as e:
            raise RuntimeError(f"Ollama generation failed: {str(e)}")


class LLMManager:
    """Manages multiple LLM clients and routing"""
    
    def __init__(self):
        self.clients: Dict[str, LLMClient] = {}
        self.active_client: str = None
        self.settings = {
            "lmstudio": {
                "enabled": True,
                "base_url": "http://localhost:1234",
                "model": None,
                "temperature": 0.7,
                "max_tokens": 2000
            },
            "ollama": {
                "enabled": True,
                "base_url": "http://localhost:11434",
                "model": "llama3.2",
                "temperature": 0.7,
                "max_tokens": 2000
            }
        }
    
    def add_client(self, name: str, client: LLMClient):
        """Add an LLM client"""
        self.clients[name] = client
        if self.active_client is None and client.enabled:
            self.active_client = name
    
    def set_active(self, name: str):
        """Set the active LLM client"""
        if name in self.clients:
            self.active_client = name
    
    def get_active_client(self) -> Optional[LLMClient]:
        """Get the currently active client"""
        if self.active_client and self.active_client in self.clients:
            return self.clients[self.active_client]
        # Try to find any enabled client
        for name, client in self.clients.items():
            if client.enabled and client.is_available():
                self.active_client = name
                return client
        return None
    
    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        """Generate text using the active client"""
        client = self.get_active_client()
        if not client:
            raise RuntimeError("No LLM client available. Please start LM Studio or Ollama.")
        
        # Merge settings
        settings = self.settings.get(self.active_client, {})
        gen_kwargs = {**settings, **kwargs}
        
        return client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=gen_kwargs.get('temperature', settings.get('temperature', 0.7)),
            max_tokens=gen_kwargs.get('max_tokens', settings.get('max_tokens', 2000))
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get status of all clients"""
        status = {}
        for name, client in self.clients.items():
            settings = self.settings.get(name, {})
            status[name] = {
                "enabled": settings.get('enabled', client.enabled),
                "active": self.active_client == name,
                "available": client.is_available(),
                "base_url": settings.get('base_url', client.base_url),
                "model": settings.get('model') or client.model,
                "models": client.get_models() if client.is_available() else [],
                "temperature": settings.get('temperature', 0.7),
                "max_tokens": settings.get('max_tokens', 2000)
            }
        return status
    
    def update_settings(self, client_name: str, **kwargs):
        """Update settings for a specific client"""
        if client_name in self.settings:
            self.settings[client_name].update(kwargs)
        
        if client_name in self.clients:
            client = self.clients[client_name]
            if 'base_url' in kwargs:
                client.base_url = kwargs['base_url']
            if 'model' in kwargs:
                client.model = kwargs['model']
            if 'enabled' in kwargs:
                client.enabled = kwargs['enabled']


def create_llm_manager() -> LLMManager:
    """Create and configure an LLM manager with default clients"""
    manager = LLMManager()
    
    lmstudio = LMStudioClient()
    ollama = OllamaClient()
    
    manager.add_client("lmstudio", lmstudio)
    manager.add_client("ollama", ollama)
    
    # Default to LM Studio if available, otherwise Ollama
    if lmstudio.is_available():
        manager.set_active("lmstudio")
    elif ollama.is_available():
        manager.set_active("ollama")
    
    return manager
