import unittest
from chatgpt_review_bridge import request_identity, validate_decision

class ChatGPTReviewBridgeTests(unittest.TestCase):
    def setUp(self):
        self.request = request_identity("job", "preflight", 0, "a"*64, "b"*40,
                        {".kicad_pcb": "a"*64}, {"self-check": {"status":"needs_work"}}, False)
        self.decision = {k: self.request[k] for k in ("request_id","job","phase","round","subject_sha256")}
        self.decision.update(reviewer="ChatGPT", verdict="FAIL", reason="native evidence missing",
                             next_task="measure original and upgraded VCAP return", evidence_commit="c"*40)

    def test_exact_fail_with_task(self):
        self.assertEqual(validate_decision(self.decision, self.request, "c"*40)["verdict"], "FAIL")

    def test_stale_and_wrong_commit(self):
        for key in ("request_id","job","phase","round","subject_sha256","evidence_commit"):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    validate_decision(dict(self.decision, **{key:"wrong"}), self.request, "c"*40)

    def test_no_override(self):
        with self.assertRaises(ValueError):
            validate_decision(dict(self.decision, verdict="PASS"), self.request, "c"*40)

    def test_fail_requires_task(self):
        with self.assertRaises(ValueError):
            validate_decision(dict(self.decision, next_task=""), self.request, "c"*40)

    def test_new_evidence_new_identity(self):
        changed = request_identity("job", "preflight", 0, "a"*64, "b"*40,
                        {".kicad_pcb": "a"*64}, {"self-check": {"status":"new_measurement"}}, False)
        self.assertNotEqual(changed["request_id"], self.request["request_id"])

if __name__ == "__main__":
    unittest.main()
