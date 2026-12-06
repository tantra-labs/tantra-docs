# Development Setup

This document covers setting up Tantra for local development: the
toolchain, the test loop, the pre-commit hooks, and the common
workflows.

If you only want to *use* Tantra, see
[Installation](../getting-started/installation.md). This document is
for people changing the code.

## Prerequisites

Same as the user installation — Rust (`1.85+`), Python `3.11+`, optionally Node.js
for `tantra-ui-web`. Plus:

- `git` (with `--recurse-submodules`)
- `make` for workspace task running
- `cargo-deny` for license and dependency auditing
- `uv` for fast Python venv & wheel installation

Install the extra tools:

```bash
cargo install cargo-deny cargo-watch
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Clone and Bootstrap

```bash
git clone --recurse-submodules https://github.com/tantra-labs/tantra-labs.git
cd tantra-labs

# Build all Rust workspaces in the canonical prod profile
make prod

# Create shared .venv, build tantra wheel, and install Python packages editable
make prepare

# Run tests
make test
```

The `Makefile` at the workspace root defines the common tasks (always using the canonical `prod` profile — never bare `cargo build` or `--release`):

```text
make prod       # build all Rust workspaces (--profile prod -> target/prod)
make check      # cargo check + fmt + clippy across workspaces (--profile prod)
make test       # Rust + Python tests across submodules
make prepare    # shared .venv + maturin wheel + editable Python installs
make docs       # build tantra-docs with mkdocs --strict
```

## The Inner Loop

The development cycle depends on which layer you are working on.

### Rust core (`tantra-core`, `tantra-ledger`, `tantra-risk`, `tantra-runtime`, ...)

```bash
# Check a single workspace in prod profile
cargo check --workspace --profile prod

# Run tests for a specific crate
cargo test -p tantra-core --profile prod

# Run a filtered test
cargo test -p tantra-market-finance --profile prod -- calendar
```

### Python control plane & SDK packages

```bash
# Rebuild the Rust/PyO3 extension wheel in prod profile after Rust changes
cd tantra-ffi && ../.venv/bin/maturin develop --profile prod

# Run Python checks (ruff + mypy --strict + pytest)
../.venv/bin/ruff check . && ../.venv/bin/ruff format --check .
../.venv/bin/mypy --strict tantra_adapters tests
../.venv/bin/pytest -q tests
```

When you change Rust code in `tantra-ffi`, re-run `maturin develop --profile prod`. When you change only Python code in `tantra-adapters`, `tantra-data`, `tantra-strategies`, or `tantra-examples`, no rebuild is needed.

### Documentation (`tantra-docs/`)

```bash
cd tantra-docs
../.venv/bin/mkdocs serve
# -> http://localhost:8000
```

Live reload works for markdown changes. Changes to `mkdocs.yml` require
a restart.

## Pre-Commit & Verification Gates

Every change must satisfy `.agents/checklists/pre-commit-gate.md`:

- `cargo fmt --check` — Rust formatting
- `cargo clippy --workspace --all-targets --profile prod -- -D warnings` — Rust lints
- `ruff check .` & `ruff format --check .` — Python lints & formatting
- `mypy --strict` — Strict Python type checking
- `mkdocs build --strict` & `python scripts/verify_conformance.py --strict` — Docs conformance

## Testing

### Rust tests

All Rust tests live strictly in parallel `tests/` directories (`crates/<crate>/tests/` or `<repo>/tests/`). Inline `#[cfg(test)] mod tests` blocks inside `src/` are forbidden.

```bash
# All tests in a workspace
cargo test --workspace --profile prod

# A single crate with output
cargo test -p tantra-risk --profile prod -- --nocapture
```

### Python tests

```bash
pytest -q tests/
```

Test markers:

```python
@pytest.mark.live         # live broker integration tests (skipped unless TANTRA_LIVE_TESTS=1)
@pytest.mark.slow         # excluded from fast CI runs
@pytest.mark.integration  # requires a data catalog
```

### Tier & Dependency Tests

Tier rules (`L0`–`L6`) are enforced directly by Rust integration tests (e.g. `tantra-agent/crates/tantra-agent-chat/tests/dependency_rules.rs`) and workspace checks. See [Dependency Rules](dependency_rules.md) before adding a new internal dependency.

## Working with Brokers

Python broker ACL adapters live in `tantra-adapters`, while production Rust
order execution lives in `tantra-exec`. The Python adapter test suite is fully
offline by default (`MockTransport` + `PaperBroker`); live broker integration
tests are gated behind `@pytest.mark.live` and `TANTRA_LIVE_TESTS=1`. See
[Adapters Package](../api/adapters-package.md#testing-verification).

## Common Development Tasks

### Add a new indicator

See [Adding Indicators](adding_indicators.md).

### Add a new broker adapter

See [Adding Adapters](adding_adapters.md).

### Update the market calendar

The NSE market calendar lives in `tantra-core` and `tantra-market-finance`. Historical calendars are never mutated retroactively — add new holiday tables per year and update tests in `tests/`.

## CI

Workspace and per-repo GitHub Actions workflows enforce:

| Job | What it checks |
|---|---|
| `rust` | `fmt`, `clippy --profile prod -- -D warnings`, `cargo test --profile prod`, `cargo deny` |
| `python` | `ruff check`, `ruff format --check`, `mypy --strict`, `pytest -q` |
| `web` | `tsc --noEmit`, `eslint`, `vitest`, `next build` |
| `docs` | `mkdocs build --strict`, `verify_conformance.py --strict`, `gen_api_reference.py --check` |
