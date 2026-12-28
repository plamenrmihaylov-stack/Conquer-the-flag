# Stage05 multi-day validation

The [CPU 4 sequence](stress_test_results/daily-cpu4-20261228/summary.md) and [CPU 3 sequence](stress_test_results/daily-cpu3-20261228/summary.md) are independent. CPU 4 is the primary configuration. CPU 3 tests whether variation persists there. Each requires three complete stages separated by at least 86,400 seconds between starts. The [existing rules](SEQUENCE.md) still apply to every workload and all three stages. A pass on one core cannot override a failure on another.

## Collection

The first CPU 4 stage started directly with sequence.py --next. Subsequent starts use daily.py. Before timing, daily.py samples Linux /proc/stat for ten seconds on the selected logical CPU and its guest-visible thread siblings. If any exceeds 2% busy ticks, collection defers to another check. This local scheduling choice limits competing guest activity. It does not measure host load. Preflight attempts appear in each directory's preflight.jsonl. No measured trial is removed or retried. The two CPUs run serially under a shared lock.

The first CPU 3 attempt deferred when CPU 2 was 6.41% busy. The second check recorded 0.70% and 0.20% on CPUs 2 and 3. The three-day series began on December 28, 2026, with the same checked executable, ffc ff899f5, GCC 15.2 and Intel Core 3 100U WSL2 as the same-process follow-up.

## Automation

The user systemd timer ffc-stage05-20261228.timer checks every half hour through January 4, 2027 UTC. When WSL or the user manager is offline it cannot collect. Persistent scheduling catches up on activation, subject to the same 24-hour minimum. Missed runs are never backdated. With the observed starts, stage 2 is first eligible at the December 29 14:00 UTC check. Stage 3 cannot start until at least 24 hours after each actual stage 2 start. The timer stops scheduling new checks after January 4. Unit files remain installed.

Run these commands from the workspace root to inspect the timer or perform a due-only check. Use the same checkout and FFC header for all days. An interrupted run needs review. The runner refuses to overwrite its evidence.

```bash
systemctl --user list-timers ffc-stage05-20261228.timer
journalctl --user -u ffc-stage05-20261228.service -n 30
python3 -B Stage05/daily.py --ffc ffc --root Stage05/stress_test_results --series 20261228
```

To stop future checks, use `systemctl --user disable --now ffc-stage05-20261228.timer`. To install a separate sequence, run `bash Stage05/install-daily.sh YYYYMMDD` with its actual UTC start date in a workspace containing ffc/ffc.h. Avoid overlapping schedules. The timer runs the local scripts as the current user. Review changes before allowing new code to run.

## Evidence

The cpu-perf library_status call returned d347f68e430b with 246/291 sources indexed. The ask query included GCC flags and prior short-run CVs on CPUs 3 and 4. No direct recommendation was available. The spacing and limits follow the Stage05 protocol. The local perf cycles:u event was unsupported. Sampling, Frontend_Bound, Bad_Speculation, Backend_Bound, Retiring and their children are unavailable. No causal claim about the prior CPU 3 failures follows from preflight measurements.
