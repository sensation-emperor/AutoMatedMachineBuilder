# Spec — Delivery (`spec-delivery.md`)

> How `AutoMatedMachineBuilder` is delivered: source-only today, with a real packaging path available (Electron Forge). The delivery story has two half-configs that don't yet compose.

## 1. Delivery model

| Aspect | State |
| --- | --- |
| Distribution | GitHub source (`sensation-emperor/AutoMatedMachineBuilder`, public, `main`) |
| Python run | `python -m src.api_server` (or `python app.py`) from a manual venv |
| UI run | `cd ui && npm install && npm start` (dev) / `npm run make` (Forge packaging, untested) |
| Packaging | Electron Forge configured (`forge.config.ts`, makers: deb/rpm/squirrel/zip) — **no release artifacts built/verified** |
| Containers | None |
| Hosting | None — localhost-only by design (with `0.0.0.0` binds! see [security.md](security.md)) |
| Releases/tags | None (no version tags; `src/__init__.py` says 0.1.0; UI package.json 1.0.0) |

## 2. The composition gap

A working delivery = backend + UI + LLM provider. Today:

- Backend: un-pinned install (`pip install fastapi uvicorn requests pytest` — no requirements.txt) ([plan.md](plan.md) R18).
- UI: `npm start` for dev only; Forge `make` untested in this restoration (requires electron download + platform tooling).
- LLM: user must run Ollama/LM Studio separately.

So "delivery" as a packaged desktop app is **not yet real**; as a source-run prototype it works per-stage.

## 3. Proposed delivery path (roadmap Phase 3/optional)

1. Phase 0 first (single backend, pins, secure binds).
2. Document Forge `make` output + required backend; optionally bundle a backend launcher script.
3. Release flow: tag `v0.1.0` → Forge `make` on CI (matrix: linux/mac/win) → attach artifacts; add `npm run package` verification to CI.
4. Docker for the backend alone (optional; reduces per-machine setup).

## 4. Reproducibility blockers today

- No requirements.txt / no package-lock integrity checks in CI (ui/package-lock.json exists — good — but no `npm ci` job).
- Python version mismatch: README 3.12+ vs CI 3.11 ([spec-ci.md](spec-ci.md)).

## 5. Delivery checklist (future formal release)

- [ ] License added
- [ ] requirements.txt + .python-version
- [ ] Single backend decision (ADR-001)
- [ ] CORS/binds secured
- [ ] Forge make green in CI for at least one platform
- [ ] Tag + release notes with the changelog

## Related
- Run: [spec-start.md](spec-start.md) · CI: [spec-ci.md](spec-ci.md) · Security gates: [security.md](security.md) · Roadmap: [roadmap.md](roadmap.md)