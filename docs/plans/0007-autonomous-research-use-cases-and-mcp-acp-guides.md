# Plan 0007: Autonomous Verifiable Research Use-Case Guides & Dual-Mode MCP/ACP Setup

**Status**: Proposed (Planning-Only — No Code Landed)
**Date**: 2026-11-28
**Target Scope**: `docs/ai/`, `docs/user-guide/`, `mkdocs.yml`
**Umbrella**: root `docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`

## 0. Executive Summary & Objective

Document end-to-end setup, verification provenance (`VerificationReceipt`), portfolio anti-accumulation rules, and worked walkthroughs for Use Cases 1–3 across **in-process Copilot** (`/api/v2/acp`) and **external LLMs** (Claude Code/Desktop, Gemini CLI, Cursor, Zed over `/api/v2/mcp`) driving the live **Research** tab.

## 1. Context & Gaps Covered

- [`docs/gaps/0007-document-verifiable-research-workflows-and-external-mcp-ui-sync.md`](../gaps/0007-document-verifiable-research-workflows-and-external-mcp-ui-sync.md)

## 2. Component Specifications & Phases

1. Add `docs/ai/verifiable-research-dossiers.md` covering `VerificationReceipt`, `PortfolioImpactDelta`, `OptionsSuitabilityGate`, and `CashFlowSchedule` (`XIRR` vs `TWRR`).
2. Add worked guides for UC1 (`₹1,00,000` investment), UC2 (`₹10,000` options suitability check & refusal/spread math), and UC3 (`₹10,000/mo × 24m` SIP + swing diversification), plus updated `docs/ai/clients/{claude,gemini,cursor}.md` showing `/api/v2/mcp` live **Research** tab hydration (`mkdocs build --strict` green).
