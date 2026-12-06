# Adapters Package (`tantra-adapters`)

The pluggable Python **Anti-Corruption Layer (ACL)** between Tantra's canonical domain and the wire formats of Indian brokers: a single installable package, `tantra-adapters`, exposing the `tantra_adapters` package with one module per broker — Dhan, Zerodha (Kite), Angel One, Upstox, Fyers, Kotak, and IIFL — plus async wheel contract wrappers (`BrokerWheelAdapter`) satisfying `tantra.adapters.base.Adapter`.

Every broker payload is translated into canonical models (`Quote`, `Bar`, `Tick`, `OrderRequest`, `Order`, `Position`, `Margin`) as exact `decimal.Decimal` values — **no `float` ever crosses the boundary**. Broker-specific structures never leak outward. For the Rust-side production adapters (feeds and execution in `tantra-market` / `tantra-exec`), see [Adapter Interface](../architecture/adapter_interface.md); for broker-by-broker practical differences, see [Brokers](../india/brokers.md).

> **Verification note.** Synced against `tantra-adapters` source on 2026-12-06. All 7 brokers are contract-certified, implement real OHLCV `get_bars`, `cancel_order` response parsing, WebSocket tick streaming, proactive per-API-key rate limiting, and wheel `Adapter` registration. Live Python order placement is **fail-closed** (`TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1` or `allow_live=True` required). Remaining open gaps: `0010` (Python/Rust mapping parity) and `0019` (example cleanup).

## Installation & Layout

```bash
pip install -e ./tantra-adapters   # requires Python >= 3.11, pydantic >= 2
```

Runtime dependencies are deliberately thin: `pydantic` (config models with `SecretStr`) and the optional `tantra` wheel (for `tantra.adapters` registry & contracts). The repo follows a 4-zone layout:

```text
tantra-adapters/
├── tantra_adapters/     # Zone 1: common / 7 broker modules / paper / registry / wheel_adapter
├── tests/                # Zone 2: offline contract certification (MockTransport & Hypothesis)
├── configs/              # Zone 3: paper + all 7 live TOML connection templates
├── examples/ scripts/    # Zone 4: fixture recorder & smoke/fuzz runners
└── docs/                 # design references, gaps, plans
```

## Quickstart

```python
from decimal import Decimal

from tantra_adapters import OrderRequest, OrderSide, OrderType, create_adapter
from tantra_adapters.common import BrokerCredentials, MockTransport
from tantra_adapters.dhan import DhanAdapter

# 1. Direct REST adapter (research / offline MockTransport)
transport = MockTransport()  # or UrllibTransport() / PooledHttpTransport() in production
dhan = DhanAdapter(
    transport=transport,
    credentials=BrokerCredentials(access_token="...", client_id="..."),
)
dhan.connect()

quote = dhan.get_quote("NSE:RELIANCE-EQ")
order = dhan.place_order(
    OrderRequest(
        instrument="NSE:RELIANCE-EQ",
        side=OrderSide.BUY,
        quantity=Decimal("10"),
        order_type=OrderType.LIMIT,
        limit_price=Decimal("2455.00"),
    )
)
positions = dhan.get_positions()
margin = dhan.get_margin()

# 2. Wheel-contract async adapter via entry-point registry (honours paper=True)
wheel_adapter = create_adapter("dhan", paper=True)
```

Adapters are constructed with an injected transport (`HttpTransport`, optional `WebSocketTransport`), optional `base_url` / `proxy_url` / `source_address`, an `InstrumentResolver`, and pydantic `BrokerCredentials` (`SecretStr` redacted).

## Canonical Models (`tantra_adapters.common.models`)

All models are `@dataclass(frozen=True, slots=True)` and self-validating in `__post_init__` — negative prices/quantities or naive timestamps raise `ValueError` at construction.

| Model | Financial / Time fields | Notes |
|-------|-------------------------|-------|
| `Quote` | `last_price` (required, positive), optional `change`/`open`/`high`/`low`/`close`, `volume`, `timestamp` (UTC/IST aware) | last-traded snapshot |
| `Bar` | `open`, `high`, `low`, `close` (required), optional `volume`, `interval`, `ts` (aware) | canonical OHLCV returned by `get_bars` |
| `Tick` | `last_price` (positive), `volume`, `ts` (aware) | canonical streaming tick |
| `OrderRequest` | `quantity`, `limit_price`, `trigger_price` | `LIMIT` orders require `limit_price` |
| `Order` | `quantity`, `filled_quantity`, `price` | broker-acknowledged state; `status` enum |
| `Position` | `quantity` (negative = short), `average_price`, optional P&L | canonical `EXCH:SYMBOL` |
| `Margin` | `available`, `used`, `total` | requires component fields; `currency` defaults to `"INR"` |

Enums follow Tantra ubiquitous language (`StrEnum`): `OrderSide` (`BUY`/`SELL`), `OrderType` (`LIMIT`/`MARKET`/`STOP_LIMIT`/`STOP_MARKET`), `TimeInForce` (`DAY`/`IOC`/`GTD`), `ProductType` (`DELIVERY`/`INTRADAY`/`MARGIN`/`COVER_ORDER`/`BRACKET_ORDER`), `OrderStatus` (`PENDING`, `OPEN`, `PARTIALLY_FILLED`, `COMPLETE`, `REJECTED`, `CANCELLED`).

## Zero Floats & Timezone Safety (`tantra_adapters.common.parse`)

- `as_decimal` accepts `Decimal`/`int`/`str` and **raises `TypeError` on `float`**.
- `require_decimal` / `optional_decimal` / `non_negative_decimal` refuse missing required fields (`MissingBrokerField`) rather than fabricating zeros.
- `parse_ts(value, naive_tz=IST)` and `today_ist(clock=...)` normalize naive exchange timestamps cleanly to IST (`+05:30`) and emit timezone-aware `datetime`s.
- `UrllibTransport` and `PooledHttpTransport` decode JSON numbers with `parse_float=Decimal`.

## Protocols, Transports & Rate Limiting (`common.protocols`, `common.transport`)

- `HttpTransport`, `WebSocketTransport`, and `InstrumentResolver` (`CatalogInstrumentResolver` over `tantra-data` Parquet/catalog) are `@runtime_checkable` `Protocol`s.
- `RateLimiterRegistry` enforces **proactive** per-`(broker, api_key)` token-bucket pacing with separate `orders` and `data` queues before HTTP calls are sent.
- `UrllibTransport` and `PooledHttpTransport` forward optional `proxy_url` and `source_address` for registered static egress IPs.
- `BaseRestAdapter.subscribe_ticks()` provides reconnect with exponential backoff, automatic channel resubscribe, periodic heartbeats, and bounded-queue `BackpressurePolicy` (`DROP_OLDEST`, `DROP_NEWEST`, `BLOCK`).
- `BaseRestAdapter.__init_subclass__` enforces a fail-closed live-order gate (`LiveOrdersDisabled` unless `allow_live=True` or `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1`), and idempotent order tagging (`encode_order_tag` matching Rust Base32 golden vectors) disables auto-retry on non-idempotent POSTs.

## Broker Modules (`tantra_adapters.<broker>`)

All seven brokers are implemented as modules of the single package, contract-tested with `MockTransport`, wrapped via `*PortAdapter` / `BrokerWheelAdapter` (`tantra_adapters.wheel_adapter`), and verified against `tantra.adapters.contract.verify_adapter_contract`:

| Broker | Module & class | Default base URL | Auth / Session policy | Contract tests |
|--------|----------------|------------------|-----------------------|----------------|
| Dhan | `dhan.DhanAdapter` | `https://api.dhan.co` | `access-token`, `client-id` (24h TTL) | `tests/test_dhan.py` |
| Zerodha | `zerodha.ZerodhaAdapter` | `https://api.kite.trade` | `token <api_key>:<access_token>` (06:00 IST expiry) | `tests/test_zerodha.py` |
| Angel One | `angelone.AngelOneAdapter` | `https://apiconnect.angelbroking.com` | `Bearer`, `X-ClientCode`, `X-ApiKey`, TOTP | `tests/test_angelone.py` |
| Upstox | `upstox.UpstoxAdapter` | `https://api.upstox.com/v2` | `Bearer` (03:30 IST expiry) | `tests/test_upstox.py` |
| Fyers | `fyers.FyersAdapter` | `https://api-t1.fyers.in/api/v3` | Raw `<access_token>` | `tests/test_fyers.py` |
| Kotak | `kotak.KotakAdapter` | `https://gw-napi.kotaksecurities.com/Orders/1.0` | `Bearer` | `tests/test_kotak.py` |
| IIFL | `iifl.IIFLAdapter` | `https://tools.iiflsec.com/a/equities/1.0` | `Bearer`, `client_id` | `tests/test_iifl.py` |

## Paper Broker & Fixture Replay (`tantra_adapters.paper`)

- **`PaperBroker(quotes, ...)`** — deterministic broker simulation with optional `order_book` depth, `slippage`, `latency_ms`, and seeded `reject_rate` risk-limit simulation.
- **`RecordingAdapter` / `ReplayingAdapter`** — records and deterministically replays JSONL call fixtures via lossless `common.codec` (`Decimal`, aware `datetime`, enums, dataclasses).

## Wheel Registry (`tantra_adapters.registry`)

```python
from tantra_adapters import register_builtin_adapters, create_adapter

registry = register_builtin_adapters()
adapter = create_adapter("zerodha", config=cfg)  # returns BrokerWheelAdapter (or Paper when config.paper=True)
```

All 7 brokers are also exposed in `[project.entry-points."tantra.adapters"]` pointing directly to `*PortAdapter` factories in `tantra_adapters.wheel_adapter` so `tantra.adapters.registry.AdapterRegistry` discovers and validates them automatically.

## Configuration (`common.config` + `configs/*.toml`)

`AdapterConfig` (pydantic) supports `broker`, `base_url`, `paper`, `proxy_url`, `source_address`, and `BrokerCredentials` (`SecretStr` for `access_token`, `api_secret`, `totp_seed`, `password`). Load via `AdapterConfig.from_toml(path)` or `AdapterConfig.load(...)` (which merges `TANTRA_<BROKER>_<FIELD>` and `*_FILE` env overrides with file-permission checks). All 8 templates (`paper`, `dhan`, `zerodha`, `angelone`, `upstox`, `fyers`, `kotak`, `iifl`) ship in `configs/*.toml`.

## Testing & Verification

```bash
cd tantra-adapters
make test    # pytest -q tests (offline MockTransport + Hypothesis + contract suite)
make check   # ruff check . && ruff format --check . && mypy --strict && pytest
```

## Remaining Limitations

- **Gap `0010`** *(deferred to Wave 4)*: Cross-language golden vector parity against `tantra-exec` Rust broker ACLs.
- **Gap `0019`** *(partial)*: `paper=True` routing is active in `create_adapter` and `AdapterConfig`; `tantra-examples` example script gate cleanup runs in Wave 2.

## Related

- [Adapters (`tantra.adapters`)](adapters.md) — wheel-level typed registry and role protocols.
- [Adding Adapters](../contributing/adding_adapters.md) — how to add an eighth broker module.
- [Brokers](../india/brokers.md) — broker API facts: auth styles, static IP, rate limits.
- [Adapter Configuration](../india/adapter_configuration.md) — credential sourcing and TOML templates.
- [Adapter Interface & Feeds](../architecture/adapter_interface.md) — the Rust-side feed/execution topology.
