# Privacy Policy (`privacy-policy.md`)

> Data practices of `AutoMatedMachineBuilder`. Core facts: **no personal data collected; localhost LLMs by default; one optional cloud-egress path (OpenAI-compatible provider) that you must opt into.** This policy stays accurate to the code as committed.

## 1. What the software is

A local LLM-driven machine-design harness: FastAPI backend (+ optional Flask GUI) and Electron desktop UI. Runs on your machine; connects to local LLM servers you control (Ollama/LM Studio).

## 2. Data flows

| Data | Destination | Default | Opt-out? |
| --- | --- | --- | --- |
| Design prompts/descriptions, chat messages | **Local LLM** (Ollama `localhost:11434` / LM Studio `localhost:1234`) | ✅ | — |
| Same, if **OpenAI-compatible** provider selected | **Your configured cloud endpoint** (default `https://api.openai.com/v1`) — prompts, designs, generated content egress **off-machine** | ❌ off by default | ✅ don't select that provider |
| Provider status probes | `localhost` only (2s HTTP probes) | ✅ | — |
| Skill results, designs, BOMs | Local process memory; export files on disk (if you call export) | ✅ | — |
| Telemetry / analytics / crash reports | **None** | — | — |
| Model downloads | Ollama/LM Studio manage their own models locally | — | — |

## 3. Third parties

- **None by default** (with Ollama/LM Studio local). If you select the `openai_compatible` provider, your prompts and designs go to the configured vendor (OpenAI default) — that vendor's privacy terms apply.
- No analytics SDKs, no cookies, no CDN calls in the Electron app (local bundle); the Flask GUI is self-contained (offline).

## 4. Retention & deletion

- The app stores nothing server-side; designs exist in process memory and die on restart.
- Export files (`export_stl`/`export_json`) persist where written until you delete them.
- LLM providers may retain conversation history per **their** settings (Ollama/LM Studio local caches; cloud provider logs if you use one) — out of the app's control.

## 5. Legal framing

- Personal-data processing: **none** (no user accounts, no PII, no collection).
- If the harness is used to process *others'* designs/data (multi-user/hosting), DPDPA/GDPR-style obligations would arise — a scope change requiring a decision ([decisions.md](decisions.md)).
- LLM providers are each governed by their own terms (Ollama open source; LM Studio local; OpenAI-compatible = that vendor's terms — **read them before selecting**).

## 6. Children

Not directed at children; no UGC platform; the design outputs are engineering artifacts.

## 7. Changes

Any change to provider defaults, egress, telemetry, or hosting requires updating this policy in the same change ([changelog.md](changelog.md), [decisions.md](decisions.md)).

## 8. Contact

Via the repository (`sensation-emperor/AutoMatedMachineBuilder`): issues, or GitHub Security Advisories for vulnerabilities ([SECURITY.md](SECURITY.md)).

## Related
- Security: [security.md](security.md) · Data model: [spec-data.md](spec-data.md) · Provider config: [spec-engine.md](spec-engine.md) §5