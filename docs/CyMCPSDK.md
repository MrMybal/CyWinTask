# Assistant, CLI and MCP

[Français](CyMCPSDK.fr.md) · [Assistant manual](../Documentation/Documentation.html#/en/assistant) · [CLI](../Documentation/Documentation.html#/en/cli) · [MCP](../Documentation/Documentation.html#/en/mcp) · [Operation reference](../Documentation/Documentation.html#/en/operations)

The complete English user instructions are in the reader, with a matching French edition. This companion retains SDK build and verification details for maintainers. The Assistant, CLI and four MCP profiles have been available since CyWinTask 0.9.0.

## Build and versions

CyWinTask compiles CyMCPSDK **0.8.0** at `721df76c33e49d7d7b05bb55dc388e2b2207184b` and CyUI **1.3.0** at `1e9ed1f5fb6981fb54644184766c44a3cb93691e`; see `native/CYMCP_REVISION` and `native/CYUI_REVISION`. Adjacent checkouts are preferred, including `../CyMCPSDK` and `../CyImgui_Interface`. Sync scripts obtain the pinned sources when needed. A modified/shared CyUI checkout is used only to extract the pinned commit into `artifacts/cyui-<revision>`; existing changes are preserved. The build checks the revision and `CYUI_VERSION` / `CYUI_VERSION_NUM` (1.3.0 / 10300). A clean SDK cache can be updated; local changes are never overwritten.

```powershell
./native/Sync-CyMCPSDK.ps1
./native/Sync-CyUI.ps1
./native/Build-Native.ps1 -Offline -Checks
```

`-Offline` uses cached NuGet packages; omit it if dependencies are absent. `-Checks` builds/runs integration checks and removes their executables from the distribution. CyMCPSDK modules Core, Platform, Http, MCP, AI and ChatUI are enabled; Local, the SDK demo, examples and its normal test targets are disabled. CyUI supplies Core, Plots and DocumentViews. CyToolsCore was not used here.

Since SDK 0.7.4, HTTP uses libcurl. Supply x64 static MSVC `/MT` curl via `-CurlRoot` when necessary. `-CurlSource` builds static Schannel curl in `artifacts/curl-mt-x64`; the adjacent SDK's `.tools/curl/curl-8.23.0` is auto-detected. Dynamic `/MD` builds are incompatible. The distribution includes curl's license. Use `-BuildDir` and `-OutputDir` for an isolated build. No GitHub workflow is required.

## Common operations

The [operation reference](../Documentation/Documentation.html#/en/operations/common) documents all seven standalone operations, their bounds, optional arguments and results. The [graphical commands](../Documentation/Documentation.html#/en/operations/ui) document every `ui.*` operation. Exact schemas come from `describe` or `tools/list`. Windows-unavailable measurements are `null`; process identity is PID plus creation time. Device-detail collection runs only while requested, and advanced reports are bounded and reread rather than stored durably.

## Graphical instance commands

UI tools run on the graphical thread and use the same state as manual controls. Tool permissions apply to chat and controlled MCP profiles. The independent CLI has its own collector and cannot control an open window unless `remote` targets that window's MCP server. The manual covers [permissions](../Documentation/Documentation.html#/en/assistant/permissions), confirmation behavior and the schema-first remote example.

## Local MCP profiles

Free is the default for missing/unselected `access_profile`; explicit `free`, `local_controlled`, `token_only` and `protected` choices are retained. The settings file is `%LOCALAPPDATA%\CyWinTask\mcp-access.json`. `CYWINTASK_MCP_CONFIG` selects an isolated file for testing; migrations preserve unrelated keys. A profile change restarts the endpoint. Token profiles generate a token or use `CYWINTASK_MCP_TOKEN` with at least 32 characters.

Free uses `LocalAccessProfile::free`, the separate `LocalMcpEndpoint` handler and `Policy::allow_all()`. Every local process can call its registered operations without a token, SDK permission or extra stop confirmation. Argument validation and collector identity protections remain. The chat, standalone `invoke` and stdio retain controlled permissions. See [all four profiles](../Documentation/Documentation.html#/en/mcp/profiles).

## Standalone CLI

The [CLI guide](../Documentation/Documentation.html#/en/cli) covers stdout/stderr, exit codes 0/1/2, invocation, process identity and bounded reports. `--allow-details` enables advanced reports and `--allow-stop` permits controlled noninteractive stops for that invocation; termination still needs `confirm:true`, PID and creation time.

## Integrated chat

The [Assistant guide](../Documentation/Documentation.html#/en/assistant) covers provider/model configuration, detection, streaming, cancellation, manual attachments and history. History is disabled by default under `%LOCALAPPDATA%\CyWinTask\chat`; restoring it is separate. Context size `0` retains provider behavior. Demo mode disables real connections/actions. Real tool calls depend on model support; cancelling generation cannot undo an already submitted stop.

## External MCP

The [transport guide](../Documentation/Documentation.html#/en/mcp/transports) covers stdio, standalone HTTP and the graphical endpoint. HTTP binds only to `127.0.0.1`, path `/mcp`; port `0` selects a free port. Token profiles use Bearer authentication. The public `/.well-known/cymcp` advertisement identifies server SDK version 0.8.0, the same as negotiation. It exposes no token or catalog; CyWinTask does not scan ports.

`/v1` retains Bearer authentication and controlled permissions in every profile. A valid `CYWINTASK_MCP_TOKEN` protects the CLI endpoint; otherwise an internal random token does. In the graphical application the protected-profile token also protects `/v1`. Free adds no `/v1` permissions. Modern discovery uses protocol `2026-07-28`, `server/discover`, `tools/list` and `tools/call`, with a 30-second discovery TTL. Measurements and mutations are not cached. The shared resource registry retains explicit filtered/large results temporarily in memory. No filesystem search or disk spooling is enabled.

## Deferred discovery, native grep and optional facilities

Chat host tools and both MCP transports expose `ToolGateway`: five bootstrap tools,
or six through `CodeModeGateway`. Search `view:"categories"` to get counts for the
existing `permissions`, `system`, `process`, `ui` prefixes. Filter by exact `category`
and description/name `query`, load `cy_tools_describe({name})`, then use
`cy_tools_call({name,arguments})`. Follow search cursors with identical filters.
Every registered operation remains searchable, including currently denied tools.
The original registry enforces permissions, schemas and cancellation on each call.
Standalone `list/describe/invoke` and authenticated `/v1` retain their direct API.
`remote describe/invoke` adapts operation names to the gateway automatically.

Add `grep:{text:"error",ignore_case:true,limit:10,context_lines:1}` to
`cy_tools_call`. The SDK filters before sending the result to the agent or VM,
using no external executable. Continue on `cy_resources_grep` with the returned
`resource.uri`, identical grep options and `cursor:nextCursor`; never rerun the
operation. Results are private to the calling principal, with a five-minute TTL,
64 MiB/128-result memory quotas and 60-second cursors. Controlled and unrestricted
profiles use separate stores. No result or write is automatically retried.

Embedded JavaScript is enabled by default in `Build-Native.ps1` (CMake
`CYMCP_BUILD_CODE_MODE=ON`). `-QuickJSSource`/`CYMCP_QUICKJS_SOURCE_DIR` supplies
offline QuickJS-NG 0.18.0 sources. Its MIT license is packaged; no qjs/Node.js,
shell, helper process or JavaScript DLL is used. Use `-CodeMode:$false` or
`CYMCP_BUILD_CODE_MODE=OFF` to build the five-tool gateway. Selecting Code Mode in a binary built without it
fails explicitly. Default VM limits remain the SDK defaults: 64 MiB, 256 KiB stack,
5 seconds active execution, 64 pending calls, one native worker per execution.

Code Mode and the on-demand documentation index are enabled in the distributed
application without an environment configuration. A build without the module
automatically uses discovery without Code Mode. To override these defaults, set
`CYWINTASK_TOOLS_CONFIG` to a UTF-8 JSON file before starting the application/CLI.
Only supplied fields override the defaults. Configuration is
loaded when each access gateway is first needed; restart after changes. Example:

```json
{"code_mode":true,"documentation":{"enabled":true}}
```

Use `{"code_mode":false,"documentation":{"enabled":false}}` to disable both at runtime.

Documentation defaults to the installed `Documentation/DocAI.md`, the complete
CyDoc reader, and two explicitly registered text manuals. Bodies load only on
first resource read/grep; the index never downloads a link. Missing files leave
their links `readable:false`. Each selected file is bounded to 16 MiB and frozen
on first read; a changed file size requires a restart. Optional
`documentation.entries` replaces the defaults with SDK link metadata (`id`,
`title`, `uri`, `kind`, `format`, `mime_type`, `description`, `language`, `version`).
An optional `path` explicitly registers a local resource at that URI; relative
paths resolve from the executable directory. Only host-selected files are exposed.
PDF files use binary resource transport; `binary:true` also selects it for a custom format.
CyDoc, Markdown, HTML, PDF, OpenAPI and custom format labels are retained.
See [example configuration](../native/Tools.example.json) and
[embedded chain](../native/ProcessChain.example.js).

Codex app-server uses dynamic host tools; API adapters use their tool transport.
Native CLI/ACP adapters receive no fictitious host-tool attachment: configure their
native MCP connection to CyWinTask and the desired profile. The UI explains this
route. Provider MCP settings detected by the SDK are preserved. A native client's
own permissions/configuration remain distinct from CyWinTask's operation policy.

## Shared optional CyInsight session

`Build-Native.ps1 -Insight` enables `CYMCP_ENABLE_INSIGHT`; it can be combined with
`-CodeMode`. `-CyInsightSource` sets the standard FetchContent override for offline
sources. The SDK requires shared CyInsightLib >=0.1.1 and pins
`bc844721f2c1be0d037cc506be4f7d0d921329a4` when fetching. The application links
`CyMCP::Insight` and owns one session in each executable before creating services;
workers and tools are destroyed before session finalization. Set
`CYWINTASK_TRACE_FILE` to opt into a capture. Without it no capture is opened.
Static scope names never include arguments, scripts, links, queries or results.
The shared runtime DLL and MIT notice are packaged together on Windows. Disabled
builds have no CyInsight dependency or trace argument evaluation.

The application and collector target Windows. `ToolIntegration` keeps its
dependencies limited to Core and optional CodeMode/Insight; this integration does
not expand the application's supported platforms. Run standalone Windows checks
from a C++ developer prompt:

```sh
cmake -S native/tests/gateway -B out/gateway -DCYMCP_SOURCE_DIR=D:/deps/CyMCPSDK -DCYMCP_BUILD_CODE_MODE=ON
cmake --build out/gateway -j 4
ctest --test-dir out/gateway --output-on-failure -j 4
```

Repeat with `CYMCP_BUILD_CODE_MODE=OFF`. The suite includes SDK Core/resources/documentation tests,
Code Mode when enabled, and host tests of discovery, paginated grep without replay,
lazy documentation, policies, schemas, cancellation, ownership and concurrent VMs.
`-OfflineNuGetSource` selects a local package source for Windows builds when the
default offline cache is absent. Installed transport checks are also available:

```powershell
$env:CYWINTASK_TEST_DIST = 'D:/build/CyWinTask'
python native/tests/gateway_integration.py
python native/tests/gateway_integration.py --code-mode
python native/tests/gateway_integration.py --without-module # binary compiled without Code Mode
```

## Local verification

`Build-Native.ps1 -Checks` tests an in-memory chat provider, streaming/cancellation, registry reads, rejected confirmation and an allowed stop of a test-created process. It also checks profile migration, explicit choices, UI command catalogs, initial refusals, UI-thread dispatch, revoked permissions and Free argument validation. MCP checks cover exact public discovery, `probe_local_mcp`, a real SDK client, separate authentication and `/v1` rights in every profile. SDK discovery checks use the pinned revision and run locally.

`python native/tests/mcp_integration.py` exercises CLI, stdio and all HTTP profiles. `python native/tests/mcp_app_integration.py` launches the real UI with isolated settings and tests default/migrated Free, reading, mutations and termination of a test-created process, plus retained controlled/protected choices. `python native/tests/mcp_hub_integration.py` checks CyMCPHub discovery; set `CYMCPHUB_EXE` when needed. Use `CYWINTASK_TEST_DIST` for an isolated distribution. No external AI provider is required. Theme/density launch choices are not live settings.
