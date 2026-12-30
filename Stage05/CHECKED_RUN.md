# Stage05 checked run · 2026-12-28

All 12 measured trials completed. Each workload passed both unchanged limits, sample CV ≤5% and mean throughput loss ≤20% against the checked one-million baseline.

| Operations | Mean million ops/s | Sample CV | Loss |
|---|---:|---:|---:|
| 1 million | 41.35 | 0.54% | 0.00% |
| 10 million | 40.56 | 0.97% | 1.91% |
| 100 million | 40.64 | 0.37% | 1.71% |
| 1 billion | 40.58 | 0.34% | 1.86% |

[Raw trials and hashes](stress_test_results/checked-20261228/results.json) include trial 0, a fixed 10-million warmup per level. Only trials 1–3 enter the statistics. No measured trials were dropped. The run used Intel Core 3 100U x86_64 WSL2 CPU 3, GCC 15.2 and ffc ff899f5 after unit tests passed.

The loop checks status, input consumption and equality to precomputed strtod results for the ten fixed positive strings. It emits the sum for cross-run checks. Lengths are precomputed. These changes and the warmup protocol limit direct comparisons with the historical 6.30% CV. This session cannot isolate the cause of that earlier failure or establish sustained stability across sessions.

## Reproduce from the repository root

This historical run used separate processes. The [current sequence](SEQUENCE.md) instead keeps all four timings for a workload in the same process.

Use a fresh output directory, Linux, Python 3.10+, GCC and a tested FFC checkout containing ffc.h.

```bash
python3 Stage05/test_validated.py
python3 Stage05/stress_test_results/sequence-20261228/original/validated.py --ffc "$FFC_DIR" --cpu 3 --out Stage05/stress_test_results/new-run
```

The command exits unsuccessfully on a failed check or limit. Inspect results.json for incomplete runs. The full workload includes 3,333,000,000 measured operations plus 40 million warmup operations.

The cpu-perf library_status check reported d347f68e430b with 246/291 sources indexed. The ask query included GCC flags, prior 100-million rates and the unused sum. The returned CXL material did not guide thresholds. Hardware cycles were unsupported on this WSL2 system. Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and children remain unavailable.

## Codex with GCP sign-in

Run `./scripts/codex-embedded.sh` from the repository root to select `codex --no-daemon` explicitly for the interactive session. The shared background server message describes the selected mode. This launcher does not authenticate, change credentials or enable shared-server support. CLI 0.180.0 accepted the flag. GCP authentication was not exercised.
