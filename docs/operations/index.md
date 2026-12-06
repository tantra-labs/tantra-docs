# Operations & Deployment Guide

This section is for operators running `tantra serve` and the Tantra trading/research stack in production, staging, or headless workstation environments.

> **Verify current regulatory circulars.** Any operational limit tied to SEBI retail algorithmic trading circulars or broker exchange notices (static IP, algo ID tagging, orders-per-second limits, audit retention duration) must be verified against current official circulars before enabling live execution.

## Deployment Topologies

Tantra supports five deployment modes (see root [Deployment Architecture](https://github.com/tantra-labs/tantra-labs/blob/main/docs/plans/0022-future-deployment-architecture.md)):

| Mode | Services | State Medium | Primary Use Case |
|---|---|---|---|
| **Workstation** | `tantra serve`, optional `tantra-ui-web`, local LLM | Local `--data-dir`, `data/{profiles,portfolios,journals}`, `~/.tantra` | Single-operator research & paper trading |
| **Single-Node Compose** | `runtime` (`tantra serve`), `web`, `library-mcp`, `llm`, `docs` | Persistent volumes (`/data`, `/state`), SQLite/Postgres (`TANTRA_DATABASE_URL`) | Dedicated server or staging box |
| **Multi-Node / Kubernetes** | Stateless API replicas behind Ingress, Postgres, Object Storage, Singleton Broker-Session Gateway | Postgres + Object Storage + leased session gateway | Multi-tenant or HA deployments |
| **Exchange-Proximate Node** | Dedicated execution + risk + feed process on local NVMe | Local WAL + risk snapshot with async replication | Latency-sensitive live execution |
| **Offline Browser / WASM** | Static UI + `tantra-ui-api-wasm` | IndexedDB / OPFS | Client-side indicator & paper studio |

## Operator Runbooks

1. **[Service Installation & Upgrades](installation-service.md)** — `systemd` unit, non-root execution, Docker/Compose layout, graceful shutdown (`SIGINT`/`SIGTERM`), and rollback.
2. **[Configuration Reference](configuration.md)** — `tantra serve` CLI flags, `TANTRA_*` environment variables, and directory layout.
3. **[Security, Auth & TLS Proxy](security-auth.md)** — Fail-closed non-loopback bind rules, `--tokens-file` (TOML scopes), JWT validation, `--cors-origin`, reverse-proxy WebSocket upgrades, and secret permissions.
4. **[Persistence, Backups & Audit WAL](persistence-backup.md)** — `TANTRA_DATABASE_URL` (SQLite/Postgres), profiles/portfolios/journals, hash-chained fsynced execution audit WAL, and restore procedures.
5. **[Observability & Readiness](observability.md)** — `/api/v2/health`, `/api/v2/capabilities`, SSE `resume_from_seq`, `TANTRA_LOG_LEVEL`, and planned `/ready` / Prometheus `/metrics` / OTLP roadmap.
6. **[SEBI & Broker Compliance Checklist](sebi-compliance.md)** — Static egress IP binding, Algo ID registration, OPS/OTR pacing, single-session discipline, and 5-year audit retention.

## Related Pages

- [Getting Started → Installation](../getting-started/installation.md)
- [REST Read API & `tantra serve`](../api/rest.md)
- [REST API Workflows](../user-guide/rest-api.md)
- [Adapter Configuration](../india/adapter_configuration.md)
