# Cursor — MCP Connection Guide

Cursor connects to the Tantra MCP gateway over the stdio transport.

## Configure

```bash
tantra mcp config --client cursor
```

This writes `.cursor/mcp.json` in the current project workspace:

```json
{
  "mcpServers": {
    "tantra": {
      "command": "tantra",
      "args": ["mcp", "--stdio"],
      "env": {
        "TANTRA_LOG": "info",
        "TANTRA_WORKSPACE": "/path/to/workspace"
      }
    }
  }
}
```

The `env` block is optional. `TANTRA_LOG` controls server logging verbosity and
`TANTRA_WORKSPACE` overrides the workspace root the server resolves data against.

## Verify

1. Check `tools/list` in Cursor's MCP panel — the `tantra` server should show 22 tools.
2. Query the catalog:

```bash
tantra tools search "GARCH volatility"
```

3. Run a first tool:

```bash
tantra tools call tantra_garch_volatility '{"returns": ["0.001", "-0.002", "0.003", "0.001"], "forecast_horizon": 5}'
```

Every response is a `tantra/result/v1` envelope (see the [Universal Result
Protocol](../result_protocol.md)).

## HTTP transport (remote gateway)

Besides stdio, the runtime serves the same tool gateway over HTTP at `POST /api/v2/mcp`.
Start the server with bearer-token auth (`tantra serve --tokens-file <file>`) and point Cursor's
HTTP MCP URL at `http://127.0.0.1:8000/api/v2/mcp` (adjust host and port) with the header
`Authorization: Bearer <token>`. Check Cursor's own documentation for the exact config keys.

- `initialize` returns an `Mcp-Session-Id` response header. Send that header on every later call;
  sessions are caller-scoped, so another token cannot use or close them.
- `DELETE /api/v2/mcp` with the header closes the session.
- Each caller has a session quota; excess `initialize` calls are refused with 503.
- The `--approval-queue` flag is pending (tantra-ui gap 0013) and not yet available.

The chat agent is also reachable over the Agent Client Protocol as a WebSocket at
`GET /api/v2/acp` (same bearer auth). Details: [MCP Gateway reference](../mcp_gateway.md#7a-http-and-acp-transports).
For the research-dossier workflow built on these tools, see
[Verifiable research dossiers](../verifiable-research-dossiers.md).

## Next steps

- [MCP Quickstart](../../getting-started/mcp.md)
- [MCP Gateway reference](../mcp_gateway.md)
