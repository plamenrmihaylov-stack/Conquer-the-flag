#!/usr/bin/env python3
"""
FFC Performance Benchmarking & Profiling Script
Profiles the FFC parser performance with detailed metrics
"""

import os
import subprocess
import sys
import time
import json
from pathlib import Path

WORKSPACE = Path(__file__).parent.resolve()
FFC_DIR = WORKSPACE / "ffc"

def run_cmd(cmd, shell=False):
    """Run shell command and return output"""
    result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
    return result.stdout + result.stderr, result.returncode

def print_header(text):
    """Print formatted header"""
    print("╔════════════════════════════════════════════════════════════════╗")
    print(f"║ {text.center(62)} ║")
    print("╚════════════════════════════════════════════════════════════════╝")

def print_step(num, text):
    """Print step header"""
    print(f"\n✓ Step {num}: {text}")
    print("-" * 60)

def main():
    print_header("FFC PERFORMANCE PROFILING & BENCHMARKING")
    
    # Step 1: Run unit tests
    print_step(1, "Running FFC unit tests")
    os.chdir(FFC_DIR)
    output, ret = run_cmd("make test", shell=True)
    if ret == 0:
        print("✅ All unit tests passed")
        # Show last few lines
        for line in output.split('\n')[-5:]:
            if line.strip():
                print(f"  {line}")
    else:
        print("❌ Tests failed!")
        print(output)
        return 1
    
    os.chdir(WORKSPACE)
    
    # Step 2: Check perf tools
    print_step(2, "Checking performance profiling tools")
    with open("/proc/sys/kernel/perf_event_paranoid") as f:
        paranoid = f.read().strip()
    print(f"  Kernel perf_event_paranoid: {paranoid}")
    
    output, _ = run_cmd("perf --version", shell=True)
    print(f"  {output.strip()}")
    
    # Step 3: Create C benchmark
    print_step(3, "Preparing standalone C benchmark source")
    
    bench_prog = '''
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
    printf("FFC Benchmark: %d iterations × %d strings\\n", ITERATIONS, BATCH_SIZE);
    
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
    
    printf("Total time: %.3f ms\\n", ns / 1e6);
    printf("Operations: %lu\\n", total_ops);
    printf("Per-op latency: %.2f ns\\n", ns_per_op);
    printf("Throughput: %.2f M ops/s\\n", total_ops / (ns / 1e9) / 1e6);
    printf("Checksum: %.2f\\n", sum);
    
    return 0;
}
'''
    
    if not Path("bench_ffc.c").is_file():
        with open("bench_ffc.c", "w") as f:
            f.write(bench_prog)
        print("✅ Benchmark program created")
    else:
        print("✅ Using checked-in benchmark source")
    
    # Step 4: Compile
    print_step(4, "Compiling benchmark")
    cmd = f"gcc -O3 -march=native -DFFC_ROUNDS_TO_NEAREST -std=c99 -D_DEFAULT_SOURCE -I{FFC_DIR} bench_ffc.c -o bench_ffc -lm"
    output, ret = run_cmd(cmd, shell=True)
    if ret != 0:
        print(f"❌ Compilation failed:\n{output}")
        return 1
    print("✅ Benchmark compiled successfully")
    
    # Step 5: Run benchmark
    print_step(5, "Running benchmark")
    for i in range(3):
        output, _ = run_cmd("./bench_ffc", shell=True)
        print(f"\n  Run {i+1}:")
        for line in output.strip().split('\n'):
            print(f"    {line}")
    
    # Step 6: Profile with perf
    print_step(6, "Profiling with perf (requires sudo)")
    
    cmd = "sudo -n perf record -o perf.data ./bench_ffc > /dev/null 2>&1"
    output, ret = run_cmd(cmd, shell=True)
    if ret == 0:
        print("✅ Perf profiling completed")
        cmd2 = "sudo -n perf report --stdio --no-children 2>/dev/null | head -30"
        output, _ = run_cmd(cmd2, shell=True)
        print("\n  Top hotspots:")
        for line in output.split('\n')[:10]:
            if line.strip() and '%' in line:
                print(f"    {line[:70]}")
    else:
        print("⚠️  Perf profiling skipped (requires elevated privileges)")
    
    print_header("BENCHMARK COMPLETE")
    print("\n📊 Profiling summary available in:")
    print(f"   - Benchmark: ./bench_ffc")
    print(f"   - Perf data: perf.data (if profiling succeeded)")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
