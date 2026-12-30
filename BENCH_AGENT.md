# Conquer the Flag benchmark agent

Read this guide before working on Redis FFC measurements, analysis scripts or reports. To request it explicitly, start a prompt with “Read BENCH_AGENT.md and follow its benchmark guidance.” In the separate FFC workspace, follow its AGENTS.md for parser changes and experiment decisions.

## Locate the evidence

Start with `git status -sb` and confirm the checkout contains the files relevant to the task. The benchmark work lives on `benchmark/exp-cx-02`. Paths below are relative to the Conquer-the-flag repository root and are case-sensitive.

| Question | Start here |
|---|---|
| Which measurements are comparable? | [Baseline](baseline.md) and [project overview](README.md) |
| How was the historical parsing benchmark built? | [Stage04 setup](stage04/README_STAGE04.md) and [C harness](stage04/bench_ffc.c) |
| What did the stress test establish? | [Stage05 report](Stage05/STAGE05_FINAL_REPORT.md), [retained results](Stage05/stress_test_results/STRESS_TEST_RESULTS.md) and [runner](Stage05/stress_test.py) |
| How does the timing gate work? | [CX-03 instructions](experiments/EXP-CX-03/README.md) and [comparison script](scripts/bench-compare.py) |
| How stable was the workstation? | [CX-04 study](experiments/EXP-CX-04/README.md) and [measurements](experiments/EXP-CX-04/runs.csv) |

## Verify changes locally

Use Python 3.10 or newer. These tests use the standard library. Run them from the repository root.

```bash
python3 scripts/test_bench_compare.py
python3 scripts/test_profile_pair.py
git diff --check
```

For CX-04, inspect local changes first. Running `python3 experiments/EXP-CX-04/analyze.py` rewrites runs.csv, tables.md and throughput.svg from 18 specific logs. Check the diff and verify 108 data rows, six parser/dataset combinations and 18 runs each. Preserve original logs. Put new measurements in a fresh experiment directory.

## Compare parsers

- Use the separate FFC workspace for builds, correctness tests and timing. Confirm source pins, compiler flags, input files and saved executable hashes. Keep the referee harness unchanged. Run correctness tests before benchmarking.
- Check executable code before timing with `python3 scripts/bench-compare.py --check-code "$BASE" "$CAND"`. This requires GNU objcopy. Stop if the code is identical. CX-03 is a rejection fixture.
- Declare the target parser and dataset in advance. Collect at least three same-binary A/A runs and three interleaved pairs on the same day, machine, build configuration and pinned core. Follow the CX-03 command examples with the new files.
- Report ffc and the first fastfloat row for random, canada and mesh. Exclude the UTF-16 row. Compute each A/A floor as 100 × (maximum − minimum) / median. Report comparison spreads separately.
- Require at least 2% target improvement, strictly above its A/A floor. Reject any other row regressing by more than its floor plus one percentage point. A timing pass still requires independent verification of the proposed mechanism.
- For profiling, use the exact timed binaries with scripts/profile_pair.py. Inspect summary.json and probe.txt. Exit 3 indicates unavailable or incomplete evidence. Record the blocker. Keep process counts, parser sample shares and pipeline slot percentages distinct. Never infer missing counters or claim acceptance from simulated tests.

## Reconcile reports

Keep Stage04, Stage05 and CX workloads separate. Stage05 uses the sample coefficient of variation, 100 × sample standard deviation / mean, with a 5% limit and a separate 20% throughput loss limit. Calculate changes from unrounded means. Three run averages cannot establish per-operation tail latency. A successful process does not validate parsed values. Inspect the hard-coded checkout path and billion-operation workload before running Stage05.

For corrections, cite the original data, show the calculation and distinguish a historical review from a fresh measurement. Update the relevant report and baseline.md together. Verify relative links and check any dashboard figures affected by the change.

## Publish safely

Review the staged diff. Exclude credentials, hostnames, private paths, raw perf captures and unrelated edits. Publish only when requested, preserve the target branch history and verify the remote commit. State the branch, measured scope, failed checks and unresolved limitations in the handoff.
