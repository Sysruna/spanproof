import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
from spanproof.core import SpanProofEngine

class SpanProofTests(unittest.TestCase):
    def test_redaction_and_scrub(self):
        e = SpanProofEngine()
        _, d = e.ingest({"trace_id": "t1", "spans": [{"name": "llm", "prompt": "p", "note": "sk-1234567890abcdef"}]})
        self.assertFalse(d["captureMessageContent"])
        sp = e.get_trace("t1")[1]["spans"][0]
        self.assertNotIn("prompt", sp); self.assertIn("[REDACTED]", sp["note"])
    def test_order_violation(self):
        _, d = SpanProofEngine().audit_trajectory({"steps": ["kaged.exec"], "required_order": [["gorigate.guardian", "kaged.exec"]]})
        self.assertFalse(d["passed"])
    def test_passk_gate(self):
        e = SpanProofEngine()
        self.assertTrue(e.gate_passk({"trials": [True] * 10, "k": 4, "threshold": 0.90})[1]["promote"])
        self.assertFalse(e.gate_passk({"trials": [True, True, True, False], "k": 4, "threshold": 0.90})[1]["promote"])
