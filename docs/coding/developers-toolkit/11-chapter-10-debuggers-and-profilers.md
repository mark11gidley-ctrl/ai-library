# Chapter 10: Debuggers and profilers


A debugger lets you stop a running program and look inside it. A profiler tells you where the time and memory go. Both replace guessing with evidence, and both are underused: many developers debug only with `print` and optimise by intuition. This chapter shows the core tools for Python and C, which between them cover the ideas you need for any language.

## 10.1 A method for debugging

Tools help only inside a method. This one works for nearly every bug:

1. **Reproduce it reliably.** Find the smallest input or the shortest sequence of steps that shows the bug. Write it down, ideally as a failing test.
2. **Read the error.** The last line of a traceback says what went wrong. The lines above say where. Read them all before changing anything.
3. **Form one hypothesis and test it.** "The list is empty when `mean` is called" can be checked in seconds with a debugger.
4. **Narrow the search.** Halve the code, the input or the history. `git bisect` (Chapter 7) halves history automatically.
5. **Fix the cause, not the symptom,** then keep the failing test so the bug cannot return.

The book on clean code and software design in this series covers testing in depth. Here we focus on the instruments.

## 10.2 Debugging Python with pdb

This program crashes:

```
def mean(values):
    total = 0
    for v in values:
        total += v
    return total / len(values)


def summarise(groups):
    return {name: mean(vals) for name, vals in groups.items()}


if __name__ == "__main__":
    data = {"north": [3, 5, 7], "south": [], "east": [10]}
    print(summarise(data))
```

```
$ python3 stats.py
...
  File "/home/user/lab/ch10/stats.py", line 5, in mean
    return total / len(values)
           ~~~~~~^~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

Python's built-in debugger, **pdb**, can stop on a condition instead of on every call. Here a breakpoint on `mean` fires only when `values` is empty (Python 3.13):

```
$ python3 -m pdb stats.py
> /home/user/lab/ch10/stats.py(1)<module>()
-> def mean(values):
(Pdb) b mean, not values
Breakpoint 1 at /home/user/lab/ch10/stats.py:2
(Pdb) c
> /home/user/lab/ch10/stats.py(2)mean()
-> total = 0
(Pdb) p values
[]
(Pdb) up
> /home/user/lab/ch10/stats.py(9)summarise()
-> return {name: mean(vals) for name, vals in groups.items()}
(Pdb) p list(groups)
['north', 'south', 'east']
```

So the "south" group has no values. The fix is a design decision: skip empty groups, return `None` for them, or raise a clearer error.

| pdb command | Effect |
| --- | --- |
| `b file:line` or `b func` | Set a breakpoint, optionally with `, condition` |
| `c` | Continue to the next breakpoint |
| `n` | Next line, stepping over calls |
| `s` | Step into a call |
| `r` | Run until the current function returns |
| `p expr` / `pp expr` | Print / pretty-print an expression |
| `l` / `ll` | List source around the current line / the whole function |
| `w` | Where: print the call stack |
| `u` / `d` | Move up / down the stack to inspect callers |
| `q` | Quit |

Three more ways in:

- Put `breakpoint()` anywhere in your code. Running the program stops there in pdb.
- `python3 -m pdb -c continue script.py` runs normally and drops into the debugger **post-mortem** at the crash, with all variables intact.
- `pytest --pdb` does the same for a failing test.

Editors wrap the same machinery in a friendlier interface: click in the margin to set a breakpoint, press F5, and inspect variables in a panel (Chapter 9). Learn the commands anyway. They work over SSH, inside containers and in CI logs, where there is no editor.

## 10.3 Debugging C with GDB

Compiled languages need debug information. Compile with `-g` (and `-O0` while debugging, so the optimiser does not reorder your code). This C program has two bugs:

```
#include <stdio.h>
#include <stdlib.h>

int sum(const int *xs, int n) {
    int total = 0;
    for (int i = 0; i <= n; i++)   /* bug: should be i < n */
        total += xs[i];
    return total;
}

int main(void) {
    int *xs = malloc(4 * sizeof *xs);
    for (int i = 0; i < 4; i++) xs[i] = i + 1;
    printf("sum = %d\n", sum(xs, 4));
    return 0;                      /* bug: xs is never freed */
}
```

```
$ gcc -g -O0 -Wall -o sum sum.c && ./sum
sum = 10
```

The output is right by luck: the read past the end of the array happened to find a zero. A debugger shows what is happening (GDB 15.1, run in batch mode here so the session could be recorded; interactively you type the same commands at the `(gdb)` prompt):

```
$ gdb -q ./sum
(gdb) break sum
Breakpoint 1 at 0x1178: file sum.c, line 5.
(gdb) run
Breakpoint 1, sum (xs=0x5555555592a0, n=4) at sum.c:5
5	    int total = 0;
(gdb) info args
xs = 0x5555555592a0
n = 4
(gdb) next
6	    for (int i = 0; i <= n; i++)   /* bug: should be i < n */
(gdb) next
7	        total += xs[i];
(gdb) print xs[0]@4
$2 = {1, 2, 3, 4}
(gdb) bt
#0  sum (xs=0x5555555592a0, n=4) at sum.c:7
#1  0x000055555555520c in main () at sum.c:14
```

`print xs[0]@4` prints four elements starting at `xs[0]`. Stepping on until `i` is 4 would show the loop reading `xs[4]`, one past the end.

| GDB command | Effect |
| --- | --- |
| `break file.c:12`, `break func` | Set a breakpoint |
| `run [args]` | Start the program |
| `next` / `step` / `finish` | Step over / into / out of a function |
| `continue` | Run to the next breakpoint |
| `print expr`, `display expr` | Show a value once / after every step |
| `bt` | Backtrace: the call stack |
| `watch expr` | Stop when a value changes |
| `info locals` | All local variables |

On macOS the equivalent is **LLDB**, with similar commands (`b`, `r`, `n`, `s`, `p`, `bt`). The book on how computers work, using C, explains the stack, the heap and pointers that these tools display.

## 10.4 Finding memory errors: sanitizers and Valgrind

Memory bugs in C and C++ often produce no visible symptom until much later. Two tools catch them at the moment they happen.

**AddressSanitizer** is built into GCC and Clang. Recompile with a flag and run:

```
$ gcc -g -fsanitize=address,undefined -o sum_asan sum.c && ./sum_asan
==4528==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x502000000020 ...
READ of size 4 at 0x502000000020 thread T0
    #0 0x55d898b74353 in sum /home/user/lab/ch10/sum.c:7
    #1 0x55d898b744f4 in main /home/user/lab/ch10/sum.c:14
...
```

It names the bug, the exact line, and where the memory was allocated. It also reports leaks at exit on Linux.

**Valgrind** needs no recompilation, at the cost of running the program many times slower (often 10 to 50 times):

```
$ valgrind --leak-check=full ./sum
==4517== Invalid read of size 4
==4517==    at 0x10919C: sum (sum.c:7)
==4517==    by 0x10920B: main (sum.c:14)
...
==4517== 16 bytes in 1 blocks are definitely lost in loss record 1 of 1
==4517==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==4517==    by 0x1091C7: main (sum.c:12)
==4517== ERROR SUMMARY: 2 errors from 2 contexts (suppressed: 0 from 0)
```

Both bugs found: the out-of-bounds read and the missing `free`. Run your C test suite under a sanitizer in CI (Chapter 14) and most of these bugs never reach users.

## 10.5 Watching a program from outside: strace

Sometimes the question is what a program asks the operating system to do: which files it opens, which network connections it makes. `strace` on Linux (`dtruss` on macOS, Process Monitor on Windows) lists every system call:

```
$ strace -e trace=openat python3 -c "open('/etc/hostname').read()" 2>&1 | grep hostname
openat(AT_FDCWD, "/etc/hostname", O_RDONLY|O_CLOEXEC) = 3
```

`strace -c` summarises counts instead. When a program fails with a vague "file not found" or hangs silently, `strace` usually shows exactly which path or call is the problem.

## 10.6 Measure before you optimise

Programs are usually slow in one or two places, and those places are rarely where you would guess. Profile first. This program is noticeably slow:

```
def is_prime(n):
    if n < 2:
        return False
    for d in range(2, n):
        if n % d == 0:
            return False
    return True


def count_primes(limit):
    return sum(1 for n in range(limit) if is_prime(n))


def has_duplicates(items):
    seen = []
    for x in items:
        if x in seen:
            return True
        seen.append(x)
    return False


if __name__ == "__main__":
    print(count_primes(20_000))
    print(has_duplicates(list(range(5_000))))
```

**Wall-clock time** first, with the shell's `time` built-in:

```
$ time python3 slow.py
2262
False

real	0m0.786s
```

**cProfile**, in the standard library, counts calls and time per function:

```
$ python3 -m cProfile -s cumulative slow.py
         27271 function calls in 0.766 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.720    0.720 slow.py:10(count_primes)
    20000    0.714    0.000    0.714    0.000 slow.py:1(is_prime)
        1    0.045    0.045    0.046    0.046 slow.py:14(has_duplicates)
...
```

`tottime` is time inside the function itself, and `cumtime` includes everything it calls. Over 93% of the time is in `is_prime`. A divisor larger than the square root of `n` always pairs with one smaller than it, so the loop can stop at the square root:

```
    for d in range(2, int(n**0.5) + 1):
```

```
$ time python3 fast.py
2262
False

real	0m0.086s
```

Nine times faster, from one changed line, found in one profiling run. The data structures and algorithms book in this series explains why: the loop went from about n steps to about √n.

**timeit** compares small alternatives precisely. `has_duplicates` searches a list for every item, which is quadratic. A set does the same job in linear time:

```
$ python3 -m timeit -s "items=list(range(5000))" "len(set(items)) != len(items)"
5000 loops, best of 5: 50.7 usec per loop
```

The list-based loop took 56 milliseconds on the same data, about a thousand times slower.

## 10.7 Sampling profilers and flame graphs

cProfile adds overhead to every call and needs you to start the program under it. A **sampling profiler** instead looks at the running program many times a second and records where it is, with little slowdown. It can even attach to a process that is already running in production.

| Language | Sampling profiler |
| --- | --- |
| Python | py-spy (`py-spy record`, `py-spy top --pid <pid>`), Scalene |
| C, C++, Rust, Go on Linux | `perf record` and `perf report` |
| Any, on macOS | Instruments (bundled with Xcode) |
| Any, on Windows | Visual Studio profiler, Windows Performance Analyzer |
| Go | `pprof` (built in) |

```
$ pip install py-spy
$ py-spy record -o profile.svg -- python3 slow.py
py-spy> Stopped sampling because process exited
py-spy> Wrote flamegraph data to 'profile.svg'. Samples: 86 Errors: 0
```

The output is a **flame graph**: each box is a function, its width is the share of samples it appeared in, and boxes stack on top of the functions that called them. Wide boxes near the top are where time goes. Open the SVG in a browser and click to zoom.

## 10.8 Memory profiling

Memory problems show up as a program that grows until it is killed. In Python, `tracemalloc` from the standard library reports what allocated the memory:

```
import tracemalloc
tracemalloc.start()
data = [str(i) * 10 for i in range(100_000)]
current, peak = tracemalloc.get_traced_memory()
print(f"current={current/1e6:.1f} MB peak={peak/1e6:.1f} MB")
for stat in tracemalloc.take_snapshot().statistics("lineno")[:1]:
    print(stat)
```

```
current=9.8 MB peak=9.8 MB
<stdin>:3: size=9561 KiB, count=100002, average=98 B
```

For C and C++, Valgrind's `massif` tool and the heap profilers in Instruments and Visual Studio play the same role.

## Exercises

1. Run `stats.py` under `python3 -m pdb -c continue` and explore the post-mortem session with `w`, `u` and `p`. Fix the bug two different ways and justify one.
2. Add a `breakpoint()` inside a loop in your own code and step through three iterations with `n`, printing a variable each time.
3. Compile `sum.c` with `-g`, set a breakpoint on line 7 with the condition `i == 4`, and print `xs[i]`. Then fix both bugs and confirm Valgrind reports zero errors.
4. Write a C program that uses memory after freeing it. Catch it with AddressSanitizer and with Valgrind and compare the reports.
5. Profile a slow script of your own with cProfile. Make one change that addresses the top entry and measure the speed-up with `time`.
6. Generate a flame graph with py-spy (or `perf` for a compiled program) and identify the widest box.
