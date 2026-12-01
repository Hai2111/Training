# Claude command: /route

Task: continue KiCad STM8 auto-routing end-to-end **without repeatedly asking for minor choices**, but never modify the owner baseline or pretend DRC PASS. Read root `CLAUDE.md`, `routing/README.md`, `ROUTING_RULES.md`, `PLACEMENT_V6_PLAN.md` first.

1. Identify the latest **local** owner `.kicad_pcb`, `.kicad_pro`, `.kicad_sch`, compare SHA256 to `routing/baseline_upload_2026-11-15.json` and Git HEAD. Never silently replace with GitHub's older routed version.
2. Run `routing/audit_pcb.py` and `routing/static_gate.py` on selected baseline. Log actual geometry; static pass != native DRC pass.
3. Validate installed KiCad10 `pcbnew` interpreter and `kicad-cli`, Freerouting Java/JAR, and versions. If unavailable: report precise missing prerequisite and **do not** claim actual routing ran.
4. Work iteratively using `routing/route_controller.py --board <path> --net <net> [--net <net2>] --execute --pcb-python <KiCadPython> --jar <JAR>` in isolated `routing_runs/`. Start with `/GATE_G`+`/GATE_B`; evaluate placement feedback before blindly optimizing the same long paths. Other separate trials: `/LED_B`, `/UART_TX`+`/UART_RX`, `/USB_DP`+`/USB_DM`, then `/CC2` and power only with known current budget.
5. Save candidate DRC JSON and per-net diffs. Reject/return to placement on new shorts/opens/DRC, changed locked components or protected nets, insufficient return plane or impossible path.
6. Update review with old/new lengths and vias, native DRC error counts, SHA, candidate path, specific action and reason. If no improvement, describe actual root cause rather than rerunning unchanged inputs.
7. Never auto merge candidate into main, alter connector pin order, delete unrelated routes, remove GND zones, change design width rule or report hardware ready.

**Only ask owner** for missing true electrical approvals (LED peak current, D1 MPN/protection, external UART contention) or non-reversible source overwrite; all normal candidate tests can proceed in sandbox.
