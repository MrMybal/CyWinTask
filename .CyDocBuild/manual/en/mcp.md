---
id: mcp
title: Connect an MCP client
description: Choose an access profile and distinguish graphical, HTTP and stdio sessions.
section: Tools
parent: assistant
order: 90
revision: 4
previous: cli
next: operations
---

## Local access profiles {#profiles}

**Free is the default.** The HTTP MCP endpoint listens only on `127.0.0.1`, at `/mcp`. In Free, any process on the same computer can call every exposed operation, including interface changes and process termination, without a token or extra SDK confirmation. Argument validation and collector identity checks still apply.

| Profile | Connection | Operations |
| --- | --- | --- |
| Free | Address alone | Every registered operation. |
| Local controlled | Address alone | Permissions selected in the Assistant. |
| Token only | Address and token | Every registered operation. |
| Protected | Address and token | Permissions selected in the Assistant. |

Choose a profile in **Assistant → MCP profile**. It is saved in `%LOCALAPPDATA%\CyWinTask\mcp-access.json`. Explicit `free`, `local_controlled`, `token_only` and `protected` choices are retained; an absent explicit choice uses Free. Changing the profile restarts the local server. Token profiles use a generated token or `CYWINTASK_MCP_TOKEN` containing at least 32 characters.

## Choose the transport {#transports}

For the **open graphical instance**, enable **Local MCP server**, copy its address and, if required, token. This endpoint works with the application's current collector and exposes `ui.*`. `CyWinTask.exe --assistant --mcp-local 8765` starts that instance and local server directly.

For **stdio**, configure the client with the actual executable path:

```json
{"command":"C:\\Apps\\CyWinTask\\CyWinTaskCli.exe","args":["mcp"]}
```

This example path must be replaced with your installation. Stdio uses the child process streams and has no network authentication. Its permissions remain controlled: add `--allow-details` for advanced reports or `--allow-stop` for termination on that instance. A controlled stop also requires `confirm:true` and the creation timestamp.

For an **independent HTTP collector**:

```powershell
.\CyWinTaskCli.exe serve 8765
.\CyWinTaskCli.exe serve 0 --profile protected
```

`0` selects a free port; stderr prints the actual address. Free is the default. Token only and Protected require `CYWINTASK_MCP_TOKEN` with 32 or more characters; clients send it as `Authorization: Bearer <token>`. Controlled standalone servers need `--allow-stop` to permit a stop. They do not expose a graphical window's UI operations.

## Discovery and permissions {#discovery}

`GET /.well-known/cymcp` is public in all four profiles. It identifies `CyWinTask`, SDK server version `0.8.0`, protocol `mcp`, path `/mcp` and whether a token is required; it contains no token or tool catalog. CyMCPHub can discover it. CyWinTask scans no ports.

The SDK supports `server/discover`, `tools/list` and `tools/call`, using MCP protocol `2026-07-28`. Discovery has a 30-second TTL; measurement and mutation results are not cached by CyWinTask. Use `permissions.list` to inspect effective access. Free and Token only require `pid` and `created` for termination, without an extra modal or `confirm` argument; an explicitly supplied `confirm:false` is rejected.

The SDK `/v1` endpoint keeps separate Bearer authentication and controlled permissions in every profile. Free does not grant extra `/v1` access. See [connection troubleshooting](doc:troubleshooting#mcp) for common profile, port and permission mistakes.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).

## Find and call an operation {#gateway}

The distributed application enables five discovery tools and embedded Code Mode.
Call `cy_tools_search` with
`{"view":"categories"}` for function counts, then `{"category":"process","query":"name"}`
to narrow the results. Categories use `permissions`, `system`, `process` and the
graphical `ui` prefix. Load the selected schema with
`cy_tools_describe({"name":"process.list"})`, then invoke:

```json
{"name":"cy_tools_call","arguments":{"name":"process.list","arguments":{"limit":5}}}
```

This is the `tools/call` payload. Permissions and validation still apply.
The independent CLI retains direct `list`, `describe` and `invoke` commands.

## Filter and continue reading {#grep}

Add `"grep":{"text":"cpu_percent","limit":2,"context_lines":1}` alongside the
operation name/arguments in `cy_tools_call`. The native SDK returns matching lines
and context, and retains the complete result temporarily. For the next page call
`cy_resources_grep` with the returned `resource.uri`, the same search options and
`cursor:nextCursor`. Follow resource manifests/chunks with `cy_resources_read`.
Keep the same credentials. Never rerun an operation to read another page.

## Optional Code Mode and documentation {#optional}

Code Mode is enabled by default and adds `cy_tools_execute` to the catalog.
Its JavaScript runs inside CyWinTask:

```json
{"name":"cy_tools_execute","arguments":{"code":"const s = await tools.call('system.summary', {}); const p = await tools.call('process.list', {limit:3}); return {cpu:s.cpu_percent,processes:p.items.map(p=>({pid:p.pid,name:p.name}))};"}}
```

Only the returned value and completed call count reach the agent. Cancellation or
failure cannot undo actions already submitted. The five discovery tools remain
available without Code Mode.

The documentation index is enabled by default. `cy_tools_search({"view":"documentation"})` lists
the guide and complete manual. Only `readable:true` entries can be read with
`cy_resources_read`; the CyDoc link opens the reader. Links alone never download
documents. Readable English/French manuals also support native grep.

Both options can be disabled through the host tool configuration. No document
body is loaded until a resource read or grep requests it.

Codex app-server and API connections accept the application's tools directly.
Other CLI and ACP connections use their own native MCP configuration. Configure
the local CyWinTask address and intended access profile in that client.
