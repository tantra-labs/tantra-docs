# `tantra-docs` — Handoff

**Status** (2026-12-29): `main`; no open plans or gaps. OpenAPI reference regenerated from `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` (latest `a19c61f`, `GET /api/v2/session`). `SCHEMA_VERSION` is 24.

## Phase / Slice Status
Nothing in flight. Done (git history): user guide + installation rewrite, paper-trading guide, MCP gateway + 15-engine reference, EE+ strategy guide, adapters docs sync, runtime docs pass.

## Decisions & Discoveries
- `.venv/bin/mkdocs build --strict` (system `mkdocs` lacks the material theme). `docs/plans/README.md` outside nav gives an informational warning only.
- Cross-directory links use `../`; heading anchors strip backticks and dots, so deep-link the slugified form.
- Wire truth: MCP gateway has no `tantra_call_tool` (use `tools/call`); runtime routes verified against the generated OpenAPI, not prose.
- `tantra-adapters`: 7 broker modules, REST-only; the SDK-side `tantra.adapters` registry is planned only (banner in `api/adapters.md`).
- Cash-equity ids are series-free since root plan 0033 (`NSE:X`, exchange kept); update examples that show `NSE:X-EQ` when touching them.

## Immediate Next Step
None outstanding. Re-sync triggers: `docs/paper-trading/` when fill fields or `/ws/live` events change; `docs/user-guide/cli.md` when `tantra-ui` `args.rs` changes; drop "planned" banners in `docs/strategies/elephant-edge/` when the upstream EE+ slices land; re-run the OpenAPI regeneration after any runtime contract change (`scripts/check_openapi_drift.py`).

## Operating Invariants
- `mkdocs build --strict` green (and `mdbook build book`); snippets match tested code in `tantra-examples` / `tantra-strategies`.
- Keep `docs/conformance_matrix.md` in sync with sub-repo plan/gap indexes.
