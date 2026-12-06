# Adapters (`tantra.adapters`): Typed Registry & Contract

The `tantra` wheel (`tantra-ffi/python/tantra/adapters/`) defines the canonical Python adapter protocols (`tantra.adapters.base`), capability descriptors (`tantra.adapters.capabilities`), entry-point registry (`tantra.adapters.registry`), and contract verification suite (`tantra.adapters.contract`).

Concrete broker implementations live in the companion [`tantra-adapters`](adapters-package.md) distribution, which advertises all seven Indian brokers and the paper simulator under the `tantra.adapters` entry-point group. See also [Adapter Interface](../architecture/adapter_interface.md) and [Wheel API Reference — `tantra.adapters`](python/reference.md#typed-adapter-registry-contracts-tantraadapters).

## Roles and Client Protocols

`Adapter` is the lifecycle facade (`capabilities()`, `connect()`, `disconnect()`, `session()`, `is_connected()`). Two role protocols define what an adapter supports:

| Protocol | Methods |
|---|---|
| `MarketDataAdapter` | `instruments`, `search_instruments`, `quote`, `depth`, `historical_bars`, `subscribe`, `unsubscribe` |
| `ExecutionAdapter` | `place_order`, `modify_order`, `cancel_order`, `cancel_all`, `order_status`, `orders`, `trades`, `positions`, `holdings`, `funds`, `margin` |

`MarketDataClient`, `ExecutionClient`, and `FullAdapterClient` combine the lifecycle members (`name`, `capabilities`, `connect`, `disconnect`, `is_connected`, `session`) with one or both roles. All protocols are `@runtime_checkable`.

## Creating a Typed Adapter

`create_market_data`, `create_execution`, and `create_full` build an adapter by name, verify its role structurally, and return it typed:

```python
from tantra.adapters import (
    default_registry,
    resolve_execution_adapter,
    resolve_market_data_adapter,
)

registry = default_registry()
md = registry.create_market_data("zerodha", config=...)
await md.connect()
found = await md.search_instruments("INFY")

# Module-level shortcuts over default_registry():
exec_client = resolve_execution_adapter("paper")
md_client = resolve_market_data_adapter("dhan", config=...)
```

Errors (all in `tantra.adapters.errors`):

- `AdapterNotFound` if no adapter is registered under `name` (the message lists installed adapters).
- `AdapterError` if the factory does not return an `Adapter` or does not satisfy the requested role.
- `CapabilityError` if an adapter refuses an unsupported operation before sending a request.
- `SessionError` / `SessionExpired` on expired or invalid broker session tokens.

## Structural Role Checks vs Runtime Capabilities

The registry role check uses `isinstance(adapter, MarketDataClient)` (or `ExecutionClient` / `FullAdapterClient`) against `@runtime_checkable` `Protocol`s, verifying that required methods and attributes exist. Individual operations also enforce declared `AdapterCapabilities` at call time via `CapabilityError`.
