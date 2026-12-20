# Play Listing (`play-listing.md`)

> Showcase listing for `AutoMatedMachineBuilder` — honest about the size and the edges. This is the most substantial repo in the restored set: real procedural engineering skills, a real agent workflow, real tests — plus real sharp edges (dual backends, flaky CI, no pins).

---

## Catalog entry

| Field | Value |
| --- | --- |
| **Title** | AutoMated Machine Builder |
| **Repo** | `sensation-emperor/AutoMatedMachineBuilder` (public) |
| **Tagline** | LLM-driven procedural machine design + manufacturing simulation harness |
| **Type** | Desktop app + API prototype (FastAPI + Electron/React + Flask GUI) |
| **Stack** | Python (FastAPI, Flask, Pydantic) · Electron Forge + Vite + React + MUI · Ollama/LM Studio |
| **Status** | Active prototype; CI flaky on main; no root license; no requirements.txt |
| **Runs** | `python -m src.api_server` + `cd ui && npm start` (or `python app.py`) |

### Short description (catalog blurb)

> Describe a machine or production workflow in natural language; AutoMated Machine Builder runs parameterized procedural **skills** (box/cylinder/sphere geometry, gyroid lattices, involute gears, helical springs, joints, patterns, topology optimization), picks **materials** with suitability rules (Al 6061, Steel 1045, CFRP, Ti-6Al-4V, ABS), plans **manufacturing** with bottleneck/throughput simulation, and emits **BOMs** — all orchestrated by local LLMs (Ollama/LM Studio) via an agent, behind a FastAPI and an Electron UI.

### What it demonstrates

- **A real procedural-engineering skills engine** (~150 KB registry) with typed, validated parameters — the kind of "tool use" design that's genuinely useful.
- **Agentic orchestration** — the LLM picks skills and fills typed params from a prompt template; state machine with step records.
- **Domain-depth data** — validated material models with application suitability predicates; production-line simulation.
- **A full-stack desktop product shape** — FastAPI + Electron/React/MUI with provider status and dynamic skill forms.
- **Test suite** — 4 pytest modules (builder, CNC concepts, LLM client, skills).

### Honest caveats

- **Two backends, one port** — FastAPI and Flask both bind `0.0.0.0:5000`; they conflict, and the Flask one runs `debug=True` ([spec-backend.md](spec-backend.md), [security.md](security.md)).
- **CI flaky** — same commit yielded green and red runs; Dependabot npm PRs red ([spec-ci.md](spec-ci.md)).
- **No `requirements.txt`** — installs are not reproducible.
- **No root LICENSE** (UI package says MIT only).
- Cloud egress available via OpenAI-compatible provider (off by default; privacy notice required — [privacy-policy.md](privacy-policy.md)).
- Substantially AI-generated codebase (UI author `qwen.ai[bot]`) — provenance matters for review.

### What it is NOT

- Not a certified CAD/CAM tool; not manufacturing advice; not a SaaS; not a collaborative platform.

---

## Guided demo (≈15 min; no LLM needed for the deterministic path)

```bash
git clone https://github.com/sensation-emperor/AutoMatedMachineBuilder.git && cd AutoMatedMachineBuilder
pip install fastapi uvicorn requests pytest
python -m src.api_server &
curl http://localhost:5000/api/skills | head -c 400     # skill catalog
curl -X POST http://localhost:5000/api/skill/execute -H "Content-Type: application/json" \
  -d '{"skill_name":"generate_gear","parameters":{"module":2,"teeth":20}}'   # involute gear
curl -X POST http://localhost:5000/api/manufacturing/simulate \
  -H "Content-Type: application/json" -d '{"batch_size":100}'                 # bottleneck report
```

Then (optional) start Ollama → relaunch with `use_llm` and watch the agent execute the design workflow.

## Talking points

1. **"What is it?"** — Procedural machine design + manufacturing simulation with LLM orchestration, as a local-first desktop/API prototype.
2. **"What's interesting?"** — Typed skill parameters (real tool-use structure), material suitability logic, bottleneck simulation, and a working Electron UI.
3. **"What's the catch?"** — Dual-backend port conflict, flaky CI, no dependency pins, no root license, no certified engineering claims — all documented with evidence.
4. **"What's next?"** — Backend decision + pins + secure binds (Phase 0), truthful CI, error taxonomy, export path sandboxing ([roadmap.md](roadmap.md)).

## Media & assets

- No screenshots bundled (UI run not performed during restoration; remote-first). The README mermaid diagram is the canonical visual. Add a UI screenshot after a local run for the catalog.

## Related
- Overview: [README.md](README.md) · Scope: [plan.md](plan.md) · Engine: [spec-engine.md](spec-engine.md)
- Evidence: [spec-ci.md](spec-ci.md), [research-log.md](research-log.md) · Fixes: [roadmap.md](roadmap.md)