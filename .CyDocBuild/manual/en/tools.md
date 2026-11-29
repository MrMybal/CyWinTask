---
id: tools
title: Console and display settings
description: Use a persistent local shell and adjust language, zoom and launch settings.
section: Tools
order: 110
revision: 2
previous: operations
next: updates
---

## Use the Console {#console}

Open **Console** (**Ctrl+4**) and choose CMD or PowerShell. The session persists between commands, so its current directory and shell state remain available. For a harmless check, enter `pwd` in PowerShell or `cd` in CMD; the output shows the current folder.

The shell runs with the application's permissions. **Clear view** clears displayed output; **Restart session** starts a new shell. Use **Copy output** when you need the displayed text. Up/Down recalls command history. Demo mode does not run real commands. If the session is unavailable, restart it and verify that the selected shell is installed.

## Language and zoom {#display}

Select English or Français in the sidebar. Text zoom ranges from 100 to 170%; **Ctrl++** increases it, **Ctrl+-** decreases it and **Ctrl+0** restores 115%. On narrow windows use **Display and language**. Language and zoom are saved under `HKCU\Software\CyWinTask`.

## Launch options {#launch-options}

Theme and density are chosen at launch, rather than changed live. For example, from the application directory:

```powershell
.\CyWinTask.exe --performance --theme navy --density compact
```

The launch example opens Performance with the navy theme and compact density. Use [the shortcut and launch reference](doc:reference) for other pages. The manual's own theme, zoom and language controls belong to the reader; they do not configure CyWinTask.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).
