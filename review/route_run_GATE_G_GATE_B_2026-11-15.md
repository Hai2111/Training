# Scoped route run — /GATE_G + /GATE_B (2026-11-15)

**Disposition: REJECTED (candidate kept only in ignored `routing_runs/`).**

- Input: `stm8_rgb_usb_c_v2.kicad_pcb` raw SHA256 `d6a43a2db9...` (= owner upload fingerprint in `routing/baseline_upload_2026-11-15.json`), repo HEAD `f2e2db4`. Static gate PASS (237 segments, all 0.2 mm).
- Engine: Freerouting 2.5.0 (official release JAR), KiCad 10.0.2 pcbnew/kicad-cli, Temurin 25.
- Freerouting result: 2 unrouted + 12 violations at pass 8, optimizer skipped.

| Metric | Baseline | Candidate |
|---|---|---|
| GATE_G | 21.92 mm / 2 vias | 23.16 mm / 2 vias |
| GATE_B | 14.59 mm / 0 vias | 15.05 mm / 2 vias |
| Native DRC errors | 0 | 2 (`track_width` 0.15 mm on /GATE_B, B.Cu) |
| Protected nets changed | - | /+5V (via drill 0.30 -> 0.35, segment merge) |

Root cause: R5/R6 are far from Q2/Q3 (see PLACEMENT_V6_PLAN.md); re-routing the same floorplan gives longer paths. Next: placement change (Candidate A) before another route attempt.

## Tooling fixes needed to run on KiCad 10.0.2 / Freerouting 2.5.0 (uncommitted)
1. `kicad_worker.py`: `PCB_VIA.GetWidth()` asserts without a layer; `isinstance(item, PCB_VIA)` is False for `GetTracks()` items; post-`Remove()` manifest crashes (stale SWIG wrappers).
2. `route_controller.py`: Freerouting 2.5.0 rejects `-de a.dsn+b.kicad_pro`; pass the DSN only (min width comes from DSN rules, 0.2 mm).
3. On Git Bash, `/GATE_G` is rewritten to a Windows path; run from PowerShell (or `MSYS_NO_PATHCONV=1`).
