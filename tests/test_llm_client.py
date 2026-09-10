"""
Tests for LLM Client Module
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from llm_client import (
    LMStudioClient, OllamaClient, LLMManager, 
    create_llm_manager
)


class TestLMStudioClient:
    """Tests for LM Studio client"""
    
    def test_init_default(self):
        """Test default initialization"""
        client = LMStudioClient()
        assert client.base_url == "http://localhost:1234"
        assert client.model is None
        assert client.enabled is True
        assert client.name == "LM Studio"
    
    def test_init_custom(self):
        """Test custom initialization"""
        client = LMStudioClient(base_url="http://custom:9999", model="test-model")
        assert client.base_url == "http://custom:9999"
        assert client.model == "test-model"
    
    def test_is_available_no_server(self):
        """Test availability check when no server running"""
        client = LMStudioClient()
        # Should not raise, should return False
        assert client.is_available() is False
    
    def test_get_models_no_server(self):
        """Test get models when no server running"""
        client = LMStudioClient()
        models = client.get_models()
        assert isinstance(models, list)
        assert len(models) == 0


class TestOllamaClient:
    """Tests for Ollama client"""
    
    def test_init_default(self):
        """Test default initialization"""
        client = OllamaClient()
        assert client.base_url == "http://localhost:11434"
        assert client.model == "llama3.2"
        assert client.enabled is True
        assert client.name == "Ollama"
    
    def test_init_custom(self):
        """Test custom initialization"""
        client = OllamaClient(base_url="http://custom:9999", model="mistral")
        assert client.base_url == "http://custom:9999"
        assert client.model == "mistral"
    
    def test_is_available_no_server(self):
        """Test availability check when no server running"""
        client = OllamaClient()
        # Should not raise, should return False
        assert client.is_available() is False
    
    def test_get_models_no_server(self):
        """Test get models when no server running"""
        client = OllamaClient()
        models = client.get_models()
        assert isinstance(models, list)
        assert len(models) == 0


class TestLLMManager:
    """Tests for LLM Manager"""
    
    def test_create_default(self):
        """Test creating default manager"""
        manager = create_llm_manager()
        assert "lmstudio" in manager.clients
        assert "ollama" in manager.clients
    
    def test_add_client(self):
        """Test adding a client"""
        manager = LLMManager()
        client = LMStudioClient()
        manager.add_client("test", client)
        assert "test" in manager.clients
        assert manager.active_client == "test"
    
    def test_set_active(self):
        """Test setting active client"""
        manager = LLMManager()
        manager.add_client("client1", LMStudioClient())
        manager.add_client("client2", OllamaClient())
        
        manager.set_active("client2")
        assert manager.active_client == "client2"
    
    def test_get_active_client_none(self):
        """Test getting active client when none available"""
        manager = LLMManager()
        # Don't add any clients - all default clients will be unavailable
        # The get_active_client should return None since no servers running
        client = manager.get_active_client()
        assert client is None
    
    def test_generate_no_client(self):
        """Test generation when no client available"""
        manager = LLMManager()
        # No clients added, should raise RuntimeError
        with pytest.raises(RuntimeError, match="No LLM client available"):
            manager.generate("test prompt")
    
    def test_get_status(self):
        """Test getting status"""
        manager = create_llm_manager()
        status = manager.get_status()
        
        assert "lmstudio" in status
        assert "ollama" in status
        
        lmstudio_status = status["lmstudio"]
        assert "enabled" in lmstudio_status
        assert "active" in lmstudio_status
        assert "available" in lmstudio_status
        assert "base_url" in lmstudio_status
    
    def test_update_settings(self):
        """Test updating settings"""
        manager = create_llm_manager()
        
        manager.update_settings("lmstudio", temperature=0.9, max_tokens=4000)
        assert manager.settings["lmstudio"]["temperature"] == 0.9
        assert manager.settings["lmstudio"]["max_tokens"] == 4000
        
        manager.update_settings("ollama", base_url="http://new:11434")
        assert manager.clients["ollama"].base_url == "http://new:11434"
    
    def test_update_enabled_setting(self):
        """Test enabling/disabling client"""
        manager = create_llm_manager()
        
        manager.update_settings("lmstudio", enabled=False)
        assert manager.settings["lmstudio"]["enabled"] is False
        assert manager.clients["lmstudio"].enabled is False


class TestIntegration:
    """Integration tests"""
    
    def test_full_workflow_offline(self):
        """Test full workflow without actual LLM servers"""
        from builder import MachineBuilder
        
        # Create builder without LLM
        builder = MachineBuilder("Test Design", use_llm=False)
        assert builder.llm_manager is None
        
        # Initialize LLM manager (will have no active client since no servers)
        builder.initialize_llm()
        # Manager exists but no active client
        assert builder.llm_manager is not None
        
        # Check status
        status = builder.get_llm_status()
        assert isinstance(status, dict)
    
    def test_builder_with_llm_flag(self):
        """Test builder initialization with use_llm flag"""
        from builder import MachineBuilder
        builder = MachineBuilder("Test", use_llm=True)
        # LLM manager created but may have no active client (no servers)
        assert builder.llm_manager is not None
        
    def test_configure_llm(self):
        """Test configuring LLM settings through builder"""
        from builder import MachineBuilder
        builder = MachineBuilder("Test")
        builder.initialize_llm()
        
        result = builder.configure_llm("lmstudio", temperature=0.5)
        assert result is True
        assert builder.llm_manager.settings["lmstudio"]["temperature"] == 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
