import React, { useState } from 'react';
import {
  Box,
  CssBaseline,
  ThemeProvider,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
  Badge,
  CircularProgress,
  Alert,
  Snackbar,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Settings as SettingsIcon,
  DesignServices as DesignIcon,
  Category as SkillsIcon,
  Chat as ChatIcon,
  Factory as ManufacturingIcon,
  Assessment as AnalyticsIcon,
  Brightness4 as DarkModeIcon,
  Brightness7 as LightModeIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { darkTheme, lightTheme } from './styles/theme';
import { useLLMProviders } from './hooks/useLLMProviders';
import { ProviderSelector } from './components/ProviderSelector';
import { SkillPanel } from './components/SkillPanel';

const drawerWidth = 280;

function App() {
  const [darkMode, setDarkMode] = useState(true);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [selectedView, setSelectedView] = useState<'skills' | 'chat' | 'design' | 'manufacturing'>('skills');
  const [llmProvider, setLlmProvider] = useState<'ollama' | 'lmstudio'>('ollama');
  const [selectedModel, setSelectedModel] = useState('');
  const [lmStudioBaseUrl, setLmStudioBaseUrl] = useState('http://localhost:1234');
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' | 'info' }>({
    open: false,
    message: '',
    severity: 'info',
  });

  const { ollama, lmstudio, loading, checkProviders } = useLLMProviders();

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const handleProviderChange = (provider: 'ollama' | 'lmstudio') => {
    setLlmProvider(provider);
    const providerData = provider === 'ollama' ? ollama : lmstudio;
    if (providerData.models.length > 0) {
      setSelectedModel(providerData.models[0]);
    }
  };

  const handleSkillRun = (skillId: string, parameters: Record<string, any>) => {
    setSnackbar({
      open: true,
      message: `Running skill: ${skillId}`,
      severity: 'info',
    });
    console.log('Running skill:', skillId, parameters);
  };

  const menuItems = [
    { id: 'skills', label: 'Skills Library', icon: <SkillsIcon /> },
    { id: 'chat', label: 'LLM Chat', icon: <ChatIcon /> },
    { id: 'design', label: 'Machine Design', icon: <DesignIcon /> },
    { id: 'manufacturing', label: 'Manufacturing', icon: <ManufacturingIcon /> },
  ];

  const drawer = (
    <Box>
      <Toolbar>
        <Typography variant="h6" noWrap component="div" sx={{ fontWeight: 600 }}>
          AutoMated
        </Typography>
      </Toolbar>
      <Divider />
      
      {/* Provider Status */}
      <Box sx={{ p: 2, bgcolor: 'background.default' }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
          <Typography variant="caption" color="text.secondary">
            LLM Providers
          </Typography>
          <IconButton size="small" onClick={checkProviders} disabled={loading}>
            <RefreshIcon fontSize="small" className={loading ? 'spin' : ''} />
          </IconButton>
        </Box>
        <ProviderSelector
          ollama={ollama}
          lmstudio={lmstudio}
          selectedProvider={llmProvider}
          onProviderChange={handleProviderChange}
          selectedModel={selectedModel}
          onModelChange={setSelectedModel}
          lmStudioBaseUrl={lmStudioBaseUrl}
          onBaseUrlChange={setLmStudioBaseUrl}
        />
      </Box>
      
      <Divider />
      
      <List>
        {menuItems.map((item) => (
          <ListItem key={item.id} disablePadding>
            <ListItemButton
              selected={selectedView === item.id}
              onClick={() => {
                setSelectedView(item.id as any);
                setMobileOpen(false);
              }}
            >
              <ListItemIcon>{item.icon}</ListItemIcon>
              <ListItemText primary={item.label} />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  );

  return (
    <ThemeProvider theme={darkMode ? darkTheme : lightTheme}>
      <CssBaseline />
      <Box sx={{ display: 'flex' }}>
        <AppBar
          position="fixed"
          sx={{
            width: { sm: `calc(100% - ${drawerWidth}px)` },
            ml: { sm: `${drawerWidth}px` },
          }}
        >
          <Toolbar>
            <IconButton
              color="inherit"
              edge="start"
              onClick={handleDrawerToggle}
              sx={{ mr: 2, display: { sm: 'none' } }}
            >
              <MenuIcon />
            </IconButton>
            <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
              Machine Builder Harness
            </Typography>
            <IconButton color="inherit" onClick={() => setDarkMode(!darkMode)}>
              {darkMode ? <LightModeIcon /> : <DarkModeIcon />}
            </IconButton>
            <IconButton color="inherit">
              <SettingsIcon />
            </IconButton>
          </Toolbar>
        </AppBar>

        <Box
          component="nav"
          sx={{ width: { sm: drawerWidth }, flexShrink: { sm: 0 } }}
        >
          <Drawer
            variant="temporary"
            open={mobileOpen}
            onClose={handleDrawerToggle}
            ModalProps={{ keepMounted: true }}
            sx={{
              display: { xs: 'block', sm: 'none' },
              '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
            }}
          >
            {drawer}
          </Drawer>
          <Drawer
            variant="permanent"
            sx={{
              display: { xs: 'none', sm: 'block' },
              '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
            }}
            open
          >
            {drawer}
          </Drawer>
        </Box>

        <Box
          component="main"
          sx={{
            flexGrow: 1,
            p: 3,
            width: { sm: `calc(100% - ${drawerWidth}px)` },
            mt: 8,
          }}
        >
          {selectedView === 'skills' && (
            <Box sx={{ height: 'calc(100vh - 100px)' }}>
              <SkillPanel onSkillRun={handleSkillRun} />
            </Box>
          )}
          
          {selectedView === 'chat' && (
            <Box sx={{ p: 2 }}>
              <Alert severity="info">
                LLM Chat interface - Select a provider and model from the sidebar to start chatting about machine designs.
              </Alert>
              <Box sx={{ mt: 2, p: 3, border: '1px dashed', borderColor: 'divider', borderRadius: 2, textAlign: 'center' }}>
                <ChatIcon sx={{ fontSize: 48, opacity: 0.5, mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Chat with your LLM
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Currently using: {llmProvider} - {selectedModel || 'No model selected'}
                </Typography>
              </Box>
            </Box>
          )}
          
          {selectedView === 'design' && (
            <Box sx={{ p: 2 }}>
              <Alert severity="info">
                Machine Design view - Use skills or chat to procedurally generate machine designs.
              </Alert>
              <Box sx={{ mt: 2, p: 3, border: '1px dashed', borderColor: 'divider', borderRadius: 2, textAlign: 'center' }}>
                <DesignIcon sx={{ fontSize: 48, opacity: 0.5, mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Machine Design Workspace
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Create components, assemblies, and complete machines using procedural skills.
                </Typography>
              </Box>
            </Box>
          )}
          
          {selectedView === 'manufacturing' && (
            <Box sx={{ p: 2 }}>
              <Alert severity="info">
                Manufacturing view - Plan production lines and simulate manufacturing processes.
              </Alert>
              <Box sx={{ mt: 2, p: 3, border: '1px dashed', borderColor: 'divider', borderRadius: 2, textAlign: 'center' }}>
                <ManufacturingIcon sx={{ fontSize: 48, opacity: 0.5, mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Manufacturing Planning
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Define workstations, processes, and analyze production bottlenecks.
                </Typography>
              </Box>
            </Box>
          )}
        </Box>
      </Box>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={3000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
      >
        <Alert severity={snackbar.severity}>{snackbar.message}</Alert>
      </Snackbar>

      <style>{`
        .spin {
          animation: spin 1s linear infinite;
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </ThemeProvider>
  );
}

export default App;
