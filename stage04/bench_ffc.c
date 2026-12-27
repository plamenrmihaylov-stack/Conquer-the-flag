
#define _DEFAULT_SOURCE
#define FFC_IMPL
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <stdint.h>
#include "ffc/ffc.h"

#define ITERATIONS 50000
#define BATCH_SIZE 100

static const char* test_floats[] = {
    "1.234567890", "123.456e-10", "9.99999999999e308",
    "1.11111111111e-308", "0.0", "1.0", "-1.5e-20",
    "3.141592653589793", "2.718281828459045", "1.414213562373095",
};
#define NUM_TEST_FLOATS (sizeof(test_floats) / sizeof(test_floats[0]))

int main(void) {
    printf("FFC Benchmark: %d iterations × %d strings\n", ITERATIONS, BATCH_SIZE);
    
    uint64_t total_ns = 0;
    double sum = 0.0;
    int test_idx = 0;
    
    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);
    
    for (int i = 0; i < ITERATIONS; i++) {
        for (int j = 0; j < BATCH_SIZE; j++) {
            const char* str = test_floats[test_idx % NUM_TEST_FLOATS];
            test_idx++;
            
            double value = 0.0;
            ffc_result res = ffc_parse_double(strlen(str), str, &value);
            
            if (res.outcome == FFC_OUTCOME_OK) {
                sum += value;
            }
        }
    }
    
    clock_gettime(CLOCK_MONOTONIC, &end);
    
    uint64_t ns = (uint64_t)(end.tv_sec - start.tv_sec) * 1000000000ULL + 
                  (uint64_t)(end.tv_nsec - start.tv_nsec);
    
    uint64_t total_ops = (uint64_t)ITERATIONS * BATCH_SIZE;
    double ns_per_op = (double)ns / total_ops;
    
    printf("Total time: %.3f ms\n", ns / 1e6);
    printf("Operations: %lu\n", total_ops);
    printf("Per-op latency: %.2f ns\n", ns_per_op);
    printf("Throughput: %.2f M ops/s\n", total_ops / (ns / 1e9) / 1e6);
    printf("Checksum: %.2f\n", sum);
    
    return 0;
}
