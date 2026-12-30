# Changelog

All notable changes to **`Sysruna/spanproof`** are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning.

## [0.2.2] - 2026-12-30
### Added
- Trace ingestion, trajectory audit & pass@k gating
- Redaction-safe secret regex checks & RFC 9457 error contracts
- Standalone container (:8803) with MCP 2026-07-28 interface
- Byte-pinned `v0.2.2` shared contracts (`schemas/contracts/contracts.lock.json`) and CI conformance checks.
- Machine-readable AI discovery files (`AGENTS.md`, `llms.txt`, `llms-full.txt`, `CITATION.cff`, and `README.ko.md`).
- Automated supply-chain hardening (`.github/dependabot.yml` and pinned OpenSSF Scorecard workflow).
