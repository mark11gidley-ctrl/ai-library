# Chapter 7. How a CPU Runs Code


A processor does one simple thing billions of times a second: it fetches an instruction from memory, works out what it means, does it, and moves on to the next. Everything a computer does, from a spreadsheet to a neural network, is built from these tiny steps. This chapter shows what those instructions look like, how C maps onto them, and the tricks modern processors use to run them far faster than the simple model suggests.

## 7.1 The instruction set

An **instruction set architecture** (ISA) is the contract between software and hardware: the list of instructions a processor understands, the registers it has, and how it addresses memory. Code compiled for one ISA will not run on another without translation.

Two ISAs dominate today. **x86-64** (also called AMD64) runs most desktops, laptops and servers, from Intel and AMD. **ARM64** (AArch64) runs nearly all phones, Apple's Mac processors and a growing share of servers. **RISC-V**, an open ISA anyone can implement without a licence, is spreading in embedded devices and research. x86-64 is a CISC design ("complex instruction set") with variable-length instructions that can work directly on memory; ARM64 and RISC-V are RISC designs with fixed-length instructions and a load/store discipline. Inside, modern x86 processors translate their instructions into simpler RISC-like operations, so the difference matters less than it once did.

This chapter uses x86-64, the platform our examples were tested on, but the ideas carry over directly.

## 7.2 Registers

Registers are a handful of tiny, very fast storage locations inside the processor. Arithmetic happens on registers; memory is only reached through loads and stores (or, on x86, memory operands). x86-64 has 16 general-purpose 64-bit registers:

| Register | Conventional role in the System V ABI |
| --- | --- |
| `%rax` | Return value |
| `%rdi`, `%rsi`, `%rdx`, `%rcx`, `%r8`, `%r9` | First six integer or pointer arguments, in order |
| `%rsp` | Stack pointer: top of the current stack frame |
| `%rbp` | Frame pointer (optional) |
| `%rbx`, `%r12`–`%r15` | Callee-saved: a function must restore them before returning |
| `%r10`, `%r11` | Scratch |

Each also has 32-bit, 16-bit and 8-bit names for its low bits: `%eax`, `%ax` and `%al` are parts of `%rax`. Writing a 32-bit register clears the upper half, which is why compilers happily use `movl $0, %edx` to zero a 64-bit register. Special registers include `%rip`, the instruction pointer, which holds the address of the next instruction, and the flags register, which records results of comparisons. There are also 16 or 32 vector registers (`%xmm`, `%ymm`, `%zmm`) used for floating point and SIMD.

## 7.3 Reading assembly

Ask the compiler for assembly with `-S`. The flags below strip some bookkeeping that would clutter the listing:

```bash
gcc -O1 -fno-asynchronous-unwind-tables -fcf-protection=none -S asm_demo.c
```

```c
/* asm_demo.c: small functions to read as assembly. */
long add(long a, long b) {
    return a + b;
}

long sum_array(const long *a, long n) {
    long total = 0;
    for (long i = 0; i < n; i++)
        total += a[i];
    return total;
}

long max_of(long a, long b) {
    return a > b ? a : b;
}
```

The listing below drops assembler directives (lines such as `.globl` and `.type`) for readability:

```text
add:
	leaq	(%rdi,%rsi), %rax
	ret
sum_array:
	testq	%rsi, %rsi
	jle	.L5
	movq	%rdi, %rax
	leaq	(%rdi,%rsi,8), %rcx
	movl	$0, %edx
.L4:
	addq	(%rax), %rdx
	addq	$8, %rax
	cmpq	%rcx, %rax
	jne	.L4
.L2:
	movq	%rdx, %rax
	ret
.L5:
	movl	$0, %edx
	jmp	.L2
max_of:
	cmpq	%rdi, %rsi
	movq	%rdi, %rax
	cmovge	%rsi, %rax
	ret
```

GCC uses **AT&T syntax** by default: the source comes first and the destination last, registers start with `%`, constants with `$`, and a suffix gives the operand size (`q` for 64-bit quad word, `l` for 32-bit long). Intel's documentation uses the opposite order; `objdump -M intel` or `gcc -masm=intel` switches.

Read each function in turn:

- **`add`** is a single instruction. The arguments arrive in `%rdi` and `%rsi`, and `leaq (%rdi,%rsi), %rax` computes their sum into the return register. `lea` ("load effective address") is the address-calculation unit pressed into service for arithmetic, a favourite compiler trick.
- **`sum_array`** first tests whether `n <= 0` and skips the loop if so. It then turns the index loop into a pointer loop: `%rax` walks through the array, `%rcx` holds the end address `a + n*8`, and each iteration adds `(%rax)`, the long at that address, to the running total in `%rdx`, advances 8 bytes, and loops while the pointer has not reached the end. That is exactly the pointer-walking style of Chapter 4, chosen by the compiler.
- **`max_of`** has no branch at all. `cmpq` sets the flags, and `cmovge` ("conditional move if greater or equal") picks the right value. Section 7.6 explains why compilers like this.

## 7.4 Function calls and the stack

A call is two instructions working with the stack from Chapter 5. `call f` pushes the return address (the address of the instruction after the call) and jumps to `f`. At the end, `ret` pops that address and jumps back to it. In between, the function may push callee-saved registers it intends to use and subtract from `%rsp` to make room for local variables. These rules about which registers carry arguments, who saves what and how the stack is aligned form the **calling convention**, part of the System V AMD64 **application binary interface** (ABI) used by Linux, macOS and the BSDs. Windows uses a different convention.

The ABI is what lets code from different compilers and languages call each other. When Python calls into NumPy's C code, or Rust calls a C library, both sides agree on these rules.

## 7.5 Pipelines and superscalar execution

The simple fetch–decode–execute model would finish one instruction at a time. Real processors overlap them, like an assembly line. While one instruction executes, the next is being decoded and the one after that fetched. This is **pipelining**.

Modern cores go much further:

- **Superscalar** cores issue several instructions per clock cycle to multiple execution units. Recent x86 and ARM cores can sustain four to eight or more simple instructions per cycle.
- **Out-of-order execution** lets a core run later instructions while an earlier one waits for data from memory, as long as they do not depend on it. Results are still committed in program order so the program cannot tell.
- **Register renaming** maps the 16 architectural registers onto hundreds of physical ones, removing false dependencies between instructions that happen to reuse a register name.

The useful measure of a core's speed is therefore not just its clock frequency but **instructions per cycle** (IPC). Code with long chains of dependent operations, or that waits on memory, gets low IPC however fast the clock. Chapter 8 shows that memory waits dominate in much real code.

## 7.6 Branch prediction

Pipelines create a problem at branches: the processor must fetch instructions after an `if` before it knows which way the `if` will go. Rather than wait, it **predicts**, using tables of past behaviour, and executes speculatively along the guessed path. A correct guess costs nothing. A wrong guess means discarding all that work and restarting, which costs around 15 to 20 cycles on modern cores.

Predictors are excellent at patterns, so a branch that goes the same way most of the time, or follows a regular rhythm, is nearly free. A branch that depends on random data is a coin toss, mispredicted half the time. This experiment sums the bytes of value 128 or more in an array, first in random order and then sorted:

```c
/* branch.c: the same loop over the same numbers, unsorted and sorted.
   Build: gcc -O1 -fno-if-conversion -fno-if-conversion2 -o branch branch.c
   (those flags keep the compiler from removing the branch). */
#define _POSIX_C_SOURCE 200809L   /* for clock_gettime under -std=c17 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N (1 << 24)

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

static long sum_big(const unsigned char *v, long n) {
    long total = 0;
    for (long i = 0; i < n; i++)
        if (v[i] >= 128)          /* taken about half the time */
            total += v[i];
    return total;
}

static int cmp_uchar(const void *a, const void *b) {
    return *(const unsigned char *)a - *(const unsigned char *)b;
}

int main(void) {
    unsigned char *v = malloc(N);
    if (!v) return 1;
    srand(1);
    for (long i = 0; i < N; i++) v[i] = (unsigned char)(rand() & 0xFF);

    double t0 = now();
    long s1 = sum_big(v, N);
    double t1 = now();
    qsort(v, N, 1, cmp_uchar);
    double t2 = now();
    long s2 = sum_big(v, N);
    double t3 = now();

    printf("random order: sum=%ld  %.1f ms  (%.2f ns per element)\n",
           s1, (t1 - t0) * 1e3, (t1 - t0) * 1e9 / N);
    printf("sorted order: sum=%ld  %.1f ms  (%.2f ns per element)\n",
           s2, (t3 - t2) * 1e3, (t3 - t2) * 1e9 / N);
    free(v);
    return 0;
}
```

```text
$ gcc -O1 -fno-if-conversion -fno-if-conversion2 -o branch branch.c && ./branch
random order: sum=1606854552  68.8 ms  (4.10 ns per element)
sorted order: sum=1606854552  9.6 ms  (0.57 ns per element)
$ gcc -O2 -o branch_O2 branch.c && ./branch_O2
random order: sum=1606854552  10.4 ms  (0.62 ns per element)
sorted order: sum=1606854552  13.4 ms  (0.80 ns per element)
```

The work is identical, but with the branch kept, random data is about seven times slower than sorted data: about half the branches mispredict. At `-O2` GCC removes the branch altogether, using conditional moves and vector instructions, and both orders run fast. That is why `max_of` used `cmov`: when the compiler cannot predict a branch well, it prefers to compute both outcomes and select one.

Speculative execution has a security side. The 2018 **Spectre** and **Meltdown** attacks showed that work done on a mispredicted path, though discarded, can leave traces in the caches that an attacker can measure. Processors, operating systems and browsers have since added mitigations, some with measurable performance costs.

## 7.7 SIMD

**Single instruction, multiple data** (SIMD) instructions operate on several values at once. An AVX2 instruction on x86 works on 256 bits, eight 32-bit floats, in one go; AVX-512 doubles that, and ARM has NEON and SVE. Compilers **auto-vectorize** simple loops at `-O2` and above (GCC enabled basic vectorization at `-O2` from version 12), which is part of why the optimized branch example was so fast. For heavy numeric work such as matrix multiplication, SIMD and its larger cousins, GPU cores and tensor units, are where almost all the speed comes from. The *AI Hardware and On-Device AI* book picks up from here.

## 7.8 Summary

- An ISA defines the instructions and registers; x86-64 and ARM64 dominate.
- Compilers turn C into register operations, loads, stores, compares and jumps.
- The calling convention fixes which registers carry arguments and results.
- Pipelining, superscalar issue and out-of-order execution run many instructions at once.
- Mispredicted branches cost 15 to 20 cycles; unpredictable branches hurt.
- SIMD processes several values per instruction.

## Exercises

1. Compile `asm_demo.c` with `-O0` and compare the output with the `-O1` listing. What does the unoptimized code do with the stack?
2. Write a function that returns the `n`th Fibonacci number with a loop. Predict its assembly before compiling it with `-O2 -S`, then compare.
3. Use `objdump -d` on the `tour` program from Chapter 2 and find the call to `printf`. Which registers hold its arguments just before the call?
4. Write a function with seven `long` parameters. Where does the seventh argument go? Check with `-S`.
5. Rewrite the loop body in `branch.c` without an `if`, using arithmetic on the comparison result, and measure it on random data at `-O1`.
6. (Harder) Compile `sum_array` for ARM64 with Compiler Explorer (godbolt.org) and compare the instructions with the x86-64 version line by line.
