---
id: quickstart
title: Install and get started
description: Launch CyWinTask and make a first comparison without changing processes.
section: Manual
parent: overview
order: 10
revision: 2
previous: overview#getting-started
next: processes
---

## Requirements {#requirements}

Use Windows x64; the published installer targets Windows 10 or later. The process collector includes its .NET runtime. The required .NET 8 runtimes are included. Some advanced sensors require the signed [PawnIO driver](https://pawnio.eu/). Install that driver explicitly only when you need the corresponding sensors. Native measurements remain available without the advanced sensor bridge.

## First launch {#getting-started}

Goal: open the application and identify the most active resource. No process termination or administrator access is needed for this exercise.

```steps
{"items":[{"title":"Get the published build","body":"Open the [0.12.0 release](https://github.com/MrMybal/CyWinTask/releases/tag/v0.12.0) and choose the installer or portable ZIP. The portable archive includes its own updater.","result":"You have a Windows x64 setup or ZIP from the release page."},{"title":"Install or extract","body":"Run the installer, or extract the entire ZIP into a folder. Keep `bridge`, `cyhwinfo-lhm`, `_cyinstall` and `CyInstallerUpdate.exe` beside `CyWinTask.exe`.","result":"The executable and its companion folders are together.","troubleshooting":"If collection fails, check the [startup remedies](doc:troubleshooting#startup) before moving individual files."},{"title":"Take a first reading","body":"Start `CyWinTask.exe`, open **Performance** with **Ctrl+2**, and let several samples arrive. Compare CPU, memory, GPU, disk and network.","result":"Available resources show current measurements and a growing history. Unavailable counters remain marked as unavailable."},{"title":"Find a process","body":"Open **Processes** with **Ctrl+1**. Click the CPU or memory column to sort, then select one row to inspect it.","result":"The side inspector identifies the selected process. Continue with [process analysis](doc:processes) or the [slowdown tutorial](doc:investigate-slowdown)."}]}
```

## Make the interface readable {#display}

Choose English or Français in the sidebar. Adjust text size with **Ctrl++**, **Ctrl+-** or the zoom buttons; **Ctrl+0** restores 115%. In a narrow window the sidebar becomes icons, and **Display and language** contains these options. Theme and density are launch options; see [the reference](doc:reference#launch-options).

## Keep help available {#help}

Open `Documentation/Documentation.html` from the application folder. Keep its complete `DocData` folder alongside it when copying the manual. This manual opens directly from local files. The [installation and update guide](doc:updates) explains migration, portable data and GitHub verification.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).
