# Scoped routing bridge for Claude — KiCad10 + Freerouting

**Status:** KiCad pcbnew 10.0.4 + Java/Freerouting 2.5.0 scoped trials and post-import DRC were run on 2026-11-17. The generated placement/routing candidates were **rejected** for new DRC violations, width violations, unconnected items or protected +5V via drill changes; see [the layout review](../reviews/REVIEW_2026-11-17-layout.md). The backend remains experimental. All destructive edits apply only to a copied board in `routing_runs/`.

## Why this backend
- [Freerouting](https://github.com/freerouting/freerouting) = mature working DSN/SES autorouter, runs on Windows/Linux/macOS, CLI usable from Claude, current [CLI docs](https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md).
- [KiCad Freerouting plugin](https://github.com/freerouting/freerouting/blob/master/integrations/KiCad/README.md) = verified DSN/SES glue and optional UI use; its DSN mode is documented as stable/default.
- [KiCad 10 Python API](https://docs.kicad.org/doxygen-python-10.0/namespacepcbnew.html) has `ExportSpecctraDSN(board,path)` and `ImportSpecctraSES(board,path)`; this worker needs the **KiCad-matching Python pcbnew module**.
- [PCBWorld](https://github.com/LGAI-Research/PCBWorld) = excellent research benchmark/tool-calling push-and-shove environment, but currently primarily Linux x86_64, and its reset strips pre-existing routing. **Do not call `env.reset()` on the only owner baseline**. Use a sandbox/benchmark separately.
- Native KiCad router has interactive shove/walk-around and local redundant-track removal; do **not** substitute a generic A* drawing tool that ignores pad geometry and clearance.

## Historical source mismatch — check before routing
The 2026-11-15 PCB blob was **`9872eabddd9b3852fbf3be43290a31557d9d7bbd`**, 160,520 bytes LF. The separately uploaded user's local file had:
- SHA256 raw `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`, 168,478 bytes CRLF
- SHA256 normalized LF `e30d952594bc0b70d317d8b15c2410a963f6cec00b645a60707db89ba726ffd2`, 160,486 bytes
- **All 237 segments width 0.20mm** on uploaded file, versus **205×0.20mm, 30×0.15mm, 2×0.10mm** in GitHub board. Same count of 24 footprints/18 vias; some endpoint coordinates differ slightly. Therefore **not equivalent** even after line-ending normalization.
- **DO NOT** automatically overwrite GitHub or replace a user's local board with GitHub version. Claude must hash the actual target file, report a source choice, then use that file as new run baseline.

The first 2026-11-17 Training PCB is a third source: SHA256 `926495726cc749f239e38e773ee726385940ee0d3b65a95f967508250ecf9569`, derived from the earlier GitHub board by widening only its 32 narrow segments. It has 237×0.20mm tracks but is **not** byte-identical or geometry-identical to the owner upload. See [width review](../reviews/REVIEW_2026-11-17.md).

The later scoped layout repair has SHA256 `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad`; see [latest review](../reviews/REVIEW_2026-11-17-layout.md). Always hash the actual file before a new run.

## Setup (desktop Windows, KiCad10)
1. Install matching **KiCad 10** with Python `pcbnew` bindings, Java version required by installed Freerouting release, and `freerouting.jar` from [official releases](https://github.com/freerouting/freerouting/releases). Do **not** download and run unknown third-party JARs.
2. Verify in the *exact interpreter*:
   ```powershell
   & "C:\path\to\KiCadPython\python.exe" -c "import pcbnew; print(pcbnew.GetBuildVersion()); print(hasattr(pcbnew,'ExportSpecctraDSN'))"
   kicad-cli version
   java -version
   ```
   Supply actual installed paths — no guessed KiCad installation paths.
3. The board must be in the **same directory** as matching `.kicad_pro` and `.kicad_sch`, plus `stm8_local.kicad_sym` and `sym-lib-table` as used by this project.

## Commands
Default mode **only prints the plan**, no PCB writing:
```powershell
python routing/audit_pcb.py .\stm8_rgb_usb_c_v2\stm8_rgb_usb_c_v2.kicad_pcb
python routing/route_controller.py --board .\stm8_rgb_usb_c_v2\stm8_rgb_usb_c_v2.kicad_pcb --net /GATE_G --net /GATE_B
```

Run actual *scoped* experiment only after dependencies are available:
```powershell
python routing/route_controller.py --board .\stm8_rgb_usb_c_v2\stm8_rgb_usb_c_v2.kicad_pcb --net /GATE_G --net /GATE_B --execute --pcb-python "C:\path\to\KiCadPython\python.exe" --jar "C:\path\to\freerouting.jar" --kicad-cli "kicad-cli" --outdir routing_runs
```

For USB trial, separate run `--net /USB_DP --net /USB_DM`, and compare GND reference after zone fill. Don't rip up USB, power, or GND in a broad unsupervised batch. For `/GATE_G`, manual **placement** correction R5→Q2 may be more effective than repeated routing; route engine is not an excuse for bad floorplan.

## Guardrails and outputs
- The controller never changes the original board. Every `--execute` gets a new UTC/hash work directory: `routing_runs/<time>_<sha>/`.
- Only selected nets are ripped up on a copy. The original pad/net/XY map and every unselected net's track geometry are checked against the candidate after SES import; if changed the experiment is rejected for automatic use.
- `selected.dsn` → Freerouting `result.ses` → candidate PCB, plus DRC JSON and `routing_diff.json`. **Any failure is logged; no auto-merge**.
- It passes `.kicad_pro` to Freerouting because **KiCad DSN alone can omit minimum trace-width**; if present, also passes `.kicad_dru`. Freerouting 2.5.0 logged that it did not recognize the `.kicad_pro` input on this Windows run, despite the current upstream CLI documentation; the explicit `--router.neck_width_um=200` did **not** prevent every underwidth imported segment. Native DRC remains the deciding check.
- Files `routing_runs/` must be ignored by git. Never produce Gerbers as PASS based on a FreeRouting clean session alone.
- If native DRC command or JSON format differs by version, stop/adjust adapter; do not silently skip validation. Passing DRC is necessary, not sufficient for SI, EMI or power.

## Automatic static validation on push
The [routing-static workflow](../../.github/workflows/routing-static.yml) runs Python syntax, per-net audit and `routing/static_gate.py` against the committed board. The corrected 2026-11-17 board passes this static gate. Native KiCad DRC still reports 8 clearance errors and 2 silk warnings after the scoped repair; a static pass is not a release gate.

## Known limitations
- Scoped DSN/SES import executed, but it changed the drill of protected +5V vias from 0.30 to 0.35 mm and some candidates contained underwidth segments despite the neck-width setting. The protection guard rejected those candidates. Do not promote an SES result without comparing every protected track/via and native DRC.
- Source has no verified maximum RGB LED current. 0.2mm is a **minimum rule**, not proof +5V or LED traces can carry requested current.
- Freerouting can re-route nonselected tracks through shoving/optimization; the protected-net guard will flag these for manual review.
- Native output remains experimental: do **not** mark layout ready unless native DRC/ERC/parity, GND, safety, D1 TVS polarity, firmware mapping and USB current budget are independently checked.
