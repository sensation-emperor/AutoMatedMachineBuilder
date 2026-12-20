# Spec — Engine (`spec-engine.md`)

> The core systems of `AutoMatedMachineBuilder` — procedural skills, the builder pipeline, materials, manufacturing simulation, and LLM orchestration. All claims traced to source.

## 1. The MachineBuilder pipeline (`src/builder.py`)

Phased, deterministic-by-default design flow:

```
define_application(application_type, requirements)   # DesignRequirement list (priority 1–5, verified flag)
   → generate_concept()                               # conceptual phase output
   → select_materials()                               # suitability rules from src/materials.py
   → plan_manufacturing()                             # ProductionLine from src/manufacturing.py
   → simulate_production(batch_size)                  # throughput + bottleneck analysis
   → generate_bom() / export_design(format)
```

- `MachineDesign` aggregates requirements, assemblies, decisions (`DesignDecision`: description/alternatives/rationale/impact/timestamp), phase (`DesignPhase`), status (`DesignStatus`: draft→…→approved/rejected).
- `Requirement`/`Decision` dataclasses enforce invariants (e.g. priority ∈ [1,5]).
- Assembly tree: `Component` → `Assembly` (hierarchy, `total_mass`, `total_cost`).
- The pipeline is **deterministic** when `use_llm=False`; LLM path routes through the agent instead.

## 2. The Skills Registry (`src/skills/__init__.py`, ≈150 KB)

- `SkillCategory` enum: geometry/material/assembly/manufacturing/optimization/validation/export/procedural.
- `SkillParameter`: name, type hint, description, required, default, min/max, choices — drives the **typed** `SkillPanel` UI and validation.
- `SkillDefinition`: metadata (returns, examples, tags) for `/api/skills` listing.
- `SkillResult`: success/data/message/warnings/errors — uniform execution result.
- `execute_skill(name, parameters)` → validated execution; `list_skills(category=…)`, `get_skill`.
- Notable skills (README list verified present): `create_box/cylinder/sphere`, `extrude_profile`; `generate_lattice` (grid/hexagonal/gyroid), `generate_gear` (involute), `generate_spring` (helical); `create_joint`, `create_pattern`, `topology_optimize`, `generative_design`; `export_stl`, `export_json`.

## 3. Materials (`src/materials.py`)

- `Material` dataclass with **runtime validation** (density/modulus/strength > 0), derived metrics (`get_specific_strength`, `get_cost_efficiency`), and `is_suitable_for_application` predicates (aerospace: density<3000 & strength>300; automotive: cost<10 & yield>200; electronics: conductivity/thermal; structural: modulus>50 & strength>400).
- `COMMON_MATERIALS`: Al 6061, Steel 1045, CFRP, Ti-6Al-4V, ABS with suppliers + property flags.

## 4. Manufacturing (`src/manufacturing.py`)

- `ManufacturingProcess`, `ProcessType`, `AutomationLevel`, `Workstation`, `ProductionLine`, `COMMON_PROCESSES`, `create_drone_production_line`.
- Simulation: batch throughput, **bottleneck analysis**; consumed by `/api/manufacturing/simulate` (default batch 100).

## 5. LLM layer

Two client modules:
- **`src/llm_client.py`** — Python-requests clients for LM Studio (`/v1/chat/completions`) and Ollama (`/api/chat`), `LLMManager` with settings (temperature 0.7, max_tokens 2000), availability probes (2s timeouts), and `create_llm_manager()` auto-selecting the running provider.
- **`src/skills/llm_client.py`** — agent-facing: `LLMProvider` enum (OLLAMA/LMSTUDIO/**OPENAI_COMPATIBLE**), `LLMConfig` (provider defaults: `localhost:11434`, `localhost:1234`, `https://api.openai.com/v1`), `ChatMessage`; `create_client(provider, model)`.

## 6. Agent workflow (`src/skills/agent.py`)

`ProceduralDesignWorkflow`: state machine (`AgentState`: idle→thinking→executing→waiting→complete/error), `WorkflowStep` (name/skill/params/result/status), `WorkflowExecution` (messages + step records, `.to_dict()`). The LLM receives skill definitions/prompt templates (`get_skill_prompt_template`) and returns skill calls that the registry executes (with typed params as the injection boundary).

## 7. Known engine-level gaps

| Gap | Impact |
| --- | --- |
| LLM sampling unseeded | Non-reproducible designs (R22) |
| Agent ↔ skill data parsed from LLM text with `json`/`re` | Needs robust parsing; malformed LLM output → error (handled?) |
| `export_stl`/`export_json` write files | Paths from skill results are **unconstrained** → filesystem write primitive via prompt injection ([security.md](security.md) A4) |
| Global singletons | Multi-user races ([spec-backend.md](spec-backend.md)) |

## 8. Test surface (maps to CI)

`tests/`: `test_builder.py` (pipeline), `test_cnc_concept.py` (CNC concepts), `test_llm_client.py` (clients with no-server guards), `test_skills.py` (registry). Flakiness evidence and fix plan: [spec-ci.md](spec-ci.md).

## Related
- Data model: [spec-data.md](spec-data.md) · APIs: [spec-backend.md](spec-backend.md) · Failures: [spec-errors.md](spec-errors.md) · Security: [security.md](security.md)