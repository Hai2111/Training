import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("pcb_loop", Path(__file__).with_name("pcb_loop.py"))
loop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loop)


class ControllerTests(unittest.TestCase):
    def test_duplicate_delivery_and_content(self):
        with tempfile.TemporaryDirectory() as directory:
            state = loop.State(directory)
            job, status = state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)
            self.assertEqual(status, "queued")
            self.assertEqual(state.enqueue("a" * 40, "board.kicad_pcb", "hash", 0)[0], job)
            state.status(job, "published", output_commit="b" * 40)
            self.assertEqual(state.enqueue("c" * 40, "board.kicad_pcb", "hash", 0)[1], "duplicate")
            state.db.close()

    def test_missing_reference_blocks(self):
        self.assertFalse(loop.reference_gate({"reference_ready": True}, ".")[0])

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
