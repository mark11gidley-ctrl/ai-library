# Chapter 2. A First Tour of C


C was created by Dennis Ritchie at Bell Labs in the early 1970s to write the Unix operating system. Fifty years later it still runs operating system kernels, databases, language runtimes and embedded devices, and nearly every other language can call C code. The reason is simple: C maps closely onto what the hardware does, so you can see the cost of everything you write.

This chapter gets you writing and building C programs. It assumes you can program in some other language and focuses on what is different about C.

## 2.1 From source file to program

C is **compiled**. A compiler translates your source file into machine code for your processor and writes an executable file, which you then run directly. There is no interpreter at run time.

```c
/* hello.c: the smallest useful C program. */
#include <stdio.h>

int main(void) {
    printf("Hello, machine!\n");
    return 0;
}
```

Build and run it:

```bash
gcc -std=c17 -Wall -Wextra -O2 -o hello hello.c
./hello
```

```text
Hello, machine!
```

The flags are worth learning now:

| Flag | Meaning |
| --- | --- |
| `-std=c17` | Use the C17 standard. GCC 15 and later default to C23 with GNU extensions. |
| `-Wall -Wextra` | Turn on most useful warnings. Treat every warning as a bug until proven otherwise. |
| `-O2` | Optimize. Use `-O0 -g` while debugging so the debugger can follow your code. |
| `-o hello` | Name the output file. |

The line `#include <stdio.h>` asks the **preprocessor** to paste in the declarations of the standard input/output functions, including `printf`. Execution starts at `main`. Its return value becomes the program's **exit status**: 0 means success, and you can see it in the shell with `echo $?`. Chapter 9 follows this process step by step.

## 2.2 Types and variables

C is statically typed: every variable has a type fixed at compile time, and the type decides how many bytes it uses and how its bits are read.

| Type | Typical size on 64-bit Linux | Use |
| --- | --- | --- |
| `char` | 1 byte | Characters, raw bytes |
| `short` | 2 bytes | Rarely needed |
| `int` | 4 bytes | Default whole-number type |
| `long` | 8 bytes (4 on Windows) | Larger whole numbers |
| `long long` | 8 bytes | At least 64 bits everywhere |
| `float` / `double` | 4 / 8 bytes | Floating point; prefer `double` |
| `_Bool` (`bool` with `<stdbool.h>`) | 1 byte | True or false |
| `size_t` | 8 bytes | Sizes and indexes; unsigned |

The standard only fixes minimum ranges, so sizes vary by platform. When the exact width matters, as in file formats or network protocols, use the fixed-width types from `<stdint.h>`: `int8_t`, `uint16_t`, `int32_t`, `uint64_t` and friends.

A local variable that you do not initialize holds whatever bits were left in that memory. Reading it is a bug. Always initialize variables when you declare them.

## 2.3 Operators and expressions

C has the usual arithmetic, comparison and logical operators, plus a few that expose the machine:

- Bitwise operators `&`, `|`, `^`, `~` work on individual bits; shifts `<<` and `>>` move bits left or right.
- `++` and `--` increment and decrement.
- Compound assignment such as `+=` and `<<=`.
- The ternary operator `cond ? a : b`.
- `sizeof`, which gives the size in bytes of a type or object at compile time.

Two rules cause most surprises:

1. **Integer division truncates toward zero.** `7 / 2` is 3 and `-7 / 2` is −3. If either operand is floating point, the division is floating point.
2. **The usual arithmetic conversions.** When an operator mixes types, C converts both operands to a common type first. Small types such as `char` are promoted to `int`. If a signed and an unsigned operand of the same width meet, the signed one is converted to unsigned. That turns −1 into 4,294,967,295.

## 2.4 Control flow and functions

Control flow looks familiar if you know Java, JavaScript or C#: `if`/`else`, `while`, `do`/`while`, `for`, `switch`, `break`, `continue` and `return`. There are no exceptions; functions report errors through return values, as later chapters show.

A function must be declared before it is called. Arguments are always passed **by value**: the function receives copies. To let a function change the caller's variable, you pass its address, which is the subject of Chapter 4.

Marking a helper function `static` makes it private to its source file, which keeps names from clashing when programs grow (Chapter 9 explains why).

## 2.5 Worked example: a short tour

This program uses functions, loops, integer division and one classic trap.

```c
/* tour.c: functions, loops, integer division and a classic trap. */
#include <stdbool.h>
#include <stdio.h>

static unsigned gcd(unsigned a, unsigned b) {
    while (b != 0) {          /* Euclid: gcd(a, b) = gcd(b, a mod b) */
        unsigned t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static bool is_prime(unsigned n) {
    if (n < 2) return false;
    for (unsigned d = 2; d * d <= n; d++)
        if (n % d == 0) return false;
    return true;
}

int main(void) {
    printf("gcd(84, 36) = %u\n", gcd(84, 36));

    printf("primes below 30:");
    for (unsigned n = 0; n < 30; n++)
        if (is_prime(n)) printf(" %u", n);
    printf("\n");

    printf("7 / 2 = %d, -7 / 2 = %d, -7 %% 2 = %d, 7 / 2.0 = %g\n",
           7 / 2, -7 / 2, -7 % 2, 7 / 2.0);

    int neg = -1;
    unsigned one = 1;
    if (neg < one)            /* -1 is converted to unsigned before comparing */
        printf("-1 < 1u\n");
    else
        printf("-1 < 1u is false, because -1 became %u\n", (unsigned)neg);

    char c = 'A';
    printf("'A' + 1 = %d, which prints as '%c'\n", c + 1, c + 1);
    return 0;
}
```

Compiling with `-Wall -Wextra` gives a warning:

```text
tour.c: In function 'main':
tour.c:34:13: warning: comparison of integer expressions of different signedness: 'int' and 'unsigned int' [-Wsign-compare]
   34 |     if (neg < one)            /* -1 is converted to unsigned before comparing */
      |             ^
```

The program still builds, and the run shows why the warning matters:

```text
gcd(84, 36) = 12
primes below 30: 2 3 5 7 11 13 17 19 23 29
7 / 2 = 3, -7 / 2 = -3, -7 % 2 = -1, 7 / 2.0 = 3.5
-1 < 1u is false, because -1 became 4294967295
'A' + 1 = 66, which prints as 'B'
```

Euclid's algorithm and the prime test behave as expected. The division line confirms truncation toward zero and shows that `%` takes the sign of the left operand. The comparison line is the trap: because `one` is unsigned, `neg` is converted to unsigned before comparing, and −1 becomes the largest 32-bit unsigned value. This exact bug appears in real code when a signed length is compared with the `size_t` result of `strlen`. The compiler warned us; the fix is to keep both sides the same signedness.

## 2.6 Input, output and errors

`printf` formats output using conversion specifiers: `%d` for `int`, `%u` for `unsigned`, `%ld` for `long`, `%zu` for `size_t`, `%g` or `%f` for `double`, `%c` for a character, `%s` for a string, `%p` for a pointer and `%x` for hex. A mismatch between specifier and argument is undefined behaviour, and `-Wall` catches most of them.

For input, read whole lines with `fgets` and then parse them with `strtol` or `sscanf`. Avoid `gets`, which was removed from the language because it cannot be used safely, and be careful with bare `scanf("%s")`, which has the same flaw.

Library functions report failure through their return value, often setting the global `errno` to say why. `perror("open")` prints a readable message for the current `errno`. Checking return values is a habit you build from the first day.

## 2.7 Summary

- C is compiled straight to machine code; build with warnings on.
- Sizes of the basic types vary by platform; use `<stdint.h>` when width matters.
- Integer division truncates; mixed signed and unsigned arithmetic converts to unsigned.
- Arguments are passed by value; errors come back as return values.

## Exercises

1. Write a program that prints a Celsius-to-Fahrenheit table from −20 to 100 in steps of 10, using `double` arithmetic.
2. Change `tour.c` so that the signed and unsigned comparison is correct, in two different ways.
3. Write `int count_bits(unsigned x)` that returns the number of 1 bits, using `&` and `>>`. Then look up GCC's `__builtin_popcount` and compare.
4. Write a program that reads numbers one per line with `fgets` and `strtol`, rejects bad input with a clear message, and prints their sum.
5. Use `switch` to write a tiny calculator that reads `3 + 4` style lines and prints the result. Handle division by zero.
6. Compile `tour.c` with `-O0` and `-O2` and compare the file sizes of the executables with `ls -l`. Why might they differ?
