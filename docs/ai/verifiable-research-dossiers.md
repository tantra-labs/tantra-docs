# Verifiable Research Dossiers

A `ResearchDossier` is the closed, typed record an AI agent produces when it
researches a question (deploy capital, check an options trade, plan a SIP).
It carries its own evidence: a provenance receipt, and, depending on the use
case, a portfolio-impact delta, an options capital check, or a cash-flow
projection.

## Untrusted-AI principle

Agent output is untrusted input. It passes through a closed typed contract
before anything acts on it:

```text
agent output -> closed typed contract (tantra-core) -> risk gate
```

- The dossier and its parts deserialize with `deny_unknown_fields`; unknown
  fields are rejected.
- Construction fails closed when evidence required by the use case is missing
  or inconsistent, or when candidates are present despite a refusal or an
  unverified receipt.
- A dossier is *actionable* only if its receipt status is `verified` and it
  has at least one candidate.

A dossier is research output, not an order. Any candidate trade still goes
through the normal pre-trade risk engine.

Use cases are `capital_deployment`, `options_suitability`,
`recurring_savings_plan` and `custom_research`.

## VerificationReceipt

The receipt states what the dossier was verified against: receipt id, an
IST (`+05:30`) `as_of_ist` timestamp, `fee_schedule_id`, and optionally a
lakehouse commit, backtest run ids, `data_ref_ids`, decision audit hashes, a
validation block, and a list of unavailable capabilities.

| Status (wire value) | Meaning |
|---|---|
| `verified` | Fully verified against backtests/data. |
| `partial_unavailable` | Some capabilities were unavailable. |
| `unverified_rejected` | Could not be verified; no candidates may be actionable. |

### Server-side downgrade rule

When a dossier is published to the runtime
(`POST /api/v2/research/dossiers`), the runtime re-checks the receipt and
returns a `server_check` with `status`, `checked` and `unverifiable` lists.
As implemented in `tantra-runtime-api-rest`:

- Every `data_ref_ids` entry is listed as unverifiable
  (`data_ref:<id>`), because the agent's data store is not visible to the
  runtime. Backtest runs are likewise unverifiable when no run service is
  configured.
- If the receipt *claims* `verified` and anything is unverifiable, the
  server status is downgraded to `partial_unavailable`. Other claimed
  statuses are left unchanged.
- The stored dossier keeps the claimed status; the list endpoint reports
  both `claimed_status` and `server_status`.
- When a lakehouse root is configured, an unknown lakehouse commit is rejected (422); without one it is recorded as unverifiable. Unknown backtest runs are rejected (422) only when a run service is configured.

Because a verified receipt normally cites a run or data ref, expect the
server status to read `partial_unavailable` until attested data refs are
supported.

## PortfolioImpactDelta

Before/after concentration impact of a proposed change: total equity,
`hhi_before`/`hhi_after` (Herfindahl-Hirschman index), `effective_n_before`/
`effective_n_after` (effective number of positions), largest single weight,
sector weights before and after, optional marginal correlations, and
accumulation flags for breached limits.

## OptionsSuitabilityGate and verdicts

The options check records available capital, required premium or margin,
round-trip fees, `fee_drag_bps` (fee drag in basis points), max loss, breakeven
move versus the IV-implied 1-sigma expected move, theta per day, and a
verdict. `tantra-core` owns the closed verdict grammar; the policy gate
(`OptionsSuitabilityGate`) lives in `tantra-risk`.

| Verdict | Shape |
|---|---|
| `suitable` | No reasons. |
| `conditional` | One or more `warnings`. |
| `refused` | One or more `reasons`; the dossier may not carry candidates. |

Reason codes include `insufficient_capital`, `margin_exceeds_capital`,
`lot_cost_exceeds_capital` (one lot costs more than available capital),
`fee_drag_excessive`, `max_loss_exceeds_budget`,
`breakeven_beyond_expected_move`, `theta_decay_excessive`, `illiquid_contract`,
`undefined_risk` and `reference_data_unavailable` (fail-closed).

## CashFlowSchedule, XIRR and TWRR

A `CashFlowSchedule` is a validated recurring contribution plan: initial
capital (may be zero), periodic amount, cadence (`weekly`, `bi_weekly`,
`monthly_ist_day` with day 1-28, `quarterly`), number of installments (max
600) and a start date in IST. Dates roll forward to a trading day via an
injected exchange calendar. A dossier's cash-flow summary must have a
`total_contributed` equal to the schedule's total, and may carry a projected
terminal value, `xirr` and max drawdown percent.

From `tantra-ledger`:

- **XIRR** is the annualized money-weighted return `r` such that `xnpv(r) = 0`
  over dated cash flows plus a terminal value.
- **TWRR** is the time-weighted return: per-period
  `r_k = (V_k - F_k) / V_{k-1} - 1`, chained as `prod(1 + r_k) - 1`.

## One dossier, two transports

The runtime serves two agent transports:

- ACP: `/api/v2/acp` (agent WebSocket).
- MCP: `/api/v2/mcp` (HTTP), for external clients.

The golden replay test
`crates/tantra-agent-mcp/tests/research_workflow_replay.rs` in
`tantra-agent` drives each use case through the headless chat path, the real
ACP JSON-RPC server and the MCP JSON-RPC server (in-process, over in-memory
channels, not through the HTTP/WebSocket routes) and asserts the published
dossiers are identical to each other and to the fixtures in `tests/golden/`.

## Worked example

!!! warning "Synthetic replay fixture - not market data or advice"
    All numbers below come from the golden replay fixtures and are
    deterministic test data.

**Capital deployment** (`research_uc1_capital_deployment.json`): equity
INR 100000 before, INR 200000 after; HHI `0.5` -> `0.3`; effective N `2` ->
`3.3`; largest weight `0.6` -> `0.4`.

**Options, refused** (`research_uc2_options_refused.json`): available capital
INR 100000, required premium INR 150000, round-trip fees INR 2400,
`fee_drag_bps` `160`. Verdict `refused` with `lot_cost_exceeds_capital` and
`fee_drag_excessive`; the dossier carries no candidates and is not actionable.

**Options, accepted** (`research_uc2_options_accepted.json`): same capital,
required premium INR 5000, fees INR 8, `fee_drag_bps` `16`, max loss
5% of capital, verdict `suitable`.

**SIP + diversification** (`research_uc3_sip_swing.json`): INR 10000 monthly on
IST day 5 for 24 installments from 2026-12-05, total contributed INR 240000.
HHI `0.44` -> `0.355`; effective N `2.27` -> `2.82`; Information Technology
weight `0.6` -> `0.45`.

## Current limitations

- `tantra ask` portfolio backtests are currently unavailable
  (`tantra-ui` gap 0014); the command returns an explicit "not available"
  error instead of fabricating results.
- `tantra serve --approval-queue` is pending (`tantra-ui` gap 0013).
