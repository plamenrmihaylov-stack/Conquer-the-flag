# Project guide

## Agent workspaces

| Workspace | Focus |
| --- | --- |
| [HDR](https://github.com/emptyncrypt-hue/hdr-agent-workspace) | Benchmarking and optimization of HdrHistogram in C. |
| [FFC](https://github.com/emptyncrypt-hue/ffc-agent-workspace) | Measured optimization of floating-point parsing in C and C++. |
| [t-digest](https://github.com/emptyncrypt-hue/t-digest-agent-workspace) | Performance and hardening work for the C t-digest implementation. |

These are separate repositories. Their submodule references are available on
the [`emptyncrypt-hue-conquer-the-flag-game` branch](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/tree/emptyncrypt-hue-conquer-the-flag-game),
not on `main`. Follow each workspace's own README and contribution guidance
for its setup and benchmark procedures.

After cloning the workspace branch without submodules, initialize them with:

```sh
git submodule update --init --recursive
```

On Windows, if checkout fails because a path is too long, enable Git's
`core.longpaths` setting before initializing the submodules.

## Related resources

- [CPU Performance Engineering](https://github.com/usamahz/cpu-performance-engineering)
  provides a reading list and CPU benchmarks. A snapshot, including its MIT
  license, is included on the workspace branch.
- [topdown-profiler](https://github.com/redis-performance/topdown-profiler)
  collects and analyzes CPU profiling information.
- [pyroscope-mcp](https://github.com/mahigadamsetty/pyroscope-mcp) provides
  a read-only MCP interface to Grafana Pyroscope profiling data.

The last two projects are links, not copies in this repository. Consult each
project's own documentation and licensing before use or redistribution.
