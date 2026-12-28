# Stage05 validation

**FAIL** · short-interval · 3/3 stages

Each stage cell shows mean million operations/s and sample CV. The final CV compares stage means. A negative loss indicates a gain.

| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |
|---|---:|---:|---:|---:|---:|---|
| 1,000,000 | 38.70 / 7.59% FAIL | 38.73 / 5.07% FAIL | 41.93 / 1.25% | 4.67% | -0.07% | Fail |
| 10,000,000 | 40.77 / 1.22% | 35.59 / 4.82% | 41.11 / 0.35% | 7.90% | +12.69% | Fail |
| 100,000,000 | 40.66 / 0.24% | 38.14 / 0.49% | 40.33 / 0.43% | 3.44% | +6.18% | Pass |
| 1,000,000,000 | 39.13 / 3.71% | 38.13 / 0.40% | 38.91 / 3.47% | 1.35% | +2.55% | Pass |

- [Stage 1](stage-1/results.json) · 2026-12-28T13:26:31Z · fail
- [Stage 2](stage-2/results.json) · 2026-12-28T13:27:59Z · fail
- [Stage 3](stage-3/results.json) · 2026-12-28T13:29:59Z · pass
