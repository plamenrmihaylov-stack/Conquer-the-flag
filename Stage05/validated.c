#define FFC_IMPL
#include "ffc.h"
#include <stdio.h>
#include <time.h>
#include <string.h>
#include <stdlib.h>

static long long elapsed(struct timespec a, struct timespec b) {
    return (b.tv_sec - a.tv_sec) * 1000000000LL + b.tv_nsec - a.tv_nsec;
}

int main(int argc, char* argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <num_operations>\\n", argv[0]);
        return 1;
    }

    long num_ops = atol(argv[1]);

    const char* test_strings[] = {
        "3.14159265358979323846",
        "2.71828182845904523536",
        "1.41421356237309504880",
        "1.73205080756887729352",
        "0.57721566490153286060",
        "1.20205690315959428539",
        "2.67893853470774763365",
        "1.64493406684822643647",
        "0.76422365358922066299",
        "0.43942491784977744717"
    };
    int num_strings = sizeof(test_strings) / sizeof(test_strings[0]);


    if (num_ops <= 0 || num_ops % num_strings) return 2;
    double expected[10];
    size_t lengths[10];
    for (int j = 0; j < num_strings; j++) {
        char *end;
        expected[j] = strtod(test_strings[j], &end);
        if (*end || end == test_strings[j]) return 2;
        lengths[j] = strlen(test_strings[j]);
    }
    // Run the warmup and three measured trials without process or I/O gaps.
    long long wall_ns[4], cpu_ns[4];
    double sums[4];
    for (int trial = 0; trial < 4; ++trial) {
        long count = trial == 0 ? 10000000L : num_ops;
        double sum = 0;
        struct timespec start, end, cpu_start, cpu_end;
        if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &cpu_start)) return 2;
        if (clock_gettime(CLOCK_MONOTONIC, &start)) return 2;
        for (long i = 0; i < count / num_strings; ++i) {
            for (int j = 0; j < num_strings; ++j) {
                double value;
                ffc_result r = ffc_parse_double(lengths[j], test_strings[j], &value);
                if (r.outcome != FFC_OUTCOME_OK || r.ptr != test_strings[j] + lengths[j]
                    || value != expected[j]) {
                    fprintf(stderr, "Mismatch at iteration %ld input %d\n", i, j);
                    return 1;
                }
                sum += value;
            }
        }
        if (clock_gettime(CLOCK_MONOTONIC, &end)) return 2;
        if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &cpu_end)) return 2;
        sums[trial] = sum;
        wall_ns[trial] = elapsed(start, end);
        cpu_ns[trial] = elapsed(cpu_start, cpu_end);
    }
    for (int i = 0; i < 4; ++i)
        printf("%lld %lld %.17g\n", wall_ns[i], cpu_ns[i], sums[i]);
    return 0;
}
