<p align="center">
  <img src="./assets/banner.svg" alt="spanproof — Agent Trace Evaluation, Citation Proof & Pass@k Gate" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Sysruna/spanproof/actions/workflows/ci.yml"><img src="https://github.com/Sysruna/spanproof/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/Sysruna/spanproof/releases/tag/v0.2.2"><img src="https://img.shields.io/badge/Release-v0.2.2-6366f1?style=flat-square" alt="Release v0.2.2" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-3b82f6?style=flat-square" alt="Apache-2.0" /></a>
  <a href="./llms.txt"><img src="https://img.shields.io/badge/AI%20Index-llms.txt-22d3ee?style=flat-square" alt="llms.txt" /></a>
  <a href="https://www.sysruna.com/oss/spanproof"><img src="https://img.shields.io/badge/Portal-sysruna.com%2Foss%2Fspanproof-0ea5e9?style=flat-square" alt="Portal" /></a>
</p>

# spanproof — Agent Trace Evaluation, Citation Proof & Pass@k Gate

> Zero-dependency Python microservice for ingesting agent execution spans, auditing tool trajectories, checking secret leakage, and enforcing pass@k regression gates.

## Architecture & Open-Standards Design

`spanproof` turns raw agent execution logs into deterministic, auditable quality gates before any model, prompt, or tool update ships to production.

- **OTel GenAI / OCSF aligned**: Models trajectories as typed execution spans with explicit provenance, citation checks, and redaction-safe secret scanning.
- **Pass@k regression gating**: Computes deterministic release-gate verdicts rather than relying on ungrounded prose summaries.
- **Zero external runtime dependencies**: Pure Python 3.12 stdlib; runs standalone (`read_only: true`, `cap_drop: ALL`, `96 MB` limit) or paired with [`Sysruna/gorigate`](https://github.com/Sysruna/gorigate) and [`Sysruna/ereon`](https://github.com/Sysruna/ereon).

## Quickstart (Standalone)

```bash
# Python CLI
python3 -m spanproof.cli serve --host 127.0.0.1 --port 8803

# Docker
docker build -t sysruna-spanproof .
docker run --rm -p 127.0.0.1:8803:8803 --read-only --cap-drop ALL sysruna-spanproof
```

## Endpoints

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/health` / `/ready` | Liveness and readiness probes |
| `GET` | `/.well-known/sysruna-service.json` | Service manifest & MCP tool index |
| `GET` | `/.well-known/oauth-protected-resource` | OAuth 2.1 protected resource metadata |
| `GET` | `/llms.txt` | Agent-readable guide |
| `POST` | `/mcp` | Stateless MCP `2026-07-28` JSON-RPC endpoint |

## Stateless MCP `2026-07-28` Usage

```bash
curl -fsS -X POST http://127.0.0.1:8803/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

curl -fsS -X POST http://127.0.0.1:8803/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"spanproof_gate_passk","arguments":{"results":[true,true,true],"threshold":0.8}}}'
```

Exposed tools: `spanproof_ingest`, `spanproof_audit_trajectory`, `spanproof_gate_passk`.

## Integration with `Sysruna/ereon`

```bash
export SPANPROOF_URL=http://127.0.0.1:8803
```

Optional environment variables: `SPANPROOF_HOST` (default `127.0.0.1`), `SPANPROOF_PORT` (default `8803`), `SPANPROOF_API_TOKEN` (optional Bearer auth).

## Verification

```bash
python3 tools/verify_contracts.py
python3 tools/verify_license_zones.py
python3 -m unittest discover -s tests -v
```

<!-- sysruna-ecosystem-v022 -->
## Sysruna Agent-Native Control Plane (26 Modular Repositories)

Every module in the **[Sysruna](https://github.com/Sysruna)** ecosystem is **100% standalone**, vendor-neutral, licensed under **Apache-2.0**, and shares **byte-pinned `v0.2.2` Draft 2020-12 JSON Schema contracts**, **RFC 9457 Problem Details**, and **stateless MCP `2026-07-28`**. Compose any subset independently or orchestrate all 25 downstream services behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon).

- **Identity & Secrets**: [`ufq-id`](https://github.com/Sysruna/ufq-id) · [`safedok`](https://github.com/Sysruna/safedok) · [`sigpass`](https://github.com/Sysruna/sigpass)
- **Governance, Evaluation & Discovery**: [`rolemd`](https://github.com/Sysruna/rolemd) · [`vestmd`](https://github.com/Sysruna/vestmd) · [`agentapis`](https://github.com/Sysruna/agentapis) · [`toolskim`](https://github.com/Sysruna/toolskim) · [`gorigate`](https://github.com/Sysruna/gorigate) · [`spanproof`](https://github.com/Sysruna/spanproof)
- **Memory & Routing**: [`memseal`](https://github.com/Sysruna/memseal) · [`wayve`](https://github.com/Sysruna/wayve) · [`fromfive`](https://github.com/Sysruna/fromfive)
- **Execution, Browser, Voice, KVM & Alerts**: [`kaged`](https://github.com/Sysruna/kaged) · [`leowser`](https://github.com/Sysruna/leowser) · [`clearsip`](https://github.com/Sysruna/clearsip) · [`knokup`](https://github.com/Sysruna/knokup) · [`brefin`](https://github.com/Sysruna/brefin) · [`cellvane`](https://github.com/Sysruna/cellvane) · [`siftdex`](https://github.com/Sysruna/siftdex) · [`keyhelm`](https://github.com/Sysruna/keyhelm)
- **Orchestration, Stage, Intents & Settlement**: [`ereon`](https://github.com/Sysruna/ereon) · [`syncdok`](https://github.com/Sysruna/syncdok) · [`relaypad`](https://github.com/Sysruna/relaypad) · [`vroker`](https://github.com/Sysruna/vroker) · [`mimeroom`](https://github.com/Sysruna/mimeroom) · [`podtap`](https://github.com/Sysruna/podtap)

Indexes: [Portal (`www.sysruna.com/oss`)](https://www.sysruna.com/oss) · [Org Profile](https://github.com/Sysruna) · [OSS Benchmarks](https://github.com/Sysruna/.github/blob/main/docs/OSS_BENCHMARKS.md) · [`llms.txt`](https://www.sysruna.com/llms.txt)
<!-- /sysruna-ecosystem-v022 -->
