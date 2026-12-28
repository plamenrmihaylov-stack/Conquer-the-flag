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
