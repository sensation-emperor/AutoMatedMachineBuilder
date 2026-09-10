import { useState, useCallback } from 'react';
import { ChatMessage } from '../types';

export const useChat = (provider: 'ollama' | 'lmstudio', model: string, baseUrl?: string) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = useCallback(async (content: string, systemPrompt?: string) => {
    setIsLoading(true);
    setError(null);

    const userMessage: ChatMessage = {
      role: 'user',
      content,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);

    const messagesToSend = systemPrompt
      ? [{ role: 'system', content: systemPrompt }, ...messages.map(m => ({ role: m.role, content: m.content })), { role: 'user', content }]
      : [...messages.map(m => ({ role: m.role, content: m.content })), { role: 'user', content }];

    try {
      const result = await window.electronAPI.sendToLLM({
        provider,
        model,
        messages: messagesToSend as Array<{ role: string; content: string }>,
        baseUrl,
      });

      if (result.success && result.response) {
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: result.response,
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, assistantMessage]);
        return result.response;
      } else {
        throw new Error(result.error || 'Failed to get response');
      }
    } catch (err: any) {
      setError(err.message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [messages, provider, model, baseUrl]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  const addSystemMessage = useCallback((content: string) => {
    const systemMessage: ChatMessage = {
      role: 'system',
      content,
      timestamp: new Date(),
    };
    setMessages(prev => [...prev, systemMessage]);
  }, []);

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    clearChat,
    addSystemMessage,
  };
};
