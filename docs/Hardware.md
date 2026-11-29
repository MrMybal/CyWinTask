# Hardware analysis in CyWinTask 0.11.0

[README](../README.md) · [Version notes](../VERSION.md) · [Français](Hardware.fr.md)

The hardware features described here remain present in the 0.12.0 source tree. Read the [English hardware and temperature manual](../Documentation/Documentation.html#/en/hardware) for the complete guide, tutorials and troubleshooting.

## GPU processes

Open **Processes → GPU processes**. A row associates a process with an adapter, so the same PID may appear on several GPUs. The table shows the busiest engine, local/shared GPU memory, confidence, CPU and process memory when available. Click headings to sort and reverse; numeric memory sorting handles KiB, MiB and GiB, with unavailable values last. Click for inspection, double-click to locate the task in the main table, or right-click for available actions.

Confidence comes from local Authenticode verification and file location; it does not replace a security analysis. Protected processes may expose neither path nor score.

## Performance and sensors

Performance offers cards or rows for CPU, physical/committed memory, GPUs, disks and network, plus details and detached graphs with up to 60 seconds of real measurements. Temperatures groups sensors in a tree and shows current/minimum/maximum/average values where available. A separate HWiNFO CSV log can also be read.

CyHWInfo supplies hardware inventory, GPU telemetry and accessible advanced sensors. Its bridge needs .NET 8; some sensors also require explicitly installed signed PawnIO. If the driver is absent or inaccessible, native measurements remain available. Administrator access may expose more sensors without guaranteeing support. Availability depends on hardware and drivers; a measured zero remains valid.
