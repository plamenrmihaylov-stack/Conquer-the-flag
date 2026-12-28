#define FFC_IMPL
#include "ffc.h"
#include <stdio.h>
#include <time.h>
#include <string.h>
#include <stdlib.h>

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
    double sum = 0;
    struct timespec start, end;
    if (clock_gettime(CLOCK_MONOTONIC, &start)) return 2;
    for (long i = 0; i < num_ops / num_strings; ++i) {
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
    long long ns = (end.tv_sec - start.tv_sec) * 1000000000LL + end.tv_nsec - start.tv_nsec;
    printf("%lld %.17g\n", ns, sum);
    return 0;
}
