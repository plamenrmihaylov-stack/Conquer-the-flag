# Stage05 validation

**FAIL** · multi-day · 3/3 stages

Each stage cell shows mean million operations/s and sample CV. The final CV compares stage means. A negative loss indicates a gain.

| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |
|---|---:|---:|---:|---:|---:|---|
| 1,000,000 | 41.71 / 0.69% | 41.18 / 1.25% | 41.83 / 0.47% | 0.82% | +1.26% | Pass |
| 10,000,000 | 40.60 / 1.17% | 41.80 / 0.31% | 41.81 / 0.58% | 1.68% | -2.96% | Pass |
| 100,000,000 | 40.51 / 0.33% | 41.59 / 0.23% | 41.73 / 0.16% | 1.61% | -2.66% | Pass |
| 1,000,000,000 | 37.96 / 3.58% | 41.61 / 0.16% | 41.80 / 0.08% | 5.35% | -9.61% | Fail |

- [Stage 1](stage-1/results.json) · 2026-12-28T13:39:53Z · pass
- [Stage 2](stage-2/results.json) · 2026-12-29T14:02:08Z · pass
- [Stage 3](stage-3/results.json) · 2026-12-30T14:32:07Z · pass
