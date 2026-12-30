# FFC performance gate and hardware profiling

[CX-03 report](report.md) · [Gate result](bench-results/gate.txt) · [Hardware probe](hardware/probe.txt)

CX-03 was rejected. Both saved executables have the same SHA-256. The included logs are useful for testing the gate. They cannot measure the effect of the patch.

## Replay the timing gate

From the repository root with Python 3.10 or newer, run the following commands. The final command should exit 1 for this dataset.

```bash
python3 scripts/test_bench_compare.py
python3 scripts/test_profile_pair.py
R=experiments/EXP-CX-03/bench-results
python3 scripts/bench-compare.py --parser ffc --dataset random \
  --aa "$R"/*-aa?.txt --baseline "$R"/*-baseline?.txt --candidate "$R"/*-candidate?.txt
```

Before timing a new candidate, run the following command with BASE and CAND set to the two executable paths. Stop on failure. This requires GNU objcopy.

```bash
python3 scripts/bench-compare.py --check-code "$BASE" "$CAND"
```

The target must improve by at least 2% and exceed its A/A floor. A regression greater than the corresponding A/A floor plus one percentage point on any other row fails the gate. Interleaved spreads are displayed separately.

## Profile a passing pair

Use the exact two timed binaries from the FFC workspace on Linux with taskset, perf and hardware cycle events. Binaries and datasets are external inputs. Select the timing core and dataset. For canada or mesh, pass --data with the directory containing the matching .txt files.

```bash
python3 scripts/profile_pair.py "$BASE" "$CAND" --cpu 3 --dataset random --out /tmp/ffc-profile-01
```

Use a new output directory for each capture. Exit 3 signals unavailable or incomplete hardware evidence. Read summary.json and probe.txt. The script never changes system settings. A successful run saves three alternating pairs of stat.csv, perf.data, record.log and symbols.txt. Keep raw captures private because they may contain machine information.

Stat counts cover the full harness. The summary reports the share of user-cycle samples in findmax_ffc and ffc_ helpers, and separately in findmax_fastfloat<char>. UTF-16 is excluded from the control numerator. Inspect symbols.txt for compiler naming changes and compare run-to-run variation before attributing changes. These samples do not measure pipeline slots or automatically approve an optimization.
