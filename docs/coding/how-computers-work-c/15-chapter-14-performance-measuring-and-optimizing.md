# Chapter 14. Performance: Measuring and Optimizing


Everything in this book comes together when a program is too slow. The cause might be an algorithm with the wrong complexity, cache misses, mispredicted branches, system calls in a tight loop, contention between threads, or simply a missing compiler flag. This chapter is about finding which, and fixing it without breaking the program.

## 14.1 Measure first

The first rule of optimization is to measure before changing anything. Programmers are famously bad at guessing where time goes. Donald Knuth's warning, usually quoted as "premature optimization is the root of all evil", continues: "Yet we should not pass up our opportunities in that critical 3%." The skill is finding that 3%.

Measurement has its own pitfalls:

- **Measure optimized builds.** Timing a `-O0` build tells you about code nobody will run.
- **Repeat, and report the minimum or median.** Other processes, frequency scaling and cold caches add noise. The fastest of several runs is the least disturbed; the median shows typical behaviour.
- **Use a monotonic clock**, `clock_gettime(CLOCK_MONOTONIC)`, never wall-clock time that can jump.
- **Make sure the work happens.** Compilers delete computations whose results are unused. Store results somewhere the compiler must respect, such as a `volatile` variable.
- **Beware of small changes with big side effects.** Researchers have shown that even the size of the environment variables or the link order can shift performance measurably by changing memory layout. Treat differences of a few percent with suspicion.

This small helper, used for every example below, times a function several times and keeps the best run:

```c
/* bench.h: a tiny timing helper. Runs fn several times and reports the
   fastest run, which is the least disturbed by other activity. */
#ifndef BENCH_H
#define BENCH_H
#define _POSIX_C_SOURCE 200809L
#include <time.h>

static inline double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e3 + ts.tv_nsec / 1e6;
}

static inline double best_of(int runs, void (*fn)(void)) {
    double best = 1e300;
    for (int r = 0; r < runs; r++) {
        double t0 = now_ms();
        fn();
        double t = now_ms() - t0;
        if (t < best) best = t;
    }
    return best;
}
#endif
```

## 14.2 Profiling

A **profiler** tells you where a program spends its time, so you know what to optimize. On Linux the standard tool is **`perf`**:

```bash
perf stat ./prog            # cycles, instructions, IPC, cache and branch misses
perf record -g ./prog       # sample where time goes, with call stacks
perf report                 # browse the hottest functions
```

`perf stat` shows the hardware counters behind the effects in Chapters 7 and 8: instructions per cycle, cache misses and branch mispredictions. A low IPC with many cache misses points at memory layout; many branch misses point at unpredictable branches. Other tools include `gprof`, Valgrind's `callgrind` and `cachegrind` (slow but precise and needing no special permissions), Intel VTune, AMD uProf and Apple Instruments. Brendan Gregg's **flame graphs** turn `perf` samples into a picture where the widest bars are the hottest code paths.

## 14.3 The order of attack

When the profile shows a hot spot, work through the options roughly in this order, because the earlier ones usually give the biggest wins:

1. **Algorithm and data structure.** An O(n log n) sort beats a micro-optimized O(n²) one for any large n. See the *Data Structures and Algorithms* book.
2. **Do less work.** Avoid repeated computation, cache results, stop early, and batch system calls (Chapter 11).
3. **Memory layout.** Make access sequential and data compact (Chapter 8).
4. **Compiler help.** Optimization flags, and code the compiler can vectorize.
5. **Parallelism.** Threads or processes across cores (Chapter 12), once the single-core version is efficient.
6. **Micro-tuning.** Branch layout, intrinsics, hand-written SIMD. Rarely needed and hard to maintain.

## 14.4 Worked example: compiler flags

This dot product of two 10-million-element `float` arrays was compiled with different flags:

```c
/* optlevels.c: the same dot product at different optimization levels. */
#include "bench.h"
#include <stdio.h>
#include <stdlib.h>

#define N 10000000
static float *a, *b;
static volatile float result;

static void dot(void) {
    float sum = 0.0f;
    for (int i = 0; i < N; i++) sum += a[i] * b[i];
    result = sum;
}

int main(void) {
    a = malloc(N * sizeof *a);
    b = malloc(N * sizeof *b);
    if (!a || !b) return 1;
    for (int i = 0; i < N; i++) { a[i] = 1.0f / (float)(i % 100 + 1); b[i] = 2.0f; }
    double ms = best_of(10, dot);       /* time first, then read the result */
    printf("%7.2f ms   result %.1f\n", ms, (double)result);
    free(a); free(b);
    return 0;
}
```

Each line below shows the GCC flags used (on top of `-std=c17 -Wall -Wextra`), the best time of 10 runs and the result:

```text
-O0                              24.23 ms   result 1022963.1
-O2                               8.38 ms   result 1022963.1
-O3                               8.66 ms   result 1022963.1
-O3 -ffast-math                   3.75 ms   result 1040196.9
-O3 -ffast-math -march=native     2.74 ms   result 1038175.1
```

`-O2` is about three times faster than `-O0`, the usual size of the gap. `-O3` adds nothing here. The big jump comes from `-ffast-math`, and it comes with a change in the answer.

Floating-point addition is not associative, so `(a + b) + c` can differ from `a + (b + c)`. Without permission, the compiler must add the terms in exactly the order written, one at a time, which stops it using SIMD instructions to add eight values at once. `-ffast-math` grants that permission and more, and the result changes in the fourth significant digit. Which answer is right? Computing the same sum in double precision gives 1,037,475.5. The plain `float` loop was off by 1.4%, because adding small terms to a large running total in `float` loses their low bits, as Chapter 1 showed. The reordered versions happen to be closer, since they keep several partial sums. The lesson is not that fast-math is always good or bad: it is that optimization flags can change numeric results, so you must test the answers, not just the speed. For accurate long sums, accumulate in `double` or use pairwise or Kahan summation.

`-march=native` lets the compiler use every instruction the build machine supports, here wider vector instructions, at the cost that the program may not run on older processors. Build for a known baseline when you distribute binaries.

## 14.5 Worked example: data layout

A particle simulation often stores each particle as a struct, an **array of structs** (AoS). If an update loop only touches two fields, every cache line it loads is mostly wasted. Storing each field in its own array, a **struct of arrays** (SoA), keeps the data the loop needs contiguous:

```c
/* layout_perf.c: array of structs versus struct of arrays. */
#include "bench.h"
#include <stdio.h>
#include <stdlib.h>

#define N 4000000

struct particle {               /* 32 bytes per particle */
    float x, y, z;
    float vx, vy, vz;
    float mass;
    int id;
};

static struct particle *aos;    /* array of structs */
static float *xs, *vxs;         /* struct of arrays: just the fields we need */
static volatile float sink;

static void update_aos(void) {
    for (int i = 0; i < N; i++) aos[i].x += aos[i].vx * 0.01f;
    sink = aos[N / 2].x;
}

static void update_soa(void) {
    for (int i = 0; i < N; i++) xs[i] += vxs[i] * 0.01f;
    sink = xs[N / 2];
}

int main(void) {
    aos = malloc(N * sizeof *aos);
    xs = malloc(N * sizeof *xs);
    vxs = malloc(N * sizeof *vxs);
    if (!aos || !xs || !vxs) return 1;
    for (int i = 0; i < N; i++) {
        aos[i] = (struct particle){.x = (float)i, .vx = 1.0f, .mass = 1.0f, .id = i};
        xs[i] = (float)i;
        vxs[i] = 1.0f;
    }
    double t_aos = best_of(10, update_aos), t_soa = best_of(10, update_soa);
    printf("array of structs: %6.2f ms  (touches %zu MiB)\n", t_aos, N * sizeof *aos >> 20);
    printf("struct of arrays: %6.2f ms  (touches %zu MiB)  %.1fx faster\n",
           t_soa, (2 * N * sizeof(float)) >> 20, t_aos / t_soa);
    free(aos); free(xs); free(vxs);
    return 0;
}
```

```text
array of structs:   7.20 ms  (touches 122 MiB)
struct of arrays:   1.53 ms  (touches 30 MiB)  4.7x faster
```

The arithmetic is identical. The SoA version reads 30 MiB instead of 122 MiB, because each 64-byte line it fetches holds 16 useful values rather than two, and the contiguous arrays vectorize easily. That is a speed-up of about five times from layout alone. Game engines, databases (column stores) and machine learning frameworks (tensors) all organize data this way for the same reason.

## 14.6 Worked example: false sharing

Chapter 12 warned that threads writing to different variables in the same cache line slow each other down. Here four threads each increment their own counter, first with the four counters packed into 32 bytes, then with each counter aligned to its own 64-byte line:

```c
/* false_sharing.c: four threads, four counters, one cache line or four. */
#include "bench.h"
#include <pthread.h>
#include <stdio.h>

#define THREADS 4
#define ITERATIONS 50000000L

struct packed_counters { volatile long count[THREADS]; };   /* all in one line */
struct padded_counter {                                     /* one line each */
    _Alignas(64) volatile long count;
};

static struct packed_counters packed;
static struct padded_counter padded[THREADS];

static void *bump_packed(void *arg) {
    long id = (long)arg;
    for (long i = 0; i < ITERATIONS; i++) packed.count[id]++;
    return NULL;
}

static void *bump_padded(void *arg) {
    long id = (long)arg;
    for (long i = 0; i < ITERATIONS; i++) padded[id].count++;
    return NULL;
}

static void run(void *(*fn)(void *)) {
    pthread_t t[THREADS];
    for (long i = 0; i < THREADS; i++) pthread_create(&t[i], NULL, fn, (void *)i);
    for (int i = 0; i < THREADS; i++) pthread_join(t[i], NULL);
}

static void packed_run(void) { run(bump_packed); }
static void padded_run(void) { run(bump_padded); }

int main(void) {
    printf("sizeof packed = %zu bytes, sizeof padded = %zu bytes\n",
           sizeof packed, sizeof padded);
    double a = best_of(3, packed_run), b = best_of(3, padded_run);
    printf("counters sharing a cache line: %7.1f ms\n", a);
    printf("one cache line per counter:    %7.1f ms  (%.1fx faster)\n", b, a / b);
    return 0;
}
```

```text
sizeof packed = 32 bytes, sizeof padded = 256 bytes
counters sharing a cache line:   120.4 ms
one cache line per counter:       15.9 ms  (7.6x faster)
```

The threads share no data at all, yet the packed version is almost eight times slower. Every increment forces the cache line to move to the writing core and invalidates it in the others. Padding to one counter per line, with C11's `_Alignas(64)`, removes the contention. Per-thread statistics, work queues and lock arrays are common places for this bug to hide.

## 14.7 A performance checklist

| Symptom | Likely cause | Remedy | Chapter |
| --- | --- | --- | --- |
| Time grows faster than input | Algorithm complexity | Better algorithm or data structure | DSA book |
| High system time, many small I/O calls | Unbuffered I/O | Larger buffers, `stdio`, batching | 11 |
| Low IPC, many cache misses | Scattered memory access | Sequential layout, SoA, blocking | 8 |
| Many branch misses | Unpredictable branches | Sort data, branchless code | 7 |
| Threads do not scale | Lock contention or false sharing | Finer locks, per-thread data, padding | 12, 14 |
| Slow startup | Dynamic linking, page faults | Fewer libraries, lazy loading | 9, 10 |
| Fast in tests, slow in production | Different data, cold caches | Profile with real workloads | 14 |

## 14.8 Where to go next

You now have a working model of the whole machine, from bits to sockets. Good next steps:

- Read *Computer Systems: A Programmer's Perspective* by Bryant and O'Hallaron for a deeper treatment of nearly every chapter here, and *Operating Systems: Three Easy Pieces* by Arpaci-Dusseau and Arpaci-Dusseau (free online) for operating systems.
- Write a small project that touches several layers: a key-value store with a network protocol, a memory allocator, a shell, or a simple HTTP server.
- Read real systems code: the Redis, SQLite or Lua source trees are well-written C of manageable size.
- Continue to the *AI Hardware and On-Device AI* book to see how these ideas scale to GPUs and accelerators, and *Building AI Systems* for serving and inference optimization.

## 14.9 Summary

- Measure optimized builds, repeat runs, and use a profiler before changing code.
- Fix algorithms first, then work, then memory layout, then compiler flags, then parallelism.
- Optimization flags can change floating-point results; test correctness as well as speed.
- Struct-of-arrays layout and cache-line padding gave 5× and 8× speed-ups in our tests with no change to the arithmetic.

## Exercises

1. Run `perf stat` on the random and sorted runs of `branch.c` from Chapter 7 and compare the branch-miss counts. (You may need to install `perf` and adjust `/proc/sys/kernel/perf_event_paranoid`.)
2. Change `optlevels.c` to accumulate in `double`. How do the speed and the result change at each optimization level?
3. Implement Kahan summation for the dot product and compare its accuracy and speed with the plain and `-ffast-math` versions.
4. Remove `_Alignas(64)` from `false_sharing.c` but keep each counter in its own struct. What is the size of the array now, and how fast does it run?
5. Profile the `vec.c` program from Chapter 5 with one million and one hundred million pushes. Where does the time go?
6. (Harder) Take the blocked matrix multiplication from Chapter 8's exercises and parallelize it with threads. Measure the speed-up on 1, 2 and 4 cores, then use `perf stat` to explain why it is or is not linear.
