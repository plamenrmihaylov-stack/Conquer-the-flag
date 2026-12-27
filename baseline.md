# Redis FFC performance baseline

These are historical results reported on 2026-12-27, not new measurements or
production guarantees. Compare future measurements only with the same workload,
build, hardware, and measurement method.

## Stage04: parsing benchmark

The [Stage04 report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/BENCHMARK_RESULTS.md)
reports three runs of 5 million parsing operations each:

| Metric | Reported value |
| --- | ---: |
| Mean throughput | 99.95 million operations/s |
| Mean latency | 10.01 ns/operation |
| Throughput range | 99.13-101.12 million operations/s |

The reported environment was WSL2 Ubuntu on x86-64, using GCC 15.2.0 with
`-O3 -march=native`. See the [Stage04 setup guide](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/README_STAGE04.md)
and benchmark source for the workload and setup requirements.

## Stage05: stress-test reference

The [Stage05 results](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/stress_test_results/STRESS_TEST_RESULTS.md)
report three runs per stress level:

| Operations per run | Mean throughput (million operations/s) | Reported variance |
| --- | ---: | ---: |
| 1 million | 37.45 | 4.07% |
| 10 million | 38.79 | 2.56% |
| 100 million | 34.38 | 6.30% |
| 1 billion | 32.27 | 0.43% |

The 100-million-operation level exceeded the report's 5% variance threshold.
The [final report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/STAGE05_FINAL_REPORT.md)
instead gives 37.78 million operations/s for the 1-million baseline; its listed
run values average approximately 37.45. Resolve this discrepancy before using
the results as a regression threshold. Stage05's latency percentiles summarize
three run averages, not per-operation latency samples.

Stage04 and Stage05 use different harnesses, so their throughput figures are not
directly comparable. The Stage05 script uses a hard-coded local FFC path and
includes billion-operation runs; inspect its configuration and resource impact
before running it.

For a new baseline, record the source revision, CPU, operating system, compiler
and flags, input data, run count, individual results, and correctness checks.
Investigate measurement discrepancies and variability before drawing conclusions.
