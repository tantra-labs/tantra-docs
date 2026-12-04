# UC2: Options Suitability

**Question:** is a defined-risk options spread suitable for my capital? The dossier either clears the trade or refuses it with reason codes.


## Backing strategy manifest

`tantra-strategies/manifests/strategies/defined_risk_vertical_spread.toml`, name `defined_risk_vertical_spread` ("Defined-Risk Vertical Spread", family `options`, status `draft`). Parameters include `direction` (`bull_call`), `lot_size` (75), `capital`, `max_single_trade_loss_pct` (25) and `max_fee_drag_bps_of_capital` (150).

## Walkthrough via MCP

The runtime serves MCP over HTTP at `/api/v2/mcp` (bearer token required).

1. `initialize`: the response carries an `Mcp-Session-Id` header. Send that
   header on every later call.
2. `prompts/get` with the prompt `evaluate_options_budget`: returns the research prompt text.
3. `tools/call` for `portfolio_view`, then `tantra_price_derivatives`, then
   `publish_research_dossier` (its argument is the `dossier` object).
4. `get_research_dossier` reads the published record back.

What comes back is a `ResearchDossier` (see
[Verifiable Research Dossiers](../verifiable-research-dossiers.md)). Tool
arguments are not reproduced here; see the replay test
`crates/tantra-agent-mcp/tests/research_workflow_replay.rs` in `tantra-agent`.

## Walkthrough via ACP

The in-process agent uses the WebSocket at `/api/v2/acp`:

1. `initialize`.
2. `session/new`: returns a `sessionId`.
3. `session/prompt` with that `sessionId` and a text prompt: the agent runs
   its tools and publishes a `ResearchDossier`; the turn ends with stop
   reason `end_turn`.

The golden replay asserts that the chat, ACP and MCP paths publish identical
dossiers (in-process, not through the HTTP/WebSocket routes).

## Numbers

!!! warning "Synthetic replay fixture - not market data or advice"
    Values come from `research_uc2_options_accepted.json` and `research_uc2_options_refused.json`. They are deterministic test data.

| Metric | Accepted | Refused |
|---|---|---|
| Available capital (INR) | 100000 | 100000 |
| Required premium/margin (INR) | 5000 | 150000 |
| Round-trip fees (INR) | 8 | 2400 |
| Fee drag (bps) | 16 | 160 |
| Max loss (INR) | 5000 (5% of capital) | 150000 (150% of capital) |
| Breakeven move % | 1.1 | 4.8 |
| IV 1-sigma expected move % | 3.2 | 3.2 |
| Theta per day (INR) | -12.5 | -180 |
| Verdict | `suitable` | `refused` |

**Why refused:** `lot_cost_exceeds_capital` (one lot premium 150000 exceeds
available capital 100000) and `fee_drag_excessive` (round-trip fees 160 bps).
A refused dossier carries no candidates and is not actionable. The accepted
case needs only 5000 of the 100000 capital with 16 bps of fee drag, so the
verdict is `suitable` with no reasons.

## Limitations

- `tantra ask` portfolio backtests are unavailable (`tantra-ui` gap 0014);
  the command returns an explicit "not available" error.
- `tantra serve --approval-queue` is pending (`tantra-ui` gap 0013).
- Receipts read `partial_unavailable` server-side until attested data refs
  are supported (runtime gap 0049); the fixtures claim `verified`.
- A dossier is research output, not an order; any trade still passes the
  pre-trade risk engine.
