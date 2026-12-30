# Three-stage validation for Stage05

Run on the same Linux host with a tested FFC header, GCC, Python 3.10+ and an available CPU core. Use a new output directory for every sequence. The runner checks binary, C source and FFC header hashes, compiler and flags, CPU model, core and result sums. It cannot identify a physical host from its CPU model alone.

| Stage | Purpose | Daily schedule | Quick schedule |
|---|---|---|---|
| 1 | Establish a reference for each workload | Day 1 | Start immediately |
| 2 | Repeat the complete reference protocol | At least 24 hours after stage 1 starts | Immediately after stage 1 ends |
| 3 | Confirm repeatability against both earlier stages | At least 24 hours after stage 2 starts | 30 seconds after stage 2 ends |

The current protocol, `same-process-v2`, keeps the warmup and all three trials for each workload in one process. It resets the sum and both timers before each trial and writes output after the last trial. The old runner started separate processes. The [original runner](stress_test_results/sequence-20261228/original/) is retained to reproduce older results. Do not mix protocols in one sequence. Legacy sequences can be reported but cannot be resumed with the current runner.

The gate still uses elapsed nanoseconds (`ns`). Process CPU nanoseconds (`cpu_ns`) are diagnostic only. The CPU clock wraps the wall-clock measurement, so a small positive excess is possible. Small differences between the clocks cannot rule out host scheduling or frequency changes under WSL2.

Each stage recompiles [validated.c](validated.c) and runs [the checked protocol](CHECKED_RUN.md) in a fresh process. Each of four levels has one fixed warmup followed by three measured trials. One sequence covers 9,999,000,000 measured operations and 120,000,000 warmup operations. No trial is retried or removed after a poor result.

## Collect over three days

From the project root, run the following command once per stage. A daily scheduler can invoke the same command with a fixed working directory and absolute paths. Allow more than 24 hours between starts to accommodate scheduling jitter. No background job is installed.

```bash
python3 Stage05/sequence.py --next --ffc "$FFC_DIR" --cpu 3 --out Stage05/stress_test_results/daily-01
```

The next stage is determined from the recorded files. An early invocation leaves them unchanged. A completed performance failure remains part of the sequence. Continue recording later stages even after a failure. For an interrupted or corrupted stage, keep the evidence and start a separate sequence.

## Check repeatability now

```bash
python3 Stage05/sequence.py --quick --ffc "$FFC_DIR" --cpu 3 --out Stage05/stress_test_results/quick-01
python3 Stage05/sequence.py --report --out Stage05/stress_test_results/quick-01
python3 -B -m unittest discover -s Stage05
```

The report command recomputes the summary from raw JSON without running the workload. A short-interval pass demonstrates only same-session repeatability. Multi-day scope requires both start gaps to reach 86,400 seconds.

## Read the result

- Within each stage, each workload must have sample CV at most 5% and mean throughput loss at most 20% against that stage's one-million reference.
- Across stages, this extension applies those same limits to the sample CV of the three workload means and the worst loss of either repeat against stage 1 for that workload. Negative loss indicates faster throughput. These additional checks are a design choice for Stage05.
- All checks must pass. The result stays incomplete until three stages exist. Read sequence.json for scope, elapsed gaps, failed workload sizes and cross-stage results. Each stage-N/results.json retains individual observations and within-stage statistics.
- A completed sequence returns 0 for pass or 1 for failure. A successful intermediate --next returns 0 while its status remains incomplete. A failed intermediate stage returns 1. An incomplete --report returns 2. Invalid inputs and collection errors return nonzero.

## First short-interval sequence · 2026-12-28

[Summary](stress_test_results/sequence-20261228/summary.md) · [Combined JSON](stress_test_results/sequence-20261228/sequence.json)

The three fresh checked processes started 86 and 122 seconds apart on the same Intel Core 3 100U WSL2 CPU 3 with GCC 15.2, ffc ff899f5 and matching binary hashes. Stage 1 and stage 3 exceeded the CV limit on one million operations. Stage 3 also exceeded it on ten million. All degradation checks passed. Both larger workloads passed all checks. These data do not establish multi-day stability.

Unit tests passed before collection. cpu-perf library_status reported d347f68e430b and 246/291 sources indexed. The ask query included GCC flags, the earlier 100-million CV and the unavailable cycles event. It returned no directly applicable passage. Using the Stage05 limits across means is a local validation design choice. The cycles:u probe returned unsupported. Sampling, Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and children are unavailable.

## Same-process follow-up · 2026-12-28

[CPU 3 sequence](stress_test_results/continuous-20261228/summary.md) · [CPU 4 sequence](stress_test_results/continuous-cpu4-20261228/summary.md)

The CPU 3 sequence failed the 1-million within-stage limit in stages 1 and 2 (7.59% and 5.07%) and the 10-million across-stage limit (7.90%). In the first 1-million block the guest CPU and elapsed times differed by less than 0.08 ms per trial. These clocks cannot explain the variability.

For one follow-up sequence, a 10-second sample of guest busy ticks from /proc/stat showed the lowest combined activity on the CPU 4–5 sibling pair (0 and 2 ticks). The CPU 3 test was still running during that observation. CPU 4 was chosen before running the comparison. All trials were retained. The identical executable passed all levels on CPU 4. Both runs used the Intel Core 3 100U, WSL2, GCC 15.2, ffc ff899f5 and the original 5% CV and 20% loss limits. The runs were sequential, so CPU affinity and changes in background activity cannot be separated.

| Operations | CPU 4 max within-stage CV | CPU 4 across-stage CV |
|---|---:|---:|
| 1 million | 4.85% | 0.84% |
| 10 million | 2.66% | 4.00% |
| 100 million | 3.06% | 2.93% |
| 1 billion | 2.82% | 1.16% |

To reproduce the passing configuration on this workstation, use the command below from the workspace root. Choose the same core for every stage of a daily sequence. Explicit affinity avoids silently changing existing CPU 3 studies.

```bash
python3 Stage05/sequence.py --quick --ffc ffc --cpu 4 --out Stage05/stress_test_results/cpu4-replication
```

The CPU 4 result covers one short-interval sequence. Multi-day validation remains open. cpu-perf library_status returned d347f68e430b with 246/291 sources indexed. The ask query included the previous CVs, GCC flags and process layout. FlexSC material did not establish a cause. No cycles event was available. Sampling, Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and children are unavailable for both configurations.
