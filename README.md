![spanproof banner](assets/banner.svg)

# spanproof

OpenTelemetry GenAI span collector, deterministic trajectory auditor, and pass^k CI promotion gate with MCP 2026-07-28.

- **License**: Apache-2.0 (Python standard library only, zero runtime dependencies)
- **Standalone Default Port**: `:8803`
- **Contracts**: Draft 2020-12 `v0.2.2` (`schemas/contracts/contracts.lock.json`)
- **Protocols**: HTTP/1.1, RFC 9457 `application/problem+json`, Stateless MCP `2026-07-28`

## Quickstart (Standalone)
```bash
python3 -m spanproof.cli serve --host 127.0.0.1 --port 8803
curl -fsS http://127.0.0.1:8803/health
curl -fsS http://127.0.0.1:8803/.well-known/sysruna-service.json
```

## EreOn MSA Integration
Configure `SPANPROOF_URL=http://labs-spanproof:8803` and `EREON_LABS_REGISTRY=1` on `Sysruna/ereon`.

## Verification
```bash
python3 tools/verify_contracts.py
python3 tools/verify_license_zones.py
python3 -m unittest discover -s tests -v
```

- Portal: https://www.sysruna.com/oss/spanproof
