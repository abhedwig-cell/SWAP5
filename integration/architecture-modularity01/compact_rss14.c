#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
long long compact_current_rss14(void) {
    PROCESS_MEMORY_COUNTERS_EX m;
    if (!GetProcessMemoryInfo(GetCurrentProcess(), (PROCESS_MEMORY_COUNTERS *)&m, sizeof(m))) return -1;
    return (long long)m.WorkingSetSize;
}
#else
#include <stdio.h>
#include <unistd.h>
long long compact_current_rss14(void) {
    long pages, resident;
    FILE *f = fopen("/proc/self/statm", "r");
    if (!f) return -1;
    int count = fscanf(f, "%ld %ld", &pages, &resident);
    fclose(f);
    if (count != 2) return -1;
    return (long long)resident * sysconf(_SC_PAGESIZE);
}
#endif
