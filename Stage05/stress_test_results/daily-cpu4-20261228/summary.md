# Stage05 validation

**PASS** · multi-day · 3/3 stages

Each stage cell shows mean million operations/s and sample CV. The final CV compares stage means. A negative loss indicates a gain.

| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |
|---|---:|---:|---:|---:|---:|---|
| 1,000,000 | 41.25 / 1.09% | 41.43 / 3.41% | 42.23 / 0.29% | 1.26% | -0.46% | Pass |
| 10,000,000 | 40.27 / 0.82% | 41.69 / 0.11% | 41.81 / 0.80% | 2.08% | -3.53% | Pass |
| 100,000,000 | 40.86 / 0.13% | 41.69 / 0.17% | 41.87 / 0.12% | 1.30% | -2.03% | Pass |
| 1,000,000,000 | 39.01 / 3.85% | 41.55 / 0.12% | 41.86 / 0.07% | 3.83% | -6.51% | Pass |

- [Stage 1](stage-1/results.json) · 2026-12-28T13:37:59Z · pass
- [Stage 2](stage-2/results.json) · 2026-12-29T14:00:35Z · pass
- [Stage 3](stage-3/results.json) · 2026-12-30T14:30:35Z · pass
