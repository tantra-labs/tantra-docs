# Elephant Edge (EE+) — Intraday Strategy Guide

> The Elephant Edge (EE+) intraday playbook: price action plus smart-money footprints —
> option open-interest walls, dealer-gamma regime, max pain, Order Blocks — traded against
> the Elephant two-support / two-resistance percentile zones on NSE index products.

!!! info "Implementation status (Updated 2026-12-24)"
    The **Elephant Edge (EE+ v4 Footprint & 1m-Club)** strategy engine, SDK primitives,
    causal past option-chain integration, `/api/v2/studies/strategy-loop/*` evaluation &
    parameter sweep pipeline, and the **Strategy Builder** web workbench (`tantra-ui-web`)
    are **shipped & tested**. In addition, the modular **EE-Club-v2.0** reconstruction
    (`tantra_strategies/ee_club_v2`: M1–M8 modules + walk-forward harness + Pine Script v5)
    is shipped in `tantra-strategies`. When an instrument lacks an option chain (cash
    equities, ETFs, forex, commodities), evaluation degrades honestly to price-action and
    theoretical hedge synthesis.

## The idea in one paragraph

Market makers and institutions leave footprints: where open interest walls up, where
dealer gamma flips, where the prior day's range and the displacement candles sit. EE+
turns those footprints into a **level map** of support and resistance **bands**, scores
each level for confluence (0–4), and only trades when price arrives at a score ≥ 3 band
with a confirming trigger candle, volume participation and regime permission. Stops sit
beyond the entire level cluster; size is risk-based and rounded to whole lots; everything
is squared off at the end-of-window exit.

## Guide sections

| Section | Covers |
| :--- | :--- |
| [Overview](overview.md) | The concept, the Elephant percentile zones, the 09:15 anchor, the shipped-vs-designed split, the parameter reference. |
| [The Level Map](level-map.md) | Every level kind, the legend table, the 0–4 confluence score, and the shipped `Level` / `LevelMap` / `OptionsSnapshot` models. |
| [Signals](signals.md) | Breakout / reversal / retest triggers, trigger candles and filters, volume participation, time window and trade-count discipline. |
| [Stops & Positioning](stops-positioning.md) | Initial SL beyond the level cluster, ATR/swing trailing stops, the first-target rule, whole-lot risk sizing, caps, intraday square-off. |
| [EE+ Studio & Chat Tools](studio.md) | The planned Strategy Studio canvas, signal/stop panel, positioning table, planned API, and the planned `level_map` / `oi_walls` chat tools. |
| [Strategy Loop, Layers & Hedges](strategy-loop.md) | The generic evaluate / sweep / hedge loop, the six OverlayScene layers and where they render, and the four read-only agent tools. |
| [Reference & Worked Example](reference.md) | The full parameter reference, declarative configuration example, and a worked session walk-through. |

## Status summary

| Layer | Status | Reference |
| :--- | :--- | :--- |
| SDK primitives (`Level`, `LevelMap`, `OptionsSnapshot`, `ElephantFootprintExtractor`, `ElephantClub1mExtractor`, `StopPlan`, ...) | **Shipped & tested** | `tantra_strategies/sdk/` & `tantra-market-compute/.../pipeline/` |
| Strategy context & causal option history (`SimulatedContext.seed_options_history`, `DatedOptionChainSnapshot`) | **Shipped & tested** | `tantra_strategies/sdk/context.py`, `pipeline/` |
| EE+ strategy engine (`ElephantEdgeStrategy` v4 Footprint/1m-Club + `ee_club_v2` M1–M8 & Pine v5) | **Shipped & tested** | `tantra_strategies/strategies/elephant_edge.py`, `tantra_strategies/ee_club_v2/` |
| Strategy Builder & Overlay workbench | **Shipped & tested** | `tantra-ui-web` (`StrategyBuilderPanel.tsx`, `elephant-edge-overlay.ts`) |
| Strategy Loop REST API & agent MCP tools (`strategy_loop_eval`, `strategy_loop_sweep`, `strategy_hedge_recommend`) | **Shipped & tested** | `tantra-runtime-server`, `tantra-agent-mcp` |
| Research basis & empirical ablations | Workspace root | `docs/research/elephant-edge-strategy.md` (§1–§11) |
| Master plan | — | `docs/plans/0005` |

## Related guides

- [Strategies overview](../index.md)
- [Writing strategies](../writing_strategies.md)
- [Position management](../position_management.md)
- [Indicators](../indicators.md)
