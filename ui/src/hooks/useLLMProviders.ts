import { useState, useEffect, useCallback } from 'react';
import { LLMProvider } from '../types';

export const useLLMProviders = () => {
  const [ollama, setOllama] = useState<LLMProvider>({
    id: 'ollama',
    name: 'Ollama',
    baseUrl: 'http://localhost:11434',
    available: false,
    models: [],
  });

  const [lmstudio, setLmstudio] = useState<LLMProvider>({
    id: 'lmstudio',
    name: 'LM Studio',
    baseUrl: 'http://localhost:1234',
    available: false,
    models: [],
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const checkProviders = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      // Check Ollama
      const ollamaStatus = await window.electronAPI.checkOllamaStatus();
      setOllama(prev => ({
        ...prev,
        available: ollamaStatus.available,
        models: ollamaStatus.models?.map((m: any) => m.name) || [],
      }));

      // Check LM Studio
      const lmStudioStatus = await window.electronAPI.checkLMStudioStatus();
      setLmstudio(prev => ({
        ...prev,
        available: lmStudioStatus.available,
        models: lmStudioStatus.models?.map((m: any) => m.id) || [],
      }));
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const getModels = useCallback(async (provider: 'ollama' | 'lmstudio', baseUrl?: string) => {
    try {
      if (provider === 'ollama') {
        const result = await window.electronAPI.getOllamaModels();
        if (result.success) {
          setOllama(prev => ({ ...prev, models: result.models }));
        }
        return result;
      } else {
        const result = await window.electronAPI.getLMStudioModels(baseUrl);
        if (result.success) {
          setLmstudio(prev => ({ ...prev, models: result.models }));
        }
        return result;
      }
    } catch (err: any) {
      return { success: false, error: err.message, models: [] };
    }
  }, []);

  useEffect(() => {
    checkProviders();
  }, [checkProviders]);

  return {
    ollama,
    lmstudio,
    loading,
    error,
    checkProviders,
    getModels,
    activeProvider: ollama.available ? ollama : lmstudio.available ? lmstudio : null,
  };
};
