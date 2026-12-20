# Spec — Getting Started (`spec-start.md`)

> How to run `AutoMatedMachineBuilder` — corrected to the reality of **two backends**, **no requirements.txt**, and an optional local LLM. Choose your path carefully.

## 1. Prerequisites

| Requirement | Detail |
| --- | --- |
| Python 3.11–3.12 | README says 3.12+; CI runs 3.11 ([spec-ci.md](spec-ci.md)) |
| pip packages | fastapi, uvicorn, requests, pytest (+ flask, flask-cors for the Flask GUI) — **no requirements.txt exists**; install manually |
| Node 18+ & npm | only for the Electron UI |
| LLM (optional) | Ollama (`localhost:11434`, model e.g. `llama3.2`) or LM Studio (`localhost:1234`) — only needed for LLM features; deterministic design path works without |

> ⚠️ **Pick ONE backend.** Both `python -m src.api_server` (FastAPI) and `python app.py` (Flask) bind **port 5000** — they cannot run at the same time, and both bind `0.0.0.0` (behind any firewall you trust).

## 2. Path A — FastAPI backend + Electron UI (recommended, matches README)

```bash
# Terminal 1 — backend
pip install fastapi uvicorn requests pytest
python -m src.api_server
# → http://localhost:5000  (health: GET / → {"status":"ok",...})

# Terminal 2 — desktop UI
cd ui
npm install
npm start        # Electron window opens

# Terminal 3 (optional) — local LLM
ollama pull llama3.2 && ollama serve    # for /api/chat, agent workflows
```

## 3. Path B — Flask web GUI (alternative; legacy-style single app)

```bash
pip install flask flask-cors
python app.py
# → http://localhost:5000  (⚠️ debug=True — do NOT expose; see security.md A1)
# Prints: 🚀 Starting AutoMated Machine Builder GUI... (cp1252 consoles may need PYTHONUTF8=1)
```

## 4. Tests

```bash
python -m pytest tests/ -v
```

> Note: CI results for these tests are **flaky on the same commit** (2026-12-18 run data). Local runs may similarly flip; see [spec-ci.md](spec-ci.md) §3.

## 5. Verify it works (no LLM needed)

```bash
# Health
curl http://localhost:5000/

# List skills
curl http://localhost:5000/api/skills

# Execute a deterministic procedural skill
curl -X POST http://localhost:5000/api/skill/execute \
  -H "Content-Type: application/json" \
  -d '{"skill_name": "create_box", "parameters": {"width": 10, "height": 5, "depth": 3}}'

# Procedural design
curl -X POST http://localhost:5000/api/design \
  -H "Content-Type: application/json" \
  -d '{"design_type": "drone_manufacturing", "parameters": {"payload": 5.0}}'

# Manufacturing simulation
curl -X POST http://localhost:5000/api/manufacturing/simulate \
  -H "Content-Type: application/json" -d '{"batch_size": 100}'
```

## 6. Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `Address already in use` on 5000 | The other backend is running (or a prior process) — pick ONE; kill the other |
| `/api/chat` → 503 `LLM provider not available` | No Ollama/LM Studio running — start one (`ollama serve`) or use deterministic paths |
| `/api/skill/execute` → 404 | Skill name typo — list with `/api/skills` (case-sensitive names like `create_box`) |
| UI shows no provider/models | Provider not running or wrong port; check `/api/llm/status` |
| Curl from another machine fails | Both backends bind `0.0.0.0` — network exposure is the **opposite** of the problem; see security A1 |
| pytest flaky | Known CI/main flakiness ([spec-ci.md](spec-ci.md)); rerun |

## 7. First reads after it runs

[README.md](README.md) → [spec-engine.md](spec-engine.md) (skills/builders) → [security.md](security.md) (binds/CORS) → [roadmap.md](roadmap.md).