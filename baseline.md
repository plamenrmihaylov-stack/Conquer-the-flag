# Redis FFC performance baseline

Historical results reported on **2026-12-27**. These are not new measurements
or production guarantees. Compare future measurements only with the same
workload, build, hardware, and measurement method.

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

| Operations per run | Mean throughput (million ops/s) | Min | Max | Reported variance |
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

### Reported variance

Each `#` represents approximately 0.5 percentage points. The report's threshold
is 5%; only the 100-million-operation level exceeds it.

```text
Operations per run   Reported variance
1 million            ########        4.07%
10 million           #####           2.56%
100 million          #############   6.30%  > 5%
1 billion            #               0.43%
```

## Measurement limitations

The 100-million-operation level exceeded the report's 5% variance threshold.
The [final report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/STAGE05_FINAL_REPORT.md)
instead gives 37.78 million operations/s for the 1-million baseline; its listed
run values average approximately 37.45. The two Stage05 documents also report
different variances for some levels. The tables above use the detailed results.
Resolve these discrepancies before using the results as a regression threshold.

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
