# SPDX-License-Identifier: Apache-2.0
"""OpenTelemetry GenAI span collector, trajectory auditor & pass^k promotion gate."""
from __future__ import annotations
import hashlib, re, time
from typing import Any

_SEC = re.compile(r"(sk-[A-Za-z0-9_-]{12,}|" + "gh" + r"p_[A-Za-z0-9]{16,}|Bearer\s+[A-Za-z0-9._\-]{12,})", re.I)

def _scrub(v: Any) -> Any:
    if isinstance(v, str): return _SEC.sub("[REDACTED]", v)
    if isinstance(v, dict): return {k: _scrub(x) for k, x in v.items()}
    if isinstance(v, list): return [_scrub(x) for x in v]
    return v

class SpanProofEngine:
    def __init__(self) -> None:
        self._traces: dict[str, list[dict[str, Any]]] = {}
        self._prev = "sha256:" + ("0" * 64)

    def ingest(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        tid, spans = str(payload.get("trace_id") or "").strip(), payload.get("spans")
        if not tid or not isinstance(spans, list): return 400, {"error": "invalid_trace", "detail": "trace_id and spans required"}
        opt_in = bool(payload.get("capture_content_opt_in", False))
        cleaned = []
        for sp in spans:
            if not isinstance(sp, dict): continue
            item = dict(sp)
            if not opt_in:
                for k in ("prompt", "completion", "messages"): item.pop(k, None)
            cleaned.append(_scrub(item))
        self._traces.setdefault(tid, []).extend(cleaned)
        return 200, {"ok": True, "trace_id": tid, "captureMessageContent": opt_in, "ingestedSpans": len(cleaned), "totalSpans": len(self._traces[tid])}

    def get_trace(self, tid: str) -> tuple[int, dict[str, Any]]:
        return (200, {"trace_id": tid, "spans": self._traces[tid]}) if tid in self._traces else (404, {"error": "trace_not_found", "detail": tid})

    def audit_trajectory(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        steps = payload.get("steps")
        if not isinstance(steps, list): return 400, {"error": "steps_required", "detail": "steps list required"}
        names = [str(s.get("name") if isinstance(s, dict) else s) for s in steps]
        issues = [f"forbidden_tool_called:{f}" for f in set(str(x) for x in (payload.get("forbidden_tools") or [])) if f in names]
        ms = int(payload.get("max_steps") or 20)
        if len(names) > ms: issues.append(f"step_budget_exceeded:{len(names)}>{ms}")
        for pair in (payload.get("required_order") or []):
            if isinstance(pair, list) and len(pair) == 2 and str(pair[1]) in names:
                a, b = str(pair[0]), str(pair[1])
                if a not in names or names.index(a) > names.index(b): issues.append(f"order_violation:{a}_before_{b}")
        return 200, {"passed": not issues, "stepCount": len(names), "issues": issues}

    def gate_passk(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        trials = payload.get("trials")
        if isinstance(trials, list) and trials:
            passed, total = sum(1 for t in trials if bool(t)), len(trials); rate = passed / total
        else:
            rate, passed, total = float(payload.get("pass_rate", 0.0)), int(payload.get("passed", 0)), int(payload.get("total", 0))
        k = max(1, int(payload.get("k") or 4)); thr = float(payload.get("threshold") or 0.90)
        pk = round(rate ** k, 6); promote = pk >= thr
        rcpt = {"receipt_version": "0.2.2", "decision": "promote" if promote else "block", "passRate": round(rate, 6), "k": k, "passHatK": pk, "threshold": thr, "timestamp_unix_ms": int(time.time() * 1000), "prev_receipt_digest": self._prev}
        rcpt["receipt_digest"] = "sha256:" + hashlib.sha256(repr(sorted(rcpt.items())).encode()).hexdigest()
        self._prev = rcpt["receipt_digest"]
        return 200, {"promote": promote, "passed": passed, "total": total, "k": k, "passRate": round(rate, 6), "passHatK": pk, "threshold": thr, "receipt": rcpt}
