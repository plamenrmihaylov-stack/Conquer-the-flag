# Redis FFC performance baseline

Historical results reported on **2026-12-27**. These are not new measurements
or production guarantees. Compare future measurements only with the same
workload, build, hardware, and measurement method.

| Stage | Workload | Reported mean throughput | Scope |
| --- | --- | ---: | --- |
| [Stage04](#stage04-parsing-benchmark) | 5 million parses per run | 99.95 million ops/s | Three benchmark runs |
| [Stage05](#stage05-stress-test-reference) | 1 million operations per run | 37.45 million ops/s | Three stress-test baseline runs |

The stages use different harnesses; these values are **not a head-to-head
comparison**. See [measurement limitations](#measurement-limitations) before
using any number as a regression threshold.

**On this page:** [Stage04](#stage04-parsing-benchmark) ·
[Stage05](#stage05-stress-test-reference) ·
[Measurement limitations](#measurement-limitations) ·
[Optimization experiment](#end-to-end-optimization-experiment)

## Stage04: parsing benchmark

The [Stage04 report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/BENCHMARK_RESULTS.md)
reports three runs of 5 million parsing operations each:

| Run | Operations | Duration (ms) | Throughput (million ops/s) | Latency (ns/op) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 5,000,000 | 50.437 | 99.13 | 10.09 |
| 2 | 5,000,000 | 49.446 | 101.12 | 9.89 |
| 3 | 5,000,000 | 50.194 | 99.61 | 10.04 |
| **Mean** | **5,000,000 per run** | **50.026** | **99.95** | **10.01** |

The reported throughput range is **99.13-101.12 million ops/s**. Run-level
latency is total elapsed time divided by the number of operations.

The reported environment was WSL2 Ubuntu on x86-64, using GCC 15.2.0 with
`-O3 -march=native`. The [benchmark source](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/bench_ffc.c)
cycles through ten input strings. See the [Stage04 setup guide](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/stage04/README_STAGE04.md)
for setup requirements.

## Stage05: stress-test reference

The [Stage05 results](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/stress_test_results/STRESS_TEST_RESULTS.md)
report three runs per stress level:

| Operations per run | Mean throughput (million ops/s) | Min | Max | Reported variance |
| --- | ---: | ---: | ---: | ---: |
| 1 million | 37.45 | 35.75 | 38.70 | 4.07% |
| 10 million | 38.79 | 37.71 | 39.66 | 2.56% |
| 100 million | 34.38 | 31.89 | 35.83 | 6.30% |
| 1 billion | 32.27 | 32.12 | 32.39 | 0.43% |

### Throughput by workload

Each `#` represents approximately 2 million operations/s; the numbers at the
right are the reported means, not estimates from the bars.

```text
Operations per run   Mean throughput (million ops/s)
1 million            ###################   37.45
10 million           ###################   38.79
100 million          #################     34.38
1 billion            ################      32.27
```

### Run-average latency

These are percentiles of **three run-average latencies**, not per-operation
latency samples.

| Operations per run | P50 (ns/op) | P90 (ns/op) | P99 (ns/op) |
| --- | ---: | ---: | ---: |
| 1 million | 26.39 | 27.97 | 27.97 |
| 10 million | 25.64 | 26.52 | 26.52 |
| 100 million | 28.23 | 31.36 | 31.36 |
| 1 billion | 30.96 | 31.14 | 31.14 |

### Reported variance

Each `#` represents approximately 0.5 percentage points. The report's threshold
is 5%; only the 100-million-operation level exceeds it.

```text
Operations per run   Reported variance
1 million            ########        4.07%
10 million           #####           2.56%
100 million          #############   6.30%  > 5%
1 billion            #               0.43%
```

## Measurement limitations

The 100-million-operation level exceeded the report's 5% variance threshold.
The [final report](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/blob/3b0e0a3aba993716a208383b0d9c9fddad48bd08/Stage05/STAGE05_FINAL_REPORT.md)
instead gives 37.78 million operations/s for the 1-million baseline; its listed
run values average approximately 37.45. The two Stage05 documents also report
different variances for some levels. The tables above use the detailed results.
Resolve these discrepancies before using the results as a regression threshold.

The Stage04 report's stated percentage variance does not match the standard
deviation calculation shown in that report, so it is not used as a noise floor
here. Three runs are insufficient to establish reliable tail latency. Historical
checksums and success claims do not independently establish parsing correctness.

Stage04 and Stage05 use different harnesses, so their throughput figures are not
directly comparable. The Stage05 script uses a hard-coded local FFC path and
includes billion-operation runs; inspect its configuration and resource impact
before running it.

For a new baseline, record the source revision, CPU, operating system, compiler
and flags, input data, exact commands, run count, individual results, and
correctness checks. Measure the current noise floor and investigate discrepancies
and variability before drawing conclusions.

## End-to-end optimization experiment

Prove you can run the optimization loop end to end. In one of the three
workspaces, take at least one experiment from idea to verdict, backing every
step with a measurement. Each experiment gets its own folder and verdict.

Every step must leave empirical evidence in the repository: the exact command,
its output, and the numbers. A claim without the run behind it does not count.
A defensible verdict is ACCEPT, REJECT, or PARK. "No effect, and here is the
measurement that shows it" is a full result; a speed-up inside the noise floor
is not.

Choose a short experiment ID, such as `EXP-ANA-01`, that is not already in
`experiments/`. Use it for the folder, the log entry, and the label on the shared
server. Challenge 2 works the same way in your own workspace; give each
experiment there its own ID too.

The loop and accept rule are defined in the workspace's `AGENTS.md` under
"The optimization loop". `docs/PARTICIPANTS.md` has the commands, and the
`optimize` skill is the coordinator's procedure for one round. Complete the
six steps in order. The ticks are your own checklist, kept in the browser;
grading is based on what you hand in.

### 1. Pass the gate on unchanged code

Clone, build, and pass the correctness gate before timing or changing anything.
The start command in step 03 does this. Your agent must not be able to edit the
benchmark or the gate.

**Evidence:** The gate command and its output, saved in the experiment folder.

### 2. Measure your noise floor

Run the same binary against itself (an A/A run) and state the machine's noise
floor today. On a laptop it can be 10% or more. That is a finding, not a
failure, and every later number is judged against it.

**Evidence:** The A/A runs, the floor as a percentage, the core you pinned to,
and what else was running.

### 3. Profile the baseline and compare it with ours

For the benchmark row you will target, collect a sampling profile and a
top-down breakdown. Compare them with the reference in `docs/BASELINES.md` and
`baselines/profiles/`. Push your profile to your private space on the profile
server and your top-down run to the shared server, labelled
`experiment=<your experiment id>`; find the baseline runs there.

If your machine refuses hardware counters or has no `perf` at all, as on macOS
or Windows, record the command, error and setting, or the profiler used in its
place. Work from the reference and write "not pushed" with the reason.

**Evidence:** Your numbers beside the reference, the run ID on the shared
server (or the query you ran and why you could not push), and one sentence on
what the profile tells you to try.

### 4. Run the population round

Bring one idea backed by the profile from step 3. It must not already be in the
workspace's experiment log (`experiments/EXPERIMENTS.md`). Have your agent
coordinate one round: it writes the brief, three independent agents each return
one proposal, they vote, and one proposal wins or the round ends without
agreement.

Ask your agent:

```text
Use the optimize skill. Coordinate one round of the optimization loop in AGENTS.md for this idea: <your idea and the evidence for it>
```

**Evidence:** `experiments/<your experiment id>/population/` with `brief.md`,
one `proposal-<n>.md` per agent, and `votes.md`.

### 5. Benchmark it, then verify it a second time

Run the correctness gate on the change. Then time baseline and candidate
interleaved, in one session, and judge the difference against the noise floor
from step 2. If there is a gain, confirm the mechanism independently: the
profile or top-down breakdown of the same binaries must show what the
hypothesis predicted.

**Evidence:** The exact commands, run count, variance, result per benchmark
row, and the second verification (or why it could not be done on your machine).

### 6. Decide, and write it down

Choose ACCEPT, REJECT, or PARK by the accept rule in `AGENTS.md`. Add the entry
to the experiment log, including paths you tried and rejected. Without hardware
counters the strongest verdict is PARK. Then commit and push everything to your
repository.

**Evidence:** One experiment entry with commands, numbers, verdict, and rejected
paths, in `experiments/EXPERIMENTS.md` and the experiment folder.
