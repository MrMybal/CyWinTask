---
id: cli
title: Use the command line
description: Read structured measurements locally or from the open application.
section: Tools
parent: assistant
order: 80
revision: 1
previous: assistant
next: mcp
---

## Read a local summary {#getting-started}

Keep `CyWinTaskCli.exe` beside `CyWinTask.exe` and `bridge`. Open PowerShell in that folder. The CLI does not launch the graphical interface and starts its own collector when a command needs measurements.

```powershell
.\CyWinTaskCli.exe --help
.\CyWinTaskCli.exe list
.\CyWinTaskCli.exe describe process.list
.\CyWinTaskCli.exe invoke system.summary '{}'
.\CyWinTaskCli.exe invoke process.list '{"query":"example","limit":10}'
```

`list` describes the operation catalog; `describe` returns a tool's schema. `invoke` returns its JSON result. Replace the fictional query `example` with the task you seek. Results go to stdout and errors to stderr. Exit code `0` means success, `1` an operation/service failure and `2` an unknown or incomplete command. JSON `null` means a measurement was unavailable.

## Inspect precisely {#identity}

Use `process.list` to obtain a current PID and `created` value, then pass them to `process.get`. Do not reuse a sample PID or timestamp from a document. `process.details` requires both values and `--allow-details`; its report is paged, with at most 8192 bytes requested per call.

The standalone `invoke` and stdio modes keep controlled permissions. A stop needs `--allow-stop` for that invocation, the current PID and creation time, and `confirm:true`. It stops one process, not its tree. Prefer a normal application exit when possible.

## Reach the open window {#remote}

Enable the local MCP server in the graphical Assistant and copy its address. For Free or Local controlled, no token is needed:

```powershell
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp list
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp describe ui.navigate
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp invoke ui.navigate '{"page":"performance"}'
```

Replace `8765` with the displayed port. The active profile controls access; Local controlled must allow the requested change. Token only and Protected also need `CYWINTASK_MCP_TOKEN` set to the window's token. `remote invoke` returns the complete MCP result, including `structuredContent` or `content`, and fails when the tool returns `isError`.

UI operations exist only in the graphical instance's registry. Calling the independent CLI collector cannot change that window. See [MCP transports](doc:mcp#transports) and [available operations](doc:operations).
