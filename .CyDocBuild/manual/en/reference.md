---
id: reference
title: Shortcuts and launch reference
description: Find navigation keys, launch arguments and the meaning of common terms.
section: Help
order: 140
revision: 1
previous: troubleshooting
next:
---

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
