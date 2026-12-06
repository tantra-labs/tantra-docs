# Configuration Reference

`tantra serve` is configured through explicit CLI flags and canonical `TANTRA_*` environment variables. Legacy non-`TANTRA_*` environment prefixes are deprecated and must not be introduced in new deployments.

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
| `TANTRA_DATA_DIR` | `tantra-runtime-backtest` | Default data/calendar root when not passed explicitly. |
| `TANTRA_LOG_LEVEL` | `tantra` CLI | Tracing filter level (`error`, `warn`, `info`, `debug`, `trace`). |
| `TANTRA_ALLOW_INSECURE_BIND` | `tantra serve` | Set to `1` / `true` only for isolated test harnesses needing an unauthenticated non-loopback socket. |
| `TANTRA_ALLOW_LIVE_PYTHON_ORDERS` | `tantra-adapters` | Set to `1` to unlock live order submission from Python REST adapters (otherwise fail-closed `LiveOrdersDisabled`). |

## 3. AI, MCP & Library Sidecar Variables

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

## 4. Python Broker Adapter Environment Overrides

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
