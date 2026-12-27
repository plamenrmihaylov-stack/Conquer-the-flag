# Redis Performance Engineering Agent

## Overview
This agent performs performance benchmarking and testing for Redis floating-point parsing using the FFC (Fast Floating-point Converter) agent workspace.

## Execution Commands

This agent runs the following sequence of commands in an Ubuntu environment:

```bash
git clone --recurse-submodules https://github.com/redis-performance/ffc-agent-workspace.git && \
  cd ffc-agent-workspace && \
  scripts/build-bench.sh && \
  make -C ffc test
```

## Steps Breakdown

1. **Clone Repository**: Clone the redis-performance/ffc-agent-workspace with all submodules
2. **Build Benchmarks**: Run the build-bench.sh script to compile benchmark tools
3. **Run Tests**: Execute the test suite in the ffc directory to validate the floating-point parser implementation

## Purpose

This agent workspace is designed to:
- Measure and optimize floating-point parsing performance
- Benchmark different implementations of FFC (Fast Floating-point Converter)
- Ensure correctness and performance of Redis's floating-point handling
- Generate performance profiles and comparisons

## Environment Requirements

- Ubuntu/Linux environment
- Git with submodule support
- Build tools (gcc, make)
- Required development libraries

## Status

Agent created as part of the Conquer-the-flag performance engineering project.

---

Generated and managed by the Copilot Performance Engineering Agent
