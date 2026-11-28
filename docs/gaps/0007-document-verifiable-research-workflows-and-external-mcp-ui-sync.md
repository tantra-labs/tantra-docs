# 0007 — Missing documentation for autonomous verifiable `ResearchDossier` workflows and external MCP → Research Tab live sync

**Status**: open
**Severity**: medium
**Plan**: [`0007`](../plans/0007-autonomous-research-use-cases-and-mcp-acp-guides.md) (root `docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`)

## What's missing

`docs/ai/` (`mcp_gateway.md`, `clients/*.md`) documents standalone stdio MCP tool calls (`plan 0001`), **but lacks guides for**:
1. Connecting external Claude/Gemini clients to `tantra serve`'s authenticated `/api/v2/mcp` endpoint so external agent research populates the live workstation **Research** tab.
2. Worked walkthroughs of the three canonical portfolio-aware workflows (`₹1,00,000` capital deployment, `₹10,000` options feasibility/fee-drag gate, and `₹10,000/mo × 24m` SIP + swing diversification) and how to inspect `VerificationReceipt` provenance seals.

## Why

Upstream architecture (`docs/design/0007`) and implementation (`docs/plans/0024` Phases 0–4) are newly planned.

## How to close it

1. Publish `docs/ai/verifiable-research-dossiers.md` and update `docs/ai/mcp_gateway.md`, `docs/ai/clients/*.md`, `docs/user-guide/ai.md`, and `docs/llms.txt` once Phases 2–4 land.
2. Verify `mkdocs build --strict`.
