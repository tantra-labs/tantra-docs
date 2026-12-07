# Service Installation, Upgrades & Rollback

`tantra serve` boots the pure-Rust HTTP/WebSocket runtime (`tantra-runtime-api-rest`) built into the `tantra` binary (`tantra-ui/target/prod/tantra`). It loads market bar files once at startup and runs until `SIGINT` or `SIGTERM`, draining active bar pumps and connections cleanly before exiting.

The web studio (`tantra-ui-web`) ships as a standalone Next.js server (`output: "standalone"`) with a multi-stage [`Dockerfile`](https://github.com/tantra-labs/tantra-ui-web/blob/main/Dockerfile) that proxies browser REST, WebSocket, chat, and ACP traffic to `tantra serve` through its server-side BFF routes.

## 1. Binary & Directory Layout

Build the canonical `prod` binary in the superproject (never bare `cargo build --release`):

```bash
make prod
sudo install -m 0755 tantra-ui/target/prod/tantra /usr/local/bin/tantra
```

Create a dedicated non-root service account and state directories:

```bash
sudo useradd --system --home-dir /var/lib/tantra --shell /usr/sbin/nologin tantra
sudo install -d -o tantra -g tantra -m 0750 \
  /var/lib/tantra \
  /var/lib/tantra/bars \
  /var/lib/tantra/profiles \
  /var/lib/tantra/portfolios \
  /var/lib/tantra/journals \
  /var/lib/tantra/audit \
  /etc/tantra
```

Always pass explicit `--profiles-dir`, `--portfolios-dir`, `--journals-dir`, and `TANTRA_HOME` so state paths never depend on the service working directory.

## 2. `systemd` Service Unit

Create `/etc/systemd/system/tantra-serve.service`:

```ini
[Unit]
Description=Tantra Runtime API Server (Paper/Live Gateway)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=tantra
Group=tantra
WorkingDirectory=/var/lib/tantra
EnvironmentFile=/etc/tantra/tantra.env
ExecStart=/usr/local/bin/tantra serve /var/lib/tantra/bars \
  --addr 127.0.0.1:8000 \
  --profiles-dir /var/lib/tantra/profiles \
  --portfolios-dir /var/lib/tantra/portfolios \
  --journals-dir /var/lib/tantra/journals \
  --tokens-file /etc/tantra/tokens.toml
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
KillSignal=SIGTERM
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/var/lib/tantra

[Install]
WantedBy=multi-user.target
```

Enable and inspect:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now tantra-serve
sudo systemctl status tantra-serve
journalctl -u tantra-serve -f
```

## 3. Container / Compose Pattern

When running in containers, pair `tantra-runtime` with the standalone `tantra-ui-web` BFF container behind a TLS-terminating reverse proxy and mount explicit volumes for immutable bars, mutable state, and secrets:

```yaml
services:
  tantra-runtime:
    image: tantra-runtime:v0.1.0
    command:
      - tantra
      - serve
      - /data/bars
      - --addr=0.0.0.0:8000
      - --profiles-dir=/state/profiles
      - --portfolios-dir=/state/portfolios
      - --journals-dir=/state/journals
      - --tokens-file=/run/secrets/tokens.toml
    environment:
      TANTRA_HOME: /state/home
      TANTRA_DATABASE_URL: sqlite:///state/tantra.db
      TANTRA_LOG_LEVEL: info
    volumes:
      - ./bars:/data/bars:ro
      - tantra_state:/state
      - ./tokens.toml:/run/secrets/tokens.toml:ro
    ports:
      - "127.0.0.1:8000:8000"

  tantra-ui-web:
    build:
      context: ./tantra-ui-web
      dockerfile: Dockerfile
    depends_on:
      - tantra-runtime
    environment:
      NODE_ENV: production
      PORT: "3000"
      HOSTNAME: "0.0.0.0"
      TANTRA_RUNTIME_URL: http://tantra-runtime:8000
      TANTRA_REQUIRE_AUTH: "1"
    ports:
      - "127.0.0.1:3000:3000"
```

Key deployment rules for `tantra-ui-web`:

- **Do not bake `NEXT_PUBLIC_TANTRA_RUNTIME_URL` into production images.** `tantra-ui-web` resolves `TANTRA_RUNTIME_URL` at request time (`getRuntimeUrl()`), allowing one image to be promoted across staging and production. In `NODE_ENV=production`, omitting `TANTRA_RUNTIME_URL` fails fast with HTTP `500` (`runtime_not_configured`) instead of falling back to `localhost`.
- **Copy static & WASM assets explicitly when launching standalone outside Docker.** Because `outputFileTracingIncludes` pre-creates `.next/standalone/public/wasm/`, merge `public/.` rather than nesting a `public/public` directory:
  ```bash
  npm run build
  cp -r public/. .next/standalone/public/
  mkdir -p .next/standalone/.next
  cp -r .next/static/. .next/standalone/.next/static/
  TANTRA_RUNTIME_URL=http://127.0.0.1:8000 TANTRA_REQUIRE_AUTH=1 NODE_ENV=production \
    node .next/standalone/server.js
  ```
- **Non-loopback runtime binding:** binding `0.0.0.0:8000` inside `tantra-runtime` requires `--tokens-file` (or JWT auth); otherwise startup fails closed (see [Security & Auth](security-auth.md)).

## 4. Zero-Risk Upgrade & Rollback Procedure

1. **Snapshot state before upgrading**: back up `TANTRA_DATABASE_URL`, `/var/lib/tantra/{profiles,portfolios,journals}`, and `/var/lib/tantra/audit` (see [Persistence & Backups](persistence-backup.md)).
2. **Stage the previous binary**: keep the prior `/usr/local/bin/tantra.prev` and note the git commit SHA.
3. **Drain and swap**:
   ```bash
   sudo cp /usr/local/bin/tantra /usr/local/bin/tantra.prev
   sudo install -m 0755 tantra-ui/target/prod/tantra /usr/local/bin/tantra
   sudo systemctl restart tantra-serve
   ```
4. **Verify readiness**:
   ```bash
   curl -fsS http://127.0.0.1:8000/api/v2/health
   curl -fsS http://127.0.0.1:8000/api/v2/capabilities | head -c 400
   curl -fsS http://127.0.0.1:3000/api/health
   ```
5. **Rollback if health or contract checks fail**:
   ```bash
   sudo mv /usr/local/bin/tantra.prev /usr/local/bin/tantra
   sudo systemctl restart tantra-serve
   ```
   If a database schema migration ran during the failed upgrade, restore the pre-upgrade database backup before starting the older binary.
