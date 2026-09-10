// See the Electron documentation for details on how to use preload scripts:
// https://www.electronjs.org/docs/latest/tutorial/process-model#preload-scripts

import { contextBridge, ipcRenderer } from 'electron';

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Ollama status and models
  checkOllamaStatus: () => ipcRenderer.invoke('check-ollama-status'),
  getOllamaModels: () => ipcRenderer.invoke('get-ollama-models'),
  
  // LM Studio status and models
  checkLMStudioStatus: (baseUrl?: string) => ipcRenderer.invoke('check-lmstudio-status', baseUrl),
  getLMStudioModels: (baseUrl?: string) => ipcRenderer.invoke('get-lmstudio-models', baseUrl),
  
  // Send message to LLM
  sendToLLM: (config: {
    provider: 'ollama' | 'lmstudio';
    model: string;
    messages: Array<{ role: string; content: string }>;
    baseUrl?: string;
  }) => ipcRenderer.invoke('send-to-llm', config),
  
  // Run Python design backend
  runPythonDesign: (data: {
    designType: string;
    parameters: any;
    useLLM: boolean;
    llmProvider?: string;
    llmModel?: string;
    prompt?: string;
  }) => ipcRenderer.invoke('run-python-design', data),
  
  // Platform info
  platform: process.platform,
});

// Type definitions for the exposed API
declare global {
  interface Window {
    electronAPI: {
      checkOllamaStatus: () => Promise<{ available: boolean; models?: any[]; error?: string }>;
      getOllamaModels: () => Promise<{ success: boolean; models: string[]; error?: string }>;
      checkLMStudioStatus: (baseUrl?: string) => Promise<{ available: boolean; models?: any[]; error?: string }>;
      getLMStudioModels: (baseUrl?: string) => Promise<{ success: boolean; models: string[]; error?: string }>;
      sendToLLM: (config: {
        provider: 'ollama' | 'lmstudio';
        model: string;
        messages: Array<{ role: string; content: string }>;
        baseUrl?: string;
      }) => Promise<{ success: boolean; response?: string; error?: string }>;
      runPythonDesign: (data: {
        designType: string;
        parameters: any;
        useLLM: boolean;
        llmProvider?: string;
        llmModel?: string;
        prompt?: string;
      }) => Promise<{ success: boolean; message: string; data: any }>;
      platform: string;
    };
  }
}
