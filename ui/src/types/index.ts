// Type definitions for the application

export interface LLMProvider {
  id: 'ollama' | 'lmstudio';
  name: string;
  baseUrl: string;
  available: boolean;
  models: string[];
}

export interface AppSettings {
  llmProvider: 'ollama' | 'lmstudio';
  lmStudioBaseUrl: string;
  selectedModel: string;
  autoCheckProviders: boolean;
  darkMode: boolean;
}

export interface DesignComponent {
  name: string;
  type: string;
  geometry?: {
    type: 'box' | 'cylinder' | 'sphere' | 'extrusion' | 'gear' | 'spring' | 'lattice';
    dimensions: Record<string, number>;
  };
  material?: string;
  mass?: number;
  cost?: number;
  manufacturingMethod?: string;
}

export interface Assembly {
  name: string;
  components: DesignComponent[];
  subAssemblies?: Assembly[];
  joints?: Joint[];
}

export interface Joint {
  type: 'fixed' | 'revolute' | 'prismatic' | 'spherical';
  component1: string;
  component2: string;
  axis?: [number, number, number];
}

export interface MachineDesign {
  name: string;
  description: string;
  assemblies: Assembly[];
  totalMass?: number;
  totalCost?: number;
  bom?: BillOfMaterials;
}

export interface BillOfMaterials {
  components: Array<{
    name: string;
    quantity: number;
    material: string;
    mass: number;
    cost: number;
  }>;
  totalMass: number;
  totalCost: number;
}

export interface SkillDefinition {
  id: string;
  name: string;
  category: 'geometry' | 'procedural' | 'assembly' | 'optimization' | 'export';
  description: string;
  parameters: SkillParameter[];
}

export interface SkillParameter {
  name: string;
  type: 'string' | 'number' | 'boolean' | 'array' | 'object';
  required: boolean;
  defaultValue?: any;
  description?: string;
  range?: [number, number];
  choices?: string[];
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

export interface DesignWorkflow {
  id: string;
  name: string;
  description: string;
  steps: WorkflowStep[];
}

export interface WorkflowStep {
  id: string;
  name: string;
  skillId: string;
  parameters: Record<string, any>;
  dependsOn?: string[];
}

export interface ProductionLine {
  workstations: Workstation[];
  bottleneck?: string;
  throughput: number;
  efficiency: number;
}

export interface Workstation {
  id: string;
  name: string;
  processes: string[];
  cycleTime: number;
  utilization: number;
}
