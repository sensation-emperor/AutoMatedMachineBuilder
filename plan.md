# Plan — `AutoMatedMachineBuilder`

> Scope, objectives, boundaries, and per-requirement status. This is the largest restored repo so far: a genuinely multi-component prototype (FastAPI + Flask + Electron/React + skills engine + simulations). The plan separates what exists and is verifiable from what is broken or absent.

## 1. Original vision

LLM-driven procedural machine design: describe a machine or workflow in natural language; the system converts it into parameterized procedural skills (geometry/assembly/optimization), selects materials, plans manufacturing, and simulates production — via local LLMs (Ollama/LM Studio). The README's claims match the code's intent; the *execution* quality varies (several sharp edges documented below).

## 2. Objectives

1. Natural-language → design workflow via agent + skills registry.
2. Deterministic procedural core (geometry, lattices, gears, joints, patterns).
3. Materials selection + manufacturing simulation + BOM.
4. Dual local-LLM support (Ollama, LM Studio) + optional OpenAI-compatible.
5. Desktop UI (Electron) + FastAPI backend (+ legacy Flask GUI).

## 3. Boundaries

**In scope:** procedural skills, builder/design pipeline, manufacturing sim, LLM orchestration, local UIs, docs.

**Out of scope (needs a decision):** cloud SaaS, multi-user collaboration, CAD CAM export to real machines, physical manufacturing control, account systems, mobile, deployment to servers.

## 4. Requirements & status

Legend: ✅ works · ⚠️ partial/defective · ❌ absent · 🔬 proposed.

| # | Requirement | Status | Evidence / gap |
| --- | --- | --- | --- |
| R1 | FastAPI backend with documented endpoints | ✅ | `src/api_server.py`, 8 routes (health, design, skill/execute, skills, chat, llm/status, design/export, manufacturing/simulate) |
| R2 | Flask web GUI (alternative) | ⚠️ | `app.py` (706 lines) works standalone **but shares port 5000 with FastAPI → conflict**; `debug=True` |
| R3 | Single supported entry point | ❌ | Two backends, same port, README documents only one |
| R4 | LLM provider abstraction (Ollama, LM Studio) | ✅ | `src/llm_client.py` + `src/skills/llm_client.py`; availability probes + model listing |
| R5 | OpenAI-compatible provider | ⚠️ | Exists (`LLMProvider.OPENAI_COMPATIBLE`, default base `https://api.openai.com/v1`) — **cloud egress if used**; UI exposure unclear |
| R6 | Skill registry with typed params & validation | ✅ | `src/skills/__init__.py` (~150 KB): `SkillParameter` (type/required/default/min/max/choices), `SkillDefinition`, categories, `execute_skill` |
| R7 | Geometry skills (box/cylinder/sphere/extrude) | ✅ | Listed in README + registry; README claims verified by source scan |
| R8 | Procedural skills (lattice; gear; spring) | ✅ | `generate_lattice` (grid/hex/gyroid), `generate_gear` (involute), `generate_spring` present |
| R9 | Assembly & optimization skills | ✅ | `create_joint`, `create_pattern`, `topology_optimize`, `generative_design` in registry |
| R10 | Agentic design workflow | ✅ | `src/skills/agent.py` `ProceduralDesignWorkflow` (state machine; LLM → skill choice + params) |
| R11 | MachineBuilder phased design | ✅ | `src/builder.py`: define_application → generate_concept → select_materials → plan_manufacturing → simulate_production; `MachineDesign` with requirements/decisions/assemblies |
| R12 | Material library + suitability | ✅ | `src/materials.py`: validated dataclass + 5 materials + per-application predicates |
| R13 | Manufacturing simulation + BOM | ✅ | `src/manufacturing.py`: Workstation/ProductionLine, bottleneck/throughput; `generate_bom` |
| R14 | Electron + React UI | ✅ | `ui/` (Forge 7.x + Vite 5 + React + MUI 9); ProviderSelector, SkillPanel, chat hooks, theme |
| R15 | UI talks to backend | ⚠️ | `useChat`/`useLLMProviders` target the FastAPI API; **CORS wildcard + credentials combination is invalid** for credentialed requests; no proxy config verified in Electron main |
| R16 | Tests | ⚠️ | 4 test modules exist; **CI results flaky** — same commit both green and red (run data 2026-12-18) |
| R17 | CI | ⚠️ | Workflow exists; installs **no requirements** (no requirements.txt; `if [ -f … ]` gates it) → tests run with only pytest; Dependabot npm runs failing |
| R18 | `requirements.txt` | ❌ | Absent → CI can't reproduce the real environment |
| R19 | Root LICENSE | ❌ | None (UI package declares MIT only) |
| R20 | SECURITY.md / CONTRIBUTING.md / issue template | ✅ | Present (added 2026-12-18) |
| R21 | `.gitignore` respected | ⚠️ | File exists but `__pycache__/*.pyc` **already committed** (src, skills, tests) |
| R22 | Deterministic seed / reproducible designs | ❌ | LLM sampling unseeded; no seed API |
| R23 | CORS posture | ❌ | `allow_origins=["*"]` + `allow_credentials=True` (invalid combo; over-broad for a JSON API) |
| R24 | Safe network binding | ❌ | Both backends bind `0.0.0.0`; Flask one with `debug=True` |

## 5. Functional summary

**Real & substantial:** procedural skills engine with typed validation; Materials/suitability; manufacturing sim with bottlenecks; agent workflow; dual local-LLM clients; Electron/React UI; tests.

**Broken / risky:** dual-backend port conflict; no requirements pinning; CI non-reproducible + flaky; CORS misconfiguration; `0.0.0.0` + debug binds; committed pyc junk; no root license.

## 6. Success criteria for "complete documentation"

All 22 files on the default branch; implemented vs defective vs absent explicit; the dual-backend story, CI flakiness, and CORS/debug binds documented with evidence (run IDs, ports, source lines); no claim of "works" without a verification marker.

## 7. Related

- [roadmap.md](roadmap.md) (fix order) · [spec-engine.md](spec-engine.md) (skills/builder) · [spec-backend.md](spec-backend.md) (endpoints) · [spec-ci.md](spec-ci.md) (CI evidence) · [security.md](security.md)