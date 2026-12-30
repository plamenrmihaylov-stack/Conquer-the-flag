# Local baseline only, 2026-12-28

For the newer 18-run study, see the [CX-04 baseline](../../baseline.md) and [108 measurements](../EXP-CX-04/runs.csv). The original CX-02 figures follow.

Three runs of benchmark-CX02 on Intel Core 3 100U x86_64 CPU 3, GCC 15.2 Release, initial load 1.22. Raw logs in bench-results. No candidate or optimization round.

cpu-perf library_status reported list d347f68e430b, 245/291 indexed. ask on pinned three-run variability with GCC release output returned a Hyperscan match without specific guidance. Used the workspace A/A range divided by median. High random and canada spread limits small comparisons.

```text
A/A noise floor, 3 runs of one binary: (max - min) / median
dataset        parser     runs MB/s                                   median  floor %
random [0,1]   fastfloat  2770 2533 2469                              2532.7     11.9
random [0,1]   ffc        2464 2168 2166                              2168.2     13.7
canada.txt     fastfloat  2180 1963 1992                              1991.5     10.9
canada.txt     ffc        2104 1880 1924                              1924.3     11.7
mesh.txt       fastfloat  1872 1868 1830                              1867.6      2.3
mesh.txt       ffc        1948 2002 1986                              1986.4      2.7
```
