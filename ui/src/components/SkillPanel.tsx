import React, { useState } from 'react';
import {
  Box,
  Typography,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemButton,
  ListItemText,
  Chip,
  Divider,
  TextField,
  Button,
  Grid,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Category as CategoryIcon,
  AddBox as GeometryIcon,
  AutoFixHigh as ProceduralIcon,
  AccountTree as AssemblyIcon,
  Tune as OptimizationIcon,
  Download as ExportIcon,
  PlayArrow as RunIcon,
} from '@mui/icons-material';
import { SkillDefinition } from '../../types';

const skills: SkillDefinition[] = [
  // Geometry Skills
  {
    id: 'create_box',
    name: 'Create Box',
    category: 'geometry',
    description: 'Create a simple box geometry',
    parameters: [
      { name: 'width', type: 'number', required: true, defaultValue: 10, description: 'Width in mm' },
      { name: 'height', type: 'number', required: true, defaultValue: 10, description: 'Height in mm' },
      { name: 'depth', type: 'number', required: true, defaultValue: 10, description: 'Depth in mm' },
    ],
  },
  {
    id: 'create_cylinder',
    name: 'Create Cylinder',
    category: 'geometry',
    description: 'Create a cylinder geometry',
    parameters: [
      { name: 'radius', type: 'number', required: true, defaultValue: 5, description: 'Radius in mm' },
      { name: 'height', type: 'number', required: true, defaultValue: 20, description: 'Height in mm' },
    ],
  },
  {
    id: 'create_sphere',
    name: 'Create Sphere',
    category: 'geometry',
    description: 'Create a sphere geometry',
    parameters: [
      { name: 'radius', type: 'number', required: true, defaultValue: 10, description: 'Radius in mm' },
    ],
  },
  {
    id: 'extrude_profile',
    name: 'Extrude Profile',
    category: 'geometry',
    description: 'Extrude a 2D profile into 3D',
    parameters: [
      { name: 'profile', type: 'array', required: true, description: '2D points array' },
      { name: 'distance', type: 'number', required: true, defaultValue: 10, description: 'Extrusion distance' },
    ],
  },
  // Procedural Skills
  {
    id: 'generate_gear',
    name: 'Generate Gear',
    category: 'procedural',
    description: 'Generate a parametric gear',
    parameters: [
      { name: 'teeth', type: 'number', required: true, defaultValue: 20, description: 'Number of teeth' },
      { name: 'module', type: 'number', required: true, defaultValue: 2, description: 'Gear module' },
      { name: 'thickness', type: 'number', required: true, defaultValue: 5, description: 'Gear thickness' },
      { name: 'pressureAngle', type: 'number', required: false, defaultValue: 20, description: 'Pressure angle' },
    ],
  },
  {
    id: 'generate_spring',
    name: 'Generate Spring',
    category: 'procedural',
    description: 'Generate a helical spring',
    parameters: [
      { name: 'coilRadius', type: 'number', required: true, defaultValue: 10, description: 'Coil radius' },
      { name: 'wireRadius', type: 'number', required: true, defaultValue: 2, description: 'Wire radius' },
      { name: 'turns', type: 'number', required: true, defaultValue: 10, description: 'Number of turns' },
      { name: 'pitch', type: 'number', required: true, defaultValue: 5, description: 'Pitch between coils' },
    ],
  },
  {
    id: 'generate_lattice',
    name: 'Generate Lattice',
    category: 'procedural',
    description: 'Generate a lattice structure for lightweight parts',
    parameters: [
      { name: 'cellSize', type: 'number', required: true, defaultValue: 5, description: 'Lattice cell size' },
      { name: 'strutRadius', type: 'number', required: true, defaultValue: 0.5, description: 'Strut radius' },
      { name: 'bounds', type: 'object', required: true, description: 'Bounding box dimensions' },
    ],
  },
  // Assembly Skills
  {
    id: 'create_joint',
    name: 'Create Joint',
    category: 'assembly',
    description: 'Create a joint between components',
    parameters: [
      { name: 'type', type: 'string', required: true, choices: ['fixed', 'revolute', 'prismatic', 'spherical'], description: 'Joint type' },
      { name: 'component1', type: 'string', required: true, description: 'First component name' },
      { name: 'component2', type: 'string', required: true, description: 'Second component name' },
      { name: 'axis', type: 'array', required: false, description: 'Joint axis [x,y,z]' },
    ],
  },
  {
    id: 'create_pattern',
    name: 'Create Pattern',
    category: 'assembly',
    description: 'Create a linear or circular pattern of components',
    parameters: [
      { name: 'patternType', type: 'string', required: true, choices: ['linear', 'circular'], description: 'Pattern type' },
      { name: 'component', type: 'string', required: true, description: 'Component to pattern' },
      { name: 'count', type: 'number', required: true, defaultValue: 4, description: 'Number of instances' },
      { name: 'spacing', type: 'number', required: false, description: 'Spacing between instances' },
    ],
  },
  // Optimization Skills
  {
    id: 'topology_optimize',
    name: 'Topology Optimize',
    category: 'optimization',
    description: 'Optimize material distribution for weight reduction',
    parameters: [
      { name: 'component', type: 'string', required: true, description: 'Component to optimize' },
      { name: 'targetReduction', type: 'number', required: true, defaultValue: 30, description: 'Target weight reduction %' },
      { name: 'loadCases', type: 'array', required: true, description: 'Load case definitions' },
    ],
  },
  {
    id: 'generative_design',
    name: 'Generative Design',
    category: 'optimization',
    description: 'Generate multiple design variants',
    parameters: [
      { name: 'seed', type: 'number', required: false, defaultValue: 42, description: 'Random seed' },
      { name: 'variants', type: 'number', required: true, defaultValue: 5, description: 'Number of variants' },
      { name: 'objectives', type: 'array', required: true, description: 'Optimization objectives' },
    ],
  },
  // Export Skills
  {
    id: 'export_stl',
    name: 'Export STL',
    category: 'export',
    description: 'Export geometry to STL format',
    parameters: [
      { name: 'component', type: 'string', required: true, description: 'Component to export' },
      { name: 'filename', type: 'string', required: true, description: 'Output filename' },
      { name: 'resolution', type: 'string', required: false, choices: ['low', 'medium', 'high'], defaultValue: 'medium' },
    ],
  },
  {
    id: 'export_json',
    name: 'Export JSON',
    category: 'export',
    description: 'Export design to JSON format',
    parameters: [
      { name: 'design', type: 'string', required: true, description: 'Design to export' },
      { name: 'filename', type: 'string', required: true, description: 'Output filename' },
      { name: 'includeMetadata', type: 'boolean', required: false, defaultValue: true },
    ],
  },
];

const categoryIcons: Record<string, React.ReactNode> = {
  geometry: <GeometryIcon fontSize="small" />,
  procedural: <ProceduralIcon fontSize="small" />,
  assembly: <AssemblyIcon fontSize="small" />,
  optimization: <OptimizationIcon fontSize="small" />,
  export: <ExportIcon fontSize="small" />,
};

const categoryColors: Record<string, 'default' | 'primary' | 'secondary'> = {
  geometry: 'primary',
  procedural: 'secondary',
  assembly: 'default',
  optimization: 'primary',
  export: 'secondary',
};

interface SkillPanelProps {
  onSkillRun?: (skillId: string, parameters: Record<string, any>) => void;
}

export const SkillPanel: React.FC<SkillPanelProps> = ({ onSkillRun }) => {
  const [expandedCategory, setExpandedCategory] = useState<string | false>('geometry');
  const [selectedSkill, setSelectedSkill] = useState<SkillDefinition | null>(null);
  const [skillParams, setSkillParams] = useState<Record<string, any>>({});

  const categories = Array.from(new Set(skills.map(s => s.category)));

  const handleAccordionChange = (category: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
    setExpandedCategory(isExpanded ? category : false);
  };

  const handleSkillSelect = (skill: SkillDefinition) => {
    setSelectedSkill(skill);
    const defaultParams: Record<string, any> = {};
    skill.parameters.forEach(p => {
      if (p.defaultValue !== undefined) {
        defaultParams[p.name] = p.defaultValue;
      }
    });
    setSkillParams(defaultParams);
  };

  const handleParamChange = (paramName: string, value: any) => {
    setSkillParams(prev => ({ ...prev, [paramName]: value }));
  };

  const handleRunSkill = () => {
    if (selectedSkill && onSkillRun) {
      onSkillRun(selectedSkill.id, skillParams);
    }
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Typography variant="h6" sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <CategoryIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        Skills Library
      </Typography>

      <Box sx={{ flex: 1, overflow: 'auto', p: 1 }}>
        {categories.map(category => (
          <Accordion
            key={category}
            expanded={expandedCategory === category}
            onChange={handleAccordionChange(category)}
            sx={{ mb: 1 }}
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                {categoryIcons[category]}
                <Typography variant="subtitle1" sx={{ textTransform: 'capitalize' }}>
                  {category}
                </Typography>
                <Chip
                  label={skills.filter(s => s.category === category).length}
                  size="small"
                  color={categoryColors[category]}
                />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <List dense>
                {skills.filter(s => s.category === category).map(skill => (
                  <ListItem key={skill.id} disablePadding>
                    <ListItemButton
                      selected={selectedSkill?.id === skill.id}
                      onClick={() => handleSkillSelect(skill)}
                    >
                      <ListItemText
                        primary={skill.name}
                        secondary={skill.description}
                        primaryTypographyProps={{ variant: 'body2' }}
                        secondaryTypographyProps={{ variant: 'caption', noWrap: true }}
                      />
                    </ListItemButton>
                  </ListItem>
                ))}
              </List>
            </AccordionDetails>
          </Accordion>
        ))}
      </Box>

      {/* Skill Parameters Panel */}
      {selectedSkill && (
        <Box sx={{ borderTop: 1, borderColor: 'divider', p: 2, bgcolor: 'background.paper' }}>
          <Typography variant="subtitle1" gutterBottom>
            {selectedSkill.name}
          </Typography>
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 2 }}>
            {selectedSkill.description}
          </Typography>

          <Grid container spacing={2}>
            {selectedSkill.parameters.map(param => (
              <Grid item xs={12} sm={6} key={param.name}>
                {param.type === 'number' && (
                  <TextField
                    fullWidth
                    size="small"
                    label={param.name}
                    type="number"
                    defaultValue={param.defaultValue}
                    required={param.required}
                    helperText={param.description}
                    onChange={(e) => handleParamChange(param.name, parseFloat(e.target.value))}
                  />
                )}
                {param.type === 'string' && param.choices && (
                  <TextField
                    fullWidth
                    size="small"
                    select
                    label={param.name}
                    SelectProps={{ native: true }}
                    defaultValue={param.defaultValue || ''}
                    required={param.required}
                    helperText={param.description}
                    onChange={(e) => handleParamChange(param.name, e.target.value)}
                  >
                    <option value="">Select...</option>
                    {param.choices.map(choice => (
                      <option key={choice} value={choice}>{choice}</option>
                    ))}
                  </TextField>
                )}
                {param.type === 'string' && !param.choices && (
                  <TextField
                    fullWidth
                    size="small"
                    label={param.name}
                    defaultValue={param.defaultValue || ''}
                    required={param.required}
                    helperText={param.description}
                    onChange={(e) => handleParamChange(param.name, e.target.value)}
                  />
                )}
                {param.type === 'boolean' && (
                  <TextField
                    fullWidth
                    size="small"
                    select
                    label={param.name}
                    SelectProps={{ native: true }}
                    defaultValue={param.defaultValue || false}
                    onChange={(e) => handleParamChange(param.name, e.target.value === 'true')}
                  >
                    <option value="true">True</option>
                    <option value="false">False</option>
                  </TextField>
                )}
                {(param.type === 'array' || param.type === 'object') && (
                  <TextField
                    fullWidth
                    size="small"
                    label={param.name}
                    multiline
                    rows={2}
                    placeholder="JSON format"
                    helperText={param.description}
                    onChange={(e) => {
                      try {
                        handleParamChange(param.name, JSON.parse(e.target.value));
                      } catch {
                        // Invalid JSON, ignore
                      }
                    }}
                  />
                )}
              </Grid>
            ))}
          </Grid>

          <Button
            variant="contained"
            color="primary"
            startIcon={<RunIcon />}
            onClick={handleRunSkill}
            sx={{ mt: 2 }}
            fullWidth
          >
            Run Skill
          </Button>
        </Box>
      )}
    </Box>
  );
};
