# Routing repository evaluation — 2026-11-15

| Repo | Actual capability | Integration with STM8 KiCad10 | Recommendation |
|---|---|---|---|
| [freerouting/freerouting](https://github.com/freerouting/freerouting) | Java CLI autorouter, DSN→SES, options for KiCad project/min-width/custom DRU. Source [CLI docs](https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md) | **Primary backend**, Windows friendly after Java/JAR setup; `routing/route_controller.py` stages and invokes it | **P1** practical routing engine; quality/DRC must be assessed |
| [Freerouting KiCad plugin](https://github.com/freerouting/freerouting/blob/master/integrations/KiCad/README.md) | In-editor ActionPlugin with stable DSN mode and experimental JSON/API; plugin has actual implementation | Useful GUI debugging, confirms DSN APIs; adapter uses PCBNew API to enable headless local Claude calls | **P1** reference implementation |
| [KiCad pcbnew Python API](https://docs.kicad.org/doxygen-python-10.0/namespacepcbnew.html) | `LoadBoard`, `ExportSpecctraDSN(board,path)`, `ImportSpecctraSES(board,path)`, `SaveBoard`, track/via/footprint inspection | `routing/kicad_worker.py`; matching KiCad Python interpreter required | **P1** CAD I/O authority |
| [LGAI-Research/PCBWorld](https://github.com/LGAI-Research/PCBWorld) | KiCad push-and-shove via Gymnasium, stepwise routing actions + DRC, baselines | **Future benchmark/interactive agent backend**. Requires Linux x86_64 primarily. `env.reset()` removes existing routing from test board | **P2** once Windows/WSL bridge tested; never reset source |
| [LGAI-Research/CADET](https://github.com/LGAI-Research/CADET) | Routing training dataset/executable action traces (paper/code) | Research/training/evaluation, not a direct replacement for KiCad interactive tool or Freerouting CLI | **P3** algorithm study only |

## Actual architecture in Training

```text
Claude (strategy/constraint selection)
  → hash + read actual .kicad_pcb/.pro/.sch, audit net class and keepouts
  → choose one net group for trial
  → routing/route_controller.py --net ... --execute
      → input copy + KiCad10 pcbnew load and ripup selected net only
      → KiCad10 pcbnew ExportSpecctraDSN
      → Freerouting JAR CLI -de board.dsn+board.kicad_pro[+board.kicad_dru] -do board.ses
      → KiCad10 pcbnew ImportSpecctraSES to candidate copy
      → strict protected-net + footprint/pad diff
      → KiCad10 CLI native DRC with zone refill/schematic parity
  → compare return-path/trace/via/width/power and update layout strategy
  → candidate review; NO automatic release/overwrite
```

Freerouting DSN mode can **lose KiCad custom rule coverage** if not explicitly passed .kicad_dru and .kicad_pro; even then, unsupported rules remain warnings, so only native KiCad DRC makes the electrical design-rule gate reliable. Routing algorithm optimization is not the same as placement optimization: long gate paths or crossing RGB drains demand floorplan feedback.

**Verification:** Python scripts statically compiled and plan-only executed in environment without KiCad desktop/JAR. No actual net reroute, SES import, ERC/DRC pass, SI/EMI, thermal or current measurements were performed in this chat.
