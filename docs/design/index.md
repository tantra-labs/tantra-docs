# Design ADRs & System Topology

Root [`docs/design/`](https://github.com/tantra-labs/tantra-labs/tree/main/docs/design) is the single owner for cross-repository Architecture Decision Records (ADRs). The self-contained platform ADRs are synced verbatim into this site via `scripts/sync_design_docs.py` (enforced by CI `--check`).

## Synced Platform ADRs

| Document | Scope | Summary |
|---|---|---|
| [System Design & Bounded Contexts](architecture.md) | `L0`–`L6` | Canonical 15-repo DDD topology, Zero-Floats, Zero-I/O purity, and hexagonal ports |
| [ADR 0005 — Agent Orchestration over ACP](0005-agent-orchestration-over-acp.md) | `tantra-agent`, `tantra-runtime` | Agent Client Protocol (ACP) session lifecycle, tool permissions, and MCP separation |
| [ADR 0006 — Runtime API Surface (`/api/v2`)](0006-runtime-api-surface.md) | `tantra-runtime`, `tantra-core` | Single `/api/v2` prefix, `ResponseEnvelope`, canonical `openapi.v2.json` generation, WS stream |
| [ADR 0008 — Shared In-Process Risk Gate](0008-shared-in-process-risk-gate.md) | `tantra-risk`, `tantra-exec`, `tantra-ffi` | Non-bypassable SEBI pre-trade gate across live, backtest, and Python FFI boundaries |

## Related Architecture Pages

- [Architectural Layers & Bounded Context Topology](../architecture/architecture_layers.md)
- [Crate Hierarchy](../architecture/crate_hierarchy.md)
- [Dependency Rules](../contributing/dependency_rules.md)
- [Platform Conformance Matrix](../conformance_matrix.md)
