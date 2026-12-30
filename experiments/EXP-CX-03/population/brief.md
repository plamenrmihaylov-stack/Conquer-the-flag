Target random ffc double decimal conversion after parsing in ffc/src/ffc.h. CX02 trailed fastfloat on random, fresh CPU3 Core 3 100U GCC15.2 -O3 -march=native -DFFC_ROUNDS_TO_NEAREST A/A below. Need >=2% above floor, no regressions beyond floor+1pp. Only ffc ff899f5 source, fast_float 46b2fba control, no harness or digit/mantissa loop edits. Preserve C99, rounding and slow paths. Avoid previous Clinger guards, exponent zero, hoisting b10_to_b2, hints, API inlining, integer SWAR and all upstream changes including #33 #36. cpu-perf consulted by coordinator, counters unsupported. Return one short proposal with falsifiable hypothesis, exact change, effect, risk and disproof.
A/A noise floor, 3 runs of one binary: (max - min) / median
dataset        parser     runs MB/s                                   median  floor %
random [0,1]   fastfloat  2767 2765 2578                              2764.6      6.8
random [0,1]   ffc        2512 2501 2496                              2501.0      0.6
canada.txt     fastfloat  2176 2186 2037                              2176.1      6.9
canada.txt     ffc        1901 2114 2102                              2102.2     10.1
mesh.txt       fastfloat  2045 2048 2051                              2047.6      0.3
mesh.txt       ffc        2173 2172 2013                              2172.4      7.4
