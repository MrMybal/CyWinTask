---
id: overview
title: CyWinTask
description: Understand system activity and choose the right investigation.
section: Manual
order: 0
revision: 2
previous:
next: quickstart
---

CyWinTask is a Windows x64 task manager for inspecting processes and following CPU, memory, GPU, disk and network activity. Start with an overall reading, find the processes involved, then inspect their identity and measurements.

## Start here {#getting-started}

- [Install and take your first readings](doc:quickstart).
- [Investigate a slowdown](doc:investigate-slowdown) with a short guided exercise.
- [Understand GPU activity](doc:investigate-gpu), including shared memory and process groups.
- [Resolve a missing reading or connection problem](doc:troubleshooting).

## Choose a task {#choose-a-task}

This map links the main investigations. Scroll normally to keep reading; choose **Explore graph** to pan and zoom, or use its text view to follow the same links.

```graph
{"id":"task-map","nodes":[{"id":"start","title":"What do you need?","description":"Choose the symptom or task to investigate.","x":0,"y":100,"outputs":[{"id":"next","label":"Choose","type":"exec"}]},{"id":"slow","title":"A slow computer","description":"Compare resource load, then inspect a process.","x":330,"y":0,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:investigate-slowdown#getting-started"},{"id":"gpu","title":"GPU activity","description":"Distinguish process, branch and adapter readings.","x":330,"y":160,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:investigate-gpu#getting-started"},{"id":"missing","title":"A missing reading","description":"Check collection, permissions and sensor availability.","x":330,"y":320,"inputs":[{"id":"in","label":"Start","type":"exec"}],"link":"doc:troubleshooting#missing-readings"}],"links":[{"from":["start","next"],"to":["slow","in"]},{"from":["start","next"],"to":["gpu","in"]},{"from":["start","next"],"to":["missing","in"]}]}
```

## What each page does {#pages}

| Application page | Use it to |
| --- | --- |
| Processes | Search, sort, inspect a task and examine related processes. |
| Performance | Compare resources and read up to 60 seconds of measured history. |
| Temperatures | Inspect available sensor readings or a separate HWiNFO CSV log. |
| System | Read CPU, memory, motherboard and GPU inventory. |
| Assistant | Ask a configured provider to use the operations you allow. |
| Console | Keep a local CMD or PowerShell session open between commands. |

## Version and limits {#limits}

This manual describes CyWinTask 0.12.0, with installed and autonomous portable editions. Updates use the configured GitHub repository over HTTPS and SHA-256, without an Ed25519 signature. Availability of counters and sensors depends on Windows, hardware, drivers and permissions. A missing reading is not proof of zero activity.

CyWinTask does not replace Windows Task Manager or its shortcuts. Application history, startup-program management and service management are not yet included. Its local confidence score is an observation about a file, not a malware verdict. CyWinTask is licensed under GNU AGPL v3.0; third-party components retain their own terms.

## Reading this manual {#reader}

Use the tree, page outline and previous/next links to move through a topic. **Ctrl+K** searches the manual. The language selector keeps the current page and explicit section when switching between English and French. Diagrams and images can be enlarged inside the reader; **Escape** closes the enlarged view. **My space** holds bookmarks and notes. Their persistence depends on your browser's local storage policy; export personal data before closing if storage is unavailable.

For the autonomous portable edition, settings and history stay in its own `UserData` folder; installed-copy paths remain unchanged. See [portable storage and relocation](doc:updates#portable).
