# Configuration Reference

`tantra serve` and `tantra-ui-web` are configured through explicit CLI flags and canonical `TANTRA_*` environment variables. Legacy non-`TANTRA_*` environment prefixes have been removed and must not be introduced in new deployments.

## 1. `tantra serve` CLI Flags

```bash
tantra serve <DATA_DIR> [OPTIONS]
```

| Flag | Default | Description |
|---|---|---|
| `<DATA_DIR>` | *(required)* | Directory holding a `catalog/` tree or flat `SYMBOL.EXCHANGE.parquet` bar files. Loaded once at startup; missing or unreadable paths fail before binding a socket. |
| `--addr <ADDR>` | `127.0.0.1:8000` | Socket address to listen on. Non-loopback binds fail closed unless auth is enabled or `--allow-insecure-bind` is set. |
| `--cors-origin <ORIGIN>` | *(none — CORS disabled)* | Repeatable browser origin allow-list (e.g. `--cors-origin https://studio.example.com`). `*` and invalid header values are rejected at startup. |
| `--profiles-dir <DIR>` | `data/profiles` | Directory storing per-user profile JSON files for `/api/v2/profile` routes. |
| `--portfolios-dir <DIR>` | `data/portfolios` | Directory storing per-user portfolio JSON files for `/api/v2/portfolio` routes. |
| `--journals-dir <DIR>` | `data/journals` | Directory storing per-run backtest/sweep journal subdirectories. |
| `--tokens-file <FILE>` | *(none)* | Path to TOML bearer-token store. Enables fail-closed auth across `/api/v2/*` and WebSockets. |
| `--allow-insecure-bind` | `false` | Explicitly overrides the fail-closed check on unauthenticated non-loopback binds (equivalent to `TANTRA_ALLOW_INSECURE_BIND=1`). |

## 2. Core Runtime & CLI Environment Variables

| Variable | Component | Purpose |
|---|---|---|
| `TANTRA_HOME` | `tantra` CLI / jobs | Root directory for CLI state (`jobs.json`, local caches). Defaults to `~/.tantra`. |
| `TANTRA_JOBS_PATH` | `tantra-runtime-api-rest` | Override path for persisted scheduled job definitions. |
| `TANTRA_DATABASE_URL` | `tantra-runtime-api-rest` | SQLx connection string (`sqlite:///path/to/tantra.db` or `postgres://...`) for dossier, portfolio, and chat session persistence. |
| `TANTRA_DATA_DIR` | `tantra-runtime-backtest` / `tantra-examples` | Default data/calendar root when not passed explicitly. |
| `TANTRA_STRATEGIES_DIR` | `tantra-examples` / `tantra-strategies` | Override directory when resolving packaged strategies outside `../tantra-strategies`. |
| `TANTRA_LOG_LEVEL` | `tantra` CLI | Tracing filter level (`error`, `warn`, `info`, `debug`, `trace`). |
| `TANTRA_ALLOW_INSECURE_BIND` | `tantra serve` | Set to `1` / `true` only for isolated test harnesses needing an unauthenticated non-loopback socket. |
| `TANTRA_ALLOW_LIVE_PYTHON_ORDERS` | `tantra-adapters` | Set to `1` to unlock live order submission from Python REST adapters (otherwise fail-closed `LiveOrdersDisabled`). |
| `TANTRA_EXAMPLES_ALLOW_LIVE_ORDERS` | `tantra-examples` | Set to `1` in `basic/04` and `basic/05` before dispatching against any non-`fake` broker adapter. |

## 3. Web Tier (`tantra-ui-web`) Environment Variables

| Variable | Scope | Purpose |
|---|---|---|
| `TANTRA_RUNTIME_URL` | Server-only (runtime) | Required in `NODE_ENV=production`. Absolute `http://` or `https://` base URL of `tantra serve`, evaluated per request by the BFF proxy (`/api/runtime/*`) and converted to `ws://`/`wss://` for `/api/chat`, `/api/acp`, and `/api/stream/research`. Defaults to `http://localhost:8000` only outside production. |
| `TANTRA_REQUIRE_AUTH` | Server-only (runtime) | Set to `1` / `true` / `yes` to fail closed locally (`401 unauthorized`) in the BFF whenever a request lacks an `Authorization` header, before contacting `tantra serve`. |
| `NEXT_PUBLIC_BASE_PATH` | Build & client | Optional URL base-path prefix (e.g. `/studio`) when hosting `tantra-ui-web` under a subpath proxy; used when fetching static WASM assets. |
| `NEXT_DIST_DIR` | Build-time only | Override Next.js build output directory (default `.next`) when running isolated builds without disturbing a running dev server. |
| `NEXT_PUBLIC_TANTRA_RUNTIME_URL` | Dev-only fallback (deprecated) | Ignored in `NODE_ENV=production` and never injected into browser production CSP. Use server-side `TANTRA_RUNTIME_URL` and the `/api/runtime/*` BFF instead. |

## 4. AI, MCP & Library Sidecar Variables

| Variable | Component | Purpose |
|---|---|---|
| `TANTRA_GGUF_PATH` | Chat / `tantra-agent` | Path to local Candle GGUF model weights (takes precedence over remote OpenAI-compatible endpoints). |
| `TANTRA_LLM_BASE_URL` | Chat / `tantra-agent` | Base URL for OpenAI-compatible inference server (e.g. `http://127.0.0.1:11434/v1`). |
| `TANTRA_LLM_MODEL` | Chat / `tantra-agent` | Model identifier sent in chat completion requests. |
| `TANTRA_LLM_API_KEY` | Chat / `tantra-agent` | Bearer key for remote OpenAI-compatible inference endpoints. |
| `TANTRA_LIBRARY_MCP_CMD` | `tantra-runtime-api-rest` | Executable for the Python quantitative library MCP child process. |
| `TANTRA_LIBRARY_MCP_ARGS` | `tantra-runtime-api-rest` | Arguments passed to `TANTRA_LIBRARY_MCP_CMD`. |
| `TANTRA_LIBRARY_LAKEHOUSE_ROOT` | Library MCP | Parquet lakehouse root exposed to quantitative research tools. |
| `TANTRA_LIBRARY_DATA_ROOT` | Library MCP | Auxiliary data directory for library tools. |
| `TANTRA_REGIME_INSTRUMENT` | Chat market context | Default benchmark instrument for market-regime summaries. |

## 5. Python Broker Adapter Environment Overrides

In `tantra-adapters`, `AdapterConfig.load(path)` reads a TOML file (`configs/<broker>.toml`) and overlays environment variables using the pattern:

```text
TANTRA_<BROKER>_<FIELD>
TANTRA_<BROKER>_<FIELD>_FILE   (takes precedence; reads secret from file)
```

Supported `<FIELD>` names: `API_KEY`, `ACCESS_TOKEN`, `CLIENT_ID`, `API_SECRET`, `TOTP_SEED`, `PASSWORD`. For example:

```bash
export TANTRA_DHAN_CLIENT_ID="1000012345"
export TANTRA_DHAN_ACCESS_TOKEN_FILE="/run/secrets/dhan_token"
```

See [Adapter Configuration](../india/adapter_configuration.md) for the full TOML schema and file-permission rules.
