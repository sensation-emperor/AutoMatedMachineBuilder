import React from 'react';
import {
  Box,
  ToggleButton,
  ToggleButtonGroup,
  Chip,
  Tooltip,
  Typography,
} from '@mui/material';
import {
  Api as LMStudioIcon,
  CheckCircle,
  Error as ErrorOutline,
  Cloud as OllamaIcon,
} from '@mui/icons-material';
import { LLMProvider } from '../../types';

interface ProviderSelectorProps {
  ollama: LLMProvider;
  lmstudio: LLMProvider;
  selectedProvider: 'ollama' | 'lmstudio';
  onProviderChange: (provider: 'ollama' | 'lmstudio') => void;
  selectedModel: string;
  onModelChange: (model: string) => void;
  lmStudioBaseUrl: string;
  onBaseUrlChange: (url: string) => void;
}

export const ProviderSelector: React.FC<ProviderSelectorProps> = ({
  ollama,
  lmstudio,
  selectedProvider,
  onProviderChange,
  selectedModel,
  onModelChange,
  lmStudioBaseUrl,
  onBaseUrlChange,
}) => {
  const handleProviderChange = (
    event: React.MouseEvent<HTMLElement>,
    newProvider: 'ollama' | 'lmstudio' | null,
  ) => {
    if (newProvider !== null) {
      onProviderChange(newProvider);
    }
  };

  const currentProvider = selectedProvider === 'ollama' ? ollama : lmstudio;

  return (
    <Box sx={{ p: 2 }}>
      <Typography variant="subtitle2" gutterBottom>
        LLM Provider
      </Typography>
      
      <ToggleButtonGroup
        value={selectedProvider}
        exclusive
        onChange={handleProviderChange}
        fullWidth
        size="small"
        sx={{ mb: 2 }}
      >
        <ToggleButton
          value="ollama"
          disabled={!ollama.available}
          sx={{ flex: 1 }}
        >
          <OllamaIcon sx={{ mr: 1 }} fontSize="small" />
          Ollama
          {ollama.available && (
            <CheckCircle color="success" sx={{ ml: 1 }} fontSize="small" />
          )}
          {!ollama.available && (
            <ErrorOutline color="error" sx={{ ml: 1 }} fontSize="small" />
          )}
        </ToggleButton>
        <ToggleButton
          value="lmstudio"
          disabled={!lmstudio.available}
          sx={{ flex: 1 }}
        >
          <LMStudioIcon sx={{ mr: 1 }} fontSize="small" />
          LM Studio
          {lmstudio.available && (
            <CheckCircle color="success" sx={{ ml: 1 }} fontSize="small" />
          )}
          {!lmstudio.available && (
            <ErrorOutline color="error" sx={{ ml: 1 }} fontSize="small" />
          )}
        </ToggleButton>
      </ToggleButtonGroup>

      {/* Status indicators */}
      <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
        <Chip
          label={`Ollama: ${ollama.available ? 'Connected' : 'Offline'}`}
          color={ollama.available ? 'success' : 'default'}
          size="small"
          variant="outlined"
        />
        <Chip
          label={`LM Studio: ${lmstudio.available ? 'Connected' : 'Offline'}`}
          color={lmstudio.available ? 'success' : 'default'}
          size="small"
          variant="outlined"
        />
      </Box>

      {/* LM Studio Base URL */}
      {selectedProvider === 'lmstudio' && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="caption" display="block" gutterBottom>
            LM Studio Server URL
          </Typography>
          <input
            type="text"
            value={lmStudioBaseUrl}
            onChange={(e) => onBaseUrlChange(e.target.value)}
            style={{
              width: '100%',
              padding: '8px',
              borderRadius: '4px',
              border: '1px solid #555',
              backgroundColor: '#333',
              color: '#fff',
            }}
            placeholder="http://localhost:1234"
          />
        </Box>
      )}

      {/* Model Selection */}
      <Box>
        <Typography variant="caption" display="block" gutterBottom>
          Model
        </Typography>
        {currentProvider.models.length > 0 ? (
          <select
            value={selectedModel}
            onChange={(e) => onModelChange(e.target.value)}
            style={{
              width: '100%',
              padding: '8px',
              borderRadius: '4px',
              border: '1px solid #555',
              backgroundColor: '#333',
              color: '#fff',
              fontSize: '14px',
            }}
          >
            {currentProvider.models.map((model) => (
              <option key={model} value={model}>
                {model}
              </option>
            ))}
          </select>
        ) : (
          <Typography variant="caption" color="text.secondary">
            {currentProvider.available
              ? 'No models available'
              : 'Provider offline - start the service to see models'}
          </Typography>
        )}
      </Box>
    </Box>
  );
};
