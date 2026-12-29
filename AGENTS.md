# AGENTS.md — Sysruna/spanproof

Technical guide for AI agents integrating or modifying `spanproof` (`v0.2.2`, Apache-2.0, `layer: governance`).

## Discovery Endpoints
- `GET /health`, `GET /ready`
- `GET /.well-known/sysruna-service.json`
- `GET /.well-known/oauth-protected-resource`
- `GET /llms.txt`
- `POST /mcp` (Stateless MCP `2026-07-28`; tools: `spanproof_ingest`, `spanproof_audit_trajectory`, `spanproof_gate_passk`)

## Invariants
- Standalone-first with zero external database or third-party runtime dependencies.
- Never modify `schemas/contracts/*` or `contracts.lock.json` (`0.2.2`).
- Keep Apache-2.0 core free of Category-X licenses (`python3 tools/verify_license_zones.py`).
- All commits require DCO `Signed-off-by:` (`git commit -s`).

## Local Verification
```bash
python3 tools/verify_contracts.py
python3 tools/verify_license_zones.py
python3 -m unittest discover -s tests -v
```
