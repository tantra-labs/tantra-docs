# Operations & Deployment Guide

This section is for operators running `tantra serve`, the `tantra-ui-web` Next.js BFF studio, and the Tantra trading/research stack in production, staging, or headless workstation environments.

> **Verify current regulatory circulars.** Any operational limit tied to SEBI retail algorithmic trading circulars or broker exchange notices (static IP, algo ID tagging, orders-per-second limits, audit retention duration) must be verified against current official circulars before enabling live execution.

## Deployment Topologies

Tantra supports five deployment modes (see root [Deployment Architecture](https://github.com/tantra-labs/tantra-labs/blob/main/docs/plans/0022-future-deployment-architecture.md)):

| Mode | Services | State Medium | Primary Use Case |
|---|---|---|---|
| **Workstation** | `tantra serve`, optional `tantra-ui-web`, local LLM | Local `--data-dir`, `data/{profiles,portfolios,journals}`, `~/.tantra` | Single-operator research & paper trading |
| **Single-Node Compose** | `runtime` (`tantra serve`), `web` (`tantra-ui-web` standalone + BFF), `library-mcp`, `llm`, `docs` | Persistent volumes (`/data`, `/state`), SQLite/Postgres (`TANTRA_DATABASE_URL`) | Dedicated server or staging box |
| **Multi-Node / Kubernetes** | Stateless API & BFF replicas behind Ingress, Postgres, Object Storage, Singleton Broker-Session Gateway | Postgres + Object Storage + leased session gateway | Multi-tenant or HA deployments |
| **Exchange-Proximate Node** | Dedicated execution + risk + feed process on local NVMe | Local WAL + risk snapshot with async replication | Latency-sensitive live execution |
| **Offline Browser / WASM** | Static UI + `tantra-ui-api-wasm` | IndexedDB / OPFS | Client-side indicator & paper studio |

### Phased Rollout Alignment (Plan `0022`)

- **D0 (Workstation hardening)** — Fail-closed non-loopback binds (`StartupError::UnauthenticatedNonLoopback`), explicit CORS origins, canonical `TANTRA_*` environment names, and explicit state directory flags.
- **D1 (Build & package)** — `tantra-ui-web` builds with `output: "standalone"` (`Dockerfile` + `/api/health`) and resolves `TANTRA_RUNTIME_URL` / `TANTRA_RUNTIME_WS_URL` at request time (zero build-time URL baking) so one image promotes cleanly across dev, staging, and production.
- **D2–D5 (Durable state, observability, live broker gateway & edge)** — Durable ledger/risk snapshots (`--profiles-dir`, `--portfolios-dir`, `--journals-dir`, `TANTRA_DATABASE_URL`), `/ready` + Prometheus `/metrics` + OTLP (`tantra-runtime` gap `0022`), singleton broker-session lease + egress self-check, and object-store lakehouse compaction.

## Operator Runbooks

1. **[Service Installation & Upgrades](installation-service.md)** — `systemd` unit, non-root execution, runtime + `tantra-ui-web` standalone Docker/Compose layout, graceful shutdown (`SIGINT`/`SIGTERM`), and rollback.
2. **[Configuration Reference](configuration.md)** — `tantra serve` CLI flags, `tantra-ui-web` server-only env vars, `TANTRA_*` environment variables, and directory layout.
3. **[Security, Auth & TLS Proxy](security-auth.md)** — Fail-closed non-loopback bind rules, `--tokens-file` (TOML scopes), JWT validation, `--cors-origin`, BFF `TANTRA_REQUIRE_AUTH` & CSP/security headers, reverse-proxy WebSocket upgrades, and secret permissions.
4. **[Persistence, Backups & Audit WAL](persistence-backup.md)** — `TANTRA_DATABASE_URL` (SQLite/Postgres), profiles/portfolios/journals, hash-chained fsynced execution audit WAL, and restore procedures.
5. **[Observability & Readiness](observability.md)** — `/api/v2/health`, `/api/v2/capabilities`, `tantra-ui-web` `/api/health`, proxy `X-Request-Id`/`Retry-After` propagation, SSE `resume_from_seq`, `TANTRA_LOG_LEVEL`, and planned `/ready` / Prometheus `/metrics` / OTLP roadmap.
6. **[SEBI & Broker Compliance Checklist](sebi-compliance.md)** — Static egress IP binding, Algo ID registration, OPS/OTR pacing, single-session discipline, and audit retention verification.

## Related Pages

- [Getting Started → Installation](../getting-started/installation.md)
- [REST Read API & `tantra serve`](../api/rest.md)
- [REST API Workflows](../user-guide/rest-api.md)
- [Adapter Configuration](../india/adapter_configuration.md)
