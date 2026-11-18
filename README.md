# Training — KiCad PCB layout projects

One folder per project. Each project folder holds its KiCad files, reviews, routing experiments, rules and its own `CLAUDE.md`.

| Project | Status | Folder |
|---|---|---|
| **singleRgbCtrl** rev 1.0 — STM8S003 + CH340C USB-C single RGB controller, 30×30 mm 2-layer | Layout closed 2026-11-18; native DRC/ERC, D1 MPN, LED current still open | [`singleRgbCtrl/`](singleRgbCtrl/README.md) |

Shared at the root: `.github/workflows/` (CI, paths per project), `.gitignore`, this index and `CLAUDE.md` (rules that apply to every project).

Layout rules: [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule) — start with `CODEX_ROUTING_GUIDE.md`.
