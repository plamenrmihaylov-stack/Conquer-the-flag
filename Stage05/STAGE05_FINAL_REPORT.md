# Stage05: Redis FFC Performance Engineering Stress Test - Final Report

**Test date** 2026-12-27 · **Reconciled** 2026-12-28

**Follow-up:** The [checked run on December 28](CHECKED_RUN.md) passed both limits at all four workloads under a revised protocol.

**One historical performance criterion failed.** At 100 million operations, throughput varied by 6.30% across three runs, exceeding the 5% limit. Every workload stayed within the 20% limit on mean throughput loss. The largest loss was 13.82% at one billion operations. The available evidence does not establish parser accuracy or production readiness.

## Throughput

Each run and mean is in millions of operations per second. Change compares each workload's unrounded mean with the one-million-operation mean. Positive values indicate higher throughput.

| Operations per run | Run 1 | Run 2 | Run 3 | Mean | Sample CV | Change | CV limit |
|---|---:|---:|---:|---:|---:|---:|---|
| 1 million | 35.75 | 37.89 | 38.70 | 37.45 | 4.07% | 0.00% | Pass |
| 10 million | 37.71 | 39.66 | 39.01 | 38.79 | 2.56% | +3.60% | Pass |
| 100 million | 35.42 | 35.83 | 31.89 | 34.38 | 6.30% | −8.19% | **Fail** |
| 1 billion | 32.39 | 32.30 | 32.12 | 32.27 | 0.43% | −13.82% | Pass |

The [stress-test script](stress_test.py) labels the sample coefficient of variation (CV) as “Variance.” It calculates 100 × sample standard deviation / mean. The third 100-million run fell to 31.89 million operations/s. All three observations remain in the calculation. The records do not establish why throughput fell.

## Time per operation

Each value is elapsed time divided by the operation count, in ns/op.

| Operations per run | Run 1 | Run 2 | Run 3 | Median | Maximum |
|---|---:|---:|---:|---:|---:|
| 1 million | 27.97 | 26.39 | 25.84 | 26.39 | 27.97 |
| 10 million | 26.52 | 25.21 | 25.64 | 25.64 | 26.52 |
| 100 million | 28.23 | 27.91 | 31.36 | 28.23 | 31.36 |
| 1 billion | 30.87 | 30.96 | 31.14 | 30.96 | 31.14 |

The script selects the largest of three run averages for both P90 and P99. Its P99.9 field defaults to zero with three observations. Per-operation tail latency remains unknown.

## Scope and validation

The script generates a single-threaded C loop over ten fixed decimal strings and measures elapsed time with `CLOCK_MONOTONIC`. It specifies GCC with `-O3 -march=native -DFFC_ROUNDS_TO_NEAREST -std=c99`. Increasing the iteration count extends the workload. This test does not exercise Redis client concurrency. Stage04 and CX-04 use different workloads, so their rates cannot quantify Stage05 degradation.

The [detailed results](stress_test_results/STRESS_TEST_RESULTS.md) report 12 successful runs covering 3,333,000,000 requested operations. Success means the runner received timing output from a successful process. The loop ignores parser return values and leaves its sum unused. The Python runner stores throughput as the checksum. Neither correctness nor the number of calls retained after optimization can be verified from these records.

Before using Stage05 for release decisions, validate parser status and values against known answers, consume a verifiable result outside the timed loop, and repeat the 100-million workload with the binary hash, machine configuration and individual timings retained.

## Reconciliation record

This review used the [original run tables](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/c70f7c7e99431da291bca1416faf1ed6ac97a3aa/Stage05/STAGE05_FINAL_REPORT.md#L237-L253), the detailed results and the script. No benchmark was rerun. The arithmetic mean of 35.75, 37.89 and 38.70 rounds to **37.45**, correcting the earlier 37.78. The corrected CVs for 1 million, 10 million and 1 billion replace 3.98%, 3.09% and 0.42%, respectively. The [baseline](../baseline.md#stage05-stress-test-reference) uses the same figures.

The original report remains available in version history alongside the [QA framework](QA_PILLARS_FRAMEWORK.md). No hardware captures were retained for this review. Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and their children are unavailable for all workloads.

The cpu-perf library_status check returned revision d347f68e430b with 246 of 291 sources indexed. The ask query included the GCC flags, monotonic timer, three baseline rates and 100-million CV. It surfaced clock_gettime(2). The script and retained values determine the calculations above.
