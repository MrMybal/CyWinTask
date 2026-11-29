---
id: processes
title: Inspect processes
description: Search, sort and identify processes before choosing an action.
section: Manual
parent: overview
order: 20
revision: 1
previous: quickstart
next: investigate-slowdown
---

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
