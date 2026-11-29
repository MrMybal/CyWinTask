---
id: updates
title: Install, migrate and update
description: Understand the 0.12.0 CyInstaller migration and recover from update errors.
section: Manual
parent: quickstart
order: 120
revision: 2
previous: tools
next: troubleshooting
---

## Which version is installed? {#getting-started}

CyWinTask 0.12.0 introduces CyInstaller installation and autonomous portable updates. Get the [Windows x64 release](https://github.com/MrMybal/CyWinTask/releases/tag/v0.12.0). The application version is separate from the CyInstaller engine version, 0.1.0.

## Migrate an older installation {#migration}

The offline setup defaults to per-user scope; machine scope needs elevation. First installation uses the stable `CyWinTask-CyInstaller` directory beside the historical `CyWinTask` directory. An initial destination must be empty.

1. Close the older application and back up settings/history outside both program directories.
2. Run the trusted new setup in its separate destination.
3. Verify the application and your settings before removing the older Inno Setup installation with its own uninstaller.

Installed copies keep MCP settings in `%LOCALAPPDATA%\CyWinTask`, chat history in its `chat` subfolder, and language/zoom in `HKCU\Software\CyWinTask`. Sensor exports remain at user-selected locations. No migration hook moves or deletes these data.

The public 0.11.0 and older releases used Inno Setup, not CyInstaller signing. A local experimental 0.12.0 installed with Ed25519 cannot accept this GitHub-mode release as an ordinary update. Back up data, remove that experimental managed installation with its own engine while keeping config/data, then use the new trusted setup. Do not edit receipts or delete trust metadata to bypass the refusal. An existing root-authority installation has the same restriction.

## Use an autonomous portable copy {#portable}

Download `CyWinTask-0.12.0-win-x64-portable.zip`, extract the entire archive and run `CyWinTask.exe`. Keep `bridge`, `cyhwinfo-lhm`, `_cyinstall` and `CyInstallerUpdate.exe` together. Each copy owns its updater and stores MCP settings in `UserData/config`, chat history in `UserData/data`, cache in `UserData/cache` and logs in `UserData/logs`. Language/zoom are in `UserData/config/ui.json`. These folders are preserved during updates and rollback.

Close a portable copy before moving its entire folder. It remains independent of installed CyWinTask and of other portable copies after relocation. It does not automatically import global AppData or registry settings. To adopt older portable settings, back up the old data and explicitly copy `mcp-access.json` into the new config folder and the contents of the old `chat` directory into the new data folder while both programs are closed. Old global files remain untouched.

The `*-portable-payload.zip` is updater input, not the first-use download. Use the full `*-portable.zip` to create a new copy. Required .NET runtimes accompany the application; privileged hardware sensors can still require an explicitly installed PawnIO driver.

## Check for an update {#check-updates}

Use **Updates… → Check and install…**, `CyWinTask.exe --check-updates`, or the portable copy's `CyInstallerUpdate.exe`. Every entry uses the engine in that copy's `_cyinstall`. It shows release notes and manages checks, downloads and installation. **Later** leaves CyWinTask open. Accepting an update requests normal closure of collection, MCP and Console sessions; save any work in those sessions first.

The engine relaunches with `--cy-updated-from`; a healthy application confirms startup, and rollback is available when a previous version was retained. Automatic checks follow engine preferences. A failed check remains an error, not an “up to date” result. Raw development builds do not check automatically.

## Understand GitHub verification {#verification}

This release explicitly uses `signing.mode: github`: the configured `MrMybal/CyWinTask` GitHub repository over HTTPS, expected sizes and SHA-256 hashes determine accepted downloads. It has no Ed25519 signature, publisher key or `update.json.sig`. Hashes verify integrity against repository metadata; they are not an independent cryptographic publisher signature. No GitHub token is embedded. Online checks need release files accessible without authentication.

## Recover from a failure {#recovery}

Read the error in **Updates…** and retry a temporary network failure. Repair a managed installation with its trusted setup/engine. For a damaged portable, restore the full trusted portable archive separately and copy back your saved `UserData`; never fabricate a receipt or borrow another copy's engine. Keep backups until recovery is verified. See [troubleshooting](doc:troubleshooting#updates).
