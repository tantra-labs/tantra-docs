# 0008 — One In-Process, Shared, Restart-Safe Risk Gate per Composition Root

**Status**: Accepted 2026-12-03
**Scope**: `tantra-risk`, `tantra-exec` (`tantra-exec-core::RiskGatedExecutor`, `tantra-exec-router`),
`tantra-runtime` (`tantra-runtime-api-rest`, `tantra-runtime-actors`, `tantra-runtime-persistence`).
**Closes the decision asked by**: `tantra-risk/docs/gaps/0010-shared-risk-state-and-kill-switch.md` §5.
**Related**: root gap 0013 (single shared fail-closed gate); root plan 0022 (deployment, HA);
`tantra-risk` gaps 0009 (trading-day rollover), 0011 (encapsulated state / operator audit).

## 1. Problem

A process can hold several independent `RiskEngine`s, using two lock types: the REST `AppState`
(`Arc<std::sync::Mutex<_>>`), `RiskActor` (by value), `RiskGatedExecutor` (`Arc<tokio::sync::Mutex<_>>`),
and `SmartOrderRouter` (builds its own). A halt on one path does not stop another. Nothing is
persisted, so a restart clears halts and counters. The exec router also has its own OTR default (25)
next to `tantra-risk`'s (20).

## 2. Options considered

| Option | Hot path | Single kill switch | Cost |
|---|---|---|---|
| **A. In-process shared gate + persisted snapshot** (chosen) | in-process, one short lock | per process | low |
| B. Stateless checker + shared `RiskStateStore` port | a store hop on every check | across replicas | store latency on every order |
| C. Central out-of-process gate service | network hop per order | global | breaks the 15 µs target |

## 3. Decision

1. **One engine per composition root.** `tantra-risk` provides `SharedRiskEngine`, a cloneable handle
   over `Arc<std::sync::Mutex<RiskEngine>>`. Access goes only through closures
   (`with(|e| ..)` / `read(|e| ..)`), so the lock cannot be held across an `.await`. Critical sections
   are pure CPU with no I/O or allocation on the check path. The binary builds it once and passes clones
   to REST, actors, `RiskGatedExecutor` and the router. Nothing on a live path calls
   `RiskEngine::new` / `default()` by itself.
2. **Independent engines only for simulation.** Backtests, sweeps, the enhancer and the Python wheel
   (separate process) each own an engine. That is intentional: a simulated halt must not halt live trading.
3. **Restart safety.** `RiskEngine::snapshot(now) -> RiskSnapshot` (versioned serde/JSON) and
   `restore_restrictive(snapshot, RestoreScope)`. Restore never relaxes state: halts and suspensions in
   either side win. `RestoreScope::HaltsOnly` (snapshot from an earlier trading day) carries halts,
   market circuit and algo suspensions only. `RestoreScope::Full` (same trading day) also carries loss,
   turnover, PnL, OTR and rate history. The runtime persists snapshots through `tantra-runtime-persistence`
   after every control change and on a timer, and restores them on boot before serving.
4. **Health.** `RiskEngine::status() -> RiskStatus` (halted, reduce-only, circuit, halted algos,
   strictness, reference-data counts) feeds the runtime readiness endpoint.
5. **One kill switch.** The REST operator state (`PUT /trading-state`) is a view of the shared
   engine's `GlobalState`: `Halted` → `halt_global`, `Reducing` → `set_reduce_only`, `Active` →
   `resume_global`. ADR 0002's two layers stay: REST's position-aware `state_refusal` runs first,
   and when it confirms an order only reduces a held position the route calls
   `RiskEngine::check_order_reducing`, which lifts only the position-free side rule (a
   short-covering Buy) under reduce-only. Every other path uses `check_order` and keeps the backstop.
6. **One OTR default.** `tantra_risk::otr::DEFAULT_MIN_ORDERS_BEFORE_ENFORCEMENT` is the only literal;
   `tantra-exec-router` derives its account-balancing threshold from it.

## 4. Consequences

- N replicas still have N gates. Multi-replica sharing (option B or C) is deferred to root plan 0022
  and needs this ADR to be revisited.
- Trading-day rollover (resetting loss/OTR at session start) is still `tantra-risk` gap 0009. Until it
  closes, the runtime picks `RestoreScope` by comparing the snapshot's IST date to today's.
- Who may resume a halt (operator identity, audit record) is still `tantra-risk` gap 0011.
- `OtrTracker`'s sliding-window events are not serialized, so a `Full` restore keeps the cumulative
  OTR counts but starts the 1-minute / 5-minute enforcement windows empty. A restart within a window
  can therefore admit up to one window of extra order actions.
