# Observability, Health Checks & Streaming Diagnostics

This guide covers liveness/capability endpoints, structured logging, SSE stream resume semantics, and the planned Prometheus/OpenTelemetry observability roadmap.

## 1. Health & Capability Probes

The following endpoints are public (exempt from `--tokens-file` bearer auth) and safe for load-balancer or `systemd` health checks:

```bash
# Liveness / HTTP responsiveness
curl -fsS http://127.0.0.1:8000/api/v2/health
# -> {"api_version":"v2","schema_version":3,"data":{"status":"ok"},...}

# Feature, crate, adapter, and endpoint capability manifest
curl -fsS http://127.0.0.1:8000/api/v2/capabilities

# Machine-readable OpenAPI 3.1 contract
curl -fsS http://127.0.0.1:8000/api/v2/openapi.json
```

> **Readiness vs Liveness Note.** Today `/api/v2/health` reports process HTTP availability (`status: ok`). Full dependency-aware `/ready` (checking market-feed staleness, broker session validity, risk-gate halt state, and database connectivity) and dedicated Prometheus `/metrics` exposure are tracked under root deployment plan `0022` (Phase D3) and `tantra-runtime` gap `0022`.

## 2. Structured Logging

Control log verbosity via `TANTRA_LOG_LEVEL` (standard `tracing` directives):

```bash
export TANTRA_LOG_LEVEL="info,tantra_runtime_api_rest=debug,tantra_exec=info"
```

When running under `systemd`, logs stream to `journald`:

```bash
journalctl -u tantra-serve --since "15 minutes ago" --no-pager
```

Startup logs explicitly print:

- Resolved listen address (`listening on http://<addr>`)
- Loaded market data directory and instrument count
- Active auth mode (`tokens_file` / JWT / unauthenticated loopback warning)

## 3. Resumable Event Streams (SSE & WebSockets)

- **Backtest SSE (`/api/v2/backtests/{id}/events`)**: Backed by the run's line-indexed `events.ndjson`. On reconnect, pass `?resume_from_seq=<N>` so clients resume without gaps or duplicate events.
- **Unified WebSocket (`/api/v2/stream`)**: Emits `{"type": "lagged", ...}` frames if a slow consumer falls behind the bounded broadcast channel (`BackpressurePolicy`). Clients should also issue periodic `{"op": "ping"}` heartbeats and handle `{"type": "pong"}`.

## 4. Planned Telemetry Expansion (Plan `0022` D3)

- **Prometheus `/metrics`**: Actor queue depths, order-to-risk latency histograms (sub-15 µs gate target), OMS fill latency, and feed tick age.
- **OpenTelemetry (`OTEL_*`)**: Distributed `traceparent` propagation from BFF proxy → Axum REST/WS → Execution Router → Audit WAL.
