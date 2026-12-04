# UC3: Monthly SIP with Swing Core-Satellite

**Question:** if I invest Rs 10,000 a month for 24 months into a core-satellite plan, how does an IT-concentrated portfolio diversify?


## Backing strategy manifest

`tantra-strategies/manifests/strategies/monthly_sip_swing_core_satellite.toml`, name `monthly_sip_swing_core_satellite` ("Monthly SIP Swing Core-Satellite", family `portfolio`, status `draft`). Parameters include `core_fraction` (0.70), `satellite_top_n` (2) and `max_sector_weight` (0.30).

## Walkthrough via MCP

The runtime serves MCP over HTTP at `/api/v2/mcp` (bearer token required).

1. `initialize`: the response carries an `Mcp-Session-Id` header. Send that
   header on every later call.
2. `prompts/get` with the prompt `plan_monthly_sip_swing` (arguments `monthly_amount` = 10000, `months` = 24): returns the research prompt text.
3. `tools/call` for `portfolio_view`, then `tantra_multi_period_optimize`, then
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
    Values come from `research_uc3_sip_swing.json`. They are deterministic test data.

| Metric | Before | After |
|---|---|---|
| Total equity (INR) | 100000 | 340000 |
| HHI | 0.44 | 0.355 |
| Effective N | 2.27 | 2.82 |
| Largest single weight | 0.6 | 0.45 |
| Information Technology weight | 0.6 | 0.45 |
| Financial Services weight | 0.2 | 0.3 |
| Healthcare weight | 0.2 | 0.25 |

Cash-flow schedule: INR 10000 monthly on IST day 5, 24 installments from
2026-12-05, initial capital 0; total contributed INR 240000.

## Limitations

- `tantra ask` portfolio backtests are unavailable (`tantra-ui` gap 0014);
  the command returns an explicit "not available" error.
- `tantra serve --approval-queue` is pending (`tantra-ui` gap 0013).
- Receipts read `partial_unavailable` server-side until attested data refs
  are supported (runtime gap 0049); the fixtures claim `verified`.
- A dossier is research output, not an order; any trade still passes the
  pre-trade risk engine.
