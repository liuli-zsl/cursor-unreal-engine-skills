# Operations: Console Commands, Settings, Recovery

Read this when something is misbehaving with the MCP server (tools missing, port collision, stale tool registry), or when you need a non-default configuration.

## Console commands

Run these from the Unreal Editor console (`~`) only when the task authorizes server changes. Resolve the intended editor's actual port from its current settings and logs, then pass it explicitly to `ModelContextProtocol.StartServer <port>`. Do not assume the first-setup default matches a custom configuration or restart an already working server.

| Command                                              | Use it for                                                                                               |
|------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| `ModelContextProtocol.StartServer [port]`            | Start the MCP server. Pass a port to override the default (e.g. when 8000 is in use).                    |
| `ModelContextProtocol.StopServer`                    | Stop the server. Useful if the registry is in a bad state and you want a clean restart.                  |
| `ModelContextProtocol.RefreshTools`                  | Re-register every toolset. Run this after the user enables a new toolset plugin.                         |
| `ModelContextProtocol.GenerateClientConfig <client>` | Regenerate a built-in client config file. Supported targets depend on the engine build (Cursor is not a built-in target; set `UNREAL_MCP_URL` in **Plugins → Configure**, or add a user or project MCP entry). |

## Tool-search mode

`tools/list` has two modes, controlled by the `bEnableToolSearch` UPROPERTY on `UModelContextProtocolSettings` (default `true`):

- **`True`** (default): discover toolsets and dispatch through `call_tool`. The schema lookup differs between UE 5.8 and 5.9. Follow the [discovery workflow](../SKILL.md#discover-then-dispatch) for the advertised tools.
- **`False`**: every toolset tool is registered as a native MCP tool at startup, schemas visible upfront. Used by the hash-mapping commandlet.

To disable tool search, set `bEnableToolSearch=False` in the [settings section for the target engine](setup.md#3-start-the-intended-endpoint).

## Proxy recovery

With the optional proxy, the client connects to `unreal-mcp-proxy` instead of directly to `unreal-mcp`. The proxy keeps that client session open while it reconnects to Unreal. Do not replace it with a second direct connection during normal recovery.

- `unreal_mcp_status` reports whether the proxy holds an initialized upstream session. It does not test current reachability.
- Visible tools can come from a stored catalog. Verify live access with a read-only Unreal tool call.
- With no stored catalog and no upstream session, the proxy exposes only `unreal_mcp_status`. After recovery, it sends `notifications/tools/list_changed`.
- Clients must fetch `tools/list` again after that notification. A client that ignores it can keep the status-only catalog, or an older cached catalog. Once Unreal is reachable, refresh or reconnect the MCP server in Cursor's MCP settings. Otherwise, reload the Cursor window to obtain the catalog. This is a client refresh limitation, not the normal proxy recovery workflow.
- Killing the proxy closes the client's STDIO connection. `Transport closed` then needs client reconnection; starting an unrelated proxy process cannot repair that connection. Ask before stopping active proxies.

If calls still fail, check the editor's MCP startup log, the configured endpoint, and proxy stderr. With multiple editors, identify which process owns the configured port. A running editor alone does not prove that the proxy targets its MCP server. Follow the actual installed plugin or client configuration entry and the engine's `Extras/Proxy/README.md` for your build's transport limits.

## Identify the editor

When available, inspect `_meta["com.epicgames.unrealengine/instance"]` in the
MCP `initialize` response (also available via `server/discover` on supported
protocol versions). Match the reported project directory, engine directory and
process ID to the intended editor. If the client might have retained an earlier
connection, follow the [editor Python instructions](python-agents.md) if authorized.
For the native 5.9 runner, start with `import os` and end with `os.getpid()`
to compare the returned process ID with the reported ID. On older
builds, check the process that owns the configured port and its executable and
project command line. Resolve a mismatch before editing.

## Troubleshooting matrix

| Symptom                                               | What to do                                                                                                                                                                                                                                                                                                          |
|-------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Unreal tools are missing, or `list_toolsets` errors | Refresh or reconnect the `unreal` server in Cursor's MCP settings after starting Unreal Editor; also check for any conflicting `unreal-mcp-proxy` configuration and inspect the editor's MCP startup log. |
| Diagnosis keeps testing `8000` while Configure uses another port | Resolve with [`../scripts/resolve_mcp_url.py`](../scripts/resolve_mcp_url.py) (`--project` and/or env/`--url`). Cursor already substitutes the saved `UNREAL_MCP_URL`; do not treat the plugin default as the live endpoint. |
| Cursor shows a stale offline error after the editor is up | A connect attempt while the editor was down can be marked non-retryable. Refresh/reconnect `unreal` in MCP settings (or reload the window), then re-probe the configured URL. |
| Editor logs "Failed to listen on port"                | Another process holds the default port. Change `ServerPortNumber` in the per-user `EditorPerProjectUserSettings.ini` (see `setup.md`), or pass `-ModelContextProtocolPort=<port>` on the next launch; restart the editor, and update **Unreal MCP URL** in **Plugins → Configure** if that single connection's port changed. |
| A toolset you expect (e.g. `NiagaraTools`) is missing | Run `ModelContextProtocol.RefreshTools`. If still missing, the toolset's plugin may not be enabled in the `.uproject`. Check there.                                                                                                                                                                                 |
| Tool calls hang or return errors                      | Editor may be busy compiling, loading a level, or in PIE. Wait and retry. Do not start compilation without explicit authorization. Once authorized, discover the available compilation tool and wait for its actual result.                                                                                                                           |
| `AIAssistantToolset.GetDockedContext` returns empty   | This tool relies on a compatible agent tab docked inside an Unreal asset editor (Blueprint, Material, etc.) to provide docked context. If undocked, that tool has nothing to report.                                                                                                                                                      |
| Concurrent tool calls produce conflicting results     | Serialize this adaptation's live UE calls and inspect each result before the next request, especially when editor state or assets overlap.                                                                                         |
