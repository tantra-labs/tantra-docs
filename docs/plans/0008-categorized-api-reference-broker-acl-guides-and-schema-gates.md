# 0008 — 12-Category `/api/v2` Reference, `/stream` & `/acp` Protocol Guides, and Dhan/Zerodha/AngelOne ACL Matrix

**Status**: Proposed (2026-12-30)  
**Master Plan**: root [`0037`](../../../docs/plans/0037-systematic-categorized-api-architecture.md)  
**Target Scope**: `tantra-docs` (`docs/api/`, `docs/india/`, `docs/architecture/`, `scripts/gen_api_reference.py`)

---

## 0. Executive Summary & Objective

Upgrade `tantra-docs` (L6 Technical Documentation) so the generated and narrative API reference cleanly organizes Tantra's entire surface into the **12 canonical API categories (`C1`–`C12`)**, fails CI if any JSON REST operation in `openapi.v2.json` degrades to `AnyValue` or emits `null` PathItem verbs, documents the WebSocket `/api/v2/stream`, `/api/v2/acp`, and `/api/v2/mcp` wire frames (which OpenAPI paths alone do not capture), updates `adapters.md`/`python-sdk.md` for the Rust-backed broker consolidation, and publishes the production **DhanHQ v2, Zerodha Kite v3, and AngelOne SmartAPI v2** ACL & SEBI retail-algo compliance handbook.

---

## 1. Context & Gaps Covered

| Gap | Summary |
|---|---|
| [`0008`](../gaps/0008-document-12-category-api-surface-stream-acp-and-broker-quirks.md) | Group generated `api-reference.md` by Categories `C1`–`C12` with typed payload schemas (zero `AnyValue`), document `/api/v2/stream`, `/api/v2/acp`, `/api/v2/postbacks/{broker}` & `Provenance`, update `python-sdk.md`/`adapters.md`, and add `docs/india/broker-acl-matrix.md` |

---

## 2. Component Specifications & Phases

### Phase 1 — Categorized OpenAPI Reference Generator & Streaming/Agent Specs (`0008`)
1. Update `scripts/gen_api_reference.py` to group operations by the 12 canonical categories (`C1`–`C12`), render typed request/response field tables from `components.schemas` (failing `--check` on `AnyValue` or `null` HTTP verbs once `tantra-runtime` gap `0079` lands), and document canonical `EXCHANGE:SYMBOL` IDs + `ResponseEnvelope<T>` + `Provenance`.
2. Add dedicated wire-protocol pages for `GET /api/v2/stream` (channels, `subscribe`/`modify_order`/`place_order`/`cancel_order` frames, backpressure `lagged` recovery), `GET /api/v2/acp` + `POST /api/v2/mcp` (`load_tool`, `prev:` chaining, `ActionProposal` lifecycle), and `POST /api/v2/postbacks/{broker}`.

### Phase 2 — Broker ACL Handbook & SDK Reference Refresh (`0008`)
- Publish `docs/india/broker-acl-matrix.md` covering DhanHQ v2, Zerodha Kite v3, and AngelOne SmartAPI v2 auth/renewal, static-IP & SEBI `AlgoId`/MPP/OTR rules, scrip-master `securityId`/MCX-contract/`100x`-strike traps, HTTP 401/403 rate-limit classification, and GTT/Super Order mappings; refresh `docs/api/{python-sdk,adapters,adapters-package}.md` and `docs/llms.txt`.

### Verification
- `python3 scripts/gen_api_reference.py --check` and `mkdocs build --strict`.
