"""Single authorized startup of real Candidate E, with immutable new reference evidence."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import pcb_loop as loop

ROOT = Path(__file__).resolve().parents[1]
STATE = Path("D:/codex/Training-loop-state")
OLD_LIBRARY = Path("D:/codex/Training-reference-library")
LIBRARY = STATE / "reference-library-r001"
BOARD = "reviews/candidates/candidate_e/stm8_rgb_usb_c_v2.kicad_pcb"
BOARD_BLOB = "5737da7af577387b53e1611617fe948e44ac5f16"
REQUEST = ROOT / "automation/requests/start-layout-r001.md"
MANIFEST = ROOT / "automation/reference-inputs/manifest.json"
CLI = "D:/Setup/kicad/bin/kicad-cli.exe"
PYTHON = "D:/Setup/kicad/bin/python.exe"

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def source_bytes(spec):
    # Recover exact Git bytes even when the Windows checkout transforms newlines.
    raw = (ROOT / spec["path"]).read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    for data in (raw, lf, lf.replace(b"\n", b"\r\n")):
        if blob(data) == spec["blob"]:
            return data
    raise RuntimeError("Pinned source blob mismatch: " + spec["path"])

def check_native(command, log):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=240)
    log.write_text(result.stdout + result.stderr, encoding="utf-8")
    return result.returncode

def build_library(manifest, request_hash):
    if LIBRARY.exists():
        ready = json.loads((LIBRARY / "startup-provenance.json").read_text(encoding="utf-8"))
        if ready["request_sha256"] != request_hash or ready["sources"] != manifest:
            raise RuntimeError("Reference revision changed; refuse stale evidence reuse")
        return
    stage = Path(tempfile.mkdtemp(prefix="reference-r001-", dir=STATE))
    try:
        shutil.copytree(OLD_LIBRARY, stage, dirs_exist_ok=True)
        catalog_path = stage / "catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        for spec in manifest:
            base = stage / spec["id"]
            if base.exists():
                raise RuntimeError("Duplicate pinned reference ID")
            cad, evidence = base / "cad", base / "evidence"
            cad.mkdir(parents=True)
            evidence.mkdir()
            for item in spec["files"]:
                dest = (cad / item["dest"]).resolve()
                if not dest.is_relative_to(cad.resolve()):
                    raise RuntimeError("Reference path outside CAD directory")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(source_bytes(item))
            board = base / spec["board"]
            upstream_hash = loop.sha(board)
            # Preserve the exact legacy bytes; native KiCad upgrades only the staged copy.
            upstream = base / "upstream" / board.name
            upstream.parent.mkdir()
            shutil.copy2(board, upstream)
            loop.run([CLI, "pcb", "upgrade", str(board)], timeout=240,
                     log=evidence / "upgrade-command.log")
            original_hash = loop.sha(board)
            stem = spec["stem"]
            # DRC without parity always retained. Legacy .sch parity/erc separately attempted.
            loop.run([CLI, "pcb", "drc", "--refill-zones", "--severity-all", "--all-track-errors",
                      "--format", "json", "-o", str(evidence / "drc.json"), str(board)],
                     timeout=240, log=evidence / "drc-command.log")
            parity_rc = check_native([CLI, "pcb", "drc", "--refill-zones", "--schematic-parity",
                                      "--severity-all", "--format", "json", "-o",
                                      str(evidence / "parity.json"), str(board)], evidence / "parity-command.log")
            erc_rc = check_native([CLI, "sch", "erc", "--format", "json", "-o",
                                   str(evidence / "erc.json"), str(cad / (stem + ".sch"))],
                                  evidence / "erc-command.log")
            for side in ("top", "bottom"):
                loop.run([CLI, "pcb", "render", "--width", "1400", "--height", "1400",
                          "--side", side, "-o", str(evidence / (side + ".png")), str(board)], timeout=240)
            for side, layers in (("front", "F.Cu,Edge.Cuts"), ("back", "B.Cu,Edge.Cuts")):
                loop.run([CLI, "pcb", "export", "svg", "--fit-page-to-board", "--exclude-drawing-sheet",
                          "--mode-single", "--layers", layers, "-o", str(evidence / (side + ".svg")), str(board)],
                         timeout=240)
            # pcbnew 10.0.2 crashes while opening this upgraded legacy board
            # beside its old .pro/.sch files. An identical, isolated PCB copy
            # loads and audits successfully; retain both hashes as proof.
            audit_input = evidence / "isolated-audit-input" / board.name
            audit_input.parent.mkdir()
            shutil.copy2(board, audit_input)
            if loop.sha(audit_input) != original_hash:
                raise RuntimeError("Isolated geometry input differs from staged CAD")
            loop.geometry_audit(PYTHON, ROOT / "automation/kicad_geometry_audit.py",
                                audit_input, evidence / "geometry.json", ROOT)
            if loop.sha(board) != original_hash:
                raise RuntimeError("Native check modified immutable CAD")
            drc = json.loads((evidence / "drc.json").read_text(encoding="utf-8"))
            if "violations" not in drc:
                raise RuntimeError("Missing native DRC evidence")
            entry = {"id": spec["id"], "directory": spec["id"], "board": spec["board"],
                     "revision": spec["revision"], "board_sha256": original_hash,
                     "areas": ["stm8s003_power_decoupling_swim_uart"],
                     "source": "https://github.com/" + spec["repository"],
                     "license": "MIT", "drc_violations": len(drc["violations"]),
                     "applicability": "Same STM8S003 TSSOP-20 VCAP/VSS 1uF topology candidate; independent qualification required",
                     "limitations": "Legacy CAD upgraded by native KiCad on a staging copy. Verify original-to-upgraded geometry and connectivity before relying on it. Parity/ERC return codes are in source.json. Check actual JSON and logs; never infer a pass from exit code. Native DRC is not electrical proof."}
            loop.write_json(base / "source.json", dict(entry, parity_rc=parity_rc, erc_rc=erc_rc, upstream=spec,
                         upstream_sha256=upstream_hash, upstream_board=str(upstream.relative_to(base)),
                         derived_sha256=original_hash))
            catalog["references"].append(entry)
        loop.write_json(catalog_path, catalog)
        loop.write_json(stage / "startup-provenance.json", {"request_sha256": request_hash, "sources": manifest})
        stage.rename(LIBRARY)
    except BaseException:
        # Retain failed staging evidence for diagnosis, never publish it as qualified.
        print("Reference staging incomplete:", stage, flush=True)
        raise

def main():
    STATE.mkdir(parents=True, exist_ok=True)
    state = loop.State(STATE)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    request_hash = loop.sha(REQUEST)
    with loop.machine_lock(STATE / "controller.lock"):
        head = loop.run(["git", "rev-parse", "HEAD"], ROOT)
        if loop.run(["git", "rev-parse", "HEAD:" + BOARD], ROOT) != BOARD_BLOB:
            raise RuntimeError("Candidate E blob changed; refuse automatic startup")
        digest = loop.sha(ROOT / BOARD)
        # Start a genuine App Server engineering turn before any fragile native audit.
        # Keep this startup role separate from the later independent reviewer/layout roles.
        diagnostic = STATE / "startup-r001-diagnostics" / head[:12]
        diagnostic.mkdir(parents=True, exist_ok=True)
        initial = diagnostic / "review-startup.json"
        if not initial.exists():
            report = loop.agent(os.environ["REMEDIATION_CODEX"], ROOT,
                REQUEST.read_text(encoding="utf-8") +
                "\nStartup task: inspect Candidate E and its native saved evidence, historical 500 mA intent, "
                "and both original legacy STM8 reference sources in automation/reference-inputs. "
                "Diagnose the previous KiCad pcbnew 0xC0000005 crash during legacy reference geometry audit "
                "and identify how to verify the staged native upgrade without changing original CAD. "
                "Read-only research: do not modify files or route before reference gate. "
                "Identify specific geometric hypotheses and verification steps for G01-G08. "
                "Return JSON only with findings, proposed_checks, limitations, and status.", initial, [], 600)
            loop.write_json(initial, report)
        if loop.run(["git", "status", "--porcelain", "--untracked-files=no"], ROOT):
            raise RuntimeError("Startup agent modified tracked source; refuse execution")
        try:
            build_library(manifest, request_hash)
        except Exception as exc:
            # A failed native tool must produce a real App-thread diagnostic, not a silent stop.
            loop.write_json(diagnostic / "native-failure.json", {"error": str(exc), "type": type(exc).__name__})
            report = loop.agent(os.environ["REMEDIATION_CODEX"], ROOT,
                "Native staging failed: " + str(exc) +
                ". Inspect retained reference-r001-* staging command logs under D:/codex/Training-loop-state "
                "if readable. Diagnose exact cause and propose a tested, bounded repair; "
                "do not alter source, cached CAD, external state, permissions or bypass reference gate. "
                "Return JSON only with cause, evidence, proposed_fix, remaining_blocker.",
                diagnostic / "review-native-failure.json", [], 600)
            loop.write_json(diagnostic / "review-native-failure.json", report)
            raise
        catalog = json.loads((LIBRARY / "catalog.json").read_text(encoding="utf-8"))
        refs = sorted((x["id"], x["revision"], x["board_sha256"]) for x in catalog["references"])
        evidence_revision = hashlib.sha256(json.dumps([digest, refs, request_hash], sort_keys=True).encode()).hexdigest()
        record = STATE / "startup-r001.json"
        if record.exists():
            saved = json.loads(record.read_text(encoding="utf-8"))
            if saved["evidence_revision"] != evidence_revision:
                raise RuntimeError("Evidence revision differs; explicit new authorized input required")
            job = saved["job"]
        else:
            job, _ = state.enqueue(head, BOARD, digest, 0)
            loop.write_json(record, {"job": job, "commit": head, "evidence_revision": evidence_revision})
            state.event(job, "new_evidence_revision", {"digest": evidence_revision, "library": str(LIBRARY)})
        row = state.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
        if not row or row["board_hash"] != digest:
            raise RuntimeError("Startup job provenance mismatch")
        if row["status"] == loop.INFRA_RETRYABLE:
            base = STATE / "jobs" / job
            state.prepare_retry(job, 6)
            loop.archive_failed_analysis(base, row["attempts"])
            for name in ("review", "layout"):
                path = base / name
                if path.exists():
                    loop.archive_agent_worktree(ROOT, path,
                        base / "attempts" / f"attempt-{row['attempts']:02d}" / "worktrees" / name)
                    loop.remove_registered_worktree(ROOT, path)
            state.retry(job, 6)
            row = state.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
        if row["status"] not in {"queued", "candidate_committed"}:
            print(json.dumps({"job": job, "status": row["status"], "detail": row["detail"]}), flush=True)
            return 0 if row["status"] in {"published", "converged", "duplicate"} else 2
        args = SimpleNamespace(repo=ROOT, state_dir=STATE, rulebook=Path("D:/codex/LayoutRule"),
            reference_library=LIBRARY, kicad_cli=CLI, kicad_python=PYTHON,
            codex=os.environ["REMEDIATION_CODEX"], agent_timeout=1800,
            max_generations=4, max_review_rounds=3, max_attempts=6, push=True)
        try:
            loop.process_job(args, state, job)
        except loop.ReferenceBlocker as exc:
            state.status(job, "blocked", str(exc))
        except (loop.InfrastructureError, subprocess.TimeoutExpired, OSError) as exc:
            state.status(job, loop.INFRA_RETRYABLE, str(exc))
        except Exception as exc:
            state.status(job, "controller_error", str(exc))
            raise
        row = state.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
        print(json.dumps({"job": job, "status": row["status"], "detail": row["detail"],
                          "output_commit": row["output_commit"]}), flush=True)
        return 0 if row["status"] in {"published", "converged", "duplicate"} else 2

if __name__ == "__main__":
    sys.exit(main())
