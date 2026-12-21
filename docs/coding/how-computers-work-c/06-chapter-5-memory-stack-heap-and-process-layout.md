# Chapter 5. Memory: Stack, Heap and Process Layout


When a program runs, the operating system gives it a private range of addresses called its **address space**. That space is divided into regions with different jobs and different rules: one for machine code, some for global data, one for the heap and one for the stack. Knowing which region a piece of data lives in tells you how long it lasts, who frees it and what happens if you misuse it.

## 5.1 The regions of a process

On x86-64 Linux, a typical process looks like this, from low addresses to high:

| Region | Contents | Lifetime | Permissions |
| --- | --- | --- | --- |
| Text | Machine code | Whole run | Read and execute |
| Read-only data | String literals, `const` globals | Whole run | Read |
| Data | Initialized globals and `static` variables | Whole run | Read and write |
| BSS | Globals and statics that start at zero | Whole run | Read and write |
| Heap | Memory from `malloc` | Until `free` | Read and write |
| Memory-mapped area | Shared libraries, large allocations, mapped files | Varies | Varies |
| Stack | Local variables, function call frames | Until the function returns | Read and write |

The BSS region takes no space in the executable file: the loader simply provides zero-filled memory. The heap grows upward from just above the program, and the stack grows downward from near the top of the user address space. Between them is a large gap where shared libraries and big allocations are mapped.

Modern systems also use **address space layout randomization** (ASLR): every run places the regions at different random offsets. That makes memory-corruption attacks much harder, because an attacker cannot predict where code or data will be. It is also why the addresses below will differ every time you run the program.

## 5.2 The stack

Each function call gets a **stack frame** holding its local variables, saved registers and the address to return to. Calling a function pushes a frame; returning pops it. Allocation is nearly free, just an adjustment of the stack pointer register, which is why local variables are fast.

The price is lifetime. A local variable dies when its function returns, and its memory is reused by the next call. Returning the address of a local variable therefore creates a dangling pointer:

```c
int *broken(void) {
    int x = 42;
    return &x;      /* GCC warns: function returns address of local variable */
}
```

The stack is also small. Linux gives the main thread 8 MiB by default (see `ulimit -s`), and other threads often get less. Deep recursion or a large local array, such as `double big[2000000]`, overflows it and crashes the program with a segmentation fault. Large or long-lived data belongs on the heap.

## 5.3 The heap

The heap holds memory whose size or lifetime is only known at run time. The C library manages it with four functions from `<stdlib.h>`:

| Function | Does |
| --- | --- |
| `malloc(n)` | Returns a pointer to `n` uninitialized bytes, or `NULL` on failure |
| `calloc(count, size)` | Like `malloc` but zero-fills, and checks `count * size` for overflow |
| `realloc(p, n)` | Resizes a block, moving it if needed; returns the new address |
| `free(p)` | Returns a block to the allocator; `free(NULL)` does nothing |

Every successful `malloc` must be matched by exactly one `free`. Forget it and you **leak** memory; free twice and you corrupt the allocator; use the pointer after freeing and you read memory that may now belong to something else. C gives you complete control and no safety net, which is why Chapter 6 exists.

Two habits prevent many bugs. Write the size in terms of the pointer, `malloc(n * sizeof *p)`, so it stays right if the type changes. And assign `realloc`'s result to a temporary first: if it fails it returns `NULL` and leaves the old block alive, and writing `p = realloc(p, n)` would lose your only pointer to it.

## 5.4 How malloc works, briefly

`malloc` is ordinary library code, not magic. The allocator in GNU libc (glibc) asks the kernel for large chunks of memory and carves them into blocks. Each block has a small header recording its size, and freed blocks go onto lists so they can be reused. Requests above a threshold (128 KiB by default in glibc) bypass the heap entirely and get their own fresh pages from the kernel with `mmap`.

This has practical consequences. Every allocation has a few bytes of overhead and some bookkeeping time, so millions of tiny allocations are slow and waste memory. And writing past the end of a block can corrupt the next block's header, which may only cause a crash much later, far from the bug. Programs that allocate heavily often use alternative allocators such as jemalloc or mimalloc, or **arenas** that allocate many objects from one big block and free them all at once.

## 5.5 Worked example: a map of the process

This program prints an address from each region, measures how much stack a function call uses, and then reads `/proc/self/maps`, a Linux file in which the kernel lists every mapped region of the reading process.

```c
/* layout.c: where code, globals, the heap and the stack live. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int initialized_global = 42;        /* .data */
int zeroed_global;                  /* .bss  */
const char greeting[] = "hi";       /* .rodata */

static void show(const char *what, const void *addr) {
    printf("%-22s %p\n", what, addr);
}

/* Return the address of a local variable in the deepest of `depth` nested
   calls. Using `marker` after the call stops the compiler turning the
   recursion into a loop. */
__attribute__((noinline)) static uintptr_t deepest_frame(int depth) {
    volatile char marker = 0;
    if (depth == 0) return (uintptr_t)&marker;
    return deepest_frame(depth - 1) + marker;
}

int main(void) {
    int local = 1;
    char *heap_small = malloc(32);
    char *heap_big = malloc(1 << 20);   /* 1 MiB: glibc uses mmap for this */
    if (!heap_small || !heap_big) return 1;

    show("code (main)", (void *)main);
    show("read-only (greeting)", greeting);
    show("data (initialized)", &initialized_global);
    show("bss (zeroed_global)", &zeroed_global);
    show("heap (32 bytes)", heap_small);
    show("heap (1 MiB)", heap_big);
    show("stack (local)", &local);
    uintptr_t top = deepest_frame(0), bottom = deepest_frame(10);
    printf("10 extra nested calls used %ju bytes of stack (%ju per call)\n",
           (uintmax_t)(top - bottom), (uintmax_t)(top - bottom) / 10);

    /* Print this process's own memory map, as the kernel sees it. */
    FILE *maps = fopen("/proc/self/maps", "r");
    char line[256];
    printf("\nselected lines of /proc/self/maps:\n");
    while (maps && fgets(line, sizeof line, maps)) {
        if (strstr(line, "layout") || strstr(line, "[heap]") || strstr(line, "[stack]"))
            fputs(line, stdout);
    }
    if (maps) fclose(maps);
    free(heap_small);
    free(heap_big);
    return 0;
}
```

One run produced this (addresses change every run because of ASLR):

```text
code (main)            0x559831334160
read-only (greeting)   0x559831335115
data (initialized)     0x559831337010
bss (zeroed_global)    0x559831337024
heap (32 bytes)        0x5598422962a0
heap (1 MiB)           0x7f1d0e094010
stack (local)          0x7fff257a2c6c
10 extra nested calls used 320 bytes of stack (32 per call)

selected lines of /proc/self/maps:
559831333000-559831334000 r--p 00000000 fe:00 508027                     /home/user/book/ch05/layout
559831334000-559831335000 r-xp 00001000 fe:00 508027                     /home/user/book/ch05/layout
559831335000-559831336000 r--p 00002000 fe:00 508027                     /home/user/book/ch05/layout
559831336000-559831337000 r--p 00002000 fe:00 508027                     /home/user/book/ch05/layout
559831337000-559831338000 rw-p 00003000 fe:00 508027                     /home/user/book/ch05/layout
559842296000-5598422b7000 rw-p 00000000 00:00 0                          [heap]
7fff25783000-7fff257ab000 rw-p 00000000 00:00 0                          [stack]
```

The addresses climb in the order of the table: code, read-only data, data, BSS, then the small heap block. The 1 MiB block lives far away at `0x7f…`, because glibc served it with `mmap` rather than from the heap. The stack sits at the very top. Each of our small recursive calls used 32 bytes of stack. The maps file shows the executable split into pages with different permissions: `r-xp` for code and `rw-p` for writable data. That separation is enforced by the hardware, so even a buggy program cannot execute its data or overwrite its code.

## 5.6 Worked example: a growable array

Arrays have a fixed size, so the standard way to collect an unknown number of items is a **dynamic array** that reallocates as it fills. Doubling the capacity each time means that n pushes cost O(n) copying in total, so each push is O(1) on average. Python's `list`, C++'s `std::vector` and Rust's `Vec` all work this way. The *Data Structures and Algorithms* book proves the bound; here we look at the memory handling.

```c
/* vec.c: a growable array of ints on the heap. */
#include <stdio.h>
#include <stdlib.h>

struct vec {
    int *data;
    size_t len;
    size_t cap;
};

/* Append one value, doubling the capacity when full.
   Returns 0 on success, -1 if memory runs out (v is left unchanged). */
static int vec_push(struct vec *v, int value) {
    if (v->len == v->cap) {
        size_t new_cap = v->cap ? v->cap * 2 : 4;
        int *p = realloc(v->data, new_cap * sizeof *p);
        if (p == NULL) return -1;      /* old block is still valid */
        v->data = p;
        v->cap = new_cap;
    }
    v->data[v->len++] = value;
    return 0;
}

static void vec_free(struct vec *v) {
    free(v->data);
    v->data = NULL;                    /* avoid a dangling pointer */
    v->len = v->cap = 0;
}

int main(void) {
    struct vec v = {0};
    size_t growths = 0, last_cap = 0;
    for (int i = 0; i < 1000000; i++) {
        if (vec_push(&v, i * i % 1000) != 0) {
            fprintf(stderr, "out of memory\n");
            vec_free(&v);
            return 1;
        }
        if (v.cap != last_cap) {
            growths++;
            last_cap = v.cap;
        }
    }
    long sum = 0;
    for (size_t i = 0; i < v.len; i++) sum += v.data[i];
    printf("len=%zu cap=%zu growths=%zu sum=%ld\n", v.len, v.cap, growths, sum);
    vec_free(&v);
    return 0;
}
```

```text
len=1000000 cap=1048576 growths=19 sum=495078616
```

A million pushes needed only 19 reallocations, because the capacity went 4, 8, 16, … up to 2^20 = 1,048,576. The code also shows the defensive habits from Section 5.3: `realloc` into a temporary, and setting the pointer to `NULL` after freeing it. Running the program under Valgrind (Chapter 6) reported no errors and no leaks.

## 5.7 Summary

- A process has separate regions for code, constants, globals, heap and stack.
- Stack memory is fast and automatic but small and short-lived.
- Heap memory lives until you `free` it, exactly once.
- `malloc` has overhead per block; large blocks come straight from the kernel.
- ASLR randomizes addresses on every run.

## Exercises

1. Run `layout` several times and confirm the addresses change. Then run it under `setarch -R ./layout`, which disables ASLR for one run, and compare.
2. Write a program that recurses until it crashes, printing the depth every 10,000 calls. How deep does it get with an 8 MiB stack? Change the stack limit with `ulimit -s` and try again.
3. Add `vec_pop` and `vec_shrink_to_fit` to `vec.c`. When is shrinking worth the cost?
4. Change the growth factor in `vec.c` from 2 to 1.5 and count reallocations for a million pushes. What do you gain and lose?
5. Write a simple **arena allocator**: one large `malloc`, a function that hands out aligned chunks from it, and a function that frees everything at once. Use it to build a linked list of 100,000 nodes and compare the speed with one `malloc` per node.
6. (Harder) Read `man 3 mallopt` and find the option that controls the `mmap` threshold. Change it from your program and show that the 1 MiB block in `layout.c` moves into the heap.
