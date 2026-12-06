# Dependency Rules

The crate hierarchy follows Tantra's strict **seven-tier DAG (`L0`–`L6`)** enforced in CI (for example `tantra-agent/crates/tantra-agent-chat/tests/dependency_rules.rs` and `Cargo.toml` workspace checks). Every Rust crate in the workspace declares its `tantra-*` dependencies in its `Cargo.toml` strictly downward along `L6 → L5 → L4 → L3 → L2 → L1 → L0`.

A pull request that introduces an upward edge or cross-repo cycle fails CI. This is intentional: keeping the dependency graph acyclic is what allows domain crates to stay pure, fast to test, and targetable to `wasm32-unknown-unknown`.

## The Allowed Tier Table

| Tier | Crate / Repo | May depend on |
|---|---|---|
| `L0` | `tantra-core` | *(nothing internal — zero Tantra dependencies)* |
| `L1` | `tantra-risk` | `tantra-core` |
| `L1` | `tantra-ledger` | `tantra-core` |
| `L2` | `tantra-market-*` | `tantra-core` |
| `L2` | `tantra-exec-*` | `tantra-core`, `tantra-risk` |
| `L3` | `tantra-agent-*` | `tantra-core`, `tantra-risk` *(plus `tantra-ledger-*` in `tantra-agent-chat-tools` only)* |
| `L3` | `tantra-runtime-*` | `tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-*`, `tantra-exec-*` *(never `tantra-agent-*`)* |
| `L4` | `tantra-ffi-*` | `tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-*`, `tantra-exec-*`, `tantra-runtime-*`, `tantra-agent-*` |
| `L5` | `tantra-ui-*` | `tantra-core` + read/API ports (`tantra-market-indicators` for WASM) |
| `L5` | `tantra-ui-web` | Generated OpenAPI v2 TypeScript contracts (`api-schema.d.ts`) |
| `L6` | `tantra-strategies`, `tantra-adapters`, `tantra-data`, `tantra-examples` | `tantra` Python wheel (`tantra-ffi`) |

Non-`tantra-*` dependencies (`serde`, `tokio`, `arrow`, etc.) are audited separately by `cargo deny`, and `L0`–`L1` + compute crates (`tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market-indicators`, `tantra-runtime-strategy`) forbid `tokio` and wall-clock/I/O crates entirely.

## Why Each Rule Exists

### `tantra-core` (`L0`) depends on nothing

`tantra-core` defines the shared domain kernel (`Price`, `Quantity`, `Money`, `InstrumentId`, `OrderRequest`, `Decision`, wire DTOs, and port traits). Keeping it at `L0` prevents circular coupling across risk, ledger, feeds, execution, and runtime.

### `tantra-risk` and `tantra-ledger` (`L1`) depend only on `tantra-core`

Both domain guards are **Zero-I/O** and deterministic: they accept explicit `DateTime<Utc>` timestamps and never touch network, disk, or clocks. Separating them at `L1` means pre-trade risk rules and FIFO double-entry accounting can be property-tested in microseconds without booting an event loop.

### `tantra-market` and `tantra-exec` (`L2`) sit below orchestration

`tantra-market-*` provides indicators, finance cost models, WebSocket feeds, and Parquet storage (`L2`); `tantra-exec-*` handles broker REST execution, token-bucket rate limiting, slicing, and audit WAL (`L2`, checking `tantra-risk` pre-trade).

### `tantra-agent` and `tantra-runtime` (`L3`) remain isolated

`tantra-runtime` must **never** depend on `tantra-agent`, and `tantra-agent` crates (`tantra-agent-*`) must **never** depend on `tantra-runtime-*`, `tantra-exec-*`, or `tantra-market-*`. Agent proposals emit closed `Decision` payloads evaluated unconditionally by `tantra-risk`.

## When You Need a Forbidden Dependency

If a lower-tier crate appears to need something from a higher tier, you have three clean options:

### 1. Move the shared contract to `tantra-core` (`L0`)

If two subsystems share a value object, DTO, or error type, promote that contract into `tantra-core`.

### 2. Introduce a port `trait` in the lower crate

Define a trait in `tantra-core/src/ports.rs` (e.g. `BrokerExecutor`, `HttpTransport`) or the domain crate, and inject the concrete implementation from `tantra-runtime`:

```rust
// In tantra-core (L0)
pub trait Clock {
    fn now(&self) -> DateTime<Utc>;
}

// In tantra-runtime (L3)
impl Clock for SystemClock {
    fn now(&self) -> DateTime<Utc> { Utc::now() }
}
```

### 3. Use dev-dependencies for cross-layer integration tests

Dev-dependencies (`[dev-dependencies]`) are test-only and do not pollute runtime dependency graphs.

## Verifying Locally

```bash
# Rust tier & dependency rule tests
cargo test --workspace --profile prod

# Docs conformance check
python3 tantra-docs/scripts/verify_conformance.py --strict
```

See [Architectural Layers & Bounded Context Topology](../architecture/architecture_layers.md) and [Crate Hierarchy](../architecture/crate_hierarchy.md) for the full topology.
