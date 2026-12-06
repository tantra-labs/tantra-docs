# Broker Adapters

Tantra connects to Indian brokers through the adapters in the `tantra-adapters`
package. Each adapter is a module of that single package implementing the same
contract — both the synchronous REST protocol (`connect`, `disconnect`, `get_quote`,
`get_bars`, `place_order`, `cancel_order`, `get_positions`, `get_margin`) and the
async `BrokerWheelAdapter` wrapper (`tantra.adapters.base.Adapter`) — while the
underlying broker APIs differ in authentication, symbol format,
data granularity, rate limits, and regulatory constraints.

This document summarises the practical differences. The package itself is
documented in [Adapters Package](../api/adapters-package.md); configuration in
[Adapter Configuration](adapter_configuration.md).

*Last verified: 2026-12-06 (synced against `tantra-adapters` Wave 1 closure; re-check
against the brokers' own developer portals before relying on live limits or pricing).*

## Adapter Status

All seven brokers are **implemented, contract-certified, and entry-point registered**
as modules of the single `tantra-adapters` package: real OHLCV `get_bars`,
`cancel_order` response parsing, WebSocket tick streaming (`subscribe_ticks`),
headless TOTP/session expiry helpers (`SESSION_POLICIES`), proactive per-API-key
rate limiting (`RateLimiterRegistry`), and `InstrumentResolver` canonical `EXCH:SYMBOL`
mapping are all shipped. Live Python order placement is **fail-closed** (`LiveOrdersDisabled`
unless `allow_live=True` or `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1`).

| Broker | Module | Implemented | Contract-certified |
|--------|-----------------|-------------|--------------------|
| Zerodha | `tantra_adapters.zerodha` | Yes (REST + WS + OHLCV) | Yes (`tests/test_zerodha.py`) |
| Dhan | `tantra_adapters.dhan` | Yes (REST + WS + OHLCV) | Yes (`tests/test_dhan.py`) |
| Angel One | `tantra_adapters.angelone` | Yes (REST + WS + OHLCV) | Yes (`tests/test_angelone.py`) |
| Upstox | `tantra_adapters.upstox` | Yes (REST + WS + OHLCV) | Yes (`tests/test_upstox.py`) |
| Fyers | `tantra_adapters.fyers` | Yes (REST + WS + OHLCV) | Yes (`tests/test_fyers.py`) |
| Kotak | `tantra_adapters.kotak` | Yes (REST + WS + OHLCV) | Yes (`tests/test_kotak.py`) |
| IIFL | `tantra_adapters.iifl` | Yes (REST + WS + OHLCV) | Yes (`tests/test_iifl.py`) |

## The Primary Brokers

The brokers most commonly used by algorithmic traders in India:

| Broker | API | Auth | Sandbox | Market data |
|--------|-----|------|---------|-------------|
| Zerodha | Kite Connect | OAuth (daily) | No | Paid (₹500/mo) |
| Dhan | DhanHQ | Token | **Yes** | Paid |
| Angel One | SmartAPI | TOTP + API key | No | Included |
| Fyers | API v3 | OAuth | No | Included |
| Upstox | Uplink | OAuth (daily) | **Yes** | Included |
| Kotak | Kotak Neo | OAuth | No | Included |

## Dhan Adapter

Dhan (`tantra_adapters.dhan`, `DhanAdapter`) is a REST/WS adapter over DhanHQ
v2 with headers `access-token` and `client-id`. It maps canonical
`NSE`/`BSE`/`NFO`/`MCX` exchanges to Dhan segments (`NSE_EQ`, `BSE_EQ`,
`NSE_FNO`, `MCX_COMM`), order types to `LIMIT`/`MARKET`/`SL`/`SL_M`, and
delivery/intraday products to `CNC`/`INTRADAY`. Positions come back as net
quantity `buyQty - sellQty` (long positive), margin from `GET /v2/funds`,
and historical OHLCV bars from `/v2/charts/historical` / `/v2/charts/intraday`.

## Zerodha Adapter

Zerodha (`tantra_adapters.zerodha`, `ZerodhaAdapter`) connects to Kite Connect
with `Authorization: token <api_key>:<access_token>` headers:

- **Order vocabulary.** Products map to `CNC` (delivery) and `MIS` (intraday);
  order types to `LIMIT`/`MARKET`/`SL`/`SL-M`; `DAY`/`IOC` validity.
  Quantities and prices are serialized as exact decimal strings with Base32
  idempotency tags (`encode_order_tag`).
- **Candle history.** `get_bars` calls `GET /instruments/historical/{token}/{interval}`
  and parses `data.candles` into canonical `Bar`s (exact `Decimal` OHLC, volume,
  IST-aware timestamps).
- **Order submission.** `POST /orders/regular` with `variety=regular` and no
  automatic retry on non-idempotent POSTs.

Kite's high-throughput Rust binary ticker lives in `tantra-market` (see
[Adapter Interface](../architecture/adapter_interface.md)).

## The Static IP Requirement

SEBI requires a registered static IP for API-based order placement. This
is the single biggest practical constraint on live algorithmic trading
in India.

- **Upstox and Dhan** offer sandbox environments that sidestep the
  static IP requirement for testing.
- **Angel One and Zerodha** do not, which means their write paths can
  be tested only after registering a static IP with the broker.[reference:24]

`UrllibTransport`, `PooledHttpTransport`, and `AdapterConfig` accept optional
`proxy_url` and `source_address` parameters so requests can bind to your
registered egress IP. **Do backtesting and paper trading with `PaperBroker`,
and only enable live order placement after registering a static IP with your
broker and verifying current SEBI circulars.**

## Authentication Differences

Each broker handles auth differently:

- **Zerodha Kite Connect:** OAuth flow with a daily access token expiring at
  06:00 IST (`exchange_zerodha_request_token` SHA-256 checksum).
- **Dhan:** Token-based (24h TTL tracked in `SESSION_POLICIES`).
- **Angel One SmartAPI:** RFC 6238 TOTP + password two-factor authentication
  (`totp_code`, `login_angelone`).
- **Fyers:** OAuth v3 with token refresh.
- **Upstox:** OAuth with daily expiry at 03:30 IST.

Credentials are supplied through `BrokerCredentials` (`SecretStr` fields) or
`TANTRA_<BROKER>_<FIELD>` / `*_FILE` environment overrides; see
[Adapter Configuration](adapter_configuration.md). Thread-safe single-flight
token refresh (`build_refresh()` + `TokenSession`) coordinates concurrent workers,
while the Rust-side session gateway lives in
[headless auth](../architecture/adapter_interface.md#32-headless-authentication-tantra-exec-auth).

## Data Granularity

| Broker | Live depth | Historical (intraday) | Historical (daily) |
|---|---|---|---|
| Zerodha | 5 levels | 1-min (paid) | From inception |
| Dhan | 5, 20, 200 levels | 1-min, 5-year window | From inception |
| Angel One | 5 levels | 1-min | From inception |
| Fyers | 5, 50 on separate feed | 1-min from mid-2017 | From inception |
| Upstox | 5, 30 on paid tier | 1-min | From 2000 |

[reference:25]

For options strategies, broker historical windows are often limited.
Supplement with NSE bhavcopy archives or your `tantra-data` Parquet lakehouse.

## Order Update Notifications

Brokers deliver order status updates through **postback webhooks** and
**WebSocket streams**.

| Broker | Postback | WebSocket |
|---|---|---|
| AliceBlue | Yes | Yes |
| Upstox | Yes | Yes |
| Fyers | Yes | Yes |
| Dhan | Yes | Yes |
| Zerodha | — | Yes |
| Angel One | — | Yes |

[reference:26]

Python `subscribe_ticks` uses `WebSocketTransport` with reconnect backoff,
automatic resubscribe, and bounded `BackpressurePolicy` queues; pull-based
`get_orders` / `reconcile_order` handle order-book reconciliation.

## Brokerage Defaults

Tantra's cost model (`tantra-market-finance`) ships with per-broker brokerage
defaults:

| Broker | Equity delivery | Equity intraday | F&O |
|---|---|---|---|
| Zerodha | ₹0 | ₹20 or 0.03% | ₹20 per order |
| Dhan | ₹0 | ₹20 or 0.03% | ₹20 per order |
| Angel One | ₹0 | ₹20 or 0.03% | ₹20 per order |
| Fyers | ₹0 | ₹20 or 0.03% | ₹20 per order |
| Upstox | ₹0 | ₹20 or 0.05% | ₹20 per order |

Verify against each broker's current pricing schedule before live deployment.

## Rate Limits

All Indian broker APIs impose per-key rate limits (e.g., Zerodha 3 orders/s,
Dhan 25 req/s, Angel One 3 historical req/s). `tantra_adapters.common.transport.RateLimiterRegistry`
enforces **proactive** per-`(broker, api_key)` token-bucket pacing with
separate `orders` and `data` queues, mirroring the Rust token-bucket limiter in
[`tantra-exec`](../architecture/adapter_interface.md#33-token-bucket-rate-limiter-tantra-exec-ratelimit).

## Adding a New Broker

New brokers are added as **modules of the single package**: subclass
`BaseRestAdapter` in `tantra_adapters/<broker>.py`, translate wire→canonical with
exact `Decimal`s, add `tests/test_<broker>.py` against `MockTransport`, add a
`*PortAdapter` in `wheel_adapter.py`, register under `[project.entry-points."tantra.adapters"]`
and `BROKER_ADAPTERS`, and add `configs/<broker>.toml`. See
[Adding Adapters](../contributing/adding_adapters.md).

## Source of Truth

- Broker developer portals and API specifications.
- Current SEBI retail algorithmic trading circulars and exchange notices.
- Broker pricing schedules for brokerage and statutory charges.
