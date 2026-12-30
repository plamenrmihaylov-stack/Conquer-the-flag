# CX-04 · Baseline stability on 28 December 2026

The same executable ran 18 times. The last six runs had lower median throughput than the first six for both parsers on every dataset. On mesh, the two declines were nearly equal (12.66% and 12.67%). Random ffc had the largest decline at 16.01%. This makes random the strongest target for a future optimization, but local drift limits small performance claims.

![Per-run throughput on three datasets with separate scales](throughput.svg)

| Dataset | Parser | Median MB/s | Median Mfloat/s | Middle 50% MB/s | A/A % | Three-run floors % | Late vs early % | Even vs odd % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| random | ffc | 2468.0 | 117.63 | 2225.1–2492.2 | 24.58 | 1.06–23.51 | -16.01 | -1.51 |
| random | fastfloat | 2761.9 | 131.64 | 2487.4–2765.0 | 28.42 | 0.15–28.16 | -9.59 | -0.12 |
| canada | ffc | 2088.0 | 119.99 | 1885.9–2103.9 | 14.59 | 0.20–12.39 | -11.53 | +0.30 |
| canada | fastfloat | 2106.1 | 121.03 | 1952.5–2186.3 | 17.30 | 0.37–17.88 | -11.45 | +6.89 |
| mesh | ffc | 2010.3 | 273.86 | 1890.6–2146.6 | 21.65 | 1.02–8.13 | -12.66 | -0.08 |
| mesh | fastfloat | 1896.4 | 258.35 | 1799.3–2048.1 | 14.45 | 0.60–8.79 | -12.67 | +1.64 |

| Dataset | Median paired ffc difference | Range % | Runs with ffc ahead |
|---|---:|---:|---:|
| random | -10.52% | -16.02–1.42 | 1/18 |
| canada | -3.67% | -6.79–5.69 | 3/18 |
| mesh | +5.37% | -2.59–9.07 | 17/18 |

## How to read these measurements

A/A is 100 times the range divided by the median, computed over all 18 runs. Three-run floors show the minimum and maximum across six consecutive nonoverlapping groups of three. Late vs early compares medians for runs 13–18 and 1–6. Even vs odd compares the two nine-run medians. These are descriptive comparisons. They cannot establish the cause of changes over time.

The paired difference is the median of 100 × (ffc / first fastfloat − 1) within each run. Every run uses the same dataset order, so pairings cannot eliminate within-run drift. No warmup or outlier was discarded. A three-run sample could substantially understate variability. Check time trends alongside the predeclared A/A gate and repeat on a stable, dedicated host before interpreting small gains.

## Reproduction and scope

Intel Core 3 100U x86_64 WSL2, CPU 3, GCC 15.2 Release -O3 -march=native -DFFC_ROUNDS_TO_NEAREST. Load averages rose from 0.31/0.38/0.35 to 1.14/0.71/0.49. Local time 15:04–15:07 EET. ffc ff899f5 and fast_float 46b2fba. Unit tests passed again and the saved binary had previously passed supplemental testing. The CX-03 baseline and candidate SHA-256 both equal b3b443b96b687c48b19ee91e38735655d94196cba8b00269c7de5f2d28066f14. Only base03 ran. This baseline study made no parser change and has no candidate verdict.

From the workspace root with the saved executable and fresh output directory, repeat using a new experiment ID to preserve this run.

```bash
export PIN_CPU=3 HOST_LABEL=workstation USE_SUDO=0
export BENCH_BIN="$PWD/simple_fastfloat_benchmark/build/saved/base03"
for i in $(seq -w 1 18); do TAG=aa$i EXP="${EXP:?set a new ID}" scripts/run-bench.sh; done
scripts/bench-compare.py --aa experiments/"$EXP"/bench-results/*-aa??.txt
```

Run python3 analyze.py here to regenerate [the CSV](runs.csv), tables and chart from [raw logs](bench-results/). The workspace comparison script independently computed [the six A/A floors](bench-results/aa.txt).

## Hardware evidence and consultation

perf stat -e cycles:u true reported “The cycles:u event is not supported.” perf_event_paranoid was 2. Sampling, Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and children are unavailable. There are no TMA captures or run IDs. No attribution to frequency, temperature or contention is possible.

cpu-perf library_status returned d347f68e430b with 246/291 indexed. Before timing, ask received GCC flags, the cycles error and previous 0.65% versus 18.28% random spreads. It returned JSON parsing and branch misprediction sources without a directly applicable drift estimator. The study uses the workspace A/A definition and descriptive paired comparisons.
