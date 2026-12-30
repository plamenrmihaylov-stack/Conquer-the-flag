# Stage05 final multi-day results · 28–30 December 2026

**CPU 4 passed. CPU 3 failed one across-day variability check.** All 24 individual workload measurements passed their daily checks and all eight aggregate rows met the 20% degradation limit. Keep CPU 4 as the preferred validation core for this workstation. No run was removed.

Throughput is in million operations per second. CV is the sample standard deviation of the three daily means divided by their mean, computed from unrounded observations. The limit is 5%.

| CPU | Operations | Dec 28 | Dec 29 | Dec 30 | Across-day CV | Result |
|---|---:|---:|---:|---:|---:|---|
| 3 | 1M | 41.71 | 41.18 | 41.83 | 0.82% | PASS |
| 3 | 10M | 40.60 | 41.80 | 41.81 | 1.68% | PASS |
| 3 | 100M | 40.51 | 41.59 | 41.73 | 1.61% | PASS |
| 3 | 1B | 37.96 | 41.61 | 41.80 | 5.35% | FAIL |
| 4 | 1M | 41.25 | 41.43 | 42.23 | 1.26% | PASS |
| 4 | 10M | 40.27 | 41.69 | 41.81 | 2.08% | PASS |
| 4 | 100M | 40.86 | 41.69 | 41.87 | 1.30% | PASS |
| 4 | 1B | 39.01 | 41.55 | 41.86 | 3.83% | PASS |

The first day was slower on the largest workload. Without concurrent PMU evidence the cause is unknown. Later software samples from the parser benchmark cannot explain this stress-test result. These measurements do not change the individual parser optimization verdicts.

[CPU 3 daily records](stress_test_results/daily-cpu3-20261228/summary.md) · [CPU 4 daily records](stress_test_results/daily-cpu4-20261228/summary.md) · [Hardware checks](TMA.md)
