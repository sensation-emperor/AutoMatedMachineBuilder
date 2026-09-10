# AutoMated Machine Builder

A comprehensive LLM-driven harness for procedural machine design and manufacturing.

## Features

### 🤖 LLM Integration
- **Dual Provider Support**: Toggle between Ollama and LM Studio
- **Model Discovery**: Automatic detection of available models
- **Agentic Workflows**: LLM-powered skill selection and execution
- **Natural Language Design**: Describe machines in plain English

### 🛠️ Procedural Skills System
13+ skills organized by category:

**Geometry Skills**
- `create_box` - Create box/cuboid geometry
- `create_cylinder` - Create cylinder with segments
- `create_sphere` - Create sphere geometry
- `extrude_profile` - Extrude 2D profiles

**Procedural Skills**
- `generate_lattice` - Generate lattice structures (grid, hexagonal, gyroid)
- `generate_gear` - Create involute gears with custom parameters
- `generate_spring` - Generate helical springs

**Assembly Skills**
- `create_joint` - Define mechanical joints (rigid, pinned, slider)
- `create_pattern` - Linear and circular patterns

**Optimization Skills**
- `topology_optimize` - Suggest topology optimizations
- `generative_design` - Generate design variants

**Export Skills**
- `export_stl` - Export to STL format
- `export_json` - Export design data

### 🏭 Manufacturing Integration
- Production line planning
- Bottleneck analysis
- Throughput simulation
- Bill of Materials generation

### 💻 Native Desktop Application
TypeScript/Electron application with:
- Modern Material UI interface
- Dark/Light theme support
- Real-time LLM provider status
- Interactive skill parameter forms
- Chat interface for LLM assistance

## Installation

### Python Backend
```bash
pip install fastapi uvicorn requests
```

### Desktop Application
```bash
cd ui
npm install
npm run package
```

## Usage

### Start API Server
```bash
python -m src.api_server
```

### Run Desktop App
```bash
cd ui
npm start
```

### Use Programmatically
```python
from src.builder import MachineBuilder
from src.skills import SkillRegistry
from src.skills.agent import ProceduralDesignWorkflow
from src.skills.llm_client import create_client

# Create builder
builder = MachineBuilder()
builder.define_application("drone_manufacturing", {"payload": 5.0})
builder.generate_concept()
builder.select_materials()
builder.plan_manufacturing()

# Use LLM-powered design
client = create_client(provider="ollama", model="llama3")
workflow = ProceduralDesignWorkflow(client)
result = workflow.design_component("Create a gearbox housing")

# Execute skills directly
registry = SkillRegistry()
result = registry.execute_skill("create_box", {"width": 10, "height": 5, "depth": 3})
```

## Project Structure
```
├── src/
│   ├── materials.py       # Material definitions
│   ├── components.py      # Component & Assembly classes
│   ├── manufacturing.py   # Production line simulation
│   ├── builder.py         # Main MachineBuilder class
│   ├── api_server.py      # FastAPI backend
│   └── skills/
│       ├── __init__.py    # Skill registry & implementations
│       ├── llm_client.py  # LLM provider integration
│       └── agent.py       # Agentic workflows
├── ui/                    # Electron desktop app
│   ├── src/
│   │   ├── main.ts        # Electron main process
│   │   ├── preload.ts     # Context bridge
│   │   └── App.tsx        # React UI
│   └── out/               # Packaged application
├── tests/                 # Test suite (87 passing tests)
└── examples/              # Usage examples
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/api/design` | POST | Generate machine design |
| `/api/skill/execute` | POST | Execute a skill |
| `/api/skills` | GET | List available skills |
| `/api/chat` | POST | Chat with LLM |
| `/api/llm/status` | GET | Check LLM provider status |
| `/api/design/export/{format}` | GET | Export design (json, bom) |
| `/api/manufacturing/simulate` | POST | Simulate production |

## Tests
All 87 tests pass:
```bash
python -m pytest tests/ -v
```

## License
MIT
