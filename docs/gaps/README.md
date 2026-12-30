# Gap Index — `tantra-docs`

Per workspace rule `.agents/rules/gap-tracking.md`: each gap is an individual missing feature, stub or workaround filed as `docs/gaps/XXXX-*.md`. Numbers are sequential and never reused. When a gap is closed, its document is removed and the item is recorded under "Closed Gaps".

## Open Gaps

| # | Title | Scope | Plan |
|---|---|---|---|
| [0008](0008-document-12-category-api-surface-stream-acp-and-broker-quirks.md) | `api-reference.md` renders 89 `AnyValue` schemas without `C1`–`C12` categorization and lacks `/stream`, `/acp`, `/postbacks`, and Dhan/Zerodha/AngelOne ACL specs | `docs/api/`, `docs/india/`, `scripts/gen_api_reference.py` | [0008](../plans/0008-categorized-api-reference-broker-acl-guides-and-schema-gates.md) (root `0037`) |

## Closed Gaps

Closed and merged gaps are not listed here. Their records (closing commits, follow-ups) live in git history: `git log -p -- docs/gaps/README.md`. Numbers used so far, never reused: 0001, 0002, 0003, 0004, 0005, 0006, 0007.
