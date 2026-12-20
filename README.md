# AutoMated Machine Builder

**An LLM-driven procedural machine design and manufacturing harness** — Python FastAPI backend + Electron/React desktop UI, with an optional Flask web GUI. Engineers describe components or workflows in natural language; the harness runs parameterized procedural "skills" (geometry, assembly, optimization), simulates manufacturing, and produces BOMs.

> **Status: Active prototype with real substance — and several sharp edges documented honestly below.**
> Verified by source inspection + CI run data (2026-12-20): the backend, skills system, tests, and Electron UI are **real and substantial** (≈150 KB skills registry, 8 FastAPI endpoints, 4 test modules). But: **two backends exist and both bind `0.0.0.0:5000` with `debug=True`** (they conflict), **no `requirements.txt` exists**, CI is **flaky on `main`** (same commit → both green and red runs), and there is **no root LICENSE** (the UI package declares MIT).

## Architecture (as built)

```mermaid
flowchart LR
    UI["Electron + React UI (ui/)"] -->|HTTP / JSON| API["FastAPI (src/api_server.py)"]
    WEB["Flask Web GUI (app.py) — ALTERNATIVE backend"] -->|"same port 5000 — conflict!"| API
    API --> Builder["MachineBuilder (src/builder.py)"]
    API --> Skills["SkillRegistry (src/skills/__init__.py)"]
    API --> Agent["ProceduralDesignWorkflow (src/skills/agent.py)"]
    Agent --> LLM["Ollama / LM Studio / OpenAI-compatible (src/skills/llm_client.py)"]
    Builder --> Mat["Materials (src/materials.py)"] & Comp["Components"] & Mfg["Manufacturing"]
```

**Entry points — pick ONE:**

| Entry | File | What it is | Notes |
| --- | --- | --- | --- |
| **FastAPI backend** (README-recommended) | `python -m src.api_server` | The 8-endpoint JSON API documented in the README | `uvicorn.run(app, host="0.0.0.0", port=5000)` |
| **Flask web GUI** | `python app.py` | Self-contained web UI (inline HTML), provider manager + design flow | `app.run(host='0.0.0.0', port=5000, debug=True)` — **same port as FastAPI** |
| **Electron UI** | `cd ui && npm start` | Desktop app consuming the FastAPI API | Requires the backend running |

Two processes cannot serve port 5000 at once — running both backends is a guaranteed bind error. `debug=True` in the Flask entry exposes the Werkzeug debugger on the network (see [security.md](security.md)).

## Key capabilities (verified in source)

- **Dual/triple LLM provider support** (`src/llm_client.py`, `src/skills/llm_client.py`): Ollama (`localhost:11434`, default model `llama3.2`), LM Studio (`localhost:1234`), and an `openai_compatible` provider (defaults to `https://api.openai.com/v1` — **cloud egress if enabled**).
- **Procedural Skills Registry** (`src/skills/__init__.py`, ~150 KB): typed parameters, validation, categories (geometry/material/assembly/manufacturing/optimization/validation/export/procedural); skills incl. `create_box`, `generate_gear` (involute), `generate_lattice` (grid/hex/gyroid), `generate_spring`, `create_joint`, `create_pattern`, `topology_optimize`, `generative_design`, `export_stl`, `export_json`.
- **Machine builder orchestration** (`src/builder.py`): phased design (requirements → conceptual → preliminary → detailed → manufacturing → validation), requirement tracking with priorities, design decisions with rationale, materials selection with suitability rules, manufacturing planning + production-line simulation with bottleneck analysis, BOM generation.
- **Agentic workflow** (`src/skills/agent.py`): `ProceduralDesignWorkflow` state machine (idle → thinking → executing → …), LLM chooses/parameterizes skills from the registry.
- **Materials library** (`src/materials.py`): validated `Material` dataclass (density, modulus, strengths, conductivity, cost, suppliers) + `COMMON_MATERIALS` (Al 6061, Steel 1045, CFRP, Ti-6Al-4V, ABS) with application-suitability predicates.
- **Manufacturing** (`src/manufacturing.py`): `ManufacturingProcess`, `ProductionLine`, `Workstation`, `COMMON_PROCESSES`, `create_drone_production_line`.
- **Electron + React + MUI UI** (`ui/`): provider selector with live status, skill parameter panel, chat interface, theme switching — Electron Forge + Vite + TypeScript.
- **Tests** (`tests/`): builder, CNC concept, LLM client, skills — pytest suites exist and pass **some of the time** in CI (see [spec-ci.md](spec-ci.md)).

## Verified gaps & risks

1. **Dual backends, same port, both `0.0.0.0`** — confusing entry story and a guaranteed conflict ([spec-backend.md](spec-backend.md)).
2. **`debug=True` in Flask entry** — Werkzeug debugger on `0.0.0.0` = RCE surface on LAN ([security.md](security.md) A1).
3. **No `requirements.txt`** — CI's install step finds nothing to install (`if [ -f requirements.txt ]` skips), so CI only ever tests with `pytest` installed ([spec-ci.md](spec-ci.md)).
4. **CI flaky on `main`** — same commit `301c306` produced both green and red runs; the last five Dependabot npm PR runs failed (run data 2026-12-18) ([spec-ci.md](spec-ci.md)).
5. **CORS `allow_origins=["*"]` + `allow_credentials=True`** — invalid combination browsers reject credentials; wildcard CORS on a JSON API is broad ([security.md](security.md) A2).
6. **Committed `__pycache__/*.pyc`** (src, src/skills, tests, incl. `pytest-9.1.1` artifacts) despite `.gitignore` — stale build junk ([roadmap.md](roadmap.md)).
7. **No root LICENSE** — UI `package.json` says MIT but the repository has none ([terms-of-service.md](terms-of-service.md)).
8. **Python version skew** — README says 3.12+, CI tests on 3.11 ([spec-ci.md](spec-ci.md)).
9. **Global mutable state** — `builder`/`skill_registry`/`builders` singletons at module level; multi-user unsafe ([spec-backend.md](spec-backend.md)).
10. **UI metadata** — `ui/package.json` author is `qwen.ai[bot]`: the UI (and much of the repo) is AI-generated; README's "What's New" aligns. AI-gen provenance matters for review/ownership ([decisions.md](decisions.md)).

## Quickstart (corrected)

```bash
# Backend (FastAPI — pick ONE backend; do NOT also run app.py)
pip install fastapi uvicorn requests pytest
python -m src.api_server        # http://localhost:5000  (binds 0.0.0.0 — see security)
#   ...or the Flask GUI instead:  pip install flask flask-cors ; python app.py

# Desktop UI (separate terminal)
cd ui && npm install && npm start

# Tests
python -m pytest tests/ -v
```

## Repository layout

```
app.py                    # Flask web GUI (alternative backend; port 5000, debug=True)
src/
  api_server.py           # FastAPI backend (8 endpoints; port 5000)
  builder.py              # MachineBuilder orchestration
  components.py           # Component/Assembly/Connection/Geometry models
  llm_client.py           # LLMManager (Ollama + LM Studio)
  manufacturing.py        # Production line + simulation
  materials.py            # Material dataclass + library + suitability rules
  skills/                 # SkillRegistry (~150 KB), LLM client, agent workflow
examples/                 # drone, robotic arm, batch, custom, llm integration, skills demo
tests/                    # test_builder, test_cnc_concept, test_llm_client, test_skills
ui/                       # Electron Forge + Vite + React + MUI
.github/                  # CI workflow, dependabot, issue template
```

## Documentation Index

README · [plan](plan.md) · [roadmap](roadmap.md) · [changelog](changelog.md) · [play-listing](play-listing.md) · [spec-start](spec-start.md) · [spec-data](spec-data.md) · [spec-ux](spec-ux.md) · [spec-delivery](spec-delivery.md) · [spec-visual](spec-visual.md) · [spec-errors](spec-errors.md) · [spec-i18n](spec-i18n.md) · [spec-backend](spec-backend.md) · [spec-ci](spec-ci.md) · [spec-engine](spec-engine.md) · [security](security.md) · [privacy-policy](privacy-policy.md) · [terms-of-service](terms-of-service.md) · [research-log](research-log.md) · [glossary](glossary.md) · [decisions](decisions.md) · [commits](commits.md)

## License

**No repository-level LICENSE.** `ui/package.json` declares MIT for the UI package only. Reuse of the root repo requires confirmation with the owner ([terms-of-service.md](terms-of-service.md)).