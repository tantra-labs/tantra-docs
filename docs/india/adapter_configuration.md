# Adapter Configuration

How the broker adapters in `tantra-adapters` are configured: constructor injection, the pydantic `AdapterConfig`/`BrokerCredentials` models (`SecretStr`), `configs/*.toml` templates and `AdapterConfig.from_toml`/`load`, paper mode, egress binding, and credential handling. For the package overview see [Adapters Package](../api/adapters-package.md); for broker differences see [Brokers](brokers.md); for the Rust production adapters see [Adapter Interface](../architecture/adapter_interface.md).

> Synced against `tantra-adapters` source on 2026-12-06.

## What Is Implemented

All seven brokers live in **one package** (`tantra-adapters`, import name `tantra_adapters`) and are contract-certified against `MockTransport` as well as wrapped as async `BrokerWheelAdapter`s for `tantra.adapters`:

| Broker | Module | Implemented | Contract-certified |
|---|---|---|---|
| Dhan | `tantra_adapters.dhan` | Yes (REST + WS + historical bars) | Yes (`tests/test_dhan.py`) |
| Zerodha (Kite) | `tantra_adapters.zerodha` | Yes (REST + WS + historical bars) | Yes (`tests/test_zerodha.py`) |
| Angel One | `tantra_adapters.angelone` | Yes (REST + WS + historical bars) | Yes (`tests/test_angelone.py`) |
| Upstox | `tantra_adapters.upstox` | Yes (REST + WS + historical bars) | Yes (`tests/test_upstox.py`) |
| Fyers | `tantra_adapters.fyers` | Yes (REST + WS + historical bars) | Yes (`tests/test_fyers.py`) |
| Kotak | `tantra_adapters.kotak` | Yes (REST + WS + historical bars) | Yes (`tests/test_kotak.py`) |
| IIFL | `tantra_adapters.iifl` | Yes (REST + WS + historical bars) | Yes (`tests/test_iifl.py`) |

## Constructor Injection

Adapters take transports, egress bindings, and credentials explicitly — no implicit environment reads inside `__init__`:

```python
from tantra_adapters.common import BrokerCredentials, MockTransport, UrllibTransport
from tantra_adapters.dhan import DhanAdapter

dhan = DhanAdapter(
    transport=UrllibTransport(timeout=15.0, proxy_url=None, source_address=None),
    base_url=None,
    credentials=BrokerCredentials(
        access_token="...",   # converted to SecretStr
        client_id="...",
    ),
)
```

Live Python order placement (`place_order`, `modify_order`, `cancel_order`) is **fail-closed**: it raises `LiveOrdersDisabled` unless `allow_live=True` is passed or `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1` is set in the environment.

## Pydantic Config Models (`tantra_adapters.common.config`)

```python
class BrokerCredentials(BaseModel):
    api_key: str = ""
    access_token: SecretStr = SecretStr("")
    client_id: str = ""
    api_secret: SecretStr = SecretStr("")
    totp_seed: SecretStr = SecretStr("")
    password: SecretStr = SecretStr("")

class AdapterConfig(BaseModel):
    broker: str
    base_url: str | None = None
    paper: bool = False
    proxy_url: str | None = None
    source_address: str | None = None
    credentials: BrokerCredentials = BrokerCredentials()
```

Secret fields use `pydantic.SecretStr` (`validate_assignment=True`) so `repr()`, `str()`, logs, and error messages never disclose raw secrets.

## Zone 3 TOML Templates & Loader

All 8 templates ship under `tantra-adapters/configs/`: `paper.toml`, `dhan.toml`, `zerodha.toml`, `angelone.toml`, `upstox.toml`, `fyers.toml`, `kotak.toml`, and `iifl.toml` (parse-verified by `tests/test_config.py`).

```toml
# configs/zerodha.toml (copy to adapter.toml, chmod 600, fill from secret store)
broker = "zerodha"
paper = false
# base_url = "https://api.kite.trade"
# source_address = "203.0.113.10"

[credentials]
api_key = "YOUR_API_KEY"
access_token = "YOUR_ACCESS_TOKEN"
client_id = ""
```

Load via:

- `AdapterConfig.from_toml(path)` — parses TOML and refuses group/world-readable files (`mode & 0o077 != 0`) that contain non-placeholder secrets.
- `AdapterConfig.load(path)` — loads TOML and overlays `TANTRA_<BROKER>_<FIELD>` environment variables (`TANTRA_<BROKER>_<FIELD>_FILE` takes precedence over plain env vars).

## Paper Mode

- **Registry-routed paper mode**: `create_adapter("zerodha", config=cfg)` or `create_adapter("dhan", paper=True)` routes through `PaperBroker` whenever `paper=True` on the call or `AdapterConfig`.
- **Deterministic `PaperBroker`**: `tantra_adapters.paper.PaperBroker` fills orders with exact `Decimal` arithmetic and supports optional depth (`order_book`), `slippage`, `latency_ms`, and seeded rejections (`reject_rate`/`reject_seed`).

## Registry Resolution

All seven brokers register under the `tantra.adapters` entry-point group in `pyproject.toml` and via `tantra_adapters.registry.register_builtin_adapters()` / `create_adapter()`. Naming an unknown broker raises `AdapterNotFound` rather than silently falling back to paper mode.

## Verification

```bash
cd tantra-adapters
make test    # pytest -q tests (offline, MockTransport + contract suite)
make check   # ruff + mypy --strict + pytest
```
