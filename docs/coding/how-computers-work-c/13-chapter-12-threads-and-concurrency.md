# Chapter 12. Threads and Concurrency


Processor clock speeds stopped rising quickly in the mid-2000s, and chip makers added more cores instead. A laptop today has eight or more cores and a server can have hundreds. To use them, a program must do several things at once. **Threads** are the most direct way: multiple flows of execution inside one process, sharing its memory. Sharing memory is what makes threads powerful, and also what makes them the hardest topic in this book.

## 12.1 Threads versus processes

A thread has its own registers, stack and instruction pointer, but shares everything else with the other threads of its process: the heap, globals, code and open files. Compared with processes, threads are cheaper to create and switch between, and can communicate simply by reading and writing shared data. The cost is that nothing stops one thread from corrupting data another thread is using.

On Linux and other Unix systems, C programs use **POSIX threads** (pthreads). C11 also added a standard `<threads.h>` with similar functions, but pthreads remains more widely used. Compile and link with `-pthread`.

```c
pthread_t t;
pthread_create(&t, NULL, worker, arg);   /* start worker(arg) in a new thread */
pthread_join(t, &result);                /* wait for it to finish */
```

## 12.2 Data races

A **data race** happens when two threads access the same memory at the same time, at least one of them writes, and nothing orders the accesses. In C, a data race is undefined behaviour.

The classic example is a shared counter. `counter++` looks like one step, but the processor does three: load the value into a register, add one, store it back. If two threads load the same value before either stores, one increment is lost. The program below runs four threads that each add one million to a counter, in three ways:

```c
/* counter.c: four threads add to one counter, three ways. */
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>

#define THREADS 4
#define ITERATIONS 1000000

static long plain_counter = 0;                 /* unprotected: a data race */
static long locked_counter = 0;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static atomic_long atomic_counter = 0;

static void *add_plain(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERATIONS; i++) {
        long v = plain_counter;                /* read ...      */
        __asm__ volatile("" ::: "memory");     /* (keep the steps separate) */
        plain_counter = v + 1;                 /* ... then write */
    }
    return NULL;
}

static void *add_locked(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERATIONS; i++) {
        pthread_mutex_lock(&lock);
        locked_counter++;                      /* only one thread at a time */
        pthread_mutex_unlock(&lock);
    }
    return NULL;
}

static void *add_atomic(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERATIONS; i++)
        atomic_fetch_add_explicit(&atomic_counter, 1, memory_order_relaxed);
    return NULL;
}

static double run(void *(*fn)(void *)) {
    struct timespec t0, t1;
    pthread_t t[THREADS];
    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (int i = 0; i < THREADS; i++) pthread_create(&t[i], NULL, fn, NULL);
    for (int i = 0; i < THREADS; i++) pthread_join(t[i], NULL);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    return (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
}

int main(void) {
    double ms;
    printf("expected: %d\n", THREADS * ITERATIONS);
    ms = run(add_plain);
    printf("plain:    %8ld  (%.1f ms)\n", plain_counter, ms);
    ms = run(add_locked);
    printf("mutex:    %8ld  (%.1f ms)\n", locked_counter, ms);
    ms = run(add_atomic);
    printf("atomic:   %8ld  (%.1f ms)\n", (long)atomic_load(&atomic_counter), ms);
    return 0;
}
```

```text
expected: 4000000
plain:     1355780  (0.6 ms)
mutex:     4000000  (204.7 ms)
atomic:    4000000  (94.6 ms)
```

The unprotected counter lost about two thirds of the four million increments, and the exact number changes from run to run. (The empty `asm` statement stops the compiler from merging the loop into one addition, which would hide the race without fixing it.) Both correct versions reach exactly 4,000,000, at a price: they are hundreds of times slower than the broken version, because every increment now forces the cores to coordinate over one cache line.

## 12.3 Mutexes

A **mutex** (mutual exclusion lock) protects a **critical section**: code that only one thread may run at a time. `pthread_mutex_lock` waits until the mutex is free and takes it; `pthread_mutex_unlock` releases it. Every access to the shared data must happen while holding the same mutex, readers included.

Mutexes are simple and general, but they bring their own problems:

- **Contention.** Threads waiting for a lock do no useful work. Keep critical sections short, and avoid one global lock for everything.
- **Deadlock.** If thread A holds lock 1 and waits for lock 2 while thread B holds lock 2 and waits for lock 1, both wait forever. The standard prevention is to always acquire multiple locks in one fixed global order.
- **Forgetting.** The compiler does not know which lock protects which data. Clang's thread-safety annotations and careful design (keeping data and its lock together in one struct) help.

## 12.4 Atomics and the memory model

C11's `<stdatomic.h>` provides **atomic** types and operations that complete as one indivisible step, even across cores. `atomic_fetch_add` is a single hardware instruction on x86-64 (`lock xadd`), which is why it ran about twice as fast as the mutex here. Atomics are the right tool for simple shared counters and flags, and the building blocks of lock-free data structures.

Atomics also answer a subtler question: in what order do other threads *see* memory writes? Compilers reorder instructions and processors reorder memory operations, both for speed. Without synchronization, another thread may see your writes in a different order from the one in your source code. The **C memory model** defines what is guaranteed. Locking and unlocking a mutex, and atomic operations with the default `memory_order_seq_cst`, create ordering that makes earlier writes visible to the thread that synchronizes next. Weaker orders such as `memory_order_relaxed`, used in the example because only the final total matters, are faster but promise less. Use the defaults unless you have measured a need and understand the rules. Note that `volatile` is **not** a synchronization tool in C; it prevents certain compiler optimizations but provides neither atomicity nor ordering between threads.

## 12.5 Condition variables

Threads often need to wait for something to happen, such as data arriving. Spinning in a loop wastes a core. A **condition variable** lets a thread sleep until another thread signals that something has changed. It is always used with a mutex and a condition the code checks:

```c
/* queue.c: a bounded producer-consumer queue with a mutex and two
   condition variables. One producer, two consumers. */
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdio.h>

#define CAPACITY 4
#define ITEMS 20
#define DONE (-1)

struct queue {
    int items[CAPACITY];
    int head, count;
    pthread_mutex_t lock;
    pthread_cond_t not_empty, not_full;
};

static struct queue q = {
    .lock = PTHREAD_MUTEX_INITIALIZER,
    .not_empty = PTHREAD_COND_INITIALIZER,
    .not_full = PTHREAD_COND_INITIALIZER,
};

static void put(int value) {
    pthread_mutex_lock(&q.lock);
    while (q.count == CAPACITY)                    /* always wait in a loop */
        pthread_cond_wait(&q.not_full, &q.lock);   /* releases the lock while asleep */
    q.items[(q.head + q.count) % CAPACITY] = value;
    q.count++;
    pthread_cond_signal(&q.not_empty);
    pthread_mutex_unlock(&q.lock);
}

static int get(void) {
    pthread_mutex_lock(&q.lock);
    while (q.count == 0)
        pthread_cond_wait(&q.not_empty, &q.lock);
    int value = q.items[q.head];
    q.head = (q.head + 1) % CAPACITY;
    q.count--;
    pthread_cond_signal(&q.not_full);
    pthread_mutex_unlock(&q.lock);
    return value;
}

static void *consumer(void *arg) {
    long id = (long)arg, sum = 0, n = 0;
    for (int v; (v = get()) != DONE; n++) sum += v;
    printf("consumer %ld took %ld items, sum %ld\n", id, n, sum);
    return (void *)sum;
}

int main(void) {
    pthread_t c1, c2;
    pthread_create(&c1, NULL, consumer, (void *)1L);
    pthread_create(&c2, NULL, consumer, (void *)2L);
    for (int i = 1; i <= ITEMS; i++) put(i);       /* produce 1..20 */
    put(DONE);
    put(DONE);                                     /* one stop marker per consumer */
    void *s1, *s2;
    pthread_join(c1, &s1);
    pthread_join(c2, &s2);
    printf("total %ld (expected %d)\n", (long)s1 + (long)s2, ITEMS * (ITEMS + 1) / 2);
    return 0;
}
```

```text
consumer 2 took 16 items, sum 200
consumer 1 took 4 items, sum 10
total 210 (expected 210)
```

All 20 items arrived exactly once (1 + 2 + … + 20 = 210), though the split between consumers depends on scheduling and will vary. Three rules are visible in the code. `pthread_cond_wait` atomically releases the mutex and sleeps, then retakes the mutex before returning. The wait is **always inside a `while` loop** that rechecks the condition, because a thread can wake to find another thread has already taken the item, and the standard allows spurious wake-ups. And the producer sends one stop marker per consumer, a simple, reliable way to shut down worker threads.

This **bounded queue** is the backbone of countless systems: thread pools, logging, network servers and the data-loading pipelines that feed training jobs.

## 12.6 Finding concurrency bugs

Concurrency bugs depend on timing, so they may appear once in a million runs and vanish under a debugger. **ThreadSanitizer** (TSan) records which thread accessed which memory and which synchronization ordered those accesses, and reports races even when the run happened to produce the right answer. (Build IDs are removed from the output below.)

```text
$ gcc -g -O1 -fsanitize=thread -pthread -o counter_tsan counter.c && ./counter_tsan
==================
WARNING: ThreadSanitizer: data race (pid=1221)
  Read of size 8 at 0x55fbf9ae9090 by thread T2:
    #0 add_plain /home/user/book/ch12/counter.c:19

  Previous write of size 8 at 0x55fbf9ae9090 by thread T1:
    #0 add_plain /home/user/book/ch12/counter.c:21

  Location is global 'plain_counter' of size 8 at 0x55fbf9ae9090
    ...
SUMMARY: ThreadSanitizer: data race /home/user/book/ch12/counter.c:19 in add_plain
```

TSan names the variable, the two conflicting accesses and their source lines. It slows programs by roughly 5 to 15 times, so it belongs in testing, not production. Run your tests under TSan whenever you write threaded code.

## 12.7 False sharing

Threads that write to *different* variables can still slow each other down if those variables sit in the same 64-byte cache line. Each write forces the line to move between cores' caches by the coherence protocol of Chapter 8, a problem called **false sharing**. The fix is to pad or align per-thread data to separate cache lines. Chapter 14 measures it.

## 12.8 Choosing a concurrency model

| Approach | Good for | Watch out for |
| --- | --- | --- |
| Separate processes | Isolation, crash safety | Higher cost to share data |
| Threads with locks | Shared in-memory state | Races, deadlocks |
| Threads with message queues | Pipelines, worker pools | Queue sizing, shutdown |
| Atomics and lock-free structures | Hot counters, low latency | Very hard to get right |
| Event loop with non-blocking I/O | Many network connections | Long tasks block everything |

Prefer the simplest model that meets your needs, share as little as possible, and pass ownership of data between threads through queues rather than sharing it.

## 12.9 Summary

- Threads share their process's memory; that is both their power and their danger.
- Unsynchronized concurrent writes are data races, which are undefined behaviour in C.
- Mutexes protect critical sections; acquire multiple locks in a fixed order.
- Atomics give indivisible operations and memory ordering; `volatile` gives neither.
- Condition variables let threads sleep until a condition changes; wait in a loop.
- ThreadSanitizer finds races that tests miss.

## Exercises

1. Run `counter` ten times and record the plain total each time. Then run it with `taskset -c 0 ./counter`, which pins it to one core. Does the race still lose updates? Why might it lose fewer?
2. Change `add_locked` to take the lock once around the whole loop. What happens to the speed, and what do you lose?
3. Write a program with two mutexes and two threads that deadlock. Then fix it by imposing a lock order.
4. Extend `queue.c` to three producers and three consumers, and check the total with ThreadSanitizer enabled.
5. Parallelize the sum of a 100-million-element array with N threads, each summing its own slice into its own local variable. Measure the speed-up for N = 1, 2, 4 and 8.
6. (Harder) Implement a thread pool: a fixed set of worker threads that take function pointers and arguments from a queue and run them, plus a function that waits until all submitted work is done.
