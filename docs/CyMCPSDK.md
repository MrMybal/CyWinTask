# Assistant, CLI and MCP

[Français](CyMCPSDK.fr.md) · [Assistant manual](../Documentation/Documentation.html#/en/assistant) · [CLI](../Documentation/Documentation.html#/en/cli) · [MCP](../Documentation/Documentation.html#/en/mcp) · [Operation reference](../Documentation/Documentation.html#/en/operations)

The complete English user instructions are in the reader, with a matching French edition. This companion retains SDK build and verification details for maintainers. The Assistant, CLI and four MCP profiles have been available since CyWinTask 0.9.0.

## Build and versions

CyWinTask compiles CyMCPSDK **0.7.5** at `35d2d4fd85982d3d0ba278594e85fa37f325b4f2` and CyUI **1.3.0** at `1e9ed1f5fb6981fb54644184766c44a3cb93691e`; see `native/CYMCP_REVISION` and `native/CYUI_REVISION`. Adjacent checkouts are preferred, including `../CyMCPSDK` and `../CyImgui_Interface`. Sync scripts obtain the pinned sources when needed. A modified/shared CyUI checkout is used only to extract the pinned commit into `artifacts/cyui-<revision>`; existing changes are preserved. The build checks the revision and `CYUI_VERSION` / `CYUI_VERSION_NUM` (1.3.0 / 10300). A clean SDK cache can be updated; local changes are never overwritten.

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

The [transport guide](../Documentation/Documentation.html#/en/mcp/transports) covers stdio, standalone HTTP and the graphical endpoint. HTTP binds only to `127.0.0.1`, path `/mcp`; port `0` selects a free port. Token profiles use Bearer authentication. The public `/.well-known/cymcp` advertisement identifies server SDK version 0.7.5, the same as negotiation. It exposes no token or catalog; CyWinTask does not scan ports.

`/v1` retains Bearer authentication and controlled permissions in every profile. A valid `CYWINTASK_MCP_TOKEN` protects the CLI endpoint; otherwise an internal random token does. In the graphical application the protected-profile token also protects `/v1`. Free adds no `/v1` permissions. Modern discovery uses protocol `2026-07-28`, `server/discover`, `tools/list` and `tools/call`, with a 30-second discovery TTL. Measurements and mutations are not cached. Pagination and history limits bound responses. No file search, text resource, change journal, subscription or large-result disk store is needed. No other application's MCP server is connected to the chat.

## Local verification

`Build-Native.ps1 -Checks` tests an in-memory chat provider, streaming/cancellation, registry reads, rejected confirmation and an allowed stop of a test-created process. It also checks profile migration, explicit choices, UI command catalogs, initial refusals, UI-thread dispatch, revoked permissions and Free argument validation. MCP checks cover exact public discovery, `probe_local_mcp`, a real SDK client, separate authentication and `/v1` rights in every profile. SDK discovery checks use the pinned revision and run locally.

`python native/tests/mcp_integration.py` exercises CLI, stdio and all HTTP profiles. `python native/tests/mcp_app_integration.py` launches the real UI with isolated settings and tests default/migrated Free, reading, mutations and termination of a test-created process, plus retained controlled/protected choices. `python native/tests/mcp_hub_integration.py` checks CyMCPHub discovery; set `CYMCPHUB_EXE` when needed. Use `CYWINTASK_TEST_DIST` for an isolated distribution. No external AI provider is required. Theme/density launch choices are not live settings.
