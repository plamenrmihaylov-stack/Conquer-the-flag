# Stage05 validation

**FAIL** · short-interval · 3/3 stages

Each stage cell shows mean million operations/s and sample CV. The final CV compares stage means. A negative loss indicates a gain.

| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |
|---|---:|---:|---:|---:|---:|---|
| 1,000,000 | 35.89 / 13.84% FAIL | 40.71 / 2.03% | 39.04 / 7.52% FAIL | 6.35% | -8.77% | Fail |
| 10,000,000 | 40.78 / 0.41% | 38.88 / 1.83% | 38.77 / 7.07% FAIL | 2.86% | +4.92% | Fail |
| 100,000,000 | 40.75 / 0.18% | 38.38 / 1.18% | 40.67 / 0.41% | 3.37% | +5.81% | Pass |
| 1,000,000,000 | 40.33 / 1.22% | 37.24 / 3.21% | 38.67 / 3.17% | 3.99% | +7.66% | Pass |

- [Stage 1](stage-1/results.json) · 2026-12-28T13:20:22Z · fail
- [Stage 2](stage-2/results.json) · 2026-12-28T13:21:48Z · pass
- [Stage 3](stage-3/results.json) · 2026-12-28T13:23:50Z · fail
