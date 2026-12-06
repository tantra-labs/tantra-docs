# Security, Auth, CORS & TLS Reverse Proxy

Tantra's runtime enforces **fail-closed** security defaults at socket bind time, authentication middleware, CORS configuration, and Python live-order dispatch.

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

## 4. TLS Termination & Reverse Proxy (Nginx / Caddy)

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

## 5. Secrets & Credential Hygiene

- Store broker credentials in `chmod 0600` TOML files or `*_FILE` environment secret mounts; `AdapterConfig.from_toml` refuses group/world-readable files holding non-placeholder secrets.
- Never place bearer tokens in query parameters (`?token=...`); authenticate WebSockets via `Authorization: Bearer ...` headers or BFF proxy injection.
- Live orders in `tantra-adapters` are gated behind `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1` (defaults to `LiveOrdersDisabled`).
