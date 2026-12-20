# Spec — Visual (`spec-visual.md`)

> The visual systems of `AutoMatedMachineBuilder` — MUI theming in the Electron UI, the Flask GUI's inline design, and shared UI conventions.

## 1. Electron/React visual layer

- **Theme** (`ui/src/styles/theme.ts`, 2.1 KB): MUI `createTheme` with brand tokens; `index.css` (170 B) minimal global overrides — dark/light toggle supported at the MUI level.
- **Icons:** MUI icons (`@mui/icons-material` v9).
- **Layout:** MUI Grid/Stack-based app shell in `App.tsx`; card-based panels (ProviderSelector, SkillPanel).
- **Typography/behavior:** MUI defaults (Roboto family via emotion), responsive grid.
- **Motion:** `framer-motion` v13 dependency present — subtle entrance/transition animations.
- **Charts:** `recharts` v3 dependency present (design/chart visualization; usage unverified without a UI run).

## 2. Flask GUI visual layer (`app.py` inline HTML)

- Inline `<style>` block (~70 lines): gradient background, card-based layout, status colors, spinner; emoji icons (🚀📡⚙️ and similar) in console + UI.
- Single-page: header + provider panel + design forms + skill panel + chat + logs area.
- No external CSS/JS (self-contained, offline-capable).

## 3. Consistency & branding

- No shared design tokens between the two UIs (MUI theme vs inline hand-rolled CSS) — visual drift is baked in by the dual-UI architecture.
- No logo, no favicon (Flask), no app icon configured in Electron (package.json has no icon entry — Forge defaults).
- README's architecture diagram is the de-facto visual identity.

## 4. Accessibility

- MUI: good baseline (labels, focus rings, ARIA roles in components).
- Flask GUI: semantic HTML with labels; no explicit aria work; button-only interactivity is minimal.

## 5. Visual debt (roadmap-adjacent)

| # | Debt |
| --- | --- |
| V1 | Two divergent visual systems (MUI vs inline CSS) — either converge or retire one |
| V2 | No app icon/branding for packaged Electron app |
| V3 | No loading skeletons for long skill/LLM calls |
| V4 | Flask GUI console emoji output breaks on legacy Windows consoles (cp1252) |

## Related
- UX: [spec-ux.md](spec-ux.md) · Delivery/packaging: [spec-delivery.md](spec-delivery.md)