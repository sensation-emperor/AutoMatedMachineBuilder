# AutoMated Machine Builder

**An LLM-driven procedural machine design and manufacturing harness with a Python FastAPI backend and an Electron + React desktop UI.**

> **Status:** Active Prototype · **Backend:** Python (FastAPI) · **Desktop UI:** Electron + React + Material UI

---

## Overview

AutoMated Machine Builder combines deterministic procedural geometry/manufacturing skills with local LLM orchestration (Ollama and LM Studio). Engineers and makers can describe mechanical components or production workflows in natural language, inspect or execute parameterized skills directly, and simulate manufacturing throughput and Bills of Materials (BOM).

## Architecture

```mermaid
flowchart LR
    UI["Electron + React UI (ui/src/App.tsx)"] -->|HTTP / JSON| API["FastAPI Server (src/api_server.py)"]
    API --> Builder["MachineBuilder (src/builder.py)"]
    API --> Skills["SkillRegistry (src/skills/__init__.py)"]
    API --> Agent["ProceduralDesignWorkflow (src/skills/agent.py)"]
    Agent --> LLM["LLM Client: Ollama / LM Studio (src/skills/llm_client.py)"]
    Builder --> Mat["Materials (src/materials.py)"]
    Builder --> Comp["Components (src/components.py)"]
    Builder --> Mfg["Manufacturing Sim (src/manufacturing.py)"]
```

## Key Capabilities

- **Dual Local LLM Provider Support** (`src/llm_client.py`, `src/skills/llm_client.py`): Auto-discover models and toggle between Ollama and LM Studio.
- **Procedural Skills Registry** (`src/skills/__init__.py`):
  - **Geometry:** `create_box`, `create_cylinder`, `create_sphere`, `extrude_profile`
  - **Procedural:** `generate_lattice` (grid, hexagonal, gyroid), `generate_gear` (involute), `generate_spring` (helical)
  - **Assembly & Optimization:** `create_joint`, `create_pattern`, `topology_optimize`, `generative_design`
  - **Export:** `export_stl`, `export_json`
- **Manufacturing Simulation** (`src/manufacturing.py`, `src/builder.py`): Production line planning, bottleneck analysis, throughput simulation, and BOM generation.
- **Desktop Application** (`ui/`): Electron Forge + Vite + React + Material UI interface with theme switching, LLM provider selector (`ProviderSelector.tsx`), skill parameter panel (`SkillPanel.tsx`), and chat interface (`useChat.ts`).

## What's New

- Added procedural skills system, agentic workflow (`src/skills/agent.py`), and skills demo (`examples/procedural/skills_demo.py`).
- Added Electron + React desktop UI (`ui/`) with real-time LLM provider status and interactive skill execution.
- Added unit tests covering builder, CNC concepts, LLM client, and skills (`tests/`).

## Quickstart

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm (for the Electron desktop UI)
- Optional: [Ollama](https://ollama.com/) or [LM Studio](https://lmstudio.ai/) running locally for LLM-assisted workflows

### 1. Run the Python Backend

```bash
pip install fastapi uvicorn requests pytest
python -m src.api_server
```

### 2. Run the Desktop UI

```bash
cd ui
npm install
npm start
```

### 3. Run Tests

```bash
python -m pytest tests/ -v
```

### 4. Programmatic Usage

```python
from src.builder import MachineBuilder
from src.skills import SkillRegistry

builder = MachineBuilder()
builder.define_application("drone_manufacturing", {"payload": 5.0})
builder.generate_concept()
builder.select_materials()
builder.plan_manufacturing()

registry = SkillRegistry()
result = registry.execute_skill("create_box", {"width": 10, "height": 5, "depth": 3})
```

## API Endpoints (`src/api_server.py`)

| Endpoint | Method | Description |
|---|---|---|
| `/` | `GET` | Health check |
| `/api/design` | `POST` | Generate machine design |
| `/api/skill/execute` | `POST` | Execute a procedural skill |
| `/api/skills` | `GET` | List available skills |
| `/api/chat` | `POST` | Chat with the configured LLM |
| `/api/llm/status` | `GET` | Check Ollama / LM Studio status |
| `/api/design/export/{format}` | `GET` | Export design (`json`, `bom`) |
| `/api/manufacturing/simulate` | `POST` | Simulate production line |

## Project Structure

```text
├── app.py                   # Application entry script
├── src/
│   ├── api_server.py        # FastAPI backend
│   ├── builder.py           # MachineBuilder orchestrator
│   ├── components.py        # Component & Assembly models
│   ├── llm_client.py        # Core LLM client
│   ├── manufacturing.py     # Production line simulation
│   ├── materials.py         # Material definitions
│   └── skills/              # SkillRegistry, LLM client, and agent workflows
├── examples/                # Drone, robotic arm, batch comparison, and skills demos
├── tests/                   # Pytest suite (builder, cnc_concept, llm_client, skills)
└── ui/                      # Electron + React + Vite desktop application
```

## License

No repository-level `LICENSE` file is currently present (note: `ui/package.json` specifies `MIT` for the UI package). Reuse permissions for the root repository should be confirmed with the repository owner.