# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations
from typing import Any
from spanproof.core import SpanProofEngine
from spanproof.http_base import make_handler, problem_json

TOOLS = [
    {"name": "spanproof_ingest", "description": "Ingest OTel GenAI spans (content redacted by default).", "inputSchema": {"type": "object", "required": ["trace_id", "spans"]}},
    {"name": "spanproof_audit_trajectory", "description": "Audit tool ordering and step limits.", "inputSchema": {"type": "object", "required": ["steps"]}},
    {"name": "spanproof_gate_passk", "description": "Compute pass^k CI promotion gate.", "inputSchema": {"type": "object"}},
]

def create_handler():
    eng = SpanProofEngine()
    def call_tool(name: str, args: dict[str, Any]):
        m = {"spanproof_ingest": eng.ingest, "spanproof_audit_trajectory": eng.audit_trajectory, "spanproof_gate_passk": eng.gate_passk}
        return m[name](args) if name in m else (404, {"error": "unknown_tool", "detail": name})
    def route(method: str, path: str, body: dict[str, Any], tid: str):
        if method == "POST" and path == "/v1/traces/ingest":
            st, d = eng.ingest(body)
            return (st, problem_json(st, d["error"], "Bad Request", d["detail"], path, tid), True) if st >= 400 else (st, d, False)
        if method == "GET" and path.startswith("/v1/traces/"):
            st, d = eng.get_trace(path[len("/v1/traces/"):])
            return (st, problem_json(st, d["error"], "Not Found", d["detail"], path, tid), True) if st >= 400 else (st, d, False)
        if method == "POST" and path == "/v1/evals/trajectory":
            st, d = eng.audit_trajectory(body)
            return (st, problem_json(st, d["error"], "Bad Request", d["detail"], path, tid), True) if st >= 400 else (st, d, False)
        if method == "POST" and path == "/v1/evals/passk":
            return (*eng.gate_passk(body), False)
        return None
    return make_handler(TOOLS, call_tool, route)
