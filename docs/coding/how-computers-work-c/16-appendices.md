# Appendices


## Appendix A. Glossary

| Term | Meaning |
| --- | --- |
| ABI (application binary interface) | Rules for calling functions and laying out data at the machine level, so separately compiled code can work together (Ch. 7) |
| Address space | The range of virtual addresses a process can use (Ch. 5, 10) |
| Alignment | Placing a value at an address that is a multiple of its size (Ch. 3) |
| ASLR | Address space layout randomization: loading regions at random addresses on each run (Ch. 5) |
| Atomic operation | An operation that completes as one indivisible step, even across cores (Ch. 12) |
| Big-endian / little-endian | Storing the most / least significant byte of a value at the lowest address (Ch. 1) |
| Branch prediction | Guessing the direction of a branch so the pipeline can keep working (Ch. 7) |
| BSS | The region holding globals that start at zero (Ch. 5) |
| Cache line | The 64-byte block in which data moves between memory and caches (Ch. 8) |
| Calling convention | Which registers carry arguments and results, and who saves what (Ch. 7) |
| Condition variable | A synchronization object that lets threads sleep until a condition may have changed (Ch. 12) |
| Context switch | The kernel saving one thread's state and restoring another's (Ch. 10) |
| Copy-on-write | Sharing pages after `fork` and copying a page only when one side writes to it (Ch. 10) |
| Data race | Unsynchronized concurrent access to the same memory where at least one access writes; undefined behaviour in C (Ch. 12) |
| Dangling pointer | A pointer to memory that has been freed or has gone out of scope (Ch. 4) |
| DNS | Domain Name System: maps names to IP addresses (Ch. 13) |
| Dynamic loader | The program that maps shared libraries and resolves references when a program starts (Ch. 9) |
| ELF | Executable and Linkable Format, the file format for Linux executables and object files (Ch. 9) |
| False sharing | Slow-down caused by threads writing different variables in the same cache line (Ch. 12, 14) |
| File descriptor | A small integer naming an open file, pipe or socket in a process (Ch. 11) |
| Heap | The region where `malloc` allocates memory that lives until `free` (Ch. 5) |
| IEEE 754 | The standard for floating-point formats and arithmetic (Ch. 1) |
| IPC (instructions per cycle) | Average number of instructions a core completes per clock cycle (Ch. 7) |
| ISA (instruction set architecture) | The instructions, registers and memory model a processor offers to software (Ch. 7) |
| Kernel mode / user mode | Privileged and unprivileged processor states (Ch. 10) |
| Linker | The tool that combines object files and libraries and fills in addresses (Ch. 9) |
| Memory leak | Allocated memory that is never freed and can no longer be reached (Ch. 5, 6) |
| MMU | Memory management unit: hardware that translates virtual addresses to physical ones (Ch. 10) |
| Mutex | A lock that lets only one thread at a time into a critical section (Ch. 12) |
| Network byte order | Big-endian order used for numbers in network protocols (Ch. 13) |
| Object file | Compiled machine code for one source file, not yet linked (Ch. 9) |
| Page / page table | The fixed-size unit of virtual memory (4 KiB by default on x86-64) and the structure mapping pages to physical memory (Ch. 10) |
| Page fault | A trap to the kernel when a program touches a page that is not currently mapped as needed (Ch. 10) |
| Pipe | A one-way kernel channel connecting the output of one process to the input of another (Ch. 11) |
| Pipelining | Overlapping the stages of several instructions in a processor (Ch. 7) |
| Preprocessor | The stage that handles `#include`, `#define` and conditional compilation (Ch. 9) |
| Process | A running program with its own address space and resources (Ch. 10) |
| Register | A small, very fast storage location inside the processor (Ch. 7) |
| Sanitizer | A compiler option that adds run-time checks for bugs, such as ASan, UBSan and TSan (Ch. 6, 12) |
| Shared library | A library loaded at run time and shared between programs (Ch. 9) |
| SIMD | Single instruction, multiple data: one instruction operating on several values (Ch. 7) |
| Socket | A file descriptor representing a network connection endpoint (Ch. 13) |
| Stack frame | The block of stack memory for one function call (Ch. 5, 7) |
| System call | A request from a program to the kernel (Ch. 10) |
| TCP / UDP | Reliable byte-stream and unreliable datagram transport protocols (Ch. 13) |
| Thread | An independent flow of execution sharing its process's memory (Ch. 12) |
| TLB | Translation lookaside buffer: a cache of recent address translations (Ch. 8, 10) |
| Two's complement | The standard encoding of signed integers (Ch. 1) |
| Undefined behaviour | A program action for which the C standard imposes no requirements (Ch. 6) |
| Virtual memory | Giving each process its own address space, translated to physical memory by hardware (Ch. 10) |

## Appendix B. Hints for selected exercises

- **1.5** The fraction field of a `float` has 23 bits plus the implied leading 1, so 24 significant bits. Try n = 2^24.
- **1.6** The `float` sum drifts far from 1,000,000 once the running total is large compared with 0.1; the `double` sum is close but not exact.
- **2.2** Either convert `one` to `int` before comparing, or check `neg < 0` first.
- **3.5** With fields in the order `char`, `double`, `short`, `int`, expect 24 bytes; ordered `double`, `int`, `short`, `char`, expect 16.
- **4.1** There is no sensible minimum of an empty array: return an error code, or document that `n` must be positive and check it with `assert`.
- **5.2** Each frame of a tiny recursive function takes a few dozen bytes, so expect hundreds of thousands of levels with an 8 MiB stack.
- **5.4** A factor of 1.5 needs more reallocations but can reuse freed memory better; count both and compare peak memory.
- **6.2** glibc usually aborts with "free(): double free detected"; ASan reports "attempting double-free" with both `free` call sites.
- **6.4** `return x != INT_MAX;` is correct for every `int`.
- **7.4** The seventh argument is passed on the stack, just above the return address.
- **8.2** With 4100 columns the column-major stride is no longer a power of two, so successive accesses spread across more cache sets.
- **9.3** The error is "multiple definition of `EPSILON`", reported by the linker.
- **10.2** When output goes to a file, `stdout` is fully buffered, so without `fflush` the first line is still in the buffer when `fork` copies it, and it is printed twice.
- **11.2** With `O_APPEND`, the seek to the end and the write happen as one atomic step in the kernel. With `lseek` then `write`, the other process can write in between and one line overwrites another.
- **12.1** On one core the threads only interleave when the scheduler preempts one in the middle of the read-modify-write, which is rarer than true parallel execution, so fewer updates are lost.
- **12.5** Give each thread its own partial sum and add them at the end; do not have all threads update one shared total.
- **13.3** Use `htonl` on the length before sending and `ntohl` after receiving, and loop on `recv` until all 4 length bytes and then all payload bytes have arrived.
- **14.2** Accumulating in `double` should give a result close to 1,037,475.5 at every optimization level, at a modest cost in speed.

## Appendix C. How the examples were tested

Every program listed below was compiled and run on 21 December 2026 on x86-64 Linux (Ubuntu 24.04, a virtual machine with 4 cores), with GCC 13.3.0, Valgrind 3.22.0 and strace. Output in the chapters was inserted by script from those runs. Timings and addresses are from single runs and will differ on your machine.

| Chapter | Program | Build flags beyond `-std=c17 -Wall -Wextra` | Extra checks |
| --- | --- | --- | --- |
| 1 | `bits.c` | `-O2` | |
| 2 | `hello.c`, `tour.c` | `-O2` | `tour.c` warning shown deliberately |
| 3 | `aggregates.c` | `-O2` | |
| 4 | `pointers.c` | `-O2` | |
| 5 | `layout.c`, `vec.c` | `-O2` | `vec.c` clean under Valgrind |
| 6 | `ub_opt.c`, `bugs.c` | `-O2`, `-O2 -fwrapv`; `-O1 -g -fsanitize=address`; `-O1 -g -fsanitize=undefined`; `-O0 -g` | Bugs are deliberate; caught by ASan, UBSan and Valgrind |
| 7 | `asm_demo.c`, `branch.c` | `-O1 -S`; `-O1 -fno-if-conversion -fno-if-conversion2`; `-O2` | Assembly inspected |
| 8 | `cache.c` | `-O2` | |
| 9 | `geometry.h`, `geometry.c`, `main.c`, `Makefile`, `steps.sh` | `-O2`, `-fPIC -shared` | Static and shared libraries built and linked |
| 10 | `processes.c`, `syscost.c` | `-O2` | `hello` traced with strace |
| 11 | `copy.c`, `stdio_copy.c`, `pipeline.c` | `-O2` | Copies verified with `cmp`; system calls counted with `strace -c` |
| 12 | `counter.c`, `queue.c` | `-O2 -pthread`; `-O1 -g -fsanitize=thread` | Race shown deliberately and caught by TSan |
| 13 | `echo.c` | `-O2 -pthread` | Run over loopback |
| 14 | `bench.h`, `optlevels.c`, `layout_perf.c`, `false_sharing.c` | `-O0` to `-O3 -ffast-math -march=native`; `-O2`; `-O2 -pthread` | Reference sum computed separately in double precision |

Two of the programs revealed a real bug while the book was being written: an unspecified order of evaluation of function arguments (Section 9.3). The `main.c` listing keeps the bug on purpose as a lesson; `optlevels.c` was fixed.

## Appendix D. References

**The C language**

1. Brian W. Kernighan and Dennis M. Ritchie. *The C Programming Language*, 2nd edition. Prentice Hall, 1988.
2. ISO/IEC 9899:2024, *Information technology — Programming languages — C* (C23). ISO, 2024. Working drafts are published by the committee, WG14, at [open-std.org](https://www.open-std.org/jtc1/sc22/wg14/).
3. Robert C. Seacord. *Effective C*, 2nd edition (covers C23). No Starch Press, 2024. [Publisher's page](https://nostarch.com/effective-c-2nd-edition).
4. Jens Gustedt. *Modern C*, 3rd edition (covers C23). Manning, 2025.
5. Dennis M. Ritchie. "The Development of the C Language." *History of Programming Languages II* (HOPL-II), ACM, 1993.

**Computer systems and architecture**

6. Randal E. Bryant and David R. O'Hallaron. *Computer Systems: A Programmer's Perspective*, 3rd edition. Pearson, 2015.
7. David A. Patterson and John L. Hennessy. *Computer Organization and Design: The Hardware/Software Interface, RISC-V Edition*, 2nd edition. Morgan Kaufmann, 2020.
8. John L. Hennessy and David A. Patterson. *Computer Architecture: A Quantitative Approach*, 6th edition. Morgan Kaufmann, 2017.
9. Ulrich Drepper. "What Every Programmer Should Know About Memory." Red Hat, 2007.
10. David Goldberg. "What Every Computer Scientist Should Know About Floating-Point Arithmetic." *ACM Computing Surveys* 23(1), 1991.
11. IEEE Std 754-2019, *IEEE Standard for Floating-Point Arithmetic*. IEEE, 2019.
12. Michael Matz, Jan Hubička, Andreas Jaeger and Mark Mitchell (editors). *System V Application Binary Interface, AMD64 Architecture Processor Supplement*. Maintained at [gitlab.com/x86-psABIs/x86-64-ABI](https://gitlab.com/x86-psABIs/x86-64-ABI).
13. Intel Corporation. *Intel 64 and IA-32 Architectures Software Developer's Manuals*.
14. Agner Fog. *Software Optimization Resources* (optimization manuals and instruction tables). [agner.org/optimize](https://www.agner.org/optimize/).
15. Paul Kocher et al. "Spectre Attacks: Exploiting Speculative Execution." *IEEE Symposium on Security and Privacy*, 2019.
16. Moritz Lipp et al. "Meltdown: Reading Kernel Memory from User Space." *USENIX Security Symposium*, 2018.

**Undefined behaviour, memory safety and tools**

17. John Regehr. "A Guide to Undefined Behavior in C and C++." *Embedded in Academia* blog, 2010.
18. Chris Lattner. "What Every C Programmer Should Know About Undefined Behavior." *LLVM Project Blog*, 2011.
19. Konstantin Serebryany, Derek Bruening, Alexander Potapenko and Dmitry Vyukov. "AddressSanitizer: A Fast Address Sanity Checker." *USENIX Annual Technical Conference*, 2012.
20. Nicholas Nethercote and Julian Seward. "Valgrind: A Framework for Heavyweight Dynamic Binary Instrumentation." *PLDI*, 2007.
21. Konstantin Serebryany and Timur Iskhodzhanov. "ThreadSanitizer: Data Race Detection in Practice." *Workshop on Binary Instrumentation and Applications*, 2009.
22. The Chromium Projects. "Memory safety." [chromium.org](https://www.chromium.org/Home/chromium-security/memory-safety/).
23. Catalin Cimpanu. "Microsoft: 70 percent of all security bugs are memory safety issues." *ZDNet*, February 2019 (reporting a Microsoft Security Response Center presentation).
24. CISA, NSA, FBI and international partners. *The Case for Memory Safe Roadmaps*. December 2023. [cisa.gov](https://www.cisa.gov/resources-tools/resources/case-memory-safe-roadmaps).

**Building programs**

25. John R. Levine. *Linkers and Loaders*. Morgan Kaufmann, 2000.
26. Ulrich Drepper. "How To Write Shared Libraries." 2011.
27. Free Software Foundation. *Using the GNU Compiler Collection* and release notes for GCC 12 and GCC 15. [gcc.gnu.org](https://gcc.gnu.org/onlinedocs/).

**Operating systems and I/O**

28. Remzi H. Arpaci-Dusseau and Andrea C. Arpaci-Dusseau. *Operating Systems: Three Easy Pieces*. Arpaci-Dusseau Books. Free online at [pages.cs.wisc.edu/~remzi/OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/).
29. Michael Kerrisk. *The Linux Programming Interface*. No Starch Press, 2010.
30. The Linux man-pages project. [man7.org/linux/man-pages](https://man7.org/linux/man-pages/).
31. IEEE Std 1003.1-2024 (POSIX.1-2024), *The Open Group Base Specifications Issue 8*. IEEE and The Open Group, 2024.

**Concurrency**

32. Maurice Herlihy, Nir Shavit, Victor Luchangco and Michael Spear. *The Art of Multiprocessor Programming*, 2nd edition. Morgan Kaufmann, 2020.
33. Hans-J. Boehm. "Threads Cannot Be Implemented as a Library." *PLDI*, 2005.
34. Leslie Lamport. "How to Make a Multiprocessor Computer That Correctly Executes Multiprocess Programs." *IEEE Transactions on Computers* C-28(9), 1979.

**Networking**

35. W. Richard Stevens, Bill Fenner and Andrew M. Rudoff. *UNIX Network Programming, Volume 1: The Sockets Networking API*, 3rd edition. Addison-Wesley, 2003.
36. Brian "Beej" Hall. *Beej's Guide to Network Programming*. [beej.us/guide/bgnet](https://beej.us/guide/bgnet/).
37. RFC 791, *Internet Protocol* (1981); RFC 8200, *Internet Protocol, Version 6 (IPv6) Specification* (2017); RFC 768, *User Datagram Protocol* (1980); RFC 9293, *Transmission Control Protocol* (2022); RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3* (2018); RFC 9000, *QUIC: A UDP-Based Multiplexed and Secure Transport* (2021). All at [rfc-editor.org](https://www.rfc-editor.org/).

**Performance**

38. Brendan Gregg. *Systems Performance: Enterprise and the Cloud*, 2nd edition. Addison-Wesley, 2020.
39. Todd Mytkowicz, Amer Diwan, Matthias Hauswirth and Peter F. Sweeney. "Producing Wrong Data Without Doing Anything Obviously Wrong!" *ASPLOS*, 2009.
40. Donald E. Knuth. "Structured Programming with go to Statements." *ACM Computing Surveys* 6(4), 1974.
