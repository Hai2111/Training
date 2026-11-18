# Claude Code instructions — Training (all projects)

Each project lives in its own folder with its own `CLAUDE.md` (for example `singleRgbCtrl/CLAUDE.md`). Read the project's `CLAUDE.md` before working on it; it takes precedence for that project.

When running on the owner's PC (bamboo), also read `CLAUDE_CODE_GUIDE.md`: repo sync steps, how to close singleRgbCtrl, how to start a new project, and lessons from earlier sessions.

## Rules for every project
1. Read the current target KiCad source, not a README as a proxy. Print its SHA256 and Git HEAD. The owner's local PCB may differ from `main`; preserve it.
2. Never modify an original schematic/PCB or overwrite a manually edited baseline without the owner asking. Experiments and reports go into a new work directory.
3. A planning response is not routing. Never label PASS on static reports alone; native KiCad DRC/ERC decides.
4. Do not ask the owner to approve ordinary candidate changes in a sandbox. Ask only for genuine electrical constraints that cannot be inferred.

## LayoutRule upstream governance
- The canonical rules live in [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule); consume an explicitly pinned commit or release. Training may generate PCB data, review reports and proposals, **not automatically edit, push or merge upstream rules**.
- Send proposed improvements as local `<project>/reviews/layout_rule_proposals/*.md` or an unmerged proposal with before/after geometry, source PCB hashes, evidence, constraints and counterexamples. The owner must expressly approve the exact canonical change before it becomes applicable.
- The owner controls LayoutRule governance; a successful Training DRC or autorouting experiment is not sufficient for automatic rule promotion.
- Preserve all local manual edits and do not claim branch protection is configured merely because governance documentation exists.
