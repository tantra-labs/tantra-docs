# Crate Hierarchy

> **[STATUS: IMPLEMENTED]** — Tiered workspace crate topology (`L0`–`L6`) and boundary crates verified against workspace manifests.

The Tantra ecosystem partitions Rust crates and Python packages across seven
strict tiers (`L0`–`L6`) following Domain-Driven Design (DDD). Every crate's
`Cargo.toml` obeys a strict directed acyclic graph (`L6 → L5 → L4 → L3 → L2 → L1 → L0`).

## Tier Topology (`L0`–`L6`)

```text
L0  tantra-core                          (Shared kernel: zero internal deps, Zero-I/O)
      │
      ├── L1  tantra-risk                (Pre-trade regulatory gate, Zero-I/O)
      ├── L1  tantra-ledger              (OMS, FIFO portfolio, journal, allocation, perf, Zero-I/O)
      │
      ├── L2  tantra-market              (indicators, signals, finance, normalizer, feed, store)
      ├── L2  tantra-exec                (core, auth, slicer, router, audit, broker ACLs)
      │
      ├── L3  tantra-agent               (llm, prompt, replay, tools, mcp, trader-loop, genetic)
      ├── L3  tantra-runtime             (config, strategy, backtest, enhancer, actors, jobs, api-rest)
      │
      ├── L4  tantra-ffi                 (codegen + PyO3/Arrow wheel `tantra`)
      ├── L5  tantra-ui / tantra-ui-web  (Leptos WASM, TUI, CLI, Next.js web workbench)
      └── L6  tantra-{data,adapters,strategies,examples,docs}
```

## Allowed Dependencies

| Tier | Repository | Boundary Crates | May Depend On |
|---|---|---|---|
| `L0` | `tantra-core` | `tantra-core` | *(none)* |
| `L1` | `tantra-risk` | `tantra-risk` | `tantra-core` |
| `L1` | `tantra-ledger` | `tantra-ledger` (`oms`, `portfolio`, `journal`, `allocation`, `performance`) | `tantra-core` |
| `L2` | `tantra-market` | `tantra-market-{finance,indicators,signals,normalizer,feed,store,dhan,zerodha}` | `tantra-core` |
| `L2` | `tantra-exec` | `tantra-exec-{core,auth,slicer,router,audit,zerodha,upstox,angelone}` | `tantra-core`, `tantra-risk` |
| `L3` | `tantra-agent` | `tantra-agent-{llm,prompt,replay,tools,mcp,chat,chat-tools,trader-loop,genetic,analytics,report}` | `tantra-core`, `tantra-risk` (`chat-tools` also `tantra-ledger`) |
| `L3` | `tantra-runtime` | `tantra-runtime-{config,strategy,backtest,enhancer,actors,persistence,jobs,api,api-rest}` | `tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-*`, `tantra-exec-*` |
| `L4` | `tantra-ffi` | `tantra-ffi-codegen`, `tantra-ffi-py` | `L0`–`L3` |
| `L5` | `tantra-ui` | `tantra-ui-{core,app,charts,api-wasm,tui,cli}` | `tantra-core`, `tantra-market-indicators` / API ports |
| `L5` | `tantra-ui-web` | Next.js App (`src/`) | OpenAPI v2 JSON/WS |

## Key Foundation Repositories

### `tantra-core` (`L0`)

Defines the canonical domain kernel shared by every layer:

```text
src/
├── types.rs            — Price, Quantity, Money, Exchange, Currency
├── instrument.rs       — InstrumentId, InstrumentKind, equity/F&O specs
├── order.rs            — OrderRequest, OrderAck, FillReport, OrderSide, TimeInForce
├── decision.rs         — Closed AI Decision grammar (#[serde(deny_unknown_fields)])
├── ports.rs            — Hexagonal port traits (BrokerExecutor, HttpTransport, etc.)
└── wire.rs             — OpenAPI 3.1 schemars contracts & ResponseEnvelope
```

**Rule:** `tantra-core` has zero I/O, zero wall-clock access, and zero floats (`f32`/`f64`).

### `tantra-risk` & `tantra-ledger` (`L1`)

* **`tantra-risk`**: Synchronous sub-15 µs SEBI pre-trade gate (OTR breakers, price bands, freeze limits, algo IDs, kill-switch).
* **`tantra-ledger`**: Pure OMS state machine, FIFO tax-lot accounting, Indian statutory tax calculator, double-entry general ledger, and portfolio allocation/performance.

**Rule:** `L1` crates depend strictly on `tantra-core` (`L0`) — never on `tokio` or `L2`+ crates.

### `tantra-market` & `tantra-exec` (`L2`)

* **`tantra-market`**: Separates pure Zero-I/O compute (`finance`, `indicators`, `signals`, `normalizer`) from async feeds (`feed`, broker WebSockets) and Parquet lakehouse storage (`store`).
* **`tantra-exec`**: Smart Order Router (`ResilientRouter`), token-bucket rate limiter, freeze slicer, headless TOTP auth, and hash-chained fsynced audit WAL.

### `tantra-runtime` & `tantra-agent` (`L3`)

* **`tantra-runtime`**: Orchestrates the supervised Tokio actor pipeline, deterministic backtester, GA/WFO enhancer, cron scheduler, persistence, and `/api/v2` Axum REST/WS server.
* **`tantra-agent`**: MCP gateway, prompt replayer, genetic strategy synthesizer, and chat assistant tools — strictly isolated from `tantra-runtime` and `tantra-exec`.

See [Dependency Rules](../contributing/dependency_rules.md) and [Architectural Layers & Bounded Context Topology](architecture_layers.md) for enforcement details.
