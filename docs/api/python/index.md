# Tantra Python API Reference

The Tantra Labs Python ecosystem provides quantitative research, broker ACL adapters, and strategy authoring over the high-performance Rust actor and SEBI pre-trade risk engine.

---

## 1. Core Python Packages

| Package | Repository | Description |
| :--- | :--- | :--- |
| `tantra` (`tantra-ffi`) | [`tantra-ffi`](https://github.com/tantra-labs/tantra-ffi) | PyO3 native extension & pure-Python SDK (`Strategy`, `run`, `tantra.backtest.session`, `tantra.client`, `tantra.adapters`, `Decimal`/Arrow zero-copy bridges, SEBI `RiskEngine`). See [Wheel API Reference](reference.md). |
| `tantra_strategies` | [`tantra-strategies`](https://github.com/tantra-labs/tantra-strategies) | Quantitative strategy authoring SDK, indicator library (SMA, EMA, RSI, ATR, MACD), signal generation, portfolio sizing, and step chaining. |
| `tantra_adapters` | [`tantra-adapters`](https://github.com/tantra-labs/tantra-adapters) | Broker ACL SDK: one package, 7 broker modules (Dhan, Zerodha, Angel One, Upstox, Fyers, Kotak, IIFL), canonical `Decimal` models over injected REST/WS transports, deterministic `PaperBroker` + fixture replay. See [Adapters Package](../adapters-package.md). |
| `tantra_data` | [`tantra-data`](https://github.com/tantra-labs/tantra-data) | Historical Parquet lakehouse data catalogs, partition management, point-in-time universe resolvers, and tick storage. |
| `tantra_examples` | [`tantra-examples`](https://github.com/tantra-labs/tantra-examples) | Production-ready reference strategies: NIFTY/BankNIFTY options selling, equity momentum, and statistical arbitrage. |

---

## 2. Strategy Authoring Quickstart (`tantra` Wheel)

```python
from decimal import Decimal

from tantra import Bar, EMA, SMA, Strategy, instrument_id, run


class DualMovingAverageStrategy(Strategy):
    def __init__(self, fast_period: int = 10, slow_period: int = 30) -> None:
        super().__init__()
        self.fast_sma = SMA(fast_period)
        self.slow_ema = EMA(slow_period)
        self.in_position = False

    def on_bar(self, bar: Bar) -> None:
        fast = self.fast_sma.add(bar.close)
        slow = self.slow_ema.add(bar.close)
        if fast is None or slow is None:
            return

        if fast > slow and not self.in_position:
            self.buy("RELIANCE.NSE", Decimal("10"))
            self.in_position = True
        elif fast < slow and self.in_position:
            self.sell("RELIANCE.NSE", Decimal("10"))
            self.in_position = False


bars = [
    Bar(
        instrument_id("RELIANCE.NSE"),
        Decimal("2450"),
        Decimal("2460"),
        Decimal("2445"),
        Decimal("2455"),
        Decimal("1000"),
        "2026-01-15T09:15:00+05:30",
    ),
]
result = run(DualMovingAverageStrategy(fast_period=1, slow_period=2), bars, algo_id="dual-ma")
print(result.summary())
```

---

## 3. High-Performance Client & In-Process Router

For interacting with an in-process dataset or a running `tantra serve` `/api/v2` server:

```python
from tantra.client import Client

# Connect to in-process Parquet lakehouse catalog
client = Client.inproc(data_dir="./bars")

# Query screener scan across NIFTY 50 universe
results = client.screener_scan(universe=["RELIANCE.NSE", "INFY.NSE", "TCS.NSE"], tf="1m")
for row in results["rows"]:
    print(row["instrument_id"], row["metrics"])
```

---

## 4. Generated Top-Level Exports (`tantra`)

See [Wheel API Reference](reference.md) for the full module-by-module generated reference (`tantra._tantra`, `tantra.backtest.session`, `tantra.client`, `tantra.strategy`, `tantra.adapters`).

::: tantra
    options:
      show_root_heading: true
      show_submodules: false
      members_order: source
      heading_level: 3
