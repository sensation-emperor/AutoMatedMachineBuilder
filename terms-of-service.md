# Terms of Service (`terms-of-service.md`)

> Terms for using the `AutoMatedMachineBuilder` repository and software — a local engineering prototype with AI-generated components and LLM integrations. Read alongside [privacy-policy.md](privacy-policy.md) and [security.md](security.md).

## 1. Acceptance

By accessing, cloning, or running this repository or its software, you agree to these terms.

## 2. What the software is

A local LLM-driven procedural machine-design and manufacturing harness (FastAPI backend, optional Flask GUI, Electron desktop UI). It is a **research prototype**, not a CAD/CAM product, not a certified engineering tool, and not a service.

## 3. License & intellectual property

- **No repository-level LICENSE file is present** (the `ui/package.json` declares MIT for the UI package only). Until a root license is added (roadmap #12), the default "all rights reserved" position applies: view/run locally for evaluation; **no right to redistribute, modify-and-distribute, or commercial use is granted** by public visibility.
- The codebase is **substantially AI-generated** (e.g., `ui/package.json` author `qwen.ai[bot]`). Generated code carries no separate license claims of its own; treat it under the repo's (future) license.
- Third-party components (FastAPI, Flask, React, MUI, Electron, Ollama, etc.) remain under their own licenses.

## 4. Your data

- You control what you send to LLM providers. **Local providers by default; selecting the OpenAI-compatible provider sends prompts/designs to a cloud vendor** — see [privacy-policy.md](privacy-policy.md) §2 before doing so.
- Design outputs and exports are yours; the authors receive nothing.

## 5. Acceptable use

You may use the software for evaluation, learning, and internal prototyping. You must **not**:
- use it for **actual manufacturing decisions** without independent engineering validation (materials/skills are approximations — [spec-data.md](spec-data.md) §6);
- expose the backends (both bind `0.0.0.0`; the Flask one runs `debug=True`) to networks or parties not under your control — [security.md](security.md) A1;
- rely on LLM-generated designs as authoritative engineering output (prompt-injection and hallucination risks documented);
- misrepresent the project's status (prototype, AI-generated, no license) or remove accuracy notices.

## 6. No warranty (DISCLAIMER)

THE SOFTWARE IS PROVIDED **"AS IS"**, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT. Known gaps (dual-backend conflict, no `requirements.txt`, flaky CI, CORS misconfig, unseeded LLM output) are documented in [plan.md](plan.md), [spec-ci.md](spec-ci.md), and [security.md](security.md); you accept all risk, including for any designs or manufacturing plans you derive from it.

## 7. Limitation of liability

To the maximum extent permitted by law, the authors shall **not be liable** for any claim, damages, or other liability arising from use of the software — including engineering decisions based on outputs, LLM-provider behavior, file exports, security incidents from network exposure, or consequential losses.

## 8. Not engineering advice

Skill outputs, material properties, and manufacturing simulations are **prototype-grade approximations**, not certified engineering data. Nothing here is a substitute for professional mechanical design review, FEA, or manufacturing validation.

## 9. Third-party components & LLM providers

- Libraries keep their own licenses; the project doesn't warrant them.
- LLM providers (Ollama, LM Studio, any OpenAI-compatible endpoint) each have their own terms and data practices — read them.

## 10. Changes

These terms may change without notice; the published version on the default branch is current.

## 11. Contact

`AutoMatedMachineBuilder` under `sensation-emperor`; issues for questions, GitHub Security Advisories for vulnerabilities ([SECURITY.md](SECURITY.md)).

## Related
- Privacy: [privacy-policy.md](privacy-policy.md) · Security: [security.md](security.md) · Scope: [plan.md](plan.md)