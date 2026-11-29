---
id: operations
title: Operation reference
description: Find the public measurements and commands exposed by chat, CLI and MCP.
section: Tools
parent: assistant
order: 100
revision: 1
previous: mcp
next: tools
---

## Common operations {#common}

These seven operations work without a graphical window. Call `describe NAME` or MCP `tools/list` for the exact input/output schema. Processes are identified by PID and creation timestamp. Unavailable readings are JSON `null`.

| Operation | Inputs | Result / use |
| --- | --- | --- |
| `permissions.list` | `{}` | Current effective permissions; cannot grant permissions. |
| `system.summary` | `{}` | Timestamp, CPU, physical memory and process count. |
| `system.devices` | Optional `kind`, `offset`, `limit` | Device metrics; limit 1–30, default 20. Detailed collection runs on demand for the call. |
| `process.list` | Optional `query`, `offset`, `limit` | Filtered processes, total and offset; limit 1–100, default 50. |
| `process.get` | `pid`, optional `created` | Identity and accessible path; `created` detects PID reuse. |
| `process.details` | `pid`, `created`, optional `offset`, `length` | Bounded advanced report, total size and next offset; length 1–8192 bytes. Initially disabled in controlled access. |
| `process.terminate` | `pid`, `created`; `confirm:true` in controlled access | Acceptance of a one-process stop after identity revalidation. |

Reports are read on each call rather than stored permanently. The standalone CLI and graphical instance use separate collector sessions. Paginate results instead of assuming that the first page covers the whole machine.

## Graphical instance operations {#ui}

These operations require the open application's chat or MCP server. They execute on its UI thread and act on the same views as manual controls. Use `permissions.list` to inspect access before requesting changes.

| Operation | Action |
| --- | --- |
| `ui.state` | Read page, filters, selection, layout, devices and open windows. |
| `ui.navigate` | Select Processes, Performance, Assistant, Console, Temperatures or System, and a supported view/device. |
| `ui.processes.configure` | Choose `view: "all"` or `"gpu"`, search, type, grouping, tree, density, inspector and sort. |
| `ui.processes.select` | Select, add or remove process rows. |
| `ui.processes.expand` | Expand or collapse a related-process branch. |
| `ui.processes.inspect` | Open an advanced process report. |
| `ui.processes.trust` | Read a process's local confidence evidence. |
| `ui.processes.open_location` | Locate its file in Explorer. |
| `ui.processes.copy` | Copy its path or name/PID. |
| `ui.performance.configure` | Set view, columns, card/row layout and CPU-core graphs. |
| `ui.performance.history` | Read up to 120 already measured points for a curve. |
| `ui.window.set` | Open or close the dashboard or a detached graph. |
| `ui.pause` | Pause or resume displayed collection. |
| `ui.scale` | Set text zoom from 100 to 170%. |

History reads existing samples; it does not add an archival recorder. Theme and density launch options do not become runtime settings through these operations. See [CLI remote access](doc:cli#remote) for a schema-first example and [MCP profiles](doc:mcp#profiles) for the permission model.
