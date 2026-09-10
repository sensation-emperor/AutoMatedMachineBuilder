import { app, BrowserWindow, ipcMain } from 'electron';
import path from 'node:path';
import started from 'electron-squirrel-startup';
import axios from 'axios';

// Handle creating/removing shortcuts on Windows when installing/uninstalling.
if (started) {
  app.quit();
}

let mainWindow: BrowserWindow | null = null;

const createWindow = () => {
  // Create the browser window.
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    title: 'AutoMated Machine Builder',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
    icon: path.join(__dirname, '../assets/icon.png'),
    show: false,
    backgroundColor: '#1e1e1e',
  });

  // and load the index.html of the app.
  if (MAIN_WINDOW_VITE_DEV_SERVER_URL) {
    mainWindow.loadURL(MAIN_WINDOW_VITE_DEV_SERVER_URL);
  } else {
    mainWindow.loadFile(
      path.join(__dirname, `../renderer/${MAIN_WINDOW_VITE_NAME}/index.html`),
    );
  }

  // Open the DevTools in development.
  if (MAIN_WINDOW_VITE_DEV_SERVER_URL) {
    mainWindow.webContents.openDevTools();
  }

  mainWindow.once('ready-to-show', () => {
    if (mainWindow) {
      mainWindow.show();
    }
  });
};

// IPC Handlers for LLM Provider Communication
ipcMain.handle('check-ollama-status', async () => {
  try {
    const response = await axios.get('http://localhost:11434/api/tags', { timeout: 3000 });
    return { available: true, models: response.data.models || [] };
  } catch (error) {
    return { available: false, error: 'Ollama not running' };
  }
});

ipcMain.handle('check-lmstudio-status', async (baseUrl: string = 'http://localhost:1234') => {
  try {
    const response = await axios.get(`${baseUrl}/v1/models`, { timeout: 3000 });
    return { available: true, models: response.data.data || [] };
  } catch (error) {
    return { available: false, error: 'LM Studio not running' };
  }
});

ipcMain.handle('send-to-llm', async (event, config: {
  provider: 'ollama' | 'lmstudio';
  model: string;
  messages: Array<{ role: string; content: string }>;
  baseUrl?: string;
}) => {
  try {
    const { provider, model, messages, baseUrl } = config;
    
    if (provider === 'ollama') {
      const response = await axios.post('http://localhost:11434/api/chat', {
        model,
        messages,
        stream: false,
      }, { timeout: 120000 });
      return { success: true, response: response.data.message?.content || '' };
    } else {
      const response = await axios.post(`${baseUrl || 'http://localhost:1234'}/v1/chat/completions`, {
        model,
        messages,
        stream: false,
      }, { timeout: 120000 });
      return { success: true, response: response.data.choices?.[0]?.message?.content || '' };
    }
  } catch (error: any) {
    return { success: false, error: error.message };
  }
});

ipcMain.handle('get-ollama-models', async () => {
  try {
    const response = await axios.get('http://localhost:11434/api/tags', { timeout: 3000 });
    return { success: true, models: response.data.models?.map((m: any) => m.name) || [] };
  } catch (error: any) {
    return { success: false, error: error.message, models: [] };
  }
});

ipcMain.handle('get-lmstudio-models', async (baseUrl: string = 'http://localhost:1234') => {
  try {
    const response = await axios.get(`${baseUrl}/v1/models`, { timeout: 3000 });
    return { success: true, models: response.data.data?.map((m: any) => m.id) || [] };
  } catch (error: any) {
    return { success: false, error: error.message, models: [] };
  }
});

ipcMain.handle('run-python-design', async (event, data: {
  designType: string;
  parameters: any;
  useLLM: boolean;
  llmProvider?: string;
  llmModel?: string;
  prompt?: string;
}) => {
  // Call Python backend via HTTP API (assuming Flask/FastAPI server running on port 5000)
  try {
    const response = await axios.post('http://localhost:5000/api/design', {
      design_type: data.designType,
      parameters: data.parameters,
      use_llm: data.useLLM,
      llm_provider: data.llmProvider,
      llm_model: data.llmModel,
      prompt: data.prompt
    }, { timeout: 120000 });
    
    return {
      success: true,
      message: 'Design generated successfully',
      data: response.data
    };
  } catch (error: any) {
    // If backend not available, return informative error
    return {
      success: false,
      error: 'Python backend not available. Please start the backend server.',
      data: null
    };
  }
});

// This method will be called when Electron has finished
// initialization and is ready to create browser windows.
app.on('ready', createWindow);

// Quit when all windows are closed, except on macOS.
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});
