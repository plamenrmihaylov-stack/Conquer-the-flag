# Conquer the Flag

### Performance Engineering

Benchmark reports, performance tools, and workspaces for investigating CPU and
data-structure performance.

**[Open the project site](https://plamenrmihaylov-stack.github.io/Conquer-the-flag/)** ·
**[View the interactive FFC dashboard](https://plamenrmihaylov-stack.github.io/Conquer-the-flag/redis_ffc_benchmark_interactive.html)**

## Start here

- [Performance baseline and latest validation status](baseline.md)
- [Three-stage checks](Stage05/SEQUENCE.md) and [multi-day validation](Stage05/DAILY.md)
- [Stage05 TMA noise and anomaly screening](Stage05/TMA.md)
- [Benchmark agent guide](BENCH_AGENT.md) and [companion FFC workspace documentation patch](docs/ffc-workspace-guidance.patch)

- **[Stage04 benchmark package](./stage04/README_STAGE04.md)** — reports,
  benchmark source, and setup notes.
- **[Benchmark report index](./BENCHMARK_INDEX.md)** — overview of the FFC
  report and dashboard.
- **[Project guide](./docs/projects.md)** — related workspaces and resources.

The Stage04 harness requires an FFC source checkout and profiling tools; review
its setup instructions before running it.

## Related workspaces

- [HDR agent workspace](https://github.com/emptyncrypt-hue/hdr-agent-workspace)
- [FFC agent workspace](https://github.com/emptyncrypt-hue/ffc-agent-workspace)
- [t-digest agent workspace](https://github.com/emptyncrypt-hue/t-digest-agent-workspace)
- [CPU performance engineering reading list](https://github.com/usamahz/cpu-performance-engineering)

The three agent workspaces are linked as submodules on the
[`emptyncrypt-hue-conquer-the-flag-game` branch](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/tree/emptyncrypt-hue-conquer-the-flag-game),
not on `main`.

> **Benchmark note:** Reported figures are historical results, not fresh
> measurements. Check their methodology and environment before relying on them.
