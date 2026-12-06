# Persistence, Backups & Audit WAL

Production deployments must externalize mutable state onto durable storage and maintain verifiable backups of both operational state and execution audit logs.

## 1. State Inventory & Storage Backends

| State Artifact | Mechanism | Default Path / Backend | Durability Notes |
|---|---|---|---|
| **Dossiers, Portfolios, Chat Sessions** | `tantra-runtime-persistence` (SQLx) | `TANTRA_DATABASE_URL` (`sqlite://` or `postgres://`) | Required for restart-safe chat/portfolio/dossier history |
| **User Profiles & Portfolios (JSON stores)** | File store | `--profiles-dir`, `--portfolios-dir` | Per-caller JSON files; mount on durable volume |
| **Backtest & Sweep Run Journals** | NDJSON event logs | `--journals-dir` | Append-only per-run `events.ndjson` (supports SSE `resume_from_seq`) |
| **Scheduled Jobs & Approvals** | JSON registry | `TANTRA_JOBS_PATH` / `$TANTRA_HOME/jobs.json` | Single-node file persistence; use DB backing for multi-replica |
| **Execution Audit WAL** | `tantra-exec-audit` | Local fsynced hash-chained JSONL WAL | SHA-256 hash-chained records; must be backed up & retained per SEBI circular |
| **Market Bar Lakehouse** | Parquet files / DuckDB catalog | `<DATA_DIR>` (`SYMBOL.EXCHANGE.parquet`) | Read-only during `tantra serve` |

## 2. Database Configuration (`TANTRA_DATABASE_URL`)

For single-node deployments, point `TANTRA_DATABASE_URL` at a SQLite file on a backed-up volume:

```bash
export TANTRA_DATABASE_URL="sqlite:///var/lib/tantra/tantra.db?mode=rwc"
```

For multi-replica or HA deployments, use PostgreSQL with TLS:

```bash
export TANTRA_DATABASE_URL="postgres://tantra:SECRET@db.internal:5432/tantra?sslmode=require"
```

## 3. Backup & Restore Runbook

### Hot Backup (SQLite + State Directories + Audit WAL)

Use `sqlite3 .backup` (never copy an open SQLite WAL file with plain `cp`):

```bash
BACKUP_DIR="/var/backups/tantra/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"

# 1. Consistent online SQLite snapshot
sqlite3 /var/lib/tantra/tantra.db ".backup '$BACKUP_DIR/tantra.db'"

# 2. Snapshot profiles, portfolios, journals, and hash-chained audit WAL
rsync -a /var/lib/tantra/profiles/   "$BACKUP_DIR/profiles/"
rsync -a /var/lib/tantra/portfolios/ "$BACKUP_DIR/portfolios/"
rsync -a /var/lib/tantra/journals/   "$BACKUP_DIR/journals/"
rsync -a /var/lib/tantra/audit/      "$BACKUP_DIR/audit/"
```

For PostgreSQL, use `pg_dump --format=custom --file="$BACKUP_DIR/tantra.pgdump" "$TANTRA_DATABASE_URL"`.

### Audit WAL Integrity & Off-Box Shipping

- Ship closed daily audit WAL segments to immutable object storage (e.g. S3 Object Lock / WORM archive) at end of trading day (post-15:45 IST).
- Never truncate or rewrite active hash-chained audit WAL files in place; verify hash chain continuity after restore.

### Restore Procedure

```bash
sudo systemctl stop tantra-serve
sudo sqlite3 /var/lib/tantra/tantra.db ".restore '$BACKUP_DIR/tantra.db'"
sudo rsync -a --delete "$BACKUP_DIR/profiles/"   /var/lib/tantra/profiles/
sudo rsync -a --delete "$BACKUP_DIR/portfolios/" /var/lib/tantra/portfolios/
sudo rsync -a "$BACKUP_DIR/audit/"               /var/lib/tantra/audit/
sudo chown -R tantra:tantra /var/lib/tantra
sudo systemctl start tantra-serve
```

After restarting in live mode, always reconcile open orders and net positions against the broker order book before resuming automated strategy execution.
