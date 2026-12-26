# Conquer the Flag

A collection of performance-engineering workspaces and resources for
benchmarking, profiling, and investigating CPU and data-structure performance.

## Explore

- [HDR agent workspace](https://github.com/emptyncrypt-hue/hdr-agent-workspace):
  measured optimization of the C implementation of HdrHistogram.
- [FFC agent workspace](https://github.com/emptyncrypt-hue/ffc-agent-workspace):
  experiments with C and C++ floating-point parsers.
- [t-digest agent workspace](https://github.com/emptyncrypt-hue/t-digest-agent-workspace):
  performance and hardening work for the C t-digest implementation.
- [CPU performance engineering](https://github.com/usamahz/cpu-performance-engineering):
  a reading list and reproducible CPU benchmarks.

See the [project guide](docs/projects.md) for profiling tools and how the
workspaces are organized.

## Repository branches

The `main` branch contains this overview. The
[`emptyncrypt-hue-conquer-the-flag-game` branch](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/tree/emptyncrypt-hue-conquer-the-flag-game)
contains the three agent workspaces as submodules and a snapshot of the CPU
performance project. Those files are not on `main`.

To clone the workspace branch with its submodules:

```sh
git clone --recurse-submodules --branch emptyncrypt-hue-conquer-the-flag-game https://github.com/plamenrmihaylov-stack/Conquer-the-flag.git
```

On Windows, Git's `core.longpaths` setting may be needed for files with long
paths. See the [project guide](docs/projects.md) for details.
