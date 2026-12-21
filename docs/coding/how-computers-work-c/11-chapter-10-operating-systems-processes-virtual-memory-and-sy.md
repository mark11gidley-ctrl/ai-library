# Chapter 10. Operating Systems: Processes, Virtual Memory and System Calls


The operating system (OS) kernel is the program that owns the hardware. It decides which program runs on which core and for how long, gives each program its own memory, and controls access to disks, networks and devices. Every other program is a guest that asks the kernel for what it needs. This chapter looks at the three ideas at the centre of that relationship: processes, virtual memory and system calls. Our examples use Linux, but macOS, the BSDs and Windows rest on the same ideas.

## 10.1 User mode and kernel mode

Processors run in at least two privilege levels. The kernel runs in **kernel mode**, where it can execute any instruction and touch any memory or device. Ordinary programs run in **user mode**, where privileged instructions are forbidden and only the program's own memory is reachable. A program that tries to step outside its bounds triggers a hardware fault, and the kernel takes over, usually ending the program with a signal such as `SIGSEGV`, the familiar "segmentation fault".

This split is what makes a computer trustworthy: a buggy or malicious program cannot overwrite the kernel or another program's memory, or talk to hardware directly.

## 10.2 System calls

When a program needs something only the kernel can do, such as reading a file, it makes a **system call**. On x86-64 Linux the program places a call number in `%rax` and arguments in registers, then executes the `syscall` instruction. The processor switches to kernel mode and jumps to the kernel's entry point. The kernel checks the request, does the work, puts the result in `%rax` and returns to user mode.

You rarely write `syscall` yourself. The C library wraps each system call in a function: `read`, `write`, `open`, `fork`, `mmap` and hundreds more. Higher-level functions such as `printf` and `fopen` are built on top of them. Linux has a few hundred system calls in all.

The tool **strace** shows every system call a program makes. Here is our `hello` program from Chapter 2:

```text
$ strace -o trace.txt ./hello
Hello, machine!
$ head -n 3 trace.txt
execve("./hello", ["./hello"], 0x7fff37345e00 /* 201 vars */) = 0
brk(NULL)                               = 0x558be476e000
mmap(NULL, 8192, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0x7f0a88a1a000
...
$ tail -n 3 trace.txt
write(1, "Hello, machine!\n", 16)       = 16
exit_group(0)                           = ?
+++ exited with 0 +++
$ grep -c . trace.txt
36
```

Even this tiny program makes about 35 system calls. Most come from the dynamic loader mapping the C library into memory (`execve`, `mmap`, `openat` and friends). The only one our code asked for is the `write` of 16 bytes to file descriptor 1, standard output, which is what `printf` became. Then `exit_group` ends the process.

System calls are much more expensive than function calls, because the processor must switch modes and the kernel must save state and check arguments:

```c
/* syscost.c: what does crossing into the kernel cost? */
#define _GNU_SOURCE
#include <stdio.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

__attribute__((noinline)) static long plain_function(long x) {
    __asm__ volatile("" ::: "memory");   /* stop the compiler deleting the loop */
    return x + 1;
}

int main(void) {
    const long n = 2000000;
    long sink = 0;
    double t0 = now();
    for (long i = 0; i < n; i++) sink += plain_function(i);
    double t1 = now();
    for (long i = 0; i < n; i++) sink += syscall(SYS_getppid);  /* a real system call */
    double t2 = now();
    printf("function call: %6.1f ns\nsystem call:   %6.1f ns  (%.0fx)\n",
           (t1 - t0) * 1e9 / n, (t2 - t1) * 1e9 / n, (t2 - t1) / (t1 - t0));
    printf("page size: %ld bytes\n", sysconf(_SC_PAGESIZE));
    return sink == 42;                   /* use sink so it is not optimized away */
}
```

```text
function call:    0.4 ns
system call:     69.8 ns  (180x)
page size: 4096 bytes
```

A trivial system call cost about 70 ns here, the time for hundreds of ordinary instructions, while the function call was too cheap to separate from the loop around it. The exact figure depends on the processor and on kernel mitigations for attacks like Spectre. The lesson is constant: avoid making system calls in tight loops. This is why `stdio` buffers output and makes one `write` for many `printf` calls, as Chapter 11 measures.

## 10.3 Processes

A **process** is a running program: an address space, one or more threads of execution, and a set of resources such as open files, all identified by a **process ID** (PID). The kernel's scheduler switches each core between runnable processes many times a second, saving one process's registers and restoring another's, a **context switch**. On a machine with more runnable processes than cores, that switching creates the illusion that they all run at once.

Unix creates processes in two steps, which turns out to be very flexible:

1. **`fork()`** creates a copy of the calling process. It is called once and returns twice: in the parent it returns the child's PID, and in the child it returns 0.
2. **`exec()`** (a family of functions such as `execvp`) replaces the current program with a new one, keeping the same PID and open files.

Between the two, the child can rearrange its file descriptors, change directory or drop privileges, which is how a shell sets up redirections such as `ls > out.txt` (Chapter 11). The parent calls **`wait()`** or `waitpid()` to collect the child's exit status. A child that has exited but not yet been waited for is a **zombie**; one whose parent exits first is adopted by the system's first process, `init`.

```c
/* processes.c: fork, exec, wait and copy-on-write. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int counter = 100;                       /* a global, to watch after fork */

int main(void) {
    printf("parent: pid %d, counter at %p\n", (int)getpid(), (void *)&counter);
    fflush(stdout);                      /* empty the buffer before forking */

    pid_t pid = fork();                  /* one call, two returns */
    if (pid < 0) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {                      /* in the child */
        counter += 1;
        printf("child:  pid %d, parent %d, counter = %d at %p\n",
               (int)getpid(), (int)getppid(), counter, (void *)&counter);
        fflush(stdout);
        char *args[] = {"echo", "child: now running echo via exec", NULL};
        execvp("echo", args);            /* replaces this program; returns only on error */
        perror("execvp");
        _exit(127);
    }

    int status;
    waitpid(pid, &status, 0);            /* wait for the child to finish */
    printf("parent: child %d exited with status %d; parent's counter = %d\n",
           (int)pid, WEXITSTATUS(status), counter);
    return 0;
}
```

```text
parent: pid 1037, counter at 0x5608b4cc0010
child:  pid 1039, parent 1037, counter = 101 at 0x5608b4cc0010
child: now running echo via exec
parent: child 1039 exited with status 0; parent's counter = 100
```

The child added 1 to `counter` and saw 101, while the parent still saw 100 afterwards, even though both printed **the same address**. The two processes each have their own address space, and the same virtual address maps to different physical memory in each. That is virtual memory at work.

The `fflush(stdout)` before `fork` matters. Without it, any text still sitting in the `stdio` buffer would be copied into the child and printed twice.

## 10.4 Virtual memory

Every address a program uses is a **virtual address**. The processor's **memory management unit** (MMU) translates each one to a **physical address** in RAM using **page tables** the kernel maintains for each process. Memory is managed in **pages**, 4 KiB on x86-64 by default, with larger "huge pages" of 2 MiB or 1 GiB available. The TLB from Chapter 8 caches recent translations so that most accesses need no table walk.

This one mechanism provides a remarkable list of features:

- **Isolation.** Each process has its own page tables, so it cannot even name another process's memory.
- **Protection.** Each page has permission bits, giving the read-only code and non-executable data of Chapter 5, and the unmapped page at address 0 that makes `NULL` dereferences crash.
- **Lazy allocation.** `malloc` of a gigabyte returns instantly. The kernel maps physical pages only when the program first touches each page, through a **page fault**.
- **Copy-on-write.** `fork` does not copy the parent's memory. Parent and child share the same physical pages, marked read-only; only when one of them writes to a page does the kernel copy that page. In our example, the child's write to `counter` triggered exactly one page copy.
- **Shared libraries and memory-mapped files.** The same physical pages of `libc.so` are mapped into every process. `mmap` can map a file into memory so that reading memory reads the file.
- **Swapping.** When RAM runs short, the kernel can write rarely used pages to disk and bring them back on demand, at a heavy cost in speed.

## 10.5 Signals

A **signal** is a small asynchronous notification sent to a process: `SIGINT` when you press Ctrl-C, `SIGSEGV` on an invalid memory access, `SIGTERM` to ask a process to stop, `SIGKILL` to force it, and `SIGCHLD` when a child exits. A process can install a handler with `sigaction` for most signals (not `SIGKILL` or `SIGSTOP`). Handlers run at arbitrary moments in the middle of other code, so they must be tiny; the safe pattern is to set a flag of type `volatile sig_atomic_t` and check it in the main loop.

## 10.6 Summary

- The kernel runs in privileged mode; programs ask it for services through system calls.
- System calls cost tens to hundreds of nanoseconds, far more than function calls.
- `fork` copies a process, `exec` replaces its program and `wait` collects its result.
- Virtual memory gives each process a private address space made of pages.
- Copy-on-write, lazy allocation and shared libraries all come from paging.

## Exercises

1. Run `strace -c` on `ls` and on `python3 -c pass`. Which system calls dominate each?
2. Remove the `fflush(stdout)` before `fork` in `processes.c` and redirect the output to a file. What changes, and why?
3. Write a tiny shell: a loop that reads a command line, splits it into words, and runs it with `fork`, `execvp` and `waitpid`. Print the exit status of each command.
4. Write a program that `malloc`s 1 GiB, touches one byte per page, and reports elapsed time and the change in `ru_maxrss` from `getrusage`. Compare with touching no pages.
5. Install a `SIGINT` handler that sets a flag, and write a loop that counts until the flag is set, then prints the count and exits cleanly.
6. (Harder) Use `mmap` to map a text file into memory and count its lines without calling `read`. Compare the speed with a `read`-based version on a large file.
