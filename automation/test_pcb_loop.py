import importlib.util
from pathlib import Path
import tempfile
import unittest
import json
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("pcb_loop", Path(__file__).with_name("pcb_loop.py"))
loop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loop)


class ControllerTests(unittest.TestCase):
    def test_incomplete_codex_reference_report_is_retryable_after_inventory_check(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.start_attempt(job, 3)
            detail = ('Codex reference gate remains open after bounded remediation: '
                      '{"review": [false, "Reference GLOBAL STOP: evidence does not cover rgb"], '
                      '"layout": [false, "Agent reference study incomplete"]}')
            state.status(job, "blocked", detail)
            with patch.object(loop, "verify_pinned_reference_inventory", return_value=(True, "")):
                self.assertEqual(state.prepare_retry(job, 3), 1)
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0],
                             loop.ANALYSIS_RETRYABLE)
            state.db.close()

    def test_geometry_audit_reuses_only_matching_staged_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            board = root / "board.kicad_pcb"
            output = root / "geometry.json"
            board.write_text("board", encoding="utf-8")
            evidence = {"sha256_normalized_lf": loop.sha(board),
                        "counts": {"footprints": 1, "pads": 2}}
            output.write_text(json.dumps(evidence), encoding="utf-8")
            self.assertEqual(loop.geometry_audit("missing-python", "missing-script", board, output, root), output)
            board.write_text("changed", encoding="utf-8")
            with self.assertRaises(loop.InfrastructureError):
                loop.geometry_audit("missing-python", "missing-script", board, output, root)

    def make_reference_library(self, root):
        library = Path(root) / "library"
        catalog = {"references": []}
        for index, area in enumerate(sorted(loop.REQUIRED_REFERENCE_AREAS)):
            reference_id = f"ref-{index}"
            directory = f"ref-{index}"
            base = library / directory
            (base / "cad").mkdir(parents=True)
            (base / "evidence").mkdir()
            board_rel = "cad/board.kicad_pcb"
            board = base / board_rel
            board.write_text(f"board-{index}", encoding="utf-8")
            (base / "evidence/drc.json").write_text('{"violations": []}', encoding="utf-8")
            (base / "evidence/top.png").write_bytes(b"png")
            catalog["references"].append({"id": reference_id, "revision": f"rev-{index}",
                "directory": directory, "board": board_rel, "board_sha256": loop.sha(board), "areas": [area]})
        library.mkdir(exist_ok=True)
        (library / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        return library, catalog

    def test_codex_child_environment_drops_registered_core_and_credentials(self):
        cleaned = loop.codex_agent_environment({
            "PATH": "safe-path", "CODEX_WINDOWS_REGISTERED_CORE": "1",
            "CODEX_PERMISSION_PROFILE": ":danger-full-access",
            "GITHUB_TOKEN": "do-not-copy", "OPENAI_API_KEY": "do-not-copy-too",
            "CODEX_HOME": "C:/Users/test/.codex",
        })
        self.assertEqual(cleaned["PATH"], "safe-path")
        self.assertEqual(cleaned["CODEX_HOME"], "C:/Users/test/.codex")
        self.assertNotIn("CODEX_WINDOWS_REGISTERED_CORE", cleaned)
        self.assertNotIn("CODEX_PERMISSION_PROFILE", cleaned)
        self.assertNotIn("GITHUB_TOKEN", cleaned)
        self.assertNotIn("OPENAI_API_KEY", cleaned)

    def test_duplicate_delivery_and_content(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, status = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            self.assertEqual(status, "queued")
            self.assertEqual(state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)[0], job)
            state.status(job, "published", output_commit="b" * 40)
            self.assertEqual(state.enqueue("c" * 40, "board.kicad_pcb", "hash", 0)[1], "duplicate")
            state.db.close()

    def test_blocked_hash_is_not_successfully_deduplicated(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "same-hash", 0)
            state.status(job, "blocked", "Reference preflight incomplete")
            other, status = state.enqueue("c" * 40, "board.kicad_pcb", "same-hash", 0)
            self.assertNotEqual(job, other)
            self.assertEqual(status, "queued")
            state.db.close()

    def test_infrastructure_retry_is_explicit_bounded_and_preserves_logs(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            self.assertTrue(state.start_attempt(job, 2))
            state.status(job, loop.INFRA_RETRYABLE, "sandbox provisioning missing")
            base = Path(directory) / "jobs" / job
            base.mkdir(parents=True)
            (base / "review-initial.jsonl").write_text("failed runtime evidence", encoding="utf-8")
            loop.archive_failed_analysis(base, 1)
            self.assertTrue((base / "attempts/attempt-01/review-initial.jsonl").exists())
            state.retry(job, 2)
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0], "queued")
            self.assertTrue(state.start_attempt(job, 2))
            state.status(job, loop.INFRA_RETRYABLE, "sandbox still unavailable")
            with self.assertRaises(ValueError):
                state.retry(job, 2)
            state.db.close()

    def test_interrupted_app_server_session_survives_recovery_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            session = base / "layout-app-server-session.json"
            session.write_text('{"thread_id":"durable"}', encoding="utf-8")
            (base / "layout-initial.jsonl").write_text("event evidence", encoding="utf-8")
            loop.archive_failed_analysis(base, 1, preserve_sessions=True)
            self.assertTrue(session.exists())
            self.assertTrue((base / "attempts/attempt-01/layout-initial.jsonl").exists())
            loop.archive_failed_analysis(base, 2, preserve_sessions=False)
            self.assertFalse(session.exists())
            self.assertTrue((base / "attempts/attempt-02/layout-app-server-session.json").exists())

    def test_legacy_blocked_job_retries_only_with_runtime_failure_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.status(job, "blocked", "Reference preflight incomplete")
            base = Path(directory) / "jobs" / job
            base.mkdir(parents=True)
            (base / "review-initial.json").write_text(
                '{"reason":"shell runner unavailable: registered Core launch requires an installed app"}',
                encoding="utf-8")
            state.retry(job, 3)
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0], "queued")
            state.db.close()

    def test_retry_preflight_classifies_legacy_failure_before_log_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.status(job, "blocked", "Reference preflight incomplete")
            base = Path(directory) / "jobs" / job
            base.mkdir(parents=True)
            evidence = base / "review-initial.jsonl"
            evidence.write_text("registered Core launch requires an installed app", encoding="utf-8")
            self.assertEqual(state.prepare_retry(job, 3), 0)
            loop.archive_failed_analysis(base, 0)
            state.retry(job, 3)
            self.assertTrue((base / "attempts/attempt-00/review-initial.jsonl").exists())
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0], "queued")
            state.db.close()

    def test_retry_preflight_recovers_only_proven_crlf_hash_contract_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            board_rel = "board.kicad_pcb"
            source_bytes = b"(kicad_pcb\r\n  (version 1)\r\n)\r\n"
            normalized = source_bytes.replace(b"\r\n", b"\n")
            expected_hash = __import__("hashlib").sha256(normalized).hexdigest()
            raw_hash = __import__("hashlib").sha256(source_bytes).hexdigest()
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, board_rel, expected_hash, 0)
            state.status(job, "blocked", "Reference preflight incomplete")
            base = Path(directory) / "jobs" / job
            (base / "source").mkdir(parents=True)
            (base / "source" / board_rel).write_bytes(source_bytes)
            (base / "review-initial.json").write_text(
                json.dumps({"blocker_class": "reference", "reason": f"Hash mismatch: raw {raw_hash}; pinned {expected_hash}"}),
                encoding="utf-8")
            self.assertEqual(state.prepare_retry(job, 3), 0)
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0], loop.INFRA_RETRYABLE)
            state.db.close()

    def test_reference_only_legacy_block_remains_non_retryable(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.status(job, "blocked", "Reference preflight incomplete")
            base = Path(directory) / "jobs" / job
            base.mkdir(parents=True)
            (base / "review-initial.json").write_text(
                '{"reason":"No applicable reference CAD available"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                state.retry(job, 3)
            state.db.close()

    def test_recovery_marks_interrupted_job_retryable_not_terminal(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.start_attempt(job, 3)
            state.status(job, "executing", "simulated process interruption")
            state.mark_interrupted_retryable()
            row = state.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
            self.assertEqual(row["status"], loop.INFRA_RETRYABLE)
            self.assertEqual(row["attempts"], 1)
            state.db.close()

    def test_recovery_does_not_retry_classified_controller_error(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.start_attempt(job, 3)
            state.status(job, "controller_error", "Unclassified controller failure")
            state.mark_interrupted_retryable()
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0], "controller_error")
            state.db.close()

    def test_missing_required_reference_area_is_a_reference_blocker(self):
        with tempfile.TemporaryDirectory() as directory:
            library = Path(directory) / "library"
            library.mkdir()
            (library / "catalog.json").write_text('{"references": []}', encoding="utf-8")
            with self.assertRaises(loop.ReferenceBlocker):
                loop.install_reference_library(library, Path(directory) / "agent")

    def test_infrastructure_classification_does_not_mislabel_reference_block(self):
        self.assertTrue(loop.classify_infrastructure("registered Core launch requires an installed app"))
        self.assertTrue(loop.classify_infrastructure("Codex usage limit reached"))
        self.assertFalse(loop.classify_infrastructure("Reference preflight incomplete; no applicable CAD tested"))
        self.assertFalse(loop.agent_reports_infrastructure({
            "blocker_class": "electrical", "reason": "Power-on sequence timed out in a bench test"}))
        self.assertFalse(loop.agent_reports_infrastructure({
            "blocker_class": "infrastructure", "reason": "KiCad CLI appears unavailable"}))
        self.assertTrue(loop.agent_reports_infrastructure({
            "blocker_class": "infrastructure", "reason": "KiCad CLI failed",
            "infrastructure_evidence": ["subprocess timed out after 240 seconds"]}))

    def test_default_attempt_budget_is_bounded_but_allows_recovery(self):
        self.assertEqual(loop.DEFAULT_MAX_ATTEMPTS, 8)

    def test_geometry_audit_checks_board_sha(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            board = base / "board.kicad_pcb"
            board.write_text("pcb", encoding="utf-8")
            output = base / "geometry.json"
            output.write_text('{"sha256_normalized_lf":"wrong"}', encoding="utf-8")
            with self.assertRaises(loop.InfrastructureError):
                loop.geometry_audit("python", "audit.py", board, output, base)

    def test_retry_cleanup_leaves_unregistered_runner_checkout_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            repo.mkdir()
            loop.run(["git", "init"], repo)
            loop.run(["git", "config", "user.email", "test@example.invalid"], repo)
            loop.run(["git", "config", "user.name", "test"], repo)
            (repo / "tracked.txt").write_text("root", encoding="utf-8")
            loop.run(["git", "add", "tracked.txt"], repo)
            loop.run(["git", "commit", "-m", "init"], repo)
            detached_clone = Path(directory) / "detached-clone"
            loop.run(["git", "clone", str(repo), str(detached_clone)], directory)
            (detached_clone / "tracked.txt").write_text("preserve", encoding="utf-8")
            self.assertFalse(loop.remove_registered_worktree(repo, detached_clone))
            self.assertEqual((detached_clone / "tracked.txt").read_text(encoding="utf-8"), "preserve")

    def test_reported_reference_hash_typo_is_analysis_retryable_only_if_inventory_is_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            base = Path(directory) / "jobs" / job
            library, catalog = self.make_reference_library(directory)
            for role in ("review", "layout"):
                root = base / role
                root.mkdir(parents=True)
                loop.install_reference_library(library, root)
                evidence = []
                for item in catalog["references"]:
                    prefix = Path("reviews/reference-audit") / item["directory"]
                    geometry = root / prefix / "evidence/geometry.json"
                    geometry.write_text(json.dumps({"sha256_normalized_lf": item["board_sha256"]}), encoding="utf-8")
                    evidence.append({"reference_id": item["id"], "revision": item["revision"],
                        "areas": item["areas"], "cad": (prefix / item["board"]).as_posix(),
                        "cad_sha256": "agent-typo", "drc": (prefix / "evidence/drc.json").as_posix(),
                        "image": (prefix / "evidence/top.png").as_posix(),
                        "applicability": "scoped", "limitations": "known DRC issues",
                        "comparisons": [{"feature": "measured route", "reference_measurement": "0.2 mm",
                            "training_correspondence": "matching topology", "electrical_mechanism": "escape",
                            "limitation": "different connector"}]})
                (base / f"{role}-initial.json").write_text(json.dumps({"reference_ready": True,
                    "reference_evidence": evidence}), encoding="utf-8")
            self.assertTrue(loop.verify_pinned_reference_inventory(base / "review")[0])
            state.status(job, "blocked", "Cross-examined review reference preflight failed: Reference CAD hash mismatch")
            self.assertEqual(state.prepare_retry(job, 2), 0)
            self.assertEqual(state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()[0],
                             loop.ANALYSIS_RETRYABLE)
            state.db.close()

    def test_retry_rejects_electrical_blocker(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.status(job, "blocked", "Native DRC identified actual short")
            with self.assertRaises(ValueError):
                state.retry(job, 3)
            state.db.close()

    def test_retry_resumes_publication_of_already_validated_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            state.start_attempt(job, 3)
            state.status(job, loop.INFRA_RETRYABLE, "push interrupted", "b" * 40)
            state.retry(job, 3)
            row = state.db.execute("SELECT status,output_commit FROM jobs WHERE id=?", (job,)).fetchone()
            self.assertEqual(row["status"], "candidate_committed")
            self.assertEqual(row["output_commit"], "b" * 40)
            state.db.close()

    def test_missing_reference_blocks(self):
        self.assertFalse(loop.reference_gate({"reference_ready": True}, ".")[0])

    def test_reference_gate_requires_all_pinned_native_reference_areas(self):
        with tempfile.TemporaryDirectory() as directory:
            library, catalog = self.make_reference_library(directory)
            root = Path(directory) / "agent"
            root.mkdir()
            ref_root, copied_catalog = loop.install_reference_library(library, root)
            self.assertEqual(len(copied_catalog["references"]), 3)
            evidence = []
            for item in catalog["references"]:
                evidence.append({
                    "reference_id": item["id"], "revision": item["revision"], "areas": item["areas"],
                    "cad": (Path("reviews/reference-audit") / item["directory"] / item["board"]).as_posix(),
                    "cad_sha256": item["board_sha256"],
                    "drc": (Path("reviews/reference-audit") / item["directory"] / "evidence/drc.json").as_posix(),
                    "image": (Path("reviews/reference-audit") / item["directory"] / "evidence/top.png").as_posix(),
                    "applicability": "relevant geometry inspected", "limitations": "not a clean reference",
                    "comparisons": [{"feature": "route", "reference_measurement": "pad A1 to U1.1, 0.20 mm",
                        "training_correspondence": "J1.1 to U2.1, 0.18 mm", "electrical_mechanism": "local escape",
                        "limitation": "different connector family"}]})
            review = {"reference_ready": True, "reference_evidence": evidence}
            self.assertTrue(loop.reference_gate(review, root)[0])
            review["reference_evidence"] = evidence[:-1]
            ok, reason = loop.reference_gate(review, root)
            self.assertFalse(ok)
            self.assertIn("does not cover", reason)

    def test_reference_gate_rejects_mismatched_revision_and_invalid_drc(self):
        with tempfile.TemporaryDirectory() as directory:
            library, catalog = self.make_reference_library(directory)
            root = Path(directory) / "agent"
            root.mkdir()
            loop.install_reference_library(library, root)
            evidence = []
            for item in catalog["references"]:
                prefix = Path("reviews/reference-audit") / item["directory"]
                evidence.append({"reference_id": item["id"], "revision": item["revision"],
                    "areas": item["areas"], "cad": (prefix / item["board"]).as_posix(),
                    "cad_sha256": item["board_sha256"], "drc": (prefix / "evidence/drc.json").as_posix(),
                    "image": (prefix / "evidence/top.png").as_posix(), "applicability": "scope", "limitations": "issues",
                    "comparisons": [{"feature": "route", "reference_measurement": "0.20 mm",
                        "training_correspondence": "0.18 mm", "electrical_mechanism": "local escape",
                        "limitation": "different context"}]})
            review = {"reference_ready": True, "reference_evidence": evidence}
            evidence[0]["revision"] = "untrusted-revision"
            ok, reason = loop.reference_gate(review, root)
            self.assertFalse(ok)
            self.assertIn("revision mismatch", reason)
            evidence[0]["revision"] = catalog["references"][0]["revision"]
            (root / evidence[0]["drc"]).write_text("not json", encoding="utf-8")
            ok, reason = loop.reference_gate(review, root)
            self.assertFalse(ok)
            self.assertIn("Invalid native DRC", reason)

    def test_reference_gate_requires_measured_geometry_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            library, catalog = self.make_reference_library(directory)
            root = Path(directory) / "agent"
            root.mkdir()
            loop.install_reference_library(library, root)
            evidence = []
            for item in catalog["references"]:
                prefix = Path("reviews/reference-audit") / item["directory"]
                evidence.append({"reference_id": item["id"], "revision": item["revision"],
                    "areas": item["areas"], "cad": (prefix / item["board"]).as_posix(),
                    "cad_sha256": item["board_sha256"], "drc": (prefix / "evidence/drc.json").as_posix(),
                    "image": (prefix / "evidence/top.png").as_posix(), "applicability": "scope", "limitations": "issues"})
            ok, reason = loop.reference_gate({"reference_ready": True, "reference_evidence": evidence}, root)
            self.assertFalse(ok)
            self.assertIn("geometry comparison incomplete", reason)

    def test_analysis_retry_requires_both_agents_verified_pinned_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, _ = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            base = Path(directory) / "jobs" / job
            base.mkdir(parents=True)
            library, catalog = self.make_reference_library(directory)
            for role in ("review", "layout"):
                root = base / role
                root.mkdir()
                loop.install_reference_library(library, root)
                evidence = []
                for item in catalog["references"]:
                    prefix = Path("reviews/reference-audit") / item["directory"]
                    evidence.append({"reference_id": item["id"], "revision": item["revision"], "areas": item["areas"],
                        "cad": (prefix / item["board"]).as_posix(), "cad_sha256": item["board_sha256"],
                        "drc": (prefix / "evidence/drc.json").as_posix(), "image": (prefix / "evidence/top.png").as_posix(),
                        "applicability": "scope", "limitations": "issues"})
                if role == "layout":
                    for item, entry in zip(evidence, catalog["references"]):
                        other_root = base / "review" / "reviews" / "reference-audit" / entry["directory"]
                        item["cad"] = str(other_root / entry["board"])
                        item["drc"] = str(other_root / "evidence/drc.json")
                        item["image"] = str(other_root / "evidence/top.png")
                report = {"reference_ready": False, "reference_evidence": evidence, "blocker_class": "reference"}
                (base / f"{role}-initial.json").write_text(json.dumps(report), encoding="utf-8")
            state.status(job, "blocked", "Reference geometry study incomplete")
            self.assertEqual(state.prepare_retry(job, 3), 0)
            row = state.db.execute("SELECT status FROM jobs WHERE id=?", (job,)).fetchone()
            self.assertEqual(row["status"], loop.ANALYSIS_RETRYABLE)
            state.db.close()

    def test_sha_rejects_command_input(self):
        with self.assertRaises(ValueError):
            loop.validate_sha("HEAD; echo unsafe")

    def test_board_hash_survives_windows_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            a = Path(directory) / "a.kicad_pcb"
            b = Path(directory) / "b.kicad_pcb"
            a.write_bytes(b"(pcb\n)\n")
            b.write_bytes(b"(pcb\r\n)\r\n")
            self.assertEqual(loop.sha(a), loop.sha(b))


if __name__ == "__main__":
    unittest.main()
