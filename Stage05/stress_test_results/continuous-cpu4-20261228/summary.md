# Stage05 validation

**PASS** · short-interval · 3/3 stages

Each stage cell shows mean million operations/s and sample CV. The final CV compares stage means. A negative loss indicates a gain.

| Operations | Stage 1 | Stage 2 | Stage 3 | Across CV | Worst loss vs stage 1 | Result |
|---|---:|---:|---:|---:|---:|---|
| 1,000,000 | 40.35 / 4.85% | 40.12 / 0.53% | 40.79 / 2.45% | 0.84% | +0.56% | Pass |
| 10,000,000 | 40.93 / 0.93% | 38.17 / 2.66% | 40.95 / 0.72% | 4.00% | +6.75% | Pass |
| 100,000,000 | 39.53 / 3.06% | 38.21 / 0.50% | 40.51 / 1.19% | 2.93% | +3.34% | Pass |
| 1,000,000,000 | 38.13 / 0.91% | 38.32 / 0.28% | 38.98 / 2.82% | 1.16% | -0.49% | Pass |

- [Stage 1](stage-1/results.json) · 2026-12-28T13:31:30Z · pass
- [Stage 2](stage-2/results.json) · 2026-12-28T13:33:00Z · pass
- [Stage 3](stage-3/results.json) · 2026-12-28T13:35:00Z · pass
