# Hyper-V readiness for Intel hardware profiling

**Deferred · 2026-12-28** — Continue the existing [Stage05 daily validation](Stage05/DAILY.md) on WSL2. No separate VM is needed for the current work. This note authorizes no installation, reboot or change to the scheduled jobs.

## Last verified state

| Component | Observation |
|---|---|
| Host | Windows 11 Pro, Intel Core 3 100U |
| Virtualization | Windows hypervisor present. Full Hyper-V role and management tools disabled. |
| Guest | WSL 3.0.5.0, Linux 6.18.58.1 |
| CPU counters | No CPU PMU exposed. The kernel reported software events only. The cycles probe failed. |
| TMA | Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and children unavailable. |
| Automation | Both validation and publication timers were active at the last check. |

## Prepared tools

- [Windows configuration helper](Stage05/IntelPmu.ps1) passed syntax validation. PowerShell execution policy blocked execution, including the preview. No policy or Windows feature was changed.
- [Linux counter check](Stage05/verify_pmu.py) found no usable hardware counters in the current guest. A successful future check would verify cycles and instructions only.
- [TMA capture and anomaly screening](Stage05/TMA.md) requires separate validation of pipeline-slot measurements. Timing variation alone cannot establish a TMA anomaly.

## When to revisit

Revisit only if hardware profiling becomes necessary and a maintenance window is approved. First check whether the current guest exposes counters. If it still does not, evaluate native Linux or a dedicated Hyper-V guest. The Hyper-V helper targets a separately managed VM and cannot enable counters inside the existing WSL2 guest.

Keep future hardware results separate from the current WSL2 baseline. Record the environment, CPU affinity, binary hash, capture scope and raw evidence before comparing measurements.

[Microsoft guidance on Intel performance monitoring in Hyper-V](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/manage/performance-monitoring-hardware)

## WSL host capability check · December 28, 2026

The host-side [CPUID probe](Stage05/wsl_pmu_host.c) returned 20. Microsoft Hyper-V reported ChildPerfmonPmuSupported = 0 (leaf 0x40000006, EAX bit 20). The user's .wslconfig was absent. On x64 the [WSL 3.0.5 configuration](https://github.com/microsoft/WSL/blob/3.0.5/src/windows/common/WslCoreConfig.h#L367) defaults hardwarePerformanceCounters to true. The [VM creation code](https://github.com/microsoft/WSL/blob/3.0.5/src/windows/service/exe/WslCoreVm.cpp#L1667-L1673) also requires the [child PMU capability](https://github.com/microsoft/WSL/blob/3.0.5/src/windows/inc/wdk.h#L330-L354). Explicitly writing the default would not change this result. The full Hyper-V role is not a prerequisite for this WSL feature.

To retest after a future platform update, run in a Windows-mounted WSL directory with Clang, GNU ld and Windows interop. The executable must run on Windows to read the host view. Exit 21 means advertised, 20 means unavailable, and any other code is inconclusive. Verify guest counters independently before collecting TMA.

```bash
clang --target=x86_64-w64-windows-gnu -O2 -ffreestanding -c Stage05/wsl_pmu_host.c -o /tmp/pmuhost.o
ld -mi386pep --no-insert-timestamp -e probe --subsystem console /tmp/pmuhost.o -o ./wsl_pmu_host.exe
./wsl_pmu_host.exe && echo 'Unexpected zero exit' || echo "Probe code $?"
python3 Stage05/verify_pmu.py --cpu 4
```
