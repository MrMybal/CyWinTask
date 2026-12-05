# Changelog

## [0.13.0] - 2026-12-05
<!-- cyinstaller: severity=recommended -->

### Added
- Embedded Code Mode enabled by default for in-process API chains.
- On-demand AI/manual documentation index and readable English/French resources.
- Native result grep with context, retained-result pagination and no command replay.
- Optional application-owned CyInsight tracing session.

### Changed
- CyMCPSDK 0.8.0 at 721df76, with deferred schemas and category discovery.
- CLI, integrated chat and MCP share the application gateways and retain their access policies.
- Windows x64 installer, portable and update payload built locally.

## [0.12.0] - 2026-11-29
<!-- cyinstaller: severity=recommended -->

### Added
- Autonomous Windows portable packages with copy-local UserData, updater and relocation support.
- Offline English/French CyDoc 0.2.0 manual with guided tasks, diagrams and troubleshooting.
- Installation, GitHub HTTPS/SHA-256 updates, startup confirmation and rollback through CyInstaller.
- A single update service, background checks and a CyInstaller update window in CyWinTask.
- Local release packaging with offline setup, engine archive, GitHub-mode update manifest and checksums.

### Changed
- Basic process samples no longer wait for optional GPU counter initialization.
- Allow a bounded cold start for on-demand Windows device metrics.
- Explicit CyInstaller GitHub trust mode without signing keys; signed experimental installations require a new trusted installation.
- CyUI 1.3.0 and full .NET runtimes in both distributions.
- CyMCPSDK 0.7.5 at 35d2d4f, including local MCP discovery and public advertisements.
- Free is the default local MCP profile; explicit profile choices and protected SDK access are preserved.
- Existing configuration, chat history, UI language and zoom remain at their original locations.
- Packaging correction: fresh installations use the real CyWinTask folder name, keep the existing per-scope parents and allow a custom destination. Existing recorded installation paths are preserved; the application binaries and version are unchanged.

## [0.11.0] - 2026-11-23

### Changed
- Native CyUI process, performance, temperature, system and assistant views, with a persistent console.
