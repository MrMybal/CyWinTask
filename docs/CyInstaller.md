# Installation and updates with CyInstaller

[Français](CyInstaller.fr.md) · [User installation/update manual](../Documentation/Documentation.html#/en/updates)

CyWinTask 0.12.0 uses the official CyInstaller 0.1.0 release at `410d520f2f7298f61f8046b27d1e7ce0f338a37a`. The permanent identity remains `mrmybal.cywintask`; the public release repository remains `MrMybal/CyWinTask`.

## Install and migrate

The offline setup defaults to user scope; machine scope needs elevation. Initial migration from Inno Setup uses the stable `CyWinTask-CyInstaller` destination beside the historical installation. Close the old program, back up data, install in an empty destination and verify before removing the old installation with its own uninstaller.

Installed-copy MCP settings and chat remain in `%LOCALAPPDATA%/CyWinTask` and its `chat` folder. Language/zoom remain in `HKCU/Software/CyWinTask`. Exports remain at user-selected paths. Autonomous portables keep configuration, history, cache and logs inside their own `UserData`; UI settings are `UserData/config/ui.json`. A move of the entire closed portable folder keeps it independent of other copies. There is no automatic import or deletion of existing global settings.

Public releases through 0.11.0 used Inno Setup and have no CyInstaller signing policy. Local experimental 0.12.0 packages used Ed25519. Those installations, and any root-policy installations, refuse an ordinary update to GitHub mode. Back up data, uninstall the experimental managed copy with its own trusted engine while preserving config/data, and make a fresh installation using the new trusted setup. Never edit receipts to weaken trust. Keep the old public trust information with any experimental package retained for recovery.

## Use updates

All application update entry points use the engine beside that copy under `_cyinstall`: background checks, Updates button and `--check-updates`. Portables also include `CyInstallerUpdate.exe`. A portable receipt has `portable:true`, `install_dir:"."` and `_cyinstall/portable.json`; paths resolve from its executable root, never the working directory or a global app lookup.

The application invokes `startup`, confirms after real collection starts, and honors rollback code 103. The updater verifies/downloads before requesting normal closure; collection, MCP and Console sessions close normally, then relaunch receives `--cy-updated-from`. Failed checks remain visible errors. Raw development builds do not auto-update.

## Build and sign locally

The historical heading is retained for existing links. This release uses **GitHub mode with no signing step**, no private key and no `--key` parameter:

```json
"signing": {"mode": "github"}
```

Verification uses the configured GitHub repository over HTTPS, expected sizes and SHA-256. It is not an Ed25519 publisher signature. No `update.json.sig` or embedded GitHub token is produced. Protect the repository and the initial distribution. Online assets must be accessible without authentication; do not change repository visibility to work around this requirement.

```powershell
python packaging/Sync-CyInstaller.py
./packaging/Build-Release.ps1 -Checks -BuildDir artifacts/build-0.12.0
```

`CyInstaller-source.json` pins the official archive and executable SHA-256 values; the downloader and builder validate before executing the tools. Maintainer Git credentials may read the private engine repository, but never ship. The engine is Windows x64. This application has no Linux distribution.

The builder compiles current sources and bundles both .NET runtimes. `-AppDir` may reuse only a matching version already built from those sources. Update `native/APP_VERSION`, project metadata, changelog and bilingual notes for future versions. A subsequent GitHub-mode release can use `-Previous` pointing at the previous GitHub-mode update.json. Do not feed an older Ed25519 update document to a trust downgrade.

Publish the whole output: offline .exe, websetup .exe, user-facing `*-portable.zip`, updater `*-portable-payload.zip`, installed payload ZIP, engine ZIP, `cyinstaller.json`, `update.json` and `SHA256SUMS.txt`. The normal ZIP payload is not a complete first-use portable. Preserve the whole Documentation folder and all notices. No GitHub Actions is needed.

## Verify and recover

Local acceptance tests use the real app, actual setups and both portable copies in the engine sandbox. Verify startup/confirm, update/relaunch, refusal of altered files, local data preservation, relocation, isolation from a second portable and an installed copy, and rollback. Reports and machine-specific diagnostics stay in ignored artifacts outside distributions.

Repair installed copies through their own trusted engine/setup. Restore a broken portable from its full archive while preserving backed-up UserData. Do not fabricate metadata or borrow another copy's engine. Keep the previous known-good release until the new release and uploaded hashes are verified.
