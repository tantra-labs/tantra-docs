# AI Layer

Tantra includes an AI feedback layer that no other Indian-market
open-source trading platform currently offers. It is also the layer
most likely to be misunderstood.

## The Documents

- **[Research Loop](research_loop.md)** — an LLM reads a journal of
  past hypotheses and their outcomes, and generates new hypotheses
  informed by what has already been tried.
- **[RL Training](rl_training.md)** — training reinforcement learning
  agents on the backtest simulator.
- **[MCP Gateway](mcp_gateway.md)** — exposing Tantra's capabilities to
  external AI agents via Model Context Protocol.
- **[Result Protocol](result_protocol.md)** — the universal
  `tantra/result/v1` envelope every MCP tool returns.
- **[Agent Personas](personas.md)** — the 9 canonical research personas
  behind the research loop.
- **[Client Connection Guides](clients/claude_code.md)** — wiring Claude
  Code, Cursor, VS Code Copilot, and Gemini CLI to the MCP gateway.
- **[MCP Quickstart](../getting-started/mcp.md)** — install, launch,
  connect, run a first tool.
- **[Quantitative Toolsets](../ai/toolsets/index.md)** — index of the 15
  quantitative engines behind the gateway.
- **[NL Verification](nl_verification.md)** — describing a strategy in
  plain English, having Tantra implement it, and getting a
  plain-English critique.
- **[Free-Tier LLM Backend (OmniRoute)](omniroute_setup.md)** — running
  the local free-tier router that powers `tantra-agent-llm` (plan 0004,
  `FreeTierPolicy` Off/Warn/Enforce, `TANTRA_LLM_BASE_URL` /
  `TANTRA_LLM_MODEL` / `TANTRA_LLM_API_KEY` wiring).
- **[Fincept vs. Quantcept](fincept-vs-quantcept.md)** — which external
  product grounded which design decision.

## Primary Research

For the deep detail behind the free-tier backend, see the workspace plans:

- `docs/future-work-bottoms-up-build-order.md` (workspace root) — the
  bottoms-up build order and index into every per-repo `docs/plans/*.md`
  from the Fincept/Quantcept gap-closing initiative.
- `tantra-agent/docs/plans/0005-local-slm-model-selection-and-reliability-reference.md`
  — model licensing, fine-tuning, quantization, and determinism behind the
  deferred embedded-local-model phase.

## What the AI Layer Is For

The AI layer accelerates research. It does not replace it.

- The **research loop** generates hypotheses faster than a human can.
  Most are wrong. The ones that survive the same validation suite a
  human-written strategy would face are worth looking at.
- **RL training** is useful for narrow problems (position sizing
  given a signal, execution optimization). It is not a reliable path
  to signal discovery.
- The **MCP gateway** lets an AI agent drive Tantra. It is the
  mechanism that turns Tantra from a tool you use into a tool your
  agent uses.
- **NL verification** is a checklist generator. It surfaces concerns
  you might not have thought of. It does not judge whether a
  strategy is good.

## What the AI Layer Is Not

- It is not a strategy generator on demand.
- It is not a replacement for the validation suite.
- It does not have access to broker credentials or live trading.

## Agent Capabilities (Current State)

`tantra-agent` (Tier 3A) ships the following capabilities, all behind the
NoFX untrusted-AI principle (LLMs propose; `tantra-risk` gates):

| Capability | Crate | Description |
|------------|-------|-------------|
| Closed decision grammar | `tantra-agent-core` | `DecisionParser` parses LLM output into `tantra_core::Decision` (`#[serde(deny_unknown_fields)]`), validates SEBI `algo_id`, price bands, price collars |
| Trader loop | `tantra-agent-trader-loop` | Event-driven loop: build prompt → `LlmProvider` → parse → validate → `RiskEngine` gate |
| LLM providers | `tantra-agent-llm` | Anthropic, OpenAI, Gemini, Ollama/vLLM, `ScriptedFakeLlm`, `OpenAiCompatibleProvider` (OmniRoute free-tier) |
| Deterministic replay | `tantra-agent-replay` | SHA-256 prompt/completion cassette archive for byte-for-byte backtest replay |
| MCP server | `tantra-agent-mcp` | 22 tools (6 base, 13 quantitative, 3 discovery) over stdio and SSE/HTTP; Two-Tier Gateway Discovery (`tantra_search_tools` / `tantra_describe_tool` / `tantra_read_result`) |
| Analytics engines | `tantra-agent-analytics` | DSR, PBO, walk-forward, regime classification, cointegration, cost stress, Monte Carlo, tearsheet |
| Genetic synthesizer | `tantra-agent-genetic` | StockSharp Odysseus-style genetic programming & rule-tree strategy synthesizer |
| Forecasting | `tantra-agent-analytics::forecast` | ARIMA, ETS, TBATS, Theta, gradient boost |
| Panel econometrics | `tantra-agent-analytics::panel` | Fama-MacBeth, fixed effects, GMM, asset pricing |
| Reports | `tantra-agent-report` | Typst/Markdown quantitative tearsheet & PDF report generator |
| Conversational assistant | `tantra-agent-chat` | Turn state machine, `ToolRisk` levels (ReadOnly/LocalWrite/External/Execute), headless CLI runner |

See [OmniRoute setup](omniroute_setup.md) for the free-tier LLM backend
configuration.

The AI layer's scope is research. Acting on research remains a human
decision.

## Honest Expectations

Of 100 hypotheses generated by the research loop:

- ~60 fail Tier 1 (obvious non-starters).
- ~35 fail Tier 2 (unrealistic after costs).
- ~4 fail the validation suite.
- **~1 survives.**

That one is worth paper trading. It is not worth deploying capital to
without further review. This ratio is not a limitation of the AI
layer; it is what quantitative research looks like.

If the AI layer produces 10 "winners" out of 100 hypotheses, the
validation suite is not being applied correctly.
