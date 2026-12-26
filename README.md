# Conquer-the-flag
Performance Engineering

The HDR, FFC, and t-digest agent workspaces are included as Git submodules.
Clone with `git clone --recurse-submodules`, or initialize them in an existing
clone with `git submodule update --init --recursive`.

On Windows, long paths may be needed when checking out the workspaces. Enable
Git's `core.longpaths` setting before initializing the submodules if checkout
fails because a filename is too long.

## Local performance projects

- `cpu-performance-engineering/` is a snapshot of
  [usamahz/cpu-performance-engineering](https://github.com/usamahz/cpu-performance-engineering)
  at commit `d347f68e430b64d2f2a1d2f732f8fb5d29ba7d5a`; its MIT license is
  included in the directory.
- [pyroscope-mcp](https://github.com/mahigadamsetty/pyroscope-mcp) and
  [topdown-profiler](https://github.com/redis-performance/topdown-profiler)
  are linked rather than copied.
