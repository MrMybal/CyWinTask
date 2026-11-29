---
id: investigate-gpu
title: Tutorial — explain GPU activity
description: Compare an adapter with its processes without adding incompatible counters.
section: Manual
parent: performance
order: 50
revision: 1
previous: performance
next: hardware
---

## Goal and preparation {#getting-started}

Identify an adapter and the processes using it. You need available Windows GPU counters and a running graphics workload. If a counter is unavailable, the useful result is to identify that limit; a dash does not mean that the application uses no GPU.

## Compare the views {#steps}

```steps
{"items":[{"title":"Select the adapter","body":"Open **Performance**, choose a GPU and note its adapter name, load and available memory readings.","result":"You have an adapter-level reference for the current interval."},{"title":"Find its processes","body":"Open **Processes → GPU processes**. Locate the same adapter group and sort GPU or memory. Click a row to inspect it; double-click to locate it in the main list.","result":"You can associate a process with the adapter. A PID on two adapters is two associations, not necessarily a duplicate error."},{"title":"Check the scope","body":"Compare the flat-list GPU value with its related-process tree. The flat value is for one process; a parent tree value includes its descendants.","result":"You can explain which value represents one task and which represents a branch."},{"title":"Separate memory counters","body":"Read local VRAM, shared GPU memory and committed GPU memory as distinct quantities. Compare the same type of reading over a similar interval.","result":"You avoid treating shared RAM as dedicated VRAM or adding overlapping totals."}]}
```

## Explain a difference {#result}

A hypothetical parent at 20% and child at 15% do not imply 35% for the branch: the parent tree reading already includes descendants. The busiest-engine percentage is not an additive total of all engines. Sampling times, adapter scope and unavailable counters can also explain differences between views.

For missing temperatures, use [hardware prerequisites](doc:hardware#performance-and-sensors). For a missing GPU counter, follow [troubleshooting](doc:troubleshooting#gpu).
