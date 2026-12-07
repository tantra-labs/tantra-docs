# Security, Auth, CORS & TLS Reverse Proxy

Tantra's runtime enforces **fail-closed** security defaults at socket bind time, authentication middleware, CORS configuration, the `tantra-ui-web` BFF proxy, and Python live-order dispatch.

## 1. Fail-Closed Non-Loopback Bind

`tantra serve` binds `127.0.0.1:8000` by default. If `--addr` resolves to a non-loopback IP without authentication configured (`--tokens-file` or JWT validators), **startup fails immediately** with `StartupError::UnauthenticatedNonLoopback`.

Only automated test harnesses on isolated networks may bypass this with `--allow-insecure-bind` or `TANTRA_ALLOW_INSECURE_BIND=1` (`true`/`yes`/`on`). Never use this override in production.

## 2. Bearer Token Auth (`--tokens-file`)

Pass `--tokens-file /etc/tantra/tokens.toml` with restrictive permissions (`chmod 0600`):

```toml
# /etc/tantra/tokens.toml
[[tokens]]
id = "trader-alice"
token = "replace-with-high-entropy-secret"
scopes = ["read", "trade", "research"]

[[tokens]]
id = "observer-ro"
token = "replace-with-read-only-secret"
scopes = ["read"]
```

When auth is enabled:

- Every `/api/v2/*` route (except public `/api/v2/health`, `/api/v2/capabilities`, `/api/v2/openapi.json`, and `/docs`) requires `Authorization: Bearer <token>`.
- Routes require their declared scope (`read`, `trade`, `admin`, `research`, or `any token`).
- Caller identity (`id`) scopes `/profile`, `/portfolio`, `/trade-journal/*`, `/ws/chat`, and `/api/v2/stream` order/fill events.
- JWT authentication (`JwtConfig`) validates `exp`, `nbf`, `aud`, and `iss` claims via `jsonwebtoken` when configured on the runtime.

## 3. CORS Policy

CORS headers are **not sent** unless `--cors-origin <origin>` is explicitly passed:

- Repeat `--cors-origin` for each allowed web origin (e.g. `https://app.example.com`).
- Wildcard `*` and malformed origins are rejected at startup.
- Authenticated origins explicitly allow the `Authorization` header for bearer tokens.

## 4. Web BFF (`tantra-ui-web`), CSP & Error-Boundary Hardening

`tantra-ui-web` isolates browser traffic from internal runtime topology via its Next.js App Router BFF handlers (`/api/runtime/*`, `/api/chat`, `/api/acp`, `/api/acp/permission`, `/api/stream/research`):

- **Local Fail-Closed Auth Gate (`TANTRA_REQUIRE_AUTH=1`)**: When enabled, all five BFF entrypoints reject requests lacking an `Authorization` header with HTTP `401` before attempting an upstream connection.
- **Authorization & Header Allow-List**: Upstream HTTP requests forward only allow-listed headers (`authorization`, `content-type`, `accept`, `idempotency-key`), and WebSocket BFF routes (`/api/chat`, `/api/acp`, `/api/stream/research`) pass `Authorization` in the server-side WebSocket handshake—never in query parameters. `/api/acp/permission` binds pending tool approvals to an owner hash derived from the caller's `Authorization` header and rejects cross-caller resolution with `403`.
- **Bounded Bodies, Timeouts & Cancel Cleanup**: BFF routes cap incoming request bodies at `4 MiB` (`4096` bytes for `/api/acp/permission`) via streaming byte reads (`413` on overflow), enforce `30s` HTTP / `90s` idle / `300s` overall timeouts (`15s` ACP handshake), and close upstream WebSockets immediately on client abort or `ReadableStream.cancel()`.
- **No Internal Topology Leaks**: Configuration (`500 runtime_not_configured`), connectivity (`502 runtime_unreachable`), and timeout (`504 runtime_timeout`) responses return generic JSON error envelopes and never echo internal hostnames or port numbers to browser clients.
- **Security Headers & CSP (`next.config.ts`)**: All routes serve:
  - `Content-Security-Policy`: `default-src 'self'`, `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'` (required for WASM indicators), `connect-src 'self' ws: wss:` (plus `localhost`/`127.0.0.1` only in non-production), `object-src 'none'`, `frame-ancestors 'none'`.
  - `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Permissions-Policy: camera=(), microphone=(self), geolocation=()`.

## 5. TLS Termination & Reverse Proxy (Nginx / Caddy)

`tantra serve` does not terminate TLS in-process. In multi-host or internet-facing deployments, terminate TLS 1.3 at a reverse proxy on the same host and proxy to `127.0.0.1:8000` with WebSocket upgrade headers for `/api/v2/stream` and `/ws/chat` plus buffering disabled for SSE (`/api/v2/backtests/{id}/events`):

```nginx
server {
    listen 443 ssl http2;
    server_name api.tantra.internal;

    ssl_certificate     /etc/letsencrypt/live/api.tantra.internal/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.tantra.internal/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket upgrade (/api/v2/stream, /ws/chat)
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Disable buffering for SSE (/api/v2/backtests/*/events)
        proxy_buffering off;
        proxy_read_timeout 3600s;
    }
}
```

## 6. Secrets & Credential Hygiene

- Store broker credentials in `chmod 0600` TOML files or `*_FILE` environment secret mounts; `AdapterConfig.from_toml` refuses group/world-readable files holding non-placeholder secrets.
- Never place bearer tokens in query parameters (`?token=...`); authenticate WebSockets via `Authorization: Bearer ...` headers or BFF proxy injection.
- Live orders in `tantra-adapters` are gated behind `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1` (defaults to `LiveOrdersDisabled`).
