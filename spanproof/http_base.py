# SPDX-License-Identifier: Apache-2.0
"""Standalone HTTP/1.1 + Stateless MCP 2026-07-28 server for spanproof."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

from spanproof import __version__

ROOT = Path(__file__).resolve().parent.parent


def problem_json(status: int, code: str, title: str, detail: str, instance: str, trace_id: str, retryable: bool = False) -> dict[str, Any]:
    return {
        "type": f"urn:x-sysruna:problem:spanproof/{code}",
        "title": title,
        "status": status,
        "detail": detail,
        "instance": instance,
        "retryable": retryable,
        "trace_id": trace_id,
    }


def _check_bearer(headers: Any, env_key: str) -> bool:
    expected = os.environ.get(env_key, "").strip()
    if not expected:
        return True
    auth = (headers.get("Authorization") or "").strip()
    if not auth.startswith("Bearer "):
        return False
    token = auth[7:].strip()
    return hmac.compare_digest(token.encode("utf-8"), expected.encode("utf-8"))


def make_handler(
    tools: list[dict[str, Any]],
    call_tool: Callable[[str, dict[str, Any]], tuple[int, dict[str, Any]]],
    route_handler: Callable[[str, str, dict[str, Any], str], tuple[int, dict[str, Any], bool] | None],
) -> type[BaseHTTPRequestHandler]:
    env_key = "SPANPROOF_API_TOKEN"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _send(self, status: int, body: bytes, ctype: str, trace_id: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Request-Id", trace_id)
            self.send_header("X-AI-Generated", "true")
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, status: int, payload: dict[str, Any], trace_id: str, problem: bool = False) -> None:
            ctype = "application/problem+json; charset=utf-8" if problem else "application/json; charset=utf-8"
            self._send(status, json.dumps(payload).encode("utf-8"), ctype, trace_id)

        def _dispatch(self, method: str) -> None:
            trace_id = (self.headers.get("X-Request-Id") or f"req_{uuid.uuid4().hex[:12]}").strip()
            path = urlparse(self.path).path.rstrip("/") or "/"

            if method == "GET" and path in ("/health", "/healthz"):
                self._send_json(200, {"ok": True, "service": "spanproof", "version": __version__, "contracts_version": "0.2.2"}, trace_id)
                return
            if method == "GET" and path in ("/ready", "/readyz"):
                self._send_json(200, {"ok": True, "ready": True, "service": "spanproof", "version": __version__}, trace_id)
                return
            if method == "GET" and path == "/.well-known/sysruna-service.json":
                manifest = json.loads((ROOT / "manifest" / "sysruna-service.json").read_text(encoding="utf-8"))
                self._send_json(200, manifest, trace_id)
                return
            if method == "GET" and path == "/.well-known/oauth-protected-resource":
                proto = (self.headers.get("X-Forwarded-Proto") or "http").split(",", 1)[0].strip()
                host = (self.headers.get("Host") or "localhost").strip()
                self._send_json(200, {
                    "resource": f"{proto}://{host}",
                    "bearer_methods_supported": ["header"],
                    "mcp_protocol_version": "2026-07-28",
                    "resource_documentation": "https://github.com/Sysruna/spanproof",
                }, trace_id)
                return
            if method == "GET" and path == "/llms.txt":
                data = (ROOT / "llms.txt").read_bytes()
                self._send(200, data, "text/plain; charset=utf-8", trace_id)
                return

            if not _check_bearer(self.headers, env_key):
                self._send_json(401, problem_json(401, "unauthorized", "Unauthorized", "Valid Bearer token required", path, trace_id), trace_id, problem=True)
                return

            body: dict[str, Any] = {}
            if method in ("POST", "PUT", "PATCH"):
                length = int(self.headers.get("Content-Length") or 0)
                if length > 1_048_576:
                    self._send_json(413, problem_json(413, "payload_too_large", "Payload Too Large", "Body exceeds 1 MiB limit", path, trace_id), trace_id, problem=True)
                    return
                if length > 0:
                    try:
                        parsed = json.loads(self.rfile.read(length).decode("utf-8"))
                        body = parsed if isinstance(parsed, dict) else {}
                    except (UnicodeDecodeError, json.JSONDecodeError):
                        self._send_json(400, problem_json(400, "invalid_json", "Bad Request", "Malformed JSON body", path, trace_id), trace_id, problem=True)
                        return

            if method == "POST" and path == "/mcp":
                rpc_id = body.get("id")
                rpc_method = str(body.get("method") or "")
                params = body.get("params") if isinstance(body.get("params"), dict) else {}
                if rpc_method in ("initialize", "server/discover"):
                    self._send_json(200, {
                        "jsonrpc": "2.0", "id": rpc_id,
                        "result": {
                            "protocolVersion": "2026-07-28",
                            "serverInfo": {"name": "spanproof", "version": __version__},
                            "capabilities": {"tools": {}},
                        },
                    }, trace_id)
                    return
                if rpc_method == "tools/list":
                    self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "result": {"tools": tools}}, trace_id)
                    return
                if rpc_method == "tools/call":
                    tname = str(params.get("name") or "")
                    targs = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
                    st, res = call_tool(tname, targs)
                    is_err = st >= 400
                    self._send_json(200, {
                        "jsonrpc": "2.0", "id": rpc_id,
                        "result": {
                            "isError": is_err,
                            "content": [{"type": "text", "text": json.dumps(res)}],
                            "structuredContent": res,
                        },
                    }, trace_id)
                    return
                self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32601, "message": f"Unknown method: {rpc_method}"}}, trace_id)
                return

            routed = route_handler(method, path, body, trace_id)
            if routed is not None:
                st, payload, is_prob = routed
                self._send_json(st, payload, trace_id, problem=is_prob)
                return

            self._send_json(404, problem_json(404, "not_found", "Not Found", f"Unknown route {method} {path}", path, trace_id), trace_id, problem=True)

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        def do_DELETE(self) -> None:
            self._dispatch("DELETE")

    return Handler


def sha256_digest(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def run_server(host: str, port: int, handler: type[BaseHTTPRequestHandler]) -> None:
    srv = ThreadingHTTPServer((host, port), handler)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
