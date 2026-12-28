# Redis FFC performance baseline

## Stage05 stability follow-up · 2026-12-28

**Day 1 passed on both CPUs. Multi-day validation remains incomplete.** This snapshot includes one of three daily stages per CPU. Each subsequent start must be at least 24 hours after the previous one. The scheduler writes locally. Later results require a separate publication.

| CPU | Short-interval sequence | Day 1 maximum workload CV | Daily evidence |
|---|---|---:|---|
| 3 | [Failed at 1M and 10M](Stage05/stress_test_results/continuous-20261228/summary.md) | 3.58% | [1 of 3](Stage05/stress_test_results/daily-cpu3-20261228/summary.md) |
| 4 | [Passed all workloads](Stage05/stress_test_results/continuous-cpu4-20261228/summary.md) | 3.85% | [1 of 3](Stage05/stress_test_results/daily-cpu4-20261228/summary.md) |

The [earlier sequence](Stage05/stress_test_results/sequence-20261228/summary.md) used separate processes. The follow-up kept each workload’s warmup and measured trials together. See the [sequence methodology](Stage05/SEQUENCE.md) and [daily scheduler](Stage05/DAILY.md) for the full protocol.

## Stage05 checked stress test · 2026-12-28

**All four workloads passed** the 5% sample coefficient of variation (CV) limit and the 20% mean throughput loss limit. The reference was 41.35 million operations/s at one million operations. Loss uses the unrounded reference mean.

| Operations per run | Mean million ops/s | Sample CV | Throughput loss | Verdict |
|---|---:|---:|---:|---|
| 1 million | 41.35 | 0.54% | 0.00% | Pass |
| 10 million | 40.56 | 0.97% | 1.91% | Pass |
| 100 million | 40.64 | 0.37% | 1.71% | Pass |
| 1 billion | 40.58 | 0.34% | 1.86% | Pass |

The 12 measured runs covered 3,333,000,000 operations on an Intel Core 3 100U under WSL2, pinned to CPU 3 with GCC 15.2 and ffc `ff899f5`. Each workload had a separate 10-million-operation warmup followed by three measured trials. The runner checks parser status, full input consumption and the value of each parse against a precomputed `strtod` reference for ten fixed strings.

The 100-million workload recorded **0.37% CV** in this session. The [historical Stage05 test](#stage05-stress-test-reference) recorded 6.30% and failed. The revised runner adds validation, precomputes string lengths and uses a fixed warmup. These changes prevent attributing the difference to a parser speedup or concluding that variability is resolved across sessions.

[Checked report](Stage05/CHECKED_RUN.md) · [Raw trials and hashes](Stage05/stress_test_results/checked-20261228/results.json) · [Runner](Stage05/validated.py) · [C source](Stage05/validated.c) · [Tests](Stage05/test_validated.py)

## CX-04 parser throughput · 2026-12-28

FFC led on mesh in 17 of 18 runs. The median paired advantage was **5.37%**. On random, fast_float led in 17 of 18 runs. Canada had the smallest median gap.

The study recorded 108 measurements from 18 runs of one executable on an Intel Core 3 100U, x86_64 WSL2, pinned to CPU 3. GCC 15.2 Release used `-O3 -march=native -DFFC_ROUNDS_TO_NEAREST`. Parser revisions were ffc `ff899f5` and fast_float `46b2fba`. The control uses the first fastfloat row (char input).

| Dataset | Parser | Median MB/s | Million floats/s | A/A spread % | Late vs early % |
|---|---|---:|---:|---:|---:|
| random | ffc | 2468.0 | 117.63 | 24.58 | -16.01 |
| random | fastfloat | 2761.9 | 131.64 | 28.42 | -9.59 |
| canada | ffc | 2088.0 | 119.99 | 14.59 | -11.53 |
| canada | fastfloat | 2106.1 | 121.03 | 17.30 | -11.45 |
| mesh | ffc | 2010.3 | 273.86 | 21.65 | -12.66 |
| mesh | fastfloat | 1896.4 | 258.35 | 14.45 | -12.67 |

The paired difference is the median of `100 × (ffc / fastfloat − 1)` calculated within each run. Positive values favor FFC.

| Dataset | Median paired ffc difference | Range % | Runs with ffc ahead |
|---|---:|---:|---:|
| random | -10.52% | -16.02–1.42 | 1/18 |
| canada | -3.67% | -6.79–5.69 | 3/18 |
| mesh | +5.37% | -2.59–9.07 | 17/18 |

**Stability matters.** A/A spread is the range divided by the median, expressed as a percentage. Late vs early compares the final six runs with the first six. Both parsers slowed on every dataset. Random FFC spread reached 24.58% across all runs, although one three-run block measured just 1.06%. Measure a fresh A/A floor for each candidate session. Hardware cycle counters were unavailable, so the cause of the slowdown remains unknown.

[Run chart](experiments/EXP-CX-04/throughput.svg) · [CSV](experiments/EXP-CX-04/runs.csv) · [Raw logs](experiments/EXP-CX-04/bench-results/) · [Method and reproduction](experiments/EXP-CX-04/README.md)

The [three-run CX-02 baseline](experiments/EXP-CX-02/baseline.md) and [CX-03 candidate review](experiments/EXP-CX-03/report.md) remain available. CX-03 used identical executables and demonstrated no optimization gain.

## Historical benchmarks · 2026-12-27

Stage04 and Stage05 used different workloads and harnesses from CX-04. Keep their operations-per-second results separate from the parser measurements above.

| Stage | Workload | Reported mean throughput | Scope |
| --- | --- | ---: | --- |
| [Stage04](#stage04-parsing-benchmark) | 5 million parses per run | 99.95 million ops/s | Three benchmark runs |
| [Stage05](#stage05-stress-test-reference) | 1 million operations per run | 37.45 million ops/s | Three stress-test baseline runs |

The stages use different harnesses; these values are **not a head-to-head
comparison**. See [measurement limitations](#measurement-limitations) before
using any number as a regression threshold.

**On this page:** [Stage04](#stage04-parsing-benchmark) ·
[Stage05](#stage05-stress-test-reference) ·
[Measurement limitations](#measurement-limitations)

## Stage04: parsing benchmark

The [Stage04 report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/BENCHMARK_RESULTS.md)
reports three runs of 5 million parsing operations each:

| Run | Operations | Duration (ms) | Throughput (million ops/s) | Latency (ns/op) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 5,000,000 | 50.437 | 99.13 | 10.09 |
| 2 | 5,000,000 | 49.446 | 101.12 | 9.89 |
| 3 | 5,000,000 | 50.194 | 99.61 | 10.04 |
| **Mean** | **5,000,000 per run** | **50.026** | **99.95** | **10.01** |

The reported throughput range is **99.13-101.12 million ops/s**. Run-level
latency is total elapsed time divided by the number of operations.

The reported environment was WSL2 Ubuntu on x86-64, using GCC 15.2.0 with
`-O3 -march=native`. The [benchmark source](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/bench_ffc.c)
cycles through ten input strings. See the [Stage04 setup guide](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/README_STAGE04.md)
for setup requirements.

## Stage05: stress-test reference

The [Stage05 results](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/stress_test_results/STRESS_TEST_RESULTS.md)
report three runs per stress level:

| Operations per run | Mean throughput (million ops/s) | Min | Max | Sample CV |
| --- | ---: | ---: | ---: | ---: |
| 1 million | 37.45 | 35.75 | 38.70 | 4.07% |
| 10 million | 38.79 | 37.71 | 39.66 | 2.56% |
| 100 million | 34.38 | 31.89 | 35.83 | 6.30% |
| 1 billion | 32.27 | 32.12 | 32.39 | 0.43% |

### Throughput by workload

Each `#` represents approximately 2 million operations/s; the numbers at the
right are the reported means, not estimates from the bars.

```text
Operations per run   Mean throughput (million ops/s)
1 million            ###################   37.45
10 million           ###################   38.79
100 million          #################     34.38
1 billion            ################      32.27
```

### Run-average latency

These are percentiles of **three run-average latencies**, not per-operation
latency samples.

| Operations per run | P50 (ns/op) | P90 (ns/op) | P99 (ns/op) |
| --- | ---: | ---: | ---: |
| 1 million | 26.39 | 27.97 | 27.97 |
| 10 million | 25.64 | 26.52 | 26.52 |
| 100 million | 28.23 | 31.36 | 31.36 |
| 1 billion | 30.96 | 31.14 | 31.14 |

### Sample CV

Each `#` represents approximately 0.5 percentage points. The report's threshold
is 5%; only the 100-million-operation level exceeds it.

```text
Operations per run   Sample CV
1 million            ########        4.07%
10 million           #####           2.56%
100 million          #############   6.30%  > 5%
1 billion            #               0.43%
```

## Measurement limitations

For the December 27 protocol, the [reconciled Stage05 report](Stage05/STAGE05_FINAL_REPORT.md) confirms
the 37.45 million operations/s baseline. Only the 100-million workload exceeded
the 5% sample coefficient of variation limit. All mean throughput losses stayed
within 20%. The runner used throughput as a checksum, so successful completion
does not establish parsing accuracy. P90 and P99 both select the largest of
three run averages.

The Stage04 report's stated percentage variance does not match the standard
deviation calculation shown in that report, so it is not used as a noise floor
here. Three runs are insufficient to establish reliable tail latency. Historical
checksums and success claims do not independently establish parsing correctness.

Stage04 and Stage05 use different harnesses, so their throughput figures are not
directly comparable. The Stage05 script uses a hard-coded local FFC path and
includes billion-operation runs; inspect its configuration and resource impact
before running it.

For a new baseline, record the source revision, CPU, operating system, compiler
and flags, input data, exact commands, run count, individual results, and
correctness checks. Measure the current noise floor and investigate discrepancies
and variability before drawing conclusions.
