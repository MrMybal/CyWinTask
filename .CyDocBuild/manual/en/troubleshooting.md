---
id: troubleshooting
title: Troubleshooting
description: Start from a symptom, check its cause and recognize a successful recovery.
section: Help
order: 130
revision: 2
previous: updates
next: reference
---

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
