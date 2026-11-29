---
id: performance
title: Read performance graphs
description: Compare resource histories and interpret missing or overlapping values.
section: Manual
parent: overview
order: 40
revision: 1
previous: investigate-slowdown
next: investigate-gpu
---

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
