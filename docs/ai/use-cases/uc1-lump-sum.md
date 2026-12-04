# UC1: Deploy a Lump Sum

**Question:** how should I deploy a Rs 1,00,000 lump sum into a diversified portfolio, and what does it do to concentration?


## Backing strategy manifest

`tantra-strategies/manifests/strategies/qvm_diversified_lumpsum.toml`, name `qvm_diversified_lumpsum` ("QVM Diversified Lump Sum", family `portfolio`, status `draft`). Parameters include `capital` (default 100000), `top_n` (5), `max_single_weight` (0.20) and `max_sector_weight` (0.30).

## Walkthrough via MCP

The runtime serves MCP over HTTP at `/api/v2/mcp` (bearer token required).

1. `initialize`: the response carries an `Mcp-Session-Id` header. Send that
   header on every later call.
2. `prompts/get` with the prompt `invest_lumpsum` (argument `capital` = 100000): returns the research prompt text.
3. `tools/call` for `portfolio_view`, then `tantra_portfolio_optimize`, then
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
    Values come from `research_uc1_capital_deployment.json`. They are deterministic test data.

| Metric | Before | After |
|---|---|---|
| Total equity (INR) | 100000 | 200000 |
| HHI | 0.5 | 0.3 |
| Effective N | 2 | 3.3 |
| Largest single weight | 0.6 | 0.4 |

## Limitations

- `tantra ask` portfolio backtests are unavailable (`tantra-ui` gap 0014);
  the command returns an explicit "not available" error.
- `tantra serve --approval-queue` is pending (`tantra-ui` gap 0013).
- Receipts read `partial_unavailable` server-side until attested data refs
  are supported (runtime gap 0049); the fixtures claim `verified`.
- A dossier is research output, not an order; any trade still passes the
  pre-trade risk engine.
