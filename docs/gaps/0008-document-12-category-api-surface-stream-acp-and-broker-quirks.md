# Gap 0008 — `api-reference.md` renders 89 `AnyValue` schemas without `C1`–`C12` categorization and lacks `/stream`, `/acp`, `/postbacks`, and Dhan/Zerodha/AngelOne ACL specs

- **Status**: open (2026-12-30)
- **Plan**: [`0008`](../plans/0008-categorized-api-reference-broker-acl-guides-and-schema-gates.md) (root [`0037`](../../../docs/plans/0037-systematic-categorized-api-architecture.md), root gaps [`0035`](../../../docs/gaps/0035-openapi-v2-anyvalue-and-wire-id-fragmentation.md), [`0036`](../../../docs/gaps/0036-split-rust-python-broker-stacks-and-asymmetric-coverage.md))
- **Target Scope**: `docs/api/`, `docs/india/`, `scripts/gen_api_reference.py`, `docs/llms.txt`

## What's stubbed or hardcoded

1. `docs/api/openapi.v2.json` and generated `docs/api/api-reference.md` mirror `tantra-runtime`'s 89 `AnyValue` response schemas, 25 `AnyValue` request bodies, and `"put": null` PathItem verbs (`tantra-runtime` gap `0079`), without organizing endpoints into the 12 platform categories (`C1`–`C12`).
2. `docs/api/rest.md`, `python-sdk.md`, `adapters.md`, and `adapters-package.md` still describe the pre-consolidation split Python adapter stack (`tantra-adapters` gap `0021`) and 15-method `tantra.client.Client` (`tantra-ffi` gap `0018`), and omit wire frame specifications for `GET /api/v2/stream`, `GET /api/v2/acp`, `POST /api/v2/mcp` (`load_tool` / `prev:` chaining), and `POST /api/v2/postbacks/{broker}`.
3. `docs/india/` has no consolidated production broker ACL reference documenting DhanHQ v2, Zerodha Kite v3, and AngelOne SmartAPI v2 wire quirks, rate-limit vs auth HTTP traps, `broker_symbol_xref` rules, and SEBI 2025/2026 static-IP / `AlgoId` / MPP compliance.

## Why

`scripts/gen_api_reference.py` renders whatever schemas `openapi.v2.json` exports without rejecting `AnyValue`, and broker/SDK narrative pages predated `root plan 0037`.

## How to close it

1. Update `scripts/gen_api_reference.py` to organize endpoints by Categories `C1`–`C12`, render full schema tables, and fail `--check` on unexpected `AnyValue` or `null` PathItem verbs after `tantra-runtime` gap `0079` lands.
2. Document `/api/v2/stream`, `/api/v2/acp`, `/api/v2/mcp`, `/api/v2/postbacks/{broker}`, and `Provenance`, update `python-sdk.md` & `adapters*.md` for Rust-backed adapters and `AsyncClient`/Arrow `PyCapsule`, and add `docs/india/broker-acl-matrix.md` (`mkdocs build --strict`).
