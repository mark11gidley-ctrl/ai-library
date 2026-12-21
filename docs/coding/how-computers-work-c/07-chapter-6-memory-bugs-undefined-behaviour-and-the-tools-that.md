# Chapter 6. Memory Bugs, Undefined Behaviour and the Tools that Catch Them


C trusts the programmer completely. It does not check array bounds, track whether memory is still allocated, or stop arithmetic from overflowing. When a program breaks one of these rules, the C standard calls the result **undefined behaviour** (UB) and places no requirements at all on what happens next. This chapter explains why that is dangerous and shows the tools that find such bugs for you.

Memory-safety bugs are not a niche concern. Microsoft and Google have each reported that around 70% of the serious security vulnerabilities in their large C and C++ codebases were memory-safety issues. That figure is a large part of why government security agencies now encourage memory-safe languages for new code, and why the tools in this chapter are standard practice for C.

## 6.1 What undefined behaviour means

The C standard sorts behaviour into three kinds. **Implementation-defined** behaviour, such as the size of `long`, varies by platform but each compiler documents its choice. **Unspecified** behaviour, such as the order in which function arguments are evaluated, has several allowed outcomes. **Undefined** behaviour has no rules at all.

Common sources of UB include:

- Reading or writing outside an array or allocated block
- Using memory after it has been freed, or freeing it twice
- Dereferencing a null or dangling pointer
- Signed integer overflow
- Reading an uninitialized variable
- Shifting by a negative amount or by at least the width of the type
- Data races between threads (Chapter 12)

The key point is that UB does not mean "the hardware does whatever it does". Optimizing compilers are allowed to **assume UB never happens** and transform the program on that basis. This is what makes UB bugs so treacherous: code can work for years and then break with a new compiler version or optimization level.

## 6.2 Worked example: the optimizer and signed overflow

This function looks as though it detects overflow:

```c
/* ub_opt.c: the optimizer assumes signed overflow never happens. */
#include <limits.h>
#include <stdio.h>

__attribute__((noinline)) int will_grow(int x) {
    return x + 1 > x;          /* "always true", unless x + 1 overflows */
}

int main(void) {
    printf("will_grow(5)       = %d\n", will_grow(5));
    printf("will_grow(INT_MAX) = %d\n", will_grow(INT_MAX));
    return 0;
}
```

```text
$ gcc -O2 -o ub_O2 ub_opt.c && ./ub_O2
will_grow(5)       = 1
will_grow(INT_MAX) = 1
$ gcc -O2 -fwrapv -o ub_wrap ub_opt.c && ./ub_wrap
will_grow(5)       = 1
will_grow(INT_MAX) = 0
```

With signed overflow undefined, the compiler reasons that `x + 1 > x` is always true and replaces the whole function body with "return 1". The disassembly of the optimized function confirms it (Chapter 7 explains how to read this):

```text
00000000000011a0 <will_grow>:
    11a0:	endbr64
    11a4:	mov    $0x1,%eax
    11a9:	ret
```

The flag `-fwrapv` tells GCC to define signed overflow as wrapping, and then the result for `INT_MAX` is 0. The right fix is not a flag but correct code: test before the operation, as in `if (x == INT_MAX)`, or use the checked arithmetic of C23's `<stdckdint.h>` (`ckd_add`) or GCC's `__builtin_add_overflow`.

## 6.3 The classic memory bugs

The program below contains one bug per command-line argument, so we can run each under the tools.

```c
/* bugs.c: five classic memory and arithmetic bugs, one per command-line
   argument. Run under the sanitizers or Valgrind to see them caught. */
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void heap_overflow(void) {
    int *a = malloc(4 * sizeof *a);
    for (int i = 0; i <= 4; i++) a[i] = i;      /* i == 4 is one past the end */
    printf("a[0] = %d\n", a[0]);
    free(a);
}

static void use_after_free(void) {
    char *name = malloc(16);
    strcpy(name, "Ada");
    free(name);
    printf("first letter = %c\n", name[0]);       /* reads freed memory */
}

static void leak(void) {
    for (int i = 0; i < 3; i++) {
        char *buf = malloc(100);
        snprintf(buf, 100, "request %d", i);    /* never freed */
    }
}

static void signed_overflow(int x) {
    int y = x + 1;                               /* undefined if x == INT_MAX */
    printf("y = %d\n", y);
}

static void uninitialized(void) {
    int *scores = malloc(3 * sizeof *scores);
    scores[0] = 10;                              /* scores[1] never written */
    if (scores[1] > 5) puts("high"); else puts("low");
    free(scores);
}

int main(int argc, char **argv) {
    const char *bug = argc > 1 ? argv[1] : "";
    if (!strcmp(bug, "overflow")) heap_overflow();
    else if (!strcmp(bug, "uaf")) use_after_free();
    else if (!strcmp(bug, "leak")) leak();
    else if (!strcmp(bug, "signed")) signed_overflow(argc > 2 ? INT_MAX : 0);
    else if (!strcmp(bug, "uninit")) uninitialized();
    else { fprintf(stderr, "usage: %s overflow|uaf|leak|signed|uninit\n", argv[0]); return 2; }
    return 0;
}
```

Built normally with `-O0` and run, none of these bugs produced an error message, and every run exited with status 0. The overflowing write landed in spare bytes the allocator happened to leave. Reading the freed name printed a stray `K` instead of `A`, because the allocator had already reused those bytes for its own bookkeeping. The leak did no visible harm in a short program, the uninitialized value happened to be small, and the overflowing addition quietly wrapped to −2147483648. That silence is the danger. We need tools that make bugs loud.

## 6.4 AddressSanitizer

**AddressSanitizer** (ASan), built into GCC and Clang, instruments every memory access at compile time. It surrounds each heap block, stack array and global with "poisoned" red zones, and delays the reuse of freed memory, keeping a compact **shadow memory** map of which bytes are valid. Any access to poisoned bytes stops the program with a report. The typical cost is about a 2× slowdown, cheap enough to use for all your tests.

```bash
gcc -std=c17 -g -O1 -fsanitize=address -fno-omit-frame-pointer -o bugs_asan bugs.c
```

```text
$ ./bugs_asan overflow
=================================================================
==785==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x502000000020 at pc 0x56002fc2049c bp 0x7fffbbf61380 sp 0x7fffbbf61370
WRITE of size 4 at 0x502000000020 thread T0
    #0 0x56002fc2049b in heap_overflow /home/user/book/ch06/bugs.c:10
    #1 0x56002fc2049b in main /home/user/book/ch06/bugs.c:43
    ...
0x502000000020 is located 0 bytes after 16-byte region [0x502000000010,0x502000000020)
```

The report names the kind of bug, whether it was a read or a write, its size, the exact source line, and where the block was allocated. The address is "0 bytes after 16-byte region", meaning the very first `int` past the end: `a[4]`.

```text
$ ./bugs_asan uaf
=================================================================
==786==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x5643edc17502 bp 0x7fff812ac360 sp 0x7fff812ac350
READ of size 1 at 0x502000000010 thread T0
    #0 0x5643edc17501 in use_after_free /home/user/book/ch06/bugs.c:19
    #1 0x5643edc17501 in main /home/user/book/ch06/bugs.c:44
    ...
freed by thread T0 here:
    #0 0x7f56108fc4d8 in free ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:52
    #1 0x5643edc174c5 in use_after_free /home/user/book/ch06/bugs.c:18
```

For use-after-free, ASan also shows where the memory was freed. ASan includes **LeakSanitizer**, which checks for unreachable blocks when the program exits:

```text
$ ./bugs_asan leak
=================================================================
==769==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 300 byte(s) in 3 object(s) allocated from:
    #0 0x7fbdc9afd9c7 in malloc ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:69
    #1 0x5598f8763566 in leak /home/user/book/ch06/bugs.c:24
    ...
SUMMARY: AddressSanitizer: 300 byte(s) leaked in 3 allocation(s).
```

Compile with `-g` so reports show file names and line numbers. ASan and a debugger together find most memory bugs in minutes.

## 6.5 UndefinedBehaviorSanitizer

**UndefinedBehaviorSanitizer** (UBSan, `-fsanitize=undefined`) inserts checks for many kinds of UB that are not memory errors: signed overflow, invalid shifts, misaligned pointers, out-of-range conversions and more. By default it prints a message and carries on.

```text
$ ./bugs_ubsan signed big
bugs.c:30:9: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
y = -2147483648
```

ASan and UBSan can be combined in one build: `-fsanitize=address,undefined`. Clang also offers MemorySanitizer for uninitialized reads and ThreadSanitizer for data races, which Chapter 12 uses.

## 6.6 Valgrind

**Valgrind** takes a different approach. Instead of recompiling, it runs your unmodified program on a simulated CPU and checks every instruction. It is much slower, often 10 to 50 times, but it needs no special build and finds uninitialized reads that ASan does not.

```text
$ valgrind ./bugs_plain uninit
==777== Conditional jump or move depends on uninitialised value(s)
==777==    at 0x109385: uninitialized (bugs.c:37)
==777==    by 0x1094A3: main (bugs.c:47)
==777== 
low
```

```text
$ valgrind --leak-check=full ./bugs_plain leak
==779== 300 bytes in 3 blocks are definitely lost in loss record 1 of 1
==779==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==779==    by 0x1092EB: leak (bugs.c:24)
==779==    by 0x10944A: main (bugs.c:45)
==779==
```

The first report points at the `if` that depends on `scores[1]`, which was never written. Adding `--track-origins=yes` shows where the uninitialized value came from. The second report confirms the leak and the line that allocated the lost blocks.

## 6.7 A workflow that catches bugs early

| Stage | Tool | What it catches |
| --- | --- | --- |
| Writing code | `-Wall -Wextra`, and `-Werror` in CI | Suspicious code at compile time |
| Static analysis | `gcc -fanalyzer`, `clang --analyze`, clang-tidy | Leaks, null dereferences, use-after-free on some paths |
| Testing | `-fsanitize=address,undefined` | Most memory errors and UB on the paths tests run |
| Deeper testing | Valgrind, ThreadSanitizer | Uninitialized reads, data races |
| Fuzzing | libFuzzer or AFL++ with sanitizers | Bugs on inputs nobody thought to test |

Sanitizers only find bugs on code paths that actually run, so they work best together with good tests and fuzzing. Debugging with GDB is covered in the companion *Git, the Command Line and Developer Tools* book.

## 6.8 Summary

- Undefined behaviour has no rules, and optimizers assume it never happens.
- Signed overflow, out-of-bounds access, use-after-free and uninitialized reads are the usual culprits.
- ASan catches memory errors and leaks at about 2× cost; UBSan catches arithmetic and type UB.
- Valgrind needs no rebuild and finds uninitialized reads, at much higher cost.
- Build tests with sanitizers as a matter of routine.

## Exercises

1. Run each mode of `bugs.c` without any tools and note what happens. Then run each under ASan and under Valgrind and compare the reports.
2. Add a double-free mode to `bugs.c`. What do glibc, ASan and Valgrind each report?
3. Add a stack-buffer-overflow mode, writing past a local array. Which tools catch it?
4. Rewrite `will_grow` so it is correct for every `int` without relying on `-fwrapv`. Check it with UBSan.
5. Use `__builtin_mul_overflow` to write a safe `size_t checked_mul(size_t a, size_t b, int *ok)` and use it to guard a `malloc(count * size)` call.
6. (Harder) Install libFuzzer (part of Clang) and write a fuzz target for the `next_word` function from Chapter 4. Introduce an off-by-one bug and see how quickly the fuzzer finds it with `-fsanitize=fuzzer,address`.
