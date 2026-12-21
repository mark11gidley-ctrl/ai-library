# Chapter 11. Files and I/O


Unix has a famous design rule: everything is a file. Regular files, terminals, pipes between programs, network connections and many devices are all used through the same small set of system calls: `open`, `read`, `write` and `close`. This chapter covers that interface, the buffering layer the C library puts on top of it, and the plumbing that lets programs be connected together.

## 11.1 File descriptors

When a process opens a file, the kernel returns a **file descriptor**: a small non-negative integer that indexes a per-process table of open files. Each entry points to a kernel object recording the file, the current read/write position (the **offset**) and the mode it was opened in. Every process starts with three descriptors already open:

| Descriptor | Name | Default |
| --- | --- | --- |
| 0 | Standard input (`STDIN_FILENO`) | Keyboard |
| 1 | Standard output (`STDOUT_FILENO`) | Terminal |
| 2 | Standard error (`STDERR_FILENO`) | Terminal |

New descriptors take the lowest free number. A process has a limit on open descriptors (often 1,024 by default, see `ulimit -n`), so closing files you no longer need matters in long-running programs.

## 11.2 The system calls

```c
int fd = open("notes.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
ssize_t n = write(fd, "hello\n", 6);
close(fd);
```

- **`open(path, flags, mode)`** returns a descriptor or −1. Flags choose read, write or both (`O_RDONLY`, `O_WRONLY`, `O_RDWR`) and options such as `O_CREAT` (create if missing), `O_TRUNC` (empty it first) and `O_APPEND` (every write goes to the end, atomically). `mode` sets permissions for a new file; `0644` means the owner can read and write and others can read.
- **`read(fd, buf, n)`** reads up to `n` bytes and returns how many it got, 0 at end of file, or −1 on error.
- **`write(fd, buf, n)`** writes up to `n` bytes and returns how many it wrote.
- **`lseek(fd, offset, whence)`** moves the offset, for random access.
- **`close(fd)`** releases the descriptor.

Two rules catch out nearly everyone. First, `read` and `write` may transfer **fewer bytes than asked**. With a regular file that is rare, but with pipes, terminals and network sockets it is normal, so robust code loops until all the data is handled. Second, every call can fail, and the reason is in `errno`. A call interrupted by a signal fails with `EINTR` and should usually just be retried. Even `close` can report an error, for instance a delayed write failure on a network file system.

## 11.3 Worked example: buffer size and system calls

This program copies a file with `read` and `write`, using a buffer size given on the command line. `write_all` handles short writes and `EINTR` correctly.

```c
/* copy.c: copy a file with open/read/write, using a chosen buffer size.
   Usage: copy SRC DST BUFSIZE */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

/* write() may write fewer bytes than asked; loop until all are written. */
static int write_all(int fd, const char *buf, size_t n) {
    while (n > 0) {
        ssize_t w = write(fd, buf, n);
        if (w < 0) {
            if (errno == EINTR) continue;    /* interrupted by a signal: retry */
            return -1;
        }
        buf += w;
        n -= (size_t)w;
    }
    return 0;
}

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s SRC DST BUFSIZE\n", argv[0]);
        return 2;
    }
    size_t bufsize = (size_t)strtoul(argv[3], NULL, 10);
    char *buf = malloc(bufsize);
    int in = open(argv[1], O_RDONLY);
    if (in < 0) {
        fprintf(stderr, "open %s: %s\n", argv[1], strerror(errno));
        return 1;
    }
    int out = open(argv[2], O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (out < 0 || buf == NULL) {
        perror("setup");
        return 1;
    }
    double t0 = now();
    ssize_t r;
    long calls = 0;
    while ((r = read(in, buf, bufsize)) > 0) {      /* 0 means end of file */
        calls++;
        if (write_all(out, buf, (size_t)r) < 0) {
            perror("write");
            return 1;
        }
    }
    if (r < 0) perror("read");
    close(in);
    if (close(out) < 0) perror("close");            /* errors can surface here */
    printf("buffer %7zu bytes: %8ld reads  %8.1f ms\n", bufsize, calls,
           (now() - t0) * 1e3);
    free(buf);
    return 0;
}
```

Copying a 4 MB file with different buffer sizes:

```text
$ head -c 4000000 /dev/urandom > data.bin
$ ./copy data.bin out.bin 1
buffer       1 bytes:  4000000 reads    1595.5 ms
$ ./copy data.bin out.bin 64
buffer      64 bytes:    62500 reads      27.7 ms
$ ./copy data.bin out.bin 4096
buffer    4096 bytes:      977 reads       2.8 ms
$ ./copy data.bin out.bin 65536
buffer   65536 bytes:       62 reads       1.4 ms
$ ./copy data.bin out.bin 1048576
buffer 1048576 bytes:        4 reads       1.9 ms
$ cmp data.bin out.bin && echo identical
identical
```

With a 1-byte buffer the program makes four million `read` calls and four million `write` calls, and takes about 1.6 seconds, roughly 200 ns per system call. A 4 KiB buffer, the size of a page, cuts the run time to under 3 ms, nearly 600 times faster. Beyond 64 KiB there is no further gain: the cost is now dominated by actually moving the bytes. Buffer size is one of the cheapest performance wins in systems programming.

## 11.4 Buffered I/O with stdio

The C library's `stdio` functions (`fopen`, `fgets`, `fprintf`, `fread`, `fgetc` and the rest) wrap a `FILE` object around a file descriptor and add a user-space **buffer**. Reads fill the buffer with one large `read` and then serve small requests from memory; writes collect in the buffer until it fills.

```c
/* stdio_copy.c: copy one byte at a time, but through stdio's buffers. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <time.h>

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: %s SRC DST\n", argv[0]);
        return 2;
    }
    FILE *in = fopen(argv[1], "rb"), *out = fopen(argv[2], "wb");
    if (!in || !out) {
        perror("fopen");
        return 1;
    }
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    int c;
    while ((c = fgetc(in)) != EOF)       /* a function call per byte... */
        fputc(c, out);                   /* ...but a system call per 4 KiB */
    fclose(in);
    fclose(out);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    printf("fgetc/fputc one byte at a time: %.1f ms\n",
           (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6);
    return 0;
}
```

```text
$ ./stdio_copy data.bin out.bin
fgetc/fputc one byte at a time: 24.0 ms
```

This copies one byte per function call, yet it is 60 times faster than the 1-byte `read`/`write` version. Running it under `strace -c` showed why: it made only 979 `read` and 978 `write` system calls, one per 4 KiB block. The function calls are cheap; the system calls are what we avoided.

Buffering has a timing side. Standard output is **line-buffered** when connected to a terminal, so each newline flushes it, but **fully buffered** when redirected to a file or pipe. Standard error is unbuffered so error messages appear at once. Use `fflush` when output must appear immediately, as we did before `fork` in Chapter 10, and remember that buffered data is lost if the program crashes before flushing.

Finally, a successful `write` means the kernel has the data, not that it is on disk. The kernel keeps written data in its **page cache** and writes it out later. Programs that must survive a power failure, such as databases, call `fsync` to force data to stable storage, and write to a temporary file then `rename` it over the old one, because `rename` replaces a file atomically.

## 11.5 Redirection and pipes

Because descriptors are just numbers in a table, a process can rearrange them. **`dup2(old, new)`** makes descriptor `new` refer to the same open file as `old`. A shell runs `sort < in.txt > out.txt` by forking, opening the two files in the child, using `dup2` to put them at descriptors 0 and 1, and then calling `exec`. The program `sort` never knows; it just reads descriptor 0 and writes descriptor 1.

A **pipe** is a one-way channel inside the kernel with a read end and a write end, created by `pipe(fds)`. Combined with `fork` and `dup2`, it connects one program's output to another's input, the `|` of the shell. This program does by hand what a shell does for `producer | sort -n`:

```c
/* pipeline.c: run `sort -n` as a child and feed it through a pipe,
   the same plumbing a shell uses for `producer | sort -n`. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int fds[2];                          /* fds[0] = read end, fds[1] = write end */
    if (pipe(fds) < 0) {
        perror("pipe");
        return 1;
    }
    pid_t pid = fork();
    if (pid < 0) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {                      /* child: stdin comes from the pipe */
        dup2(fds[0], STDIN_FILENO);
        close(fds[0]);
        close(fds[1]);                   /* or sort would never see end of file */
        execlp("sort", "sort", "-n", (char *)NULL);
        perror("execlp");
        _exit(127);
    }
    close(fds[0]);                       /* parent only writes */
    const char *numbers[] = {"42\n", "7\n", "1000\n", "-3\n", "19\n"};
    for (size_t i = 0; i < sizeof numbers / sizeof numbers[0]; i++)
        if (write(fds[1], numbers[i], strlen(numbers[i])) < 0) perror("write");
    close(fds[1]);                       /* end of file for the child */
    int status;
    waitpid(pid, &status, 0);
    printf("sort exited with status %d\n", WEXITSTATUS(status));
    return 0;
}
```

```text
-3
7
19
42
1000
sort exited with status 0
```

The detail that trips people up is closing unused ends. `sort` reads until end of file, and a pipe only reports end of file when **every** copy of its write end is closed. If the child forgot to close its inherited copy of `fds[1]`, it would wait for itself forever. Pipes also have a fixed capacity (64 KiB by default on Linux); a writer blocks when the pipe is full until the reader catches up, which naturally keeps fast producers in step with slow consumers.

## 11.6 Other kinds of I/O in brief

- **Memory-mapped files.** `mmap` maps a file into the address space, so reading memory reads the file through the page cache (Chapter 10).
- **Non-blocking I/O and event loops.** With `O_NONBLOCK`, calls return at once with `EAGAIN` instead of waiting. `poll` and Linux's `epoll` let one thread wait on thousands of descriptors and handle whichever is ready; that is how high-performance servers and runtimes such as Node.js work.
- **Asynchronous I/O.** Linux's `io_uring` lets a program submit batches of I/O requests through shared memory rings and collect completions later, avoiding a system call per operation.

## 11.7 Summary

- Files, pipes, terminals and sockets are all used through file descriptors.
- `read` and `write` can transfer less than asked; loop, and handle `EINTR`.
- System calls are expensive, so buffer: 4 KiB or more per call.
- `stdio` buffers for you; flush when timing matters.
- `dup2` and `pipe` let programs be connected without knowing it.

## Exercises

1. Write `mycat`, which copies each file named on the command line to standard output, or standard input if none are given. Report errors with the file name and `strerror(errno)`.
2. Write a program that opens a file with `O_APPEND`, forks, and has parent and child each append 1,000 lines. Check that no lines are lost or interleaved mid-line. Then remove `O_APPEND` and use `lseek` to the end before each write, and explain the difference.
3. Write `tail -n N`: print the last N lines of a file, using `lseek` to read from the end in blocks.
4. Extend `pipeline.c` into a two-stage pipeline equivalent to `ls / | sort -r`, with two children and one pipe.
5. Measure `fprintf(stdout, ...)` of a million short lines to a terminal and to a file (`./prog > out.txt`). Explain the difference using buffering modes.
6. (Harder) Implement a safe "save file" function that writes to a temporary file in the same directory, calls `fsync`, and then `rename`s it over the target.
