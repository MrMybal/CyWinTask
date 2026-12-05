# Use the Assistant


## Connect a provider {#getting-started}

Open **Assistant** (**Ctrl+3**) or launch `CyWinTask.exe --assistant`. Choose a provider and model, then **Connect**. **Detect** searches for available providers when requested. Ollama and supported local providers can select a model when the model field is empty. API providers need their normal configuration; the environment-key field reads the key from an environment variable without displaying it.

Messages arrive progressively. **Cancel** interrupts generation; connection and generation errors appear in the panel. In `--demo`, the panel is visible but real connections and actions are disabled. Provider/model support determines whether tool calls and attachments work.

## Choose permissions {#permissions}

Open **Tool permissions** before asking for an action. Each operation has a checkbox. Basic readings start enabled; advanced reports, interface changes, copy, Explorer, inspection and termination start disabled. The **Read only**, **UI control** and **Allow all** presets adjust these permissions for the open session.

These permissions apply to chat and to the Local controlled / Protected HTTP MCP profiles. Free and Token only expose every registered MCP operation, independently of these checkboxes. See [MCP profiles](doc:mcp#profiles) before connecting a client.

An allowed termination from chat or a controlled graphical MCP session requires the PID, creation time, `confirm:true` and a human modal confirmation. The collector always rechecks identity. Cancelling a generation cannot undo a stop already sent to the collector.

## Try a reading {#first-request}

Ask: “Read the current CPU and memory summary, then list the five busiest processes you can inspect.” Review which tools the provider actually calls and the returned timestamps. The standalone CLI can return a bounded process list; sorting a list in a model is not a new application counter. No provider can grant itself tool permissions. Use [the operation reference](doc:operations) to understand available readings.

## Attachments and history {#history}

Choose attachments manually with the chat button, and use formats supported by your provider. Local history is optional and disabled by default; when enabled, it is stored under `%LOCALAPPDATA%\CyWinTask\chat`. Restoring history is a separate option. The context size in KiB is adjustable for providers that support it; `0` keeps provider behavior.

For connection symptoms, follow [Assistant troubleshooting](doc:troubleshooting#assistant). To work without a chat provider, use [the CLI](doc:cli).

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Use the command line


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


# Hardware and temperatures


## GPU processes {#gpu-processes}

Open **Processes → GPU processes**. Each row associates a process with a GPU adapter; the same PID can appear on several GPUs. The table shows the busiest engine's utilization and local/shared GPU memory, plus confidence, CPU and process memory when available.

Click any heading to sort, then click again to reverse. Memory sorts by its actual quantity across KiB, MiB and GiB, and unavailable readings stay at the end of numeric sorts. Click a row for quick inspection; double-click it to locate the process in the main table. Right-click for available process actions.

Local VRAM, shared GPU memory and committed GPU memory are different counters. Shared memory is not extra dedicated VRAM. Windows exposes these readings only where hardware and drivers support them. Follow [the GPU tutorial](doc:investigate-gpu) before comparing process and adapter totals.

## Performance and sensors {#performance-and-sensors}

**Temperatures** (**Ctrl+5**) groups sensors by hardware in a tree. It displays current, minimum, maximum and average values where supplied, with session statistics where available. Filter to available sensors when the full tree is too long. A valid measured zero remains a measurement.

CyHWInfo supplies CPU, GPU, memory and motherboard inventory, GPU telemetry and accessible advanced sensors. Its advanced bridge needs .NET 8. Some low-level sensors also need the signed [PawnIO driver](https://pawnio.eu/), installed explicitly. Missing or inaccessible PawnIO leaves native measurements working while the affected sensors are unavailable. Restarting as administrator can expose more sensors but does not guarantee driver support.

## Read an HWiNFO CSV log {#hwinfo-csv}

Choose the HWiNFO CSV log option in **Temperatures** and select the log you recorded with HWiNFO. This is a separate source from live CyHWInfo measurements. Check its file and timestamps before treating it as current; refresh the log view after recording more data. If it cannot be read, verify that the file is an accessible HWiNFO CSV rather than an unrelated spreadsheet.

## Read system inventory {#system-info}

Open **System** (**Ctrl+6**) for CPU, memory, motherboard and GPU inventory. Missing fields may reflect firmware, driver or access limits. Inventory identifies installed hardware; use **Performance** for activity and **Temperatures** for sensors. See [troubleshooting](doc:troubleshooting#missing-readings) when those sources disagree or remain unavailable.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Tutorial — explain GPU activity


## Goal and preparation {#getting-started}

Identify an adapter and the processes using it. You need available Windows GPU counters and a running graphics workload. If a counter is unavailable, the useful result is to identify that limit; a dash does not mean that the application uses no GPU.

## Compare the views {#steps}

```steps
{"items":[{"title":"Select the adapter","body":"Open **Performance**, choose a GPU and note its adapter name, load and available memory readings.","result":"You have an adapter-level reference for the current interval."},{"title":"Find its processes","body":"Open **Processes → GPU processes**. Locate the same adapter group and sort GPU or memory. Click a row to inspect it; double-click to locate it in the main list.","result":"You can associate a process with the adapter. A PID on two adapters is two associations, not necessarily a duplicate error."},{"title":"Check the scope","body":"Compare the flat-list GPU value with its related-process tree. The flat value is for one process; a parent tree value includes its descendants.","result":"You can explain which value represents one task and which represents a branch."},{"title":"Separate memory counters","body":"Read local VRAM, shared GPU memory and committed GPU memory as distinct quantities. Compare the same type of reading over a similar interval.","result":"You avoid treating shared RAM as dedicated VRAM or adding overlapping totals."}]}
```

## Explain a difference {#result}

A hypothetical parent at 20% and child at 15% do not imply 35% for the branch: the parent tree reading already includes descendants. The busiest-engine percentage is not an additive total of all engines. Sampling times, adapter scope and unavailable counters can also explain differences between views.

For missing temperatures, use [hardware prerequisites](doc:hardware#performance-and-sensors). For a missing GPU counter, follow [troubleshooting](doc:troubleshooting#gpu).


# Tutorial — investigate a slowdown


## Goal and preparation {#getting-started}

Find which resource is busy and which process merits closer inspection. Start CyWinTask with live collection, leave updates running and reproduce a familiar workload. This exercise needs no administrator access and stops no processes. Demo mode is useful for learning the controls, but its fictional values cannot diagnose your computer.

## Follow the evidence {#steps}

```steps
{"items":[{"title":"Find sustained activity","body":"Open **Performance** with **Ctrl+2**. Observe several samples of CPU, memory, disk, network and GPU. Read each unit and time scale.","result":"You can name a resource with sustained activity, or see that the slowdown does not coincide with a resource peak.","troubleshooting":"If curves do not advance, resume collection. For unavailable values, follow [missing readings](doc:troubleshooting#missing-readings)."},{"title":"Inspect a candidate","body":"Open **Processes**, sort by the relevant exposed CPU, memory or GPU column, and select a row. For disk/network symptoms, use the overall resource view as context; do not assume the table provides per-process I/O attribution.","result":"The inspector shows an identifiable candidate, with its PID and available executable information."},{"title":"Check related activity","body":"Expand its related-process branch and compare the children. If investigating GPU, compare flat and tree readings using [the GPU tutorial](doc:investigate-gpu).","result":"You distinguish the selected task from its child processes and avoid counting a branch twice."},{"title":"Compare after a normal change","body":"If appropriate, save work and close the suspected application normally. Return to **Performance** and observe new samples over a comparable interval.","result":"You can report whether activity decreased. A correlation is evidence to investigate, not proof of a fault."}]}
```

## Record a useful observation {#result}

For example: “During a file copy, disk activity remained high; after the copy finished, it dropped.” Include the resource, interval and visible change. A process name or confidence score alone cannot explain a slowdown. If there is no sustained load, examine the workload and available measurements before deciding to stop anything.


# Connect an MCP client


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


# Operation reference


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


# CyWinTask


CyWinTask is a Windows x64 task manager for inspecting processes and following CPU, memory, GPU, disk and network activity. Start with an overall reading, find the processes involved, then inspect their identity and measurements.

## Start here {#getting-started}

- [Install and take your first readings](doc:quickstart).
- [Investigate a slowdown](doc:investigate-slowdown) with a short guided exercise.
- [Understand GPU activity](doc:investigate-gpu), including shared memory and process groups.
- [Resolve a missing reading or connection problem](doc:troubleshooting).

## Choose a task {#choose-a-task}

This map links the main investigations. Scroll normally to keep reading; choose **Explore graph** to pan and zoom, or use its text view to follow the same links.

```graph
{"id":"task-map","nodes":[{"id":"start","title":"What do you need?","description":"Choose the symptom or task to investigate.","x":0,"y":100,"outputs":[{"id":"next","label":"Choose","type":"exec"}]},{"id":"slow","title":"A slow computer","description":"Compare resource load, then inspect a process.","x":330,"y":0,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:investigate-slowdown#getting-started"},{"id":"gpu","title":"GPU activity","description":"Distinguish process, branch and adapter readings.","x":330,"y":160,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:investigate-gpu#getting-started"},{"id":"missing","title":"A missing reading","description":"Check collection, permissions and sensor availability.","x":330,"y":320,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:troubleshooting#missing-readings"}],"links":[{"from":["start","next"],"to":["slow","in"]},{"from":["start","next"],"to":["gpu","in"]},{"from":["start","next"],"to":["missing","in"]}]}
```

## What each page does {#pages}

| Application page | Use it to |
| --- | --- |
| Processes | Search, sort, inspect a task and examine related processes. |
| Performance | Compare resources and read up to 60 seconds of measured history. |
| Temperatures | Inspect available sensor readings or a separate HWiNFO CSV log. |
| System | Read CPU, memory, motherboard and GPU inventory. |
| Assistant | Ask a configured provider to use the operations you allow. |
| Console | Keep a local CMD or PowerShell session open between commands. |

## Version and limits {#limits}

This manual describes CyWinTask 0.12.0, with installed and autonomous portable editions. Updates use the configured GitHub repository over HTTPS and SHA-256, without an Ed25519 signature. Availability of counters and sensors depends on Windows, hardware, drivers and permissions. A missing reading is not proof of zero activity.

CyWinTask does not replace Windows Task Manager or its shortcuts. Application history, startup-program management and service management are not yet included. Its local confidence score is an observation about a file, not a malware verdict. CyWinTask is licensed under GNU AGPL v3.0; third-party components retain their own terms.

## Reading this manual {#reader}

Use the tree, page outline and previous/next links to move through a topic. **Ctrl+K** searches the manual. The language selector keeps the current page and explicit section when switching between English and French. Diagrams and images can be enlarged inside the reader; **Escape** closes the enlarged view. **My space** holds bookmarks and notes. Their persistence depends on your browser's local storage policy; export personal data before closing if storage is unavailable.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Read performance graphs


## Compare resources {#getting-started}

Open **Performance** (**Ctrl+2**) and wait for samples. Compact cards keep CPU, physical memory, committed virtual memory, disks, network and GPU visible together. Use full-width rows for more space, select a resource for details or detach a graph to compare it beside another view.

```image
{"id":"performance-dashboard","src":"assets/performance.png","alt":"CyWinTask Performance dashboard with CPU, memory, GPU, disk and network history, captured with fictional demo readings and English interface labels.","controls":"minimal"}
```

This earlier `--demo` capture illustrates resource graphs with fictional readings. Current builds use a sidebar instead of the top navigation shown here. The readings are not a baseline for your hardware.

## Interpret a curve {#graphs}

Read the scale and unit before comparing heights. Hover for a value and use time markers to compare the same interval. History contains up to 60 seconds of measured samples; a newly opened resource may need time to accumulate data. A short spike differs from sustained load. **Pause updates** freezes collection for inspection; resume before making a new comparison.

| Reading | Meaning |
| --- | --- |
| Physical memory | RAM currently used relative to installed/available physical capacity. |
| Committed virtual memory | Memory commitments; it is a different quantity from physical RAM usage. |
| GPU percentage | Activity reported by the available GPU counters; a process uses its busiest engine. |
| Missing / unavailable | No usable measurement; do not interpret it as zero. |
| A measured zero | A valid zero from an available counter or sensor. |

## Where readings come from {#measurement-sources}

CyHWInfo supplies CPU/RAM activity, GPU telemetry and available advanced sensors; Windows counters provide fallback measurements. The separate process collector supplies process measurements. This diagram explains why a missing temperature can coexist with a working process table.

```diagram
{"type":"flow","title":"Two measurement paths","description":"Process measurements and advanced hardware sensors have separate dependencies and meet in the interface.","nodes":[{"id":"process","label":"Windows process collector","x":0,"y":0},{"id":"sensors","label":"CyHWInfo and available sensors","x":0,"y":150},{"id":"ui","label":"CyWinTask views","x":330,"y":70}],"edges":[{"from":"process","to":"ui","label":"Processes"},{"from":"sensors","to":"ui","label":"Sensors"}]}
```

For sensor prerequisites, use [hardware and temperatures](doc:hardware). To turn readings into an investigation, follow [the slowdown tutorial](doc:investigate-slowdown).


# Inspect processes


## Find and select {#getting-started}

Open **Processes** (**Ctrl+1**). **Ctrl+F** focuses its name/PID search. Click a column heading to sort; click again to reverse the order. Type filters and optional grouping help narrow the table. Clear the search and filters when a known task seems absent.

Select a row for the side inspector. Use **Ctrl** to add or remove selections and **Shift** for a range. The right-click menu presents available actions; advanced details provide more information when Windows allows it. Protected processes can hide their path, icon or modules.

```image
{"id":"process-table","src":"assets/processes.png","alt":"Earlier CyWinTask Processes layout with a related-process tree, resource columns and an inspector below the table, using fictional demo data and English interface labels.","controls":"minimal"}
```

This earlier application capture uses `--demo`: process names and readings are fictional. Current builds use a sidebar and place the inspector beside the table. The capture illustrates process relationships and resource columns, not measurements from a real computer.

## Read a process tree {#process-tree}

Expand a parent to see related children. In the flat list, the GPU column measures the process alone. In the tree, the parent includes GPU activity from its descendants. Do not add a branch total to each child's value: that counts the same activity twice. The GPU percentage is the busiest engine, not the sum of every engine. See the [GPU tutorial](doc:investigate-gpu).

## Understand confidence {#trust}

The confidence score uses local Authenticode verification and executable location. Verification runs in the background without online revocation checks; Windows catalog signatures may not be confirmed. Hover the score or read the inspector for evidence. An absent or low score does not establish that a file is malicious, and a high score does not establish that it is safe.

## Choose an action {#actions}

Use the inspector or context menu to copy identity information, locate an executable or inspect details. Prefer closing an application normally when investigating a slowdown. Stopping a process can discard its unsaved work.

For a manual stop, CyWinTask asks for confirmation and revalidates PID and creation time before acting. A reused PID must not target a different process. Children are never stopped implicitly. Automated permissions vary by [MCP profile](doc:mcp#profiles); Free and Token only expose termination without the extra controlled-profile confirmation.


# Install and get started


## Requirements {#requirements}

Use Windows x64; the published installer targets Windows 10 or later. The process collector includes its .NET runtime. The required .NET 8 runtimes are included. Some advanced sensors require the signed [PawnIO driver](https://pawnio.eu/). Install that driver explicitly only when you need the corresponding sensors. Native measurements remain available without the advanced sensor bridge.

## First launch {#getting-started}

Goal: open the application and identify the most active resource. No process termination or administrator access is needed for this exercise.

```steps
{"items":[{"title":"Get the published build","body":"Open the [0.12.0 release](https://github.com/MrMybal/CyWinTask/releases/tag/v0.12.0) and choose the installer or portable ZIP. The portable archive includes its own updater.","result":"You have a Windows x64 setup or ZIP from the release page."},{"title":"Install or extract","body":"Run the installer, or extract the entire ZIP into a folder. Keep `bridge`, `cyhwinfo-lhm`, `_cyinstall` and `CyInstallerUpdate.exe` beside `CyWinTask.exe`.","result":"The executable and its companion folders are together.","troubleshooting":"If collection fails, check the [startup remedies](doc:troubleshooting#startup) before moving individual files."},{"title":"Take a first reading","body":"Start `CyWinTask.exe`, open **Performance** with **Ctrl+2**, and let several samples arrive. Compare CPU, memory, GPU, disk and network.","result":"Available resources show current measurements and a growing history. Unavailable counters remain marked as unavailable."},{"title":"Find a process","body":"Open **Processes** with **Ctrl+1**. Click the CPU or memory column to sort, then select one row to inspect it.","result":"The side inspector identifies the selected process. Continue with [process analysis](doc:processes) or the [slowdown tutorial](doc:investigate-slowdown)."}]}
```

## Make the interface readable {#display}

Choose English or Français in the sidebar. Adjust text size with **Ctrl++**, **Ctrl+-** or the zoom buttons; **Ctrl+0** restores 115%. In a narrow window the sidebar becomes icons, and **Display and language** contains these options. Theme and density are launch options; see [the reference](doc:reference#launch-options).

## Keep help available {#help}

Open `Documentation/Documentation.html` from the application folder. Keep its complete `DocData` folder alongside it when copying the manual. This manual opens directly from local files. The [installation and update guide](doc:updates) explains migration, portable data and GitHub verification.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Shortcuts and launch reference


## Application shortcuts {#shortcuts}

| Keys | Action |
| --- | --- |
| Ctrl+1 / Ctrl+2 | Processes / Performance. |
| Ctrl+3 / Ctrl+4 | Assistant / Console. |
| Ctrl+5 / Ctrl+6 | Temperatures / System. |
| Ctrl+F in Processes | Focus process search. |
| Ctrl+click / Shift+click | Toggle a selection / select a range. |
| Ctrl++ / Ctrl+- | Increase / decrease text zoom. |
| Ctrl+0 | Restore 115% text zoom. |

In this manual, **Ctrl+K** opens search and **Escape** dismisses enlarged media/dialogs. In an exploring graph, Escape first leaves exploration. Application and reader shortcuts belong to their respective windows.

## Launch options {#launch-options}

Run from the installation folder. These options select existing views; they do not install dependencies.

| Argument | Effect |
| --- | --- |
| `--performance` / `--performance-details` | Open Performance / its details view. |
| `--assistant` | Open the Assistant. |
| `--console` | Open the Console. |
| `--temperatures` / `--system-info` | Open Temperatures / System. |
| `--mcp-local PORT` | Start the graphical instance's local MCP server; `0` requests a free port. |
| `--check-updates` | Open CyInstaller's update window for a managed installation. |
| `--theme navy` | Select a launch theme; navy is the default. |
| `--density compact` | Use compact density; comfortable is the default. |
| `--demo` | Display fictional demonstration data; real Assistant connections/actions are disabled. |

## Terms {#terms}

| Term | Meaning |
| --- | --- |
| PID | Windows process identifier; it can be reused after a process exits. |
| `created` | Creation timestamp used with a PID to distinguish process instances. |
| Branch | A parent process and its related descendants. |
| VRAM / shared GPU memory | Dedicated local GPU memory / system memory available to the GPU. |
| Commit | Memory commitments, distinct from physical RAM currently used. |
| MCP | The protocol used by external clients to discover and call the exposed tools. |

Return to [the overview](doc:overview#getting-started) to choose another task.


# Console and display settings


## Use the Console {#console}

Open **Console** (**Ctrl+4**) and choose CMD or PowerShell. The session persists between commands, so its current directory and shell state remain available. For a harmless check, enter `pwd` in PowerShell or `cd` in CMD; the output shows the current folder.

The shell runs with the application's permissions. **Clear view** clears displayed output; **Restart session** starts a new shell. Use **Copy output** when you need the displayed text. Up/Down recalls command history. Demo mode does not run real commands. If the session is unavailable, restart it and verify that the selected shell is installed.

## Language and zoom {#display}

Select English or Français in the sidebar. Text zoom ranges from 100 to 170%; **Ctrl++** increases it, **Ctrl+-** decreases it and **Ctrl+0** restores 115%. On narrow windows use **Display and language**. Language and zoom are saved under `HKCU\Software\CyWinTask`.

## Launch options {#launch-options}

Theme and density are chosen at launch, rather than changed live. For example, from the application directory:

```powershell
.\CyWinTask.exe --performance --theme navy --density compact
```

The launch example opens Performance with the navy theme and compact density. Use [the shortcut and launch reference](doc:reference) for other pages. The manual's own theme, zoom and language controls belong to the reader; they do not configure CyWinTask.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Troubleshooting


## Startup or empty process table {#startup}

**Symptom:** collection fails or no processes appear after startup. Check that the entire ZIP was extracted, with `bridge` beside the executable. Clear process search/type filters and resume paused collection. A first sample needs time to arrive. Restore missing files by extracting the full trusted package again. **Success:** the table fills and new samples arrive.

## Missing readings or temperatures {#missing-readings}

**Symptom:** a field shows unavailable or a dash. First distinguish missing data from a measured zero. Open the relevant resource and allow samples to arrive. For advanced sensors, check the .NET 8 Runtime, `cyhwinfo-lhm` folder and the sensor's hardware/driver support. Some sensors need explicitly installed PawnIO; restarting as administrator can improve access without guaranteeing support. **Success:** supported sensors return measurements, while unsupported ones remain clearly unavailable. Native measurements can work independently.

## GPU values disagree {#gpu}

Check the adapter name, sampling interval and whether the reading is for one process or a branch. The busiest-engine percentage is not an additive sum. The same PID may legitimately appear on multiple adapters. Keep local, shared and committed memory distinct. **Success:** values being compared have the same scope and unit; an unsupported counter remains unavailable. See [the GPU exercise](doc:investigate-gpu).

## Process identity, confidence or stop failure {#process}

A protected process can hide its path or modules. An unconfirmed catalog signature can lower local confidence without establishing maliciousness. If a stop reports “not found” or PID reuse, refresh the list and inspect current identity; do not retry with an old creation timestamp. In controlled automation, check permission, confirmation and required arguments. **Success:** you have current identity evidence and either a permitted action or a clear access/identity refusal.

## Assistant does not connect or call tools {#assistant}

Verify the provider is running/reachable, the model exists and its environment-key variable is configured. Use **Detect** when needed, then **Connect**. Check whether the model supports tools, whether the requested operation is allowed and whether demo mode is active. **Success:** a streamed reply or an explicit provider error appears; a tool result should contain current evidence, not just a claim that a tool ran.

## MCP connection or permission denied {#mcp}

Copy the current address after a server/profile restart, including `/mcp`. Use the token only for the profiles that require it. For a denied controlled operation, inspect `permissions.list` and the Assistant's checkboxes. For missing `ui.*`, connect to the graphical instance rather than an independent CLI collector. Stdio and `/v1` have separate rules. **Success:** discovery succeeds and a permitted read returns a result. See [profiles and transports](doc:mcp).

## Update unavailable or failed {#updates}

Check the copy’s `_cyinstall` engine and read the error panel. Installed and full portable packages update through their own engine. A raw development build has no managed updater. Retry temporary network errors; a modified payload must be refused. An older local Ed25519 installation cannot downgrade to GitHub verification by ordinary update: follow [migration and recovery](doc:updates#migration). **Success:** a verified update starts, or the specific failure is visible without changing data or another copy.

## Manual or saved notes do not load {#manual}

Keep `Documentation.html` and its complete `DocData` folder together. Open the HTML directly. If an old copy has missing images or scripts, replace the complete exported folder. If notes/bookmarks are session-only, the browser may deny local storage: export personal data before closing. **Success:** pages, images, diagrams, graph links and both languages open locally. Keeping the folder available is necessary for existing bookmarks to the manual.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).


# Install, migrate and update


## Which version is installed? {#getting-started}

CyWinTask 0.12.0 introduces CyInstaller installation and autonomous portable updates. Get the [Windows x64 release](https://github.com/MrMybal/CyWinTask/releases/tag/v0.13.0). The application version is separate from the CyInstaller engine version, 0.1.0.

## Migrate an older installation {#migration}

The offline setup defaults to per-user scope in `%LOCALAPPDATA%\Programs\CyWinTask`; machine scope proposes `%ProgramFiles%\CyWinTask` and needs elevation. You can select another destination with the necessary permissions. The final default folder is always `CyWinTask`. An initial destination must be empty.

1. Close the older application and back up settings/history outside the program directories. Verify that the backup can be restored.
2. If an Inno Setup installation occupies the proposed target, use its verified uninstaller/migration procedure while preserving data, then confirm that the target is available. Do this before launching the new setup; setup cannot clear an occupied legacy target through migration hooks. Do not delete unidentified user files or invent a folder suffix to bypass the refusal.
3. Install with the trusted new setup in the normal folder, or another empty destination you choose, and verify the application and saved settings. If a legacy installation is elsewhere, check its uninstaller cannot remove the new destination or shared data before removing it.

Earlier 0.12.0 packages proposed `CyWinTask-CyInstaller`. Correcting the default does not move an existing managed installation: its engine continues to use its recorded path, scope and identity. You may keep using it there. To change its location, back up data, close the application, uninstall through that installation's own CyInstaller engine with **config/data kept**, then reinstall with the corrected trusted setup in the same scope. Verify the new copy before removing backups. Never rename an installed folder manually or rewrite receipts/registry paths. Portable relocation follows the separate procedure below.

Installed copies keep MCP settings in `%LOCALAPPDATA%\CyWinTask`, chat history in its `chat` subfolder, and language/zoom in `HKCU\Software\CyWinTask`. Sensor exports remain at user-selected locations. No migration hook moves or deletes these data.

The public 0.11.0 and older releases used Inno Setup, not CyInstaller signing. A local experimental 0.12.0 installed with Ed25519 cannot accept this GitHub-mode release as an ordinary update. Back up data, remove that experimental managed installation with its own engine while keeping config/data, then use the new trusted setup. Do not edit receipts or delete trust metadata to bypass the refusal. An existing root-authority installation has the same restriction.

## Use an autonomous portable copy {#portable}

Download `CyWinTask-0.12.0-win-x64-portable.zip`, extract the entire archive and run `CyWinTask.exe`. Keep `bridge`, `cyhwinfo-lhm`, `_cyinstall` and `CyInstallerUpdate.exe` together. Each copy owns its updater and stores MCP settings in `UserData/config`, chat history in `UserData/data`, cache in `UserData/cache` and logs in `UserData/logs`. Language/zoom are in `UserData/config/ui.json`. These folders are preserved during updates and rollback.

Close a portable copy before moving its entire folder. It remains independent of installed CyWinTask and of other portable copies after relocation. It does not automatically import global AppData or registry settings. To adopt older portable settings, back up the old data and explicitly copy `mcp-access.json` into the new config folder and the contents of the old `chat` directory into the new data folder while both programs are closed. Old global files remain untouched.

The `*-portable-payload.zip` is updater input, not the first-use download. Use the full `*-portable.zip` to create a new copy. Required .NET runtimes accompany the application; privileged hardware sensors can still require an explicitly installed PawnIO driver.

## Check for an update {#check-updates}

Use **Updates… → Check and install…**, `CyWinTask.exe --check-updates`, or the portable copy's `CyInstallerUpdate.exe`. Every entry uses the engine in that copy's `_cyinstall`. It shows release notes and manages checks, downloads and installation. **Later** leaves CyWinTask open. Accepting an update requests normal closure of collection, MCP and Console sessions; save any work in those sessions first.

The engine relaunches with `--cy-updated-from`; a healthy application confirms startup, and rollback is available when a previous version was retained. Automatic checks follow engine preferences. A failed check remains an error, not an “up to date” result. Raw development builds do not check automatically.

## Understand GitHub verification {#verification}

This release explicitly uses `signing.mode: github`: the configured `MrMybal/CyWinTask` GitHub repository over HTTPS, expected sizes and SHA-256 hashes determine accepted downloads. It has no Ed25519 signature, publisher key or `update.json.sig`. Hashes verify integrity against repository metadata; they are not an independent cryptographic publisher signature. No GitHub token is embedded. Online checks need release files accessible without authentication.

## Recover from a failure {#recovery}

Read the error in **Updates…** and retry a temporary network failure. Repair a managed installation with its trusted setup/engine. For a damaged portable, restore the full trusted portable archive separately and copy back your saved `UserData`; never fabricate a receipt or borrow another copy's engine. Keep backups until recovery is verified. See [troubleshooting](doc:troubleshooting#updates).
