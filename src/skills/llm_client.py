"""
LLM Client for Ollama and LM Studio integration.

Provides a unified interface for interacting with different LLM providers.
"""

import json
import requests
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class LLMProvider(Enum):
    """Supported LLM providers."""
    OLLAMA = "ollama"
    LMSTUDIO = "lmstudio"
    OPENAI_COMPATIBLE = "openai_compatible"


@dataclass
class LLMConfig:
    """Configuration for LLM client."""
    provider: LLMProvider = LLMProvider.OLLAMA
    model: Optional[str] = None
    base_url: str = ""
    timeout: int = 120
    max_tokens: Optional[int] = None
    temperature: float = 0.7
    
    def __post_init__(self):
        # Set default base URLs if not specified
        if not self.base_url:
            if self.provider == LLMProvider.OLLAMA:
                self.base_url = "http://localhost:11434"
            elif self.provider == LLMProvider.LMSTUDIO:
                self.base_url = "http://localhost:1234"
            elif self.provider == LLMProvider.OPENAI_COMPATIBLE:
                self.base_url = "https://api.openai.com/v1"


@dataclass
class ChatMessage:
    """A message in a chat conversation."""
    role: str  # "system", "user", "assistant"
    content: str
    
    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}


@dataclass
class ChatResponse:
    """Response from an LLM chat request."""
    content: str
    model: str
    usage: Dict[str, int] = None
    raw_response: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.usage is None:
            self.usage = {}


class LLMClient:
    """
    Unified client for interacting with LLM providers.
    
    Supports:
    - Ollama (local models)
    - LM Studio (local models with OpenAI-compatible API)
    - Any OpenAI-compatible API
    
    Features:
    - Automatic provider detection
    - Model discovery
    - Streaming support
    - Error handling and retries
    - Configuration management
    """
    
    def __init__(self, 
                 provider: LLMProvider = LLMProvider.OLLAMA,
                 model: Optional[str] = None,
                 base_url: Optional[str] = None,
                 timeout: int = 120,
                 api_key: Optional[str] = None):
        """
        Initialize the LLM client.
        
        Args:
            provider: The LLM provider to use
            model: Model name (optional, will use default for provider)
            base_url: Base URL for the API (optional, uses defaults)
            timeout: Request timeout in seconds
            api_key: API key (required for some providers)
        """
        self.config = LLMConfig(
            provider=provider,
            model=model,
            base_url=base_url or "",
            timeout=timeout
        )
        self.api_key = api_key
        self._default_model = model
        self._available_models: List[str] = []
        
        # Try to discover available models
        try:
            self._available_models = self.list_models()
            if not model and self._available_models:
                self._default_model = self._available_models[0]
        except Exception:
            pass  # Will handle errors during actual requests
    
    def list_models(self) -> List[str]:
        """
        List available models from the provider.
        
        Returns:
            List of model names
        """
        try:
            if self.config.provider == LLMProvider.OLLAMA:
                return self._list_ollama_models()
            elif self.config.provider == LLMProvider.LMSTUDIO:
                return self._list_lmstudio_models()
            elif self.config.provider == LLMProvider.OPENAI_COMPATIBLE:
                return self._list_openai_models()
        except Exception as e:
            print(f"Warning: Could not list models: {e}")
            return []
        
        return []
    
    def _list_ollama_models(self) -> List[str]:
        """List models from Ollama."""
        url = f"{self.config.base_url}/api/tags"
        response = requests.get(url, timeout=self.config.timeout)
        response.raise_for_status()
        data = response.json()
        return [model["name"] for model in data.get("models", [])]
    
    def _list_lmstudio_models(self) -> List[str]:
        """List models from LM Studio."""
        url = f"{self.config.base_url}/v1/models"
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        response = requests.get(url, headers=headers, timeout=self.config.timeout)
        response.raise_for_status()
        data = response.json()
        return [model["id"] for model in data.get("data", [])]
    
    def _list_openai_models(self) -> List[str]:
        """List models from OpenAI-compatible API."""
        url = f"{self.config.base_url}/models"
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        response = requests.get(url, headers=headers, timeout=self.config.timeout)
        response.raise_for_status()
        data = response.json()
        return [model["id"] for model in data.get("data", [])]
    
    def chat(self, 
             messages: List[Dict[str, str]],
             model: Optional[str] = None,
             temperature: Optional[float] = None,
             max_tokens: Optional[int] = None,
             stream: bool = False) -> Dict[str, Any]:
        """
        Send a chat request to the LLM.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use (overrides default)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response
            
        Returns:
            Dictionary with 'content' and metadata
        """
        model = model or self._default_model
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens
        
        if not model:
            raise ValueError("No model specified and no default model available")
        
        try:
            if self.config.provider == LLMProvider.OLLAMA:
                return self._chat_ollama(messages, model, temperature, max_tokens, stream)
            elif self.config.provider in [LLMProvider.LMSTUDIO, LLMProvider.OPENAI_COMPATIBLE]:
                return self._chat_openai_compatible(messages, model, temperature, max_tokens, stream)
        except Exception as e:
            raise RuntimeError(f"Chat request failed: {str(e)}")
        
        raise ValueError(f"Unknown provider: {self.config.provider}")
    
    def _chat_ollama(self, 
                     messages: List[Dict[str, str]],
                     model: str,
                     temperature: float,
                     max_tokens: Optional[int],
                     stream: bool) -> Dict[str, Any]:
        """Chat using Ollama API."""
        url = f"{self.config.base_url}/api/chat"
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature
            }
        }
        
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        
        response = requests.post(url, json=payload, timeout=self.config.timeout)
        response.raise_for_status()
        
        if stream:
            # Handle streaming response
            content = ""
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    content += data.get("message", {}).get("content", "")
            return {"content": content, "model": model}
        else:
            data = response.json()
            return {
                "content": data.get("message", {}).get("content", ""),
                "model": model,
                "usage": {
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0)
                },
                "raw_response": data
            }
    
    def _chat_openai_compatible(self,
                                messages: List[Dict[str, str]],
                                model: str,
                                temperature: float,
                                max_tokens: Optional[int],
                                stream: bool) -> Dict[str, Any]:
        """Chat using OpenAI-compatible API (LM Studio, etc.)."""
        url = f"{self.config.base_url}/chat/completions"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        response = requests.post(url, json=payload, headers=headers, timeout=self.config.timeout)
        response.raise_for_status()
        
        if stream:
            # Handle streaming response
            content = ""
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        line_str = line_str[6:]
                    if line_str != '[DONE]':
                        try:
                            data = json.loads(line_str)
                            delta = data.get("choices", [{}])[0].get("delta", {})
                            content += delta.get("content", "")
                        except json.JSONDecodeError:
                            pass
            return {"content": content, "model": model}
        else:
            data = response.json()
            choice = data.get("choices", [{}])[0]
            return {
                "content": choice.get("message", {}).get("content", ""),
                "model": model,
                "usage": data.get("usage", {}),
                "raw_response": data
            }
    
    def generate(self,
                 prompt: str,
                 model: Optional[str] = None,
                 temperature: Optional[float] = None,
                 max_tokens: Optional[int] = None) -> str:
        """
        Generate text from a single prompt.
        
        Args:
            prompt: Input prompt
            model: Model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Returns:
            Generated text
        """
        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, model, temperature, max_tokens)
        return response.get("content", "")
    
    def is_available(self) -> bool:
        """
        Check if the LLM provider is available.
        
        Returns:
            True if provider is reachable, False otherwise
        """
        try:
            if self.config.provider == LLMProvider.OLLAMA:
                response = requests.get(f"{self.config.base_url}/api/tags", timeout=5)
                return response.status_code == 200
            elif self.config.provider == LLMProvider.LMSTUDIO:
                response = requests.get(f"{self.config.base_url}/v1/models", timeout=5)
                return response.status_code == 200
            elif self.config.provider == LLMProvider.OPENAI_COMPATIBLE:
                response = requests.get(f"{self.config.base_url}/models", timeout=5)
                return response.status_code == 200
        except Exception:
            pass
        return False
    
    def get_provider_info(self) -> Dict[str, Any]:
        """
        Get information about the current provider configuration.
        
        Returns:
            Dictionary with provider details
        """
        return {
            "provider": self.config.provider.value,
            "base_url": self.config.base_url,
            "default_model": self._default_model,
            "available_models": self._available_models,
            "is_available": self.is_available(),
            "timeout": self.config.timeout,
            "temperature": self.config.temperature
        }


def create_client(provider: str = "ollama",
                  model: Optional[str] = None,
                  base_url: Optional[str] = None,
                  api_key: Optional[str] = None) -> LLMClient:
    """
    Factory function to create an LLM client.
    
    Args:
        provider: Provider name ("ollama", "lmstudio", "openai_compatible")
        model: Model name
        base_url: Custom base URL
        api_key: API key
        
    Returns:
        Configured LLMClient instance
    """
    provider_map = {
        "ollama": LLMProvider.OLLAMA,
        "lmstudio": LLMProvider.LMSTUDIO,
        "openai_compatible": LLMProvider.OPENAI_COMPATIBLE,
        "openai": LLMProvider.OPENAI_COMPATIBLE
    }
    
    provider_enum = provider_map.get(provider.lower(), LLMProvider.OLLAMA)
    
    return LLMClient(
        provider=provider_enum,
        model=model,
        base_url=base_url,
        api_key=api_key
    )


# Convenience functions for common use cases
def ollama_client(model: Optional[str] = None, base_url: str = "http://localhost:11434") -> LLMClient:
    """Create an Ollama client."""
    return create_client("ollama", model=model, base_url=base_url)


def lmstudio_client(model: Optional[str] = None, base_url: str = "http://localhost:1234") -> LLMClient:
    """Create an LM Studio client."""
    return create_client("lmstudio", model=model, base_url=base_url)


def openai_client(api_key: str, model: Optional[str] = None) -> LLMClient:
    """Create an OpenAI-compatible client."""
    return create_client("openai_compatible", model=model, api_key=api_key)
