// Native Windows x64 probe. No imports or configuration changes.
// WSL 3.0.5 src/windows/inc/wdk.h and service/exe/WslCoreVm.cpp.
#include <cpuid.h>

int probe(void) {
    unsigned a,b,c,d;
    __cpuid_count(0x40000000,0,a,b,c,d);
    if (a < 0x40000006 || b != 0x7263694d || c != 0x666f736f || d != 0x76482074)
        return 10; // Not Microsoft Hv or missing feature leaf.
    __cpuid_count(0x40000006,0,a,b,c,d);
    // Exit 20 = no child PMU, 21 = advertised. Other codes are inconclusive.
    return 20 + ((a >> 20) & 1);
}
