## EXP-CX-03 — 2026-12-28 — [ffc] Normal rounding after tie correction — REJECT

The candidate replaces the odd-bit mask and addition in ffc_compute_float (ffc/src/ffc.h) with an unconditional increment before shifting. The shift discards the extra bit for even inputs. The intermediate fits in 55 bits. The hypothesis predicts at least 2% higher random ffc throughput by removing a dependent AND. See candidate.patch.

Workstation Intel Core 3 100U x86_64, GCC 15.2 Release, CPU 3, load 0.32/0.18/0.15, governor unavailable, perf_event_paranoid 2. Workspace c5e46e5, ffc ff899f5, fast_float 46b2fba, harness a28e2c4. Upstream FFC through #37 still masks the low bit.

### Population round

Codex CLI 0.180.0, GPT-6 coordinator and three independent subagents. All proposed the same code. Proposal 1 won with sums 2, 4, 3 and no objections. See experiments/EXP-CX-03/population/.

### Correctness gate

The saved CX02 baseline passed unit and supplemental tests and matched the build byte for byte. Candidate passed make -C ffc ffc.h, test and supplemental_tests, plus rounding.c compiled with GCC -std=c99 -O3 -DFFC_ROUNDS_TO_NEAREST -Iffc -lm for halfway and carry cases. Clang warned about inline linkage and a supplemental scanf format mismatch. No scanning loop changed.

### Benchmark

Three A/A runs followed by three alternating baseline/candidate pairs on CPU 3. Raw data in experiments/EXP-CX-03/bench-results/.

```
A/A noise floor, 3 runs of one binary: (max - min) / median
dataset        parser     runs MB/s                                   median  floor %
random [0,1]   fastfloat  2767 2765 2578                              2764.6      6.8
random [0,1]   ffc        2512 2501 2496                              2501.0      0.6
canada.txt     fastfloat  2176 2186 2037                              2176.1      6.9
canada.txt     ffc        1901 2114 2102                              2102.2     10.1
mesh.txt       fastfloat  2045 2048 2051                              2047.6      0.3
mesh.txt       ffc        2173 2172 2013                              2172.4      7.4
baseline 3 runs, candidate 3 runs; medians in MB/s
dataset        parser      baseline  candidate  change %  floor %  verdict
random [0,1]   fastfloat     2523.6     2517.2      -0.3     16.2  not distinguishable
random [0,1]   ffc           2239.8     2139.3      -4.5     18.3  not distinguishable
canada.txt     fastfloat     1988.9     2001.9      +0.7     10.8  not distinguishable
canada.txt     ffc           1915.0     1909.2      -0.3     12.6  not distinguishable
mesh.txt       fastfloat     1872.3     1871.3      -0.0      5.0  not distinguishable
mesh.txt       ffc           1986.3     1974.0      -0.6      6.8  not distinguishable
Only the row of the parser you changed is the result; the other parser is the control.
```

### Second verification and TMA classification

Both binaries (base03 and candidate03) lack sampling and topdown-profiler data. For both, Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and all children are unavailable. The perf stat -e cycles true probe returned “The cycles:u event is not supported.” See perf.txt. No collection, tool revision, run IDs, captures or quality estimates. Timing failed before mechanism verification.

### cpu-perf consultation

library_status returned d347f68e430b (246/291 indexed). ask on GCC 15.2 release flags, unsupported cycles and CX02 variability surfaced perf_event_open(2) without a parser-specific recommendation. Used local timings only.

### Decision

REJECT at step 7. Random ffc measured −4.5%, missing the required +2%. Reverted source and retained the patch for reproduction.

**2026-12-28 correction.** The saved binaries share SHA-256 b3b443b96b687c48b19ee91e38735655d94196cba8b00269c7de5f2d28066f14 and identical .text sections. The timing differences reflect repeated runs of one executable. The candidate cannot demonstrate an improvement. REJECT stands. See bench-results/gate.txt in EXP-CX-03. During the gate review, cpu-perf library_status reported d347f68e430b (246/291 indexed). The ask query on GCC 15.2, absent cycles and divergent spreads returned unrelated ARM SVE material. The gate follows AGENTS.md step 7.

### Lessons

The initial random floor of 0.6% rose to 18.3% among interleaved baselines. The comparison cannot establish a slowdown. Recheck stability during comparisons.

### Hardware profiling follow-up — 2026-12-28

The paired collector recorded both SHA-256 hashes on CPU 3, random workload, Linux 6.18.58.1 WSL2, perf 7.0.14. No CPU PMU was listed in sysfs. The pinned cycles:u probe exited unsuccessfully before sampling. See hardware/summary.json and hardware/probe.txt under EXP-CX-03. Neither variant has hardware samples or TMA data. No topdown-profiler collection was possible. cpu-perf library_status reported d347f68e430b, 246/291 indexed. The ask query included the perf error and sysfs devices and surfaced perf_event_open(2) and pmu-tools. The local probe determined availability. Simulated tests validate code paths only.
