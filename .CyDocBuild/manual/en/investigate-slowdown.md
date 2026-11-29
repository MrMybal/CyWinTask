---
id: investigate-slowdown
title: Tutorial — investigate a slowdown
description: Move from a sustained resource load to a verified process identity.
section: Manual
parent: processes
order: 30
revision: 1
previous: processes
next: performance
---

## Goal and preparation {#getting-started}

Find which resource is busy and which process merits closer inspection. Start CyWinTask with live collection, leave updates running and reproduce a familiar workload. This exercise needs no administrator access and stops no processes. Demo mode is useful for learning the controls, but its fictional values cannot diagnose your computer.

## Follow the evidence {#steps}

```steps
{"items":[{"title":"Find sustained activity","body":"Open **Performance** with **Ctrl+2**. Observe several samples of CPU, memory, disk, network and GPU. Read each unit and time scale.","result":"You can name a resource with sustained activity, or see that the slowdown does not coincide with a resource peak.","troubleshooting":"If curves do not advance, resume collection. For unavailable values, follow [missing readings](doc:troubleshooting#missing-readings)."},{"title":"Inspect a candidate","body":"Open **Processes**, sort by the relevant exposed CPU, memory or GPU column, and select a row. For disk/network symptoms, use the overall resource view as context; do not assume the table provides per-process I/O attribution.","result":"The inspector shows an identifiable candidate, with its PID and available executable information."},{"title":"Check related activity","body":"Expand its related-process branch and compare the children. If investigating GPU, compare flat and tree readings using [the GPU tutorial](doc:investigate-gpu).","result":"You distinguish the selected task from its child processes and avoid counting a branch twice."},{"title":"Compare after a normal change","body":"If appropriate, save work and close the suspected application normally. Return to **Performance** and observe new samples over a comparable interval.","result":"You can report whether activity decreased. A correlation is evidence to investigate, not proof of a fault."}]}
```

## Record a useful observation {#result}

For example: “During a file copy, disk activity remained high; after the copy finished, it dropped.” Include the resource, interval and visible change. A process name or confidence score alone cannot explain a slowdown. If there is no sustained load, examine the workload and available measurements before deciding to stop anything.
