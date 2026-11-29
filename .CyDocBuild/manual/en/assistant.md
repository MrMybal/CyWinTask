---
id: assistant
title: Use the Assistant
description: Connect a provider, choose tool permissions and manage chat history.
section: Tools
order: 70
revision: 2
previous: hardware
next: cli
---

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
