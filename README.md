# Conquer the Flag

Performance engineering resources, benchmark documentation, and an interactive
Redis FFC dashboard.

## Interactive dashboard

Open [`redis_ffc_benchmark_interactive.html`](./redis_ffc_benchmark_interactive.html)
in a browser to explore the charts. The repository also includes an `index.html`
landing page for GitHub Pages. GitHub Pages is not enabled for this repository
yet, so the site URL is not currently live.

## Stage04 benchmark files

Stage04 reports, source, and scripts are grouped under
[`stage04/`](./stage04/README_STAGE04.md). Start with the
[Stage04 navigation guide](./stage04/STAGE04_NAVIGATION.md). The benchmark
scripts depend on an FFC source checkout and profiling tools; read their setup
requirements before running them.

Historical benchmark numbers in reports are reported results, not independently
verified by this repository's landing page. Review the methodology and
environment before relying on them.

## Other performance resources

- [HDR agent workspace](https://github.com/emptyncrypt-hue/hdr-agent-workspace)
- [FFC agent workspace](https://github.com/emptyncrypt-hue/ffc-agent-workspace)
- [t-digest agent workspace](https://github.com/emptyncrypt-hue/t-digest-agent-workspace)
- [CPU performance engineering reading list](https://github.com/usamahz/cpu-performance-engineering)
- [Project guide](./docs/projects.md)

The three agent workspaces are linked as submodules on the
[`emptyncrypt-hue-conquer-the-flag-game` branch](https://github.com/plamenrmihaylov-stack/Conquer-the-flag/tree/emptyncrypt-hue-conquer-the-flag-game);
they are not submodules on `main`.
