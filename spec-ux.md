# Spec — UX (`spec-ux.md`)

> User experience across the three surfaces: the Electron desktop UI (primary), the Flask web GUI (alternative), and console/outputs. Notably, depth of feature ≠ depth of UX: this repo has the most UI code of the restored repos and the least verified interaction data (no UI runtime run performed).

## 1. Electron + React UI (primary, `ui/`)

**Screens/components (from source):**
- `App.tsx` (9.4 KB): app shell; sections for provider status, skills panel, design/chat flows; Material UI layout.
- `ProviderSelector.tsx` (4.7 KB): pick Ollama/LM Studio; shows availability + models (backed by `/api/llm/status`).
- `SkillPanel.tsx` (14.8 KB): dynamic typed-parameter form rendered from `/api/skills` definitions (respects type/required/min/max/choices); execute + result display.
- `useChat.ts` (2.1 KB): chat messages to `/api/chat`; `useLLMProviders.ts` (2.3 KB): provider state.
- `theme.ts` (2.1 KB): MUI theme tokens (dark/light switching); `index.css` minimal.

**UX strengths (source-verified):** typed parameter forms reduce input errors; provider status is live; MUI gives accessible defaults; chat + skills coexist in one shell.

**UX gaps (unverified by runtime — source-inferred):**
- No error boundary; fetch failures likely surface as raw states.
- No loading skeletons for skill execution (skills can be slow; LLM calls up to 120s timeout).
- No cancellation for long LLM/skill calls.
- No offline/no-provider empty-state guidance beyond status.
- Backend URL hard-cast to localhost — no settings UI to point elsewhere.

## 2. Flask web GUI (alternative, `app.py`)

- Self-contained single-page HTML template (inline CSS/JS) with provider management, design flow, skill execution, chat, and a spinner; statuses via toasts/divs (source-inferred).
- UX quirks: `debug=True` dev server; port conflicts with FastAPI (cannot run both) ([spec-backend.md](spec-backend.md) §1).

## 3. Console & CLI

- `python -m src.api_server` prints nothing custom; uvicorn banner only.
- Flask prints emoji startup lines (`🚀`, `📡`, `⚙️` — cp1252 crash risk on legacy Windows cmd, same class as VideoGenerator D3; may need `PYTHONUTF8=1`).

## 4. Accessibility & polish

- MUI is accessible-by-default (labels, focus, ARIA in components) — a good baseline; no custom a11y audit performed.
- No keyboard shortcuts for common actions; no tests for UI.

## 5. Target UX improvements (roadmap Phase 2)

1. Error boundary + consistent toast/state for API failures.
2. Progress/cancel for skill execution and chat.
3. Backend-URL configuration in settings.
4. Empty-state guidance (no models loaded / provider not running) with action links.
5. UI CI: eslint + tsc (currently absent — [spec-ci.md](spec-ci.md)).

## Related
- Visual layer: [spec-visual.md](spec-visual.md) · Failures: [spec-errors.md](spec-errors.md) · Backend contract: [spec-backend.md](spec-backend.md)