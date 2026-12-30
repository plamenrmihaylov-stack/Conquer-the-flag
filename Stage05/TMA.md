# TMA noise and anomalies · Stage05

**Hardware evidence unavailable on December 28, 2026.** The Intel Core 3 100U WSL2 guest did not expose hardware cycles. The command `perf stat -e cycles:u true` returned “No supported events found. The cycles:u event is not supported.” The local topdown-profiler query for runs labelled Stage05 over the previous seven days returned none. There are no usable capture IDs, slot samples, child measurements or collection-quality estimates. No conclusion about the presence or absence of TMA anomalies is possible.

| Pipeline slots | CPU 3 | CPU 4 |
|---|---|---|
| Frontend_Bound | unavailable | unavailable |
| Bad_Speculation | unavailable | unavailable |
| Backend_Bound | unavailable | unavailable |
| Retiring | unavailable | unavailable |

## Timing observations to investigate

[CPU 3](stress_test_results/continuous-20261228/summary.md) exceeded the 5% timing CV limit on the one-million workload in stages 1 and 2 (7.59% and 5.07%). Its ten-million stage means varied by 7.90%. [CPU 4](stress_test_results/continuous-cpu4-20261228/summary.md) passed the short sequence. Both CPUs passed the first daily stage. These are throughput observations. The runs occurred at different times and cannot isolate a core effect.

On hardware with counter support, repeat matched captures of the same binary, workload and pinned CPU and keep each run separate. Check whether slow intervals repeatedly coincide with a change in a particular slot category beyond normal same-binary variability. A similar distribution in fast and slow intervals would weaken that explanation. A whole-process capture cannot identify a parser-specific cause.

## Screen captured intervals

Use a Linux topdown-profiler export, with one JSON file per run. Keep the raw export private and inspect labels before sharing. From the repository root, run

```bash
uvx --from topdown-profiler==0.3.3 topdown export --run-id "$RUN_ID" --db "$DB" -o run.json
python3 Stage05/tma_noise.py run.json > noise.json
python3 -B -m unittest discover -s Stage05
```

The analyzer checks each CPU and timestamp independently. Missing or duplicate root shares, nonfinite or out-of-range percentages, incompatible units, and totals outside 100 ± 1 percentage point invalidate the capture. It does not rescale values. Check unsupported events, multiplexing, missing whole intervals, scope, workload alignment and collector status in the raw capture as well.

For each CPU and measured metric, including dotted children, the report gives the window count, median, median absolute deviation (MAD), range and flagged timestamps. At least five observations are required to screen for spikes. A spike is an absolute deviation from the median greater than the larger of 2 percentage points and 3 × 1.4826 × MAD. This descriptive rule can miss sustained shifts. It is a review aid, not a significance test or a performance gate. The options --total-tolerance and --minimum-jump adjust only this screen.

Exit 0 means no flags, 1 requests review for spikes, collector markers or short series, and 2 indicates invalid input. Retain the output with the export checksum, tool revision, exact command, binary hash, CPU affinity, SMT state, workload and duration. The script runs offline and leaves the scheduled timing tests unchanged.

The cpu-perf library_status check reported d347f68e430b and 247/291 indexed sources. The ask query included the failed cycles probe and GCC flags. The response surfaced pmu-tools. The screen uses the installed topdown-profiler 0.3.3 transfer schema and locally chosen diagnostic thresholds. Synthetic test fixtures are excluded from the measurement record.

## Intel Linux capture workflow

Both WSL2 probes failed on December 28, 2026. See [CPU 3](tma-probes/cpu3/status.json) and [CPU 4](tma-probes/cpu4/status.json). Windows 11 Pro build 26300, WSL 3.0.5.0, Linux 6.18.58.1 and perf 7.0.14 were checked. The guest exposes neither arch_perfmon nor a CPU PMU. Windows WPR lists native host counters, which cannot be attributed to this Linux benchmark from the available evidence. No kernel permissions or virtualization settings were changed.

Run the following from the project root on a PMU-enabled Intel Linux host. Provide perf, taskset, pmu-tools with toplev.py on PATH, uv and the FFC checkout. Start with a fresh private output directory. The probe returns 3 for missing counters. Success at this step establishes cycles access only.

```bash
python3 Stage05/capture_tma.py --cpu 4 --out probe-4
```

After a successful probe, use the exact checked binary and metadata from a validation stage on that host. If validated.py has already removed the temporary binary, rebuild with its recorded compiler and flags. The collector checks the executable hash, C source, CPU model and core against the reference before collecting. Do not mix machines or rebuilds in a comparison.

```bash
gcc -O3 -march=native -DFFC_ROUNDS_TO_NEAREST -std=c99 -D_POSIX_C_SOURCE=200809L \
  -I "$FFC_DIR" Stage05/validated.c -o stress -lm
uv run --no-project --with topdown-profiler==0.3.3 python Stage05/capture_tma.py \
  --cpu 4 --binary ./stress --reference "$STAGE_RESULTS_JSON" --out capture-4
```

On hybrid CPUs set --group core or --group atom according to the verified PMU type of the selected CPU. Collect separately for CPU 3. The Intel runner in topdown-profiler 0.3.3 selects CPU 0 when supplied PIDs. This script builds the command with explicit -C and no PID, records the affinity inside the taskset wrapper, and measures one logical CPU, including competing work. It requests level 2 at one-second intervals over the fixed warmup and three checked billion-operation trials. This separate run cannot explain individual historical short-trial spikes.

Inspect status.json, affinity.txt, stdout, stderr, export.json and noise.json. A screen with no flags returns 0, review returns 1, invalid windows return 2 and unavailable or unsuccessful collection returns 3. Inspect raw stderr for multiplexing and tool warnings before accepting any interpretation. Keep private paths and raw data local. The scheduled daily jobs do not launch this collector.

The installed library passed an integration test with synthetic CSV and a simulated command. Live collection still requires hardware verification. The cpu-perf follow-up ask included both perf errors, kernel and WSL versions. It surfaced pmu-tools and the Linux perf tutorial. The direct device checks establish the current blocker.

## Automated hardware checks · 30 December 2026

The local user timer `ffc-pipeline.timer` checks CPUs 3 and 4 sequentially at 04:35 local time while WSL is available. It uses the Stage05 daily lock. The first run found no CPU PMU on either core. Both sets of four slot shares remain unavailable. The cpu-perf library at d347f68e430b had 248/291 sources indexed. The query with the unsupported cycles error surfaced perf_event_open documentation. The decision to skip collection follows the actual failed probes.

Run `systemctl --user start ffc-pipeline.service` for a manual check. Inspect `~/.local/state/ffc-pipeline/latest.json` and the corresponding UTC directory for probe errors and capture files. The service returns 0 for clean measurements, 1 for review, 2 for setup or capture errors, 3 for unavailable hardware and 4 for a busy lock. Nonzero codes appear as failed in systemd. The timer remains scheduled. Disable it with `systemctl --user disable --now ffc-pipeline.timer`.

When probes succeed the wrapper checks the December 28 sequence's Day 3 source, header, flags and rebuilt executable hash, then runs the collector described above. The new measurements are independent of the completed daily stages. The pipeline check makes no changes to their verdicts.
