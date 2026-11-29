---
id: hardware
title: Hardware and temperatures
description: Inspect GPU processes, sensor availability and hardware inventory.
section: Manual
parent: performance
order: 60
revision: 2
previous: investigate-gpu
next: assistant
---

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
