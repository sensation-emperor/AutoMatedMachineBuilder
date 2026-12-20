# Glossary (`glossary.md`)

> Terms used across the `AutoMatedMachineBuilder` documentation, defined as used here, with cross-references.

## Domain & engine

- **Skill** — a named, parameterized procedural operation (e.g. `create_box`, `generate_gear`) registered in the skills system with typed parameters ([spec-engine.md](spec-engine.md) §2).
- **SkillParameter** — typed parameter definition (name/type/required/default/min/max/choices) driving validation and the UI form ([spec-engine.md](spec-engine.md) §2).
- **SkillRegistry** — the skill catalog + execution engine (`execute_skill`, `list_skills`, `get_skill`) ([spec-engine.md](spec-engine.md) §2).
- **MachineBuilder** — the orchestrator: define_application → generate_concept → select_materials → plan_manufacturing → simulate_production ([spec-engine.md](spec-engine.md) §1).
- **MachineDesign / DesignPhase / DesignStatus** — the design state object, its phase ladder (requirements→…→validation), and status ladder (draft→…→approved/rejected) ([spec-engine.md](spec-engine.md) §1).
- **DesignRequirement / DesignDecision** — tracked requirements (priority 1–5, verified) and decisions (alternatives/rationale/impact) ([spec-engine.md](spec-engine.md) §1).
- **Materials / suitability** — `Material` dataclass (validated mechanical/thermal/electrical/cost properties) + per-application predicates (aerospace/automotive/electronics/structural) ([spec-engine.md](spec-engine.md) §3).
- **ProductionLine / Workstation / bottleneck** — manufacturing simulation objects; bottleneck/throughput analysis from batch simulation ([spec-engine.md](spec-engine.md) §4).
- **BOM** — bill of materials generated from the design ([spec-backend.md](spec-backend.md) §2).
- **Agent (ProceduralDesignWorkflow)** — state machine that translates natural language into skill calls via an LLM; step records with statuses ([spec-engine.md](spec-engine.md) §6).
- **Lattice / involute gear / helical spring** — procedural geometry skill outputs (grid/hex/gyroid lattices; gear profile; spring coil) ([spec-engine.md](spec-engine.md) §2).

## LLM & integration

- **Ollama / LM Studio** — local LLM servers (localhost:11434 / localhost:1234); the default providers ([spec-engine.md](spec-engine.md) §5).
- **OpenAI-compatible provider** — optional provider defaulting to `https://api.openai.com/v1`; **cloud egress when selected** ([spec-data.md](spec-data.md) §2, [privacy-policy.md](privacy-policy.md) §2).
- **LLMManager** — multi-provider routing with settings (temperature 0.7, max_tokens 2000) and live availability probes ([spec-engine.md](spec-engine.md) §5).
- **Prompt template** — `get_skill_prompt_template` feeds skill definitions to the LLM for tool selection ([spec-engine.md](spec-engine.md) §6).

## Architecture specifics

- **FastAPI backend** — `src/api_server.py`, the documented 8-endpoint API ([spec-backend.md](spec-backend.md) §2).
- **Flask web GUI** — `app.py`, a 706-line alternative backend; **same port 5000, debug=True** ([spec-backend.md](spec-backend.md) §1, [security.md](security.md) A1).
- **Electron UI** — `ui/` Forge+Vite+React+MUI desktop app ([spec-ux.md](spec-ux.md) §1).
- **Global singletons** — module-level `builder`/`skill_registry`/`builders`/`llm_manager`; shared mutable state ([spec-backend.md](spec-backend.md) §3).
- **CORS** — cross-origin policy; currently `*` + credentials (invalid combo) ([security.md](security.md) A2).
- **qwen.ai[bot]** — the AI-generator identity in `ui/package.json` author; marks AI-generated provenance ([commits.md](commits.md)).

## Quality & process (shared vocabulary)

- **Flaky CI** — same commit producing both green and red runs (verified 2026-12-18 data) ([spec-ci.md](spec-ci.md) §2).
- **Dependabot npm PRs** — automated dependency bumps for `ui/`; currently failing in CI ([spec-ci.md](spec-ci.md) §2).
- **requirements.txt** — absent; CI's conditional install skips it ([spec-ci.md](spec-ci.md) §1).
- **Implemented / Defective / Absent / Proposed** — status vocabulary in [plan.md](plan.md) §4.
- **Verified / source-inferred / unverified** — evidence labels used across this doc set ([research-log.md](research-log.md) Part D).

## Related
- Deep dives: [spec-engine.md](spec-engine.md), [spec-backend.md](spec-backend.md), [spec-ci.md](spec-ci.md)
- Evidence: [research-log.md](research-log.md) · Decisions: [decisions.md](decisions.md)