# tantra-docs (L6)
MkDocs Material + mdBook knowledge base: regulations, cost models (STT, GST, stamp duty), SEBI algo circulars, tutorials. Code snippets must match tested code in `tantra-examples`/`tantra-strategies`. Check `.agents/HANDOFF.md` before editing.

## Required skills & rules
- Skills: `simplify`, `code-review` (reviewer pass after non-trivial implementation).
- Rules (auto-load on matching files): gap-tracking (and handoff-hygiene for `.agents/HANDOFF.md`).

## Verify
`mkdocs build --strict` (no broken links or anchors); `mdbook build book`.
