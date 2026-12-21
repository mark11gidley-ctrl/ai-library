# Chapter 8. The Memory Hierarchy and Caches


A modern processor core can execute several instructions every nanosecond, but fetching a value from main memory takes around a hundred nanoseconds. If every load went to main memory, the core would spend nearly all its time waiting. Computers bridge this gap with a hierarchy of smaller, faster memories called **caches**. Code that works with the caches can be many times faster than code that fights them, with no change to the algorithm.

## 8.1 The hierarchy

| Level | Typical size | Typical latency | Approximate cycles at 3 GHz |
| --- | --- | --- | --- |
| Registers | A few hundred bytes | Under 1 ns | 0 to 1 |
| L1 data cache | 32 to 64 KiB per core | About 1 ns | 4 to 5 |
| L2 cache | 1 to 3 MiB per core | 3 to 5 ns | 12 to 16 |
| L3 cache | 16 to hundreds of MiB, shared | 10 to 40 ns | 30 to 120 |
| Main memory (DRAM) | Gigabytes | 60 to 120 ns | 200 to 350 |
| NVMe SSD | Terabytes | 10 to 100 µs | Tens of thousands and up |
| Hard disk | Terabytes | 5 to 10 ms | Tens of millions |

These figures are typical of recent desktop and server processors; exact values vary by chip. The pattern is what matters: each level is roughly ten times larger and several times slower than the one above it. Faster memory costs more per byte and draws more power, so only small amounts of it fit close to the core.

## 8.2 Locality

Caches work because programs are predictable. Most programs show:

- **Temporal locality**: data used recently is likely to be used again soon, such as a loop counter or a running total.
- **Spatial locality**: data near recently used data is likely to be used soon, such as the next element of an array.

Caches exploit spatial locality by moving data in fixed-size blocks called **cache lines**, 64 bytes on x86-64 and most ARM cores. When you read one `int`, the hardware fetches the whole 64-byte line around it, so the next fifteen `int`s arrive for free. On top of that, **hardware prefetchers** watch for regular access patterns, such as walking forward through memory, and fetch lines before they are asked for.

Code with good locality gets most of its data from L1. Code that jumps randomly through a large structure gets most of its data from DRAM, at up to a hundred times the cost per access.

## 8.3 How a cache is organized

A cache is divided into **sets**, each holding a few lines called **ways**. The address of a line decides which set it goes in. An 8-way set-associative cache can keep 8 different lines that map to the same set; a ninth evicts one of them, usually the least recently used. Programs that access addresses separated by large powers of two can map many lines onto the same set and thrash it, a reason performance sometimes changes sharply when an array dimension is a power of two.

Writes normally use a **write-back** policy: a store updates the cache line and marks it dirty, and the line is written to memory only when evicted. In a multicore chip each core has its own L1 and L2, so the hardware runs a **cache coherence** protocol to keep every core's view of memory consistent. Chapter 12 shows the cost of this when two threads write to the same line.

The processor also caches address translations. Every memory access uses a virtual address that must be translated to a physical one (Chapter 10). The **translation lookaside buffer** (TLB) holds recent translations; a TLB miss requires walking page tables in memory and adds to the cost of scattered accesses across large data.

## 8.4 Worked example: measuring the hierarchy

This program does two experiments. First it sums a 64 MiB matrix row by row and then column by column. Second, it measures the latency of a single load by chasing pointers through a random cycle, where each load's address depends on the previous load, so neither out-of-order execution nor the prefetcher can hide the wait.

```c
/* cache.c: how access patterns meet the memory hierarchy. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

#define ROWS 4096
#define COLS 4096                       /* 4096 x 4096 ints = 64 MiB */

static void traversal(int (*m)[COLS]) {
    long sum = 0;
    double t0 = now();
    for (int r = 0; r < ROWS; r++)      /* row by row: consecutive addresses */
        for (int c = 0; c < COLS; c++) sum += m[r][c];
    double t1 = now();
    for (int c = 0; c < COLS; c++)      /* column by column: 16 KiB jumps */
        for (int r = 0; r < ROWS; r++) sum += m[r][c];
    double t2 = now();
    printf("row-major:    %6.1f ms\ncolumn-major: %6.1f ms  (%.1fx slower) [sum %ld]\n",
           (t1 - t0) * 1e3, (t2 - t1) * 1e3, (t2 - t1) / (t1 - t0), sum);
}

/* Follow a random cycle through `n` slots: each load depends on the last,
   so this measures the latency of whichever cache level the data fits in. */
static double chase_ns(size_t n, uint32_t *next, long steps) {
    for (size_t i = 0; i < n; i++) next[i] = (uint32_t)i;
    for (size_t i = n - 1; i > 0; i--) {         /* Sattolo's shuffle: one big cycle */
        size_t j = (size_t)rand() % i;
        uint32_t t = next[i]; next[i] = next[j]; next[j] = t;
    }
    uint32_t p = 0;
    double t0 = now();
    for (long s = 0; s < steps; s++) p = next[p];
    double t1 = now();
    if (p == UINT32_MAX) puts("");               /* keep p alive */
    return (t1 - t0) * 1e9 / steps;
}

int main(void) {
    int (*m)[COLS] = malloc(sizeof(int[ROWS][COLS]));
    if (!m) return 1;
    for (int r = 0; r < ROWS; r++)
        for (int c = 0; c < COLS; c++) m[r][c] = r ^ c;
    traversal(m);
    free(m);

    printf("\nworking set   latency per dependent load\n");
    size_t max_n = (size_t)64 << 20;             /* 64 Mi entries = 256 MiB */
    uint32_t *next = malloc(max_n * sizeof *next);
    if (!next) return 1;
    for (size_t bytes = 16 << 10; bytes <= max_n * sizeof *next; bytes *= 4) {
        size_t n = bytes / sizeof *next;
        printf("%7zu KiB   %6.1f ns\n", bytes >> 10, chase_ns(n, next, 20000000));
    }
    free(next);
    return 0;
}
```

Output on the test machine, an Intel Xeon server core reporting a 48 KiB L1 data cache and a 2 MiB L2 cache per core plus a large shared L3:

```text
row-major:       9.8 ms
column-major:  199.7 ms  (20.3x slower) [sum 68702699520]

working set   latency per dependent load
     16 KiB      1.4 ns
     64 KiB      2.4 ns
    256 KiB      4.4 ns
   1024 KiB      5.5 ns
   4096 KiB     52.0 ns
  16384 KiB     62.9 ns
  65536 KiB    175.1 ns
 262144 KiB    180.7 ns
```

**Traversal order.** Summing row by row reads consecutive addresses: each cache line serves 16 `int`s and the prefetcher streams the rest. Column by column, each access jumps 4096 × 4 = 16 KiB, so every access touches a different line, and with 4096 rows those lines are evicted before the next column could reuse them. Same data, same arithmetic, twenty times slower. This is why C stores arrays in row-major order, why you should loop over the last index innermost, and why numerical libraries are careful about matrix layout.

**Latency.** The pointer chase shows the hierarchy as steps. At 16 KiB the cycle fits in L1 and each load takes about 1.4 ns. At 64 KiB it no longer fits in the 48 KiB L1, and at 256 KiB and 1 MiB it lives in L2 at 4 to 6 ns. At 4 MiB and 16 MiB it spills into the shared L3 at 50 to 60 ns, which is slow on this server chip. At 64 MiB and beyond it is main memory, around 175 ns per load, including TLB misses. A dependent load from DRAM costs as much time as hundreds of simple instructions.

## 8.5 Writing cache-friendly code

- **Walk memory in order.** Traverse arrays sequentially and put the fastest-changing index last.
- **Keep data compact.** Smaller types and less padding (Chapter 3) mean more useful data per line.
- **Prefer arrays to linked structures.** Following a pointer to a node allocated somewhere else is a pointer chase. A linked list of a million nodes can be an order of magnitude slower to traverse than an array of the same values.
- **Group data by use.** If a loop reads only one field of a large struct, a "struct of arrays" layout keeps that field contiguous. Chapter 14 measures this.
- **Work in blocks.** Algorithms such as matrix multiplication are restructured to process tiles that fit in cache, called **blocking** or tiling. This is the single biggest optimization in high-performance linear algebra.

The same principles reach far beyond CPUs. GPUs have their own hierarchy of registers, shared memory and high-bandwidth memory, and the speed of large-model inference is often limited by how fast weights can stream from memory rather than by arithmetic.

## 8.6 Summary

- Memory is a hierarchy: registers, L1, L2, L3, DRAM, storage, each larger and slower.
- Data moves in 64-byte cache lines; sequential access uses every byte fetched.
- Dependent loads from DRAM cost around 100 ns or more; out-of-order execution cannot hide them.
- Access order alone changed the run time of the same computation by 20× in our test.
- Compact, sequential, blocked data layouts are cache-friendly.

## Exercises

1. Find your own machine's cache sizes with `lscpu` or by reading `/sys/devices/system/cpu/cpu0/cache/index*/size`, and run `cache.c`. Do the steps in latency line up with the sizes?
2. Change the matrix to `ROWS = 4096` and `COLS = 4100` and rerun the traversal test. Does the column-major time change? Explain with cache sets.
3. Replace the random cycle in `chase_ns` with a sequential one (`next[i] = i + 1`). How does the latency change, and why?
4. Build a linked list of 10 million nodes in random memory order and an array of the same values. Time a sum over each.
5. Write a naive matrix multiplication for 1024 × 1024 `double` matrices, then swap the order of the loops to `i, k, j`. Measure both.
6. (Harder) Implement blocked matrix multiplication with a tile size you can vary. Find the tile size that runs fastest and relate it to your L1 and L2 sizes.
