# Gap Index — `tantra-docs`

Per workspace rule `.agents/rules/gap-tracking.md`: each gap is an individual missing feature, stub or workaround filed as `docs/gaps/XXXX-*.md`. Numbers are sequential and never reused. When a gap is closed, its document is removed and the item is recorded under "Closed Gaps".

## Open Gaps

*(none)*

## Closed Gaps

| # | Title | Closed In |
|---|---|---|
| 0001 | No deploy/publish pipeline and no versioned docs | Closed 2026-12-06: added `.github/workflows/deploy.yml` with `mike` versioning (`dev` on `main`, `<tag>` + `latest` on `v*` tags), PR `site-preview` artifact + naming/drift gates in `.github/workflows/ci.yml`, pinned all plugins in `requirements.txt` / `requirements-dev.txt`, configured `extra.version.provider: mike` in `mkdocs.yml`. |
| 0002 | No operator documentation (deployment, config, auth, backups, upgrades) | Closed 2026-12-06: added `docs/operations/` (`index`, `installation-service`, `configuration`, `security-auth`, `persistence-backup`, `observability`, `sebi-compliance`), wired into `mkdocs.yml` nav, and linked from `docs/getting-started/`. |
| 0003 | Declared mkdocstrings/redirects plugins not configured; Python API reference is hand-written | Closed 2026-12-06: added `scripts/sync_stubs.py` + `stubs/tantra/` snapshot, enabled `mkdocstrings` + `redirects` + `mdx_truly_sane_lists` in `mkdocs.yml`, created `docs/api/python/reference.md`, verified quickstart snippet in `docs/api/python/index.md` against the installed `tantra` wheel, and synced `docs/api/adapters.md`, `docs/api/adapters-package.md`, `docs/india/adapter_configuration.md`, and `docs/india/brokers.md`. |
| 0004 | "Generated" API reference is hand-committed with a bogus crate path and no regeneration step | Closed 2026-12-06: updated `scripts/gen_api_reference.py` (`--check`) to sync `docs/api/openapi.v2.json` and regenerate `docs/api/api-reference.md`, added Redoc viewer `docs/api/openapi.md`, wired `Makefile` `api-docs` / `check` and CI diff gate, and fixed bogus `tantra-marketssages` crate names. |
| 0005 | Pages still describing legacy runtime/crate names | Closed 2026-12-06: cleaned non-archive legacy `honba` references across AI toolsets, architecture, examples, `scripts/extract_tutorials.py`, and `scripts/verify_conformance.py`; enforced via CI naming gate. |
| 0006 | Architecture/conformance pages reference nonexistent `tantra-fe` and omit `tantra-ui-web` | Closed 2026-12-06: replaced `tantra-fe` with `tantra-ui-web`, added `tantra-ui-web` to `architecture_layers.md` and `conformance_matrix.md`, added missing `[STATUS: IMPLEMENTED]` badges, and fixed `verify_conformance.py --strict` nav parsing. |
| 0007 | Missing documentation for verifiable `ResearchDossier` workflows and external MCP/ACP setup | Closed 2026-12-04 (`4896696`, `8a5a240`): `docs/ai/verifiable-research-dossiers.md`, `docs/ai/use-cases/uc1..uc3`, HTTP MCP / ACP setup on client, gateway and user-guide pages; numbers come only from the golden fixtures in `tantra-agent` (`6c802a7`, `8e3a104`). `mkdocs build --strict` green. |
