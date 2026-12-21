# How Computers Work: A Practical Guide Through C

*Book 5 of the general programming set. As of 21 December 2026.*

## Preface

Every program you write, in any language, ends up as bits in memory, instructions on a processor, and requests to an operating system. This book shows you that machinery directly, using C, the language that sits closest to it while still being readable.

### Who this book is for

This book is for programmers who can already write small programs in some language and want to know what happens underneath. If you have worked through the companion book *Programming Fundamentals with Python*, you are ready. No prior C is assumed: Chapters 2 to 4 teach the language as we go.

It is also for AI practitioners who keep meeting systems ideas in the other books of this library. Caches, memory bandwidth, threads and system calls decide how fast a model trains or serves, and they are much easier to reason about once you have touched them yourself.

### What you will learn

The chapters follow a path from the smallest unit of data up to programs that talk across a network.

| Part | Chapters | Question it answers |
| --- | --- | --- |
| Data | 1 | How are numbers and text stored as bits? |
| The C language | 2 to 4 | How do I write, build and reason about C programs? |
| Memory | 5 to 6 | Where does data live, and how do programs break it? |
| The processor | 7 to 8 | What does the CPU actually execute, and why does memory speed matter so much? |
| Building programs | 9 | How does source code become a running process? |
| The operating system | 10 to 12 | How do processes, files and threads work? |
| The outside world | 13 | How do programs talk over a network? |
| Speed | 14 | How do I measure and improve performance? |

### How to use this book

Read the chapters in order the first time; each one leans on the ones before. Type the examples in rather than copying them, change them, and break them on purpose. Each chapter ends with exercises graded from straightforward to open-ended, and Appendix B gives hints for selected ones.

You need a Unix-like system with a C compiler. Linux is the reference platform. macOS works for nearly everything except a few Linux-specific tools in Chapters 6, 9 and 10. On Windows, use the Windows Subsystem for Linux (WSL). Install GCC or Clang, Make, GDB and Valgrind through your package manager, for example `sudo apt install build-essential gdb valgrind strace` on Debian or Ubuntu.

### How the examples were tested

Every C program in this book was compiled and run before publication, on x86-64 Linux (Ubuntu 24.04) with GCC 13.3 and, where noted, Clang 18.1. Unless a listing says otherwise, programs were built with:

```bash
gcc -std=c17 -Wall -Wextra -O2 -o prog prog.c
```

The output shown under each listing is the real output of that run, pasted in by script rather than retyped. Where output depends on the machine, such as memory addresses or timings, the text says so; your numbers will differ but the pattern should hold. Appendix C lists every program and how it was checked.

### Companion books

This book is one of five general programming books in this library. To keep overlap small it points to the others rather than repeating them:

- *Programming Fundamentals with Python* covers variables, control flow, functions and problem solving from scratch.
- *Data Structures and Algorithms* covers lists, trees, hash tables, graphs and complexity analysis in depth. Here we only build the data structures needed to explain memory.
- *Clean Code and Software Design* covers naming, testing, modules and design. We follow its advice in our listings but do not teach it.
- *Git, the Command Line and Developer Tools* covers the shell, Git, editors and debuggers. Chapter 6 uses a debugger and sanitizers; that book covers the wider toolset.

For the hardware that runs modern AI, see *AI Hardware and On-Device AI* in the AI section of this library, which builds on Chapters 7, 8 and 14.

## Chapter 1. Bits, Bytes and Numbers

A computer stores everything as bits, and the meaning of a bit pattern comes entirely from how a program chooses to read it. The same 32 bits can be a whole number, a fraction, four letters or a machine instruction. This chapter shows the standard encodings so that the rest of the book has solid ground to stand on.

### 1.1 Bits and bytes

A **bit** is a single 0 or 1. Hardware stores bits as voltages, charges or magnetic states, but software only ever sees the two values. Eight bits make a **byte**, the smallest unit of memory that has its own address on every mainstream machine.

With n bits you can make 2^n different patterns. One byte gives 256 patterns, 16 bits give 65,536, 32 bits about 4.3 billion and 64 bits about 1.8 × 10^19. Everything that follows is a choice about which value each pattern stands for.

### 1.2 Binary and hexadecimal

Binary is base 2. The pattern `1101` means 1×8 + 1×4 + 0×2 + 1×1 = 13. To convert a decimal number to binary, repeatedly divide by 2 and read the remainders from last to first: 13 → 6 r1 → 3 r0 → 1 r1 → 0 r1, giving `1101`.

Long binary strings are hard to read, so programmers use **hexadecimal** (base 16). Each hex digit stands for exactly four bits, with digits `0`–`9` then `A`–`F` for 10 to 15. A byte is always two hex digits. In C a hex literal starts with `0x`:

| Decimal | Binary | Hex |
| --- | --- | --- |
| 9 | 1001 | 0x9 |
| 10 | 1010 | 0xA |
| 15 | 1111 | 0xF |
| 200 | 1100 1000 | 0xC8 |
| 1000 | 0000 0011 1110 1000 | 0x03E8 |

Converting between binary and hex is mechanical: group bits in fours from the right and translate each group.

### 1.3 Unsigned integers

An **unsigned** integer of n bits reads the pattern as a plain binary number, so it covers 0 to 2^n − 1. An 8-bit unsigned value runs from 0 to 255.

When an unsigned result does not fit, C keeps only the low n bits. Mathematically, unsigned arithmetic is done **modulo 2^n**. In 8 bits, 250 + 10 = 260, and 260 mod 256 = 4. This wraparound is defined behaviour in C and is used deliberately in hashing and checksums. It is also a classic source of bugs, for example when a loop counter counts down past zero.

### 1.4 Signed integers and two's complement

Every mainstream processor stores signed integers in **two's complement**, and the C23 standard finally requires it. In n-bit two's complement, the top bit has weight −2^(n−1) instead of +2^(n−1). For 8 bits:

- `00000101` = 5
- `11111011` = −128 + 64 + 32 + 16 + 8 + 2 + 1 = −5
- `11111111` = −1
- `10000000` = −128, the most negative value

The range is −2^(n−1) to 2^(n−1) − 1, which is −128 to 127 for 8 bits. There is one more negative number than positive, which is why `abs(INT_MIN)` cannot be represented.

To negate a number, flip every bit and add 1. For 5: `00000101` → `11111010` → `11111011`. The beauty of the scheme is that addition hardware does not need to know whether numbers are signed: the same adder circuit gives correct bit patterns for both readings.

There is one sharp difference from unsigned types. In C, **signed overflow is undefined behaviour**. If `int` arithmetic exceeds `INT_MAX`, the standard says nothing about what happens, and optimizing compilers assume it never does. Chapter 6 shows the consequences.

### 1.5 Byte order

A 32-bit integer occupies four bytes, and machines disagree about which byte goes first. A **little-endian** machine (x86-64, and ARM as normally configured) stores the least significant byte at the lowest address. A **big-endian** machine stores the most significant byte first. Network protocols use big-endian, which is why Chapter 13 needs conversion functions such as `htons`.

Byte order only matters when you look at the individual bytes of a multi-byte value: when you write binary files, send data over a network, or reinterpret memory.

### 1.6 Characters and text

Text is stored as numbers too. **ASCII** assigns 0 to 127 to English letters, digits, punctuation and control codes: `'A'` is 65, `'a'` is 97, `'0'` is 48 and newline is 10. In C, a `char` is just a small integer, so `'A' + 1` is 66.

Modern text uses **Unicode**, which assigns a number (a code point) to over 150,000 characters. Its most common encoding, **UTF-8**, stores ASCII characters as one byte and other characters as two to four bytes. UTF-8 is backward-compatible with ASCII, which is a large part of why it won. A C string is a sequence of bytes, so a UTF-8 string with an accented letter has more bytes than characters, and `strlen` counts bytes.

### 1.7 Floating-point numbers

Fractions and very large or small numbers use **floating point**, standardized by IEEE 754. A 64-bit `double` has three fields:

- 1 sign bit
- 11 exponent bits, stored with a bias of 1023
- 52 fraction bits, with an implied leading 1 for normal numbers

The value is (−1)^sign × 1.fraction × 2^(exponent − 1023). A 32-bit `float` has the same layout with 8 exponent bits (bias 127) and 23 fraction bits.

Like scientific notation, this keeps about 15 to 16 significant decimal digits for a `double` and about 7 for a `float`, across an enormous range. It cannot store most decimal fractions exactly. The value 0.1 in binary is 0.000110011001100… repeating forever, so the stored value is the closest `double`, which is slightly more than 0.1. Small errors like this are why `0.1 + 0.2 == 0.3` is false.

The format also has special values: positive and negative zero, positive and negative infinity (from overflow or division by zero), and NaN ("not a number", from operations such as 0/0). NaN is not equal to anything, including itself.

Two rules keep floating-point code honest. Compare with a tolerance, not `==`, when values come from arithmetic. And remember that the gap between neighbouring values grows with magnitude: above 2^24 a `float` can no longer represent every integer.

Machine learning uses even smaller formats such as 16-bit `bfloat16` and 8-bit and 4-bit floats. The *AI Hardware and On-Device AI* book covers them; the principles are the same as here.

### 1.8 Worked example: looking at the bits

This program prints the sizes of the basic types, shows two's complement and wraparound, checks the machine's byte order, and takes apart some `double` values. It uses `memcpy` to copy raw bytes from one type to another, which is the safe, standard way to reinterpret bits in C.

```c
/* bits.c: look at how integers and floating-point numbers are stored. */
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static void print_bits(const char *label, uint64_t v, int width) {
    printf("%-10s ", label);
    for (int i = width - 1; i >= 0; i--) {
        putchar(((v >> i) & 1) ? '1' : '0');
        if (i % 8 == 0 && i != 0) putchar(' ');
    }
    putchar('\n');
}

static void describe_double(double d) {
    uint64_t bits;
    memcpy(&bits, &d, sizeof bits);           /* copy the raw bytes */
    unsigned sign = (unsigned)(bits >> 63);
    unsigned exponent = (unsigned)((bits >> 52) & 0x7FF);
    uint64_t fraction = bits & ((UINT64_C(1) << 52) - 1);
    printf("%-6g = 0x%016llX  sign=%u exponent=%u (2^%d) fraction=0x%013llX\n",
           d, (unsigned long long)bits, sign, exponent, (int)exponent - 1023,
           (unsigned long long)fraction);
}

int main(void) {
    printf("char=%zu short=%zu int=%zu long=%zu long long=%zu pointer=%zu\n",
           sizeof(char), sizeof(short), sizeof(int), sizeof(long),
           sizeof(long long), sizeof(void *));
    printf("INT_MAX=%d INT_MIN=%d UINT_MAX=%u\n\n", INT_MAX, INT_MIN, UINT_MAX);

    print_bits("5", (uint8_t)5, 8);
    print_bits("-5", (uint8_t)(int8_t)-5, 8);
    print_bits("-1", (uint8_t)(int8_t)-1, 8);
    print_bits("-128", (uint8_t)(int8_t)INT8_MIN, 8);
    print_bits("1000", (uint16_t)1000, 16);

    uint8_t u = 250;
    u += 10;                         /* unsigned arithmetic wraps modulo 256 */
    printf("\n250 + 10 stored in a uint8_t = %u\n", u);

    uint32_t x = 0x0A0B0C0D;
    unsigned char bytes[4];
    memcpy(bytes, &x, sizeof x);
    printf("0x0A0B0C0D in memory: %02X %02X %02X %02X (%s-endian)\n\n",
           bytes[0], bytes[1], bytes[2], bytes[3],
           bytes[0] == 0x0D ? "little" : "big");

    describe_double(1.0);
    describe_double(-2.5);
    describe_double(0.1);
    printf("0.1 + 0.2 == 0.3 ? %s\n", (0.1 + 0.2 == 0.3) ? "yes" : "no");
    printf("0.1 + 0.2 = %.17g\n", 0.1 + 0.2);
    float f = 16777216.0f;           /* 2^24 */
    printf("16777216.0f + 1.0f = %.1f\n", (double)(f + 1.0f));
    return 0;
}
```

Output on x86-64 Linux:

```text
char=1 short=2 int=4 long=8 long long=8 pointer=8
INT_MAX=2147483647 INT_MIN=-2147483648 UINT_MAX=4294967295

5          00000101
-5         11111011
-1         11111111
-128       10000000
1000       00000011 11101000

250 + 10 stored in a uint8_t = 4
0x0A0B0C0D in memory: 0D 0C 0B 0A (little-endian)

1      = 0x3FF0000000000000  sign=0 exponent=1023 (2^0) fraction=0x0000000000000
-2.5   = 0xC004000000000000  sign=1 exponent=1024 (2^1) fraction=0x4000000000000
0.1    = 0x3FB999999999999A  sign=0 exponent=1019 (2^-4) fraction=0x999999999999A
0.1 + 0.2 == 0.3 ? no
0.1 + 0.2 = 0.30000000000000004
16777216.0f + 1.0f = 16777216.0
```

Read the output against the sections above. On this platform `int` is 4 bytes and `long` and pointers are 8, the common "LP64" model of 64-bit Unix systems (64-bit Windows keeps `long` at 4 bytes). The bytes of `0x0A0B0C0D` come out lowest first, confirming a little-endian machine. The fraction of 0.1 is the repeating hex pattern `999…`, rounded up to `A` in the last digit, which is exactly why 0.1 is stored as slightly more than 0.1. And adding 1 to 2^24 in a `float` changes nothing, because 2^24 + 1 needs 25 significant bits.

### 1.9 Summary

- Bits have no meaning until a program chooses an encoding.
- Unsigned n-bit integers cover 0 to 2^n − 1 and wrap modulo 2^n.
- Signed integers use two's complement; signed overflow in C is undefined behaviour.
- x86-64 and most ARM systems are little-endian; networks are big-endian.
- `char` is a small integer; UTF-8 strings can use several bytes per character.
- IEEE 754 floating point gives about 16 significant digits in a `double` and cannot store most decimal fractions exactly.

### Exercises

1. Convert 45, 127 and 300 to binary and hex by hand, then check with `printf("%x")`.
2. Write the 8-bit two's complement patterns for −1, −2, −100 and −128. Why does −128 have no positive partner?
3. Modify `bits.c` to print the bits of a `float` and decode its sign, exponent and fraction fields. Try 1.0f, 0.5f and 3.0f.
4. Write a function `int is_little_endian(void)` without using `memcpy`, by reading the first byte of an `int` through an `unsigned char` pointer.
5. Find the smallest positive integer n for which `(float)n + 1.0f == (float)n`. Explain the answer in terms of the fraction field.
6. Write a loop that sums 0.1 ten million times into a `double` and into a `float`. Compare both results with 1,000,000 and explain the difference.
7. (Harder) Write `size_t utf8_count(const char *s)` that counts code points in a UTF-8 string by counting bytes that are not of the form `10xxxxxx`. Test it on a string containing "naïve".

## Chapter 2. A First Tour of C

C was created by Dennis Ritchie at Bell Labs in the early 1970s to write the Unix operating system. Fifty years later it still runs operating system kernels, databases, language runtimes and embedded devices, and nearly every other language can call C code. The reason is simple: C maps closely onto what the hardware does, so you can see the cost of everything you write.

This chapter gets you writing and building C programs. It assumes you can program in some other language and focuses on what is different about C.

### 2.1 From source file to program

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

### 2.2 Types and variables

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

### 2.3 Operators and expressions

C has the usual arithmetic, comparison and logical operators, plus a few that expose the machine:

- Bitwise operators `&`, `|`, `^`, `~` work on individual bits; shifts `<<` and `>>` move bits left or right.
- `++` and `--` increment and decrement.
- Compound assignment such as `+=` and `<<=`.
- The ternary operator `cond ? a : b`.
- `sizeof`, which gives the size in bytes of a type or object at compile time.

Two rules cause most surprises:

1. **Integer division truncates toward zero.** `7 / 2` is 3 and `-7 / 2` is −3. If either operand is floating point, the division is floating point.
2. **The usual arithmetic conversions.** When an operator mixes types, C converts both operands to a common type first. Small types such as `char` are promoted to `int`. If a signed and an unsigned operand of the same width meet, the signed one is converted to unsigned. That turns −1 into 4,294,967,295.

### 2.4 Control flow and functions

Control flow looks familiar if you know Java, JavaScript or C#: `if`/`else`, `while`, `do`/`while`, `for`, `switch`, `break`, `continue` and `return`. There are no exceptions; functions report errors through return values, as later chapters show.

A function must be declared before it is called. Arguments are always passed **by value**: the function receives copies. To let a function change the caller's variable, you pass its address, which is the subject of Chapter 4.

Marking a helper function `static` makes it private to its source file, which keeps names from clashing when programs grow (Chapter 9 explains why).

### 2.5 Worked example: a short tour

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

### 2.6 Input, output and errors

`printf` formats output using conversion specifiers: `%d` for `int`, `%u` for `unsigned`, `%ld` for `long`, `%zu` for `size_t`, `%g` or `%f` for `double`, `%c` for a character, `%s` for a string, `%p` for a pointer and `%x` for hex. A mismatch between specifier and argument is undefined behaviour, and `-Wall` catches most of them.

For input, read whole lines with `fgets` and then parse them with `strtol` or `sscanf`. Avoid `gets`, which was removed from the language because it cannot be used safely, and be careful with bare `scanf("%s")`, which has the same flaw.

Library functions report failure through their return value, often setting the global `errno` to say why. `perror("open")` prints a readable message for the current `errno`. Checking return values is a habit you build from the first day.

### 2.7 Summary

- C is compiled straight to machine code; build with warnings on.
- Sizes of the basic types vary by platform; use `<stdint.h>` when width matters.
- Integer division truncates; mixed signed and unsigned arithmetic converts to unsigned.
- Arguments are passed by value; errors come back as return values.

### Exercises

1. Write a program that prints a Celsius-to-Fahrenheit table from −20 to 100 in steps of 10, using `double` arithmetic.
2. Change `tour.c` so that the signed and unsigned comparison is correct, in two different ways.
3. Write `int count_bits(unsigned x)` that returns the number of 1 bits, using `&` and `>>`. Then look up GCC's `__builtin_popcount` and compare.
4. Write a program that reads numbers one per line with `fgets` and `strtol`, rejects bad input with a clear message, and prints their sum.
5. Use `switch` to write a tiny calculator that reads `3 + 4` style lines and prints the result. Handle division by zero.
6. Compile `tour.c` with `-O0` and `-O2` and compare the file sizes of the executables with `ls -l`. Why might they differ?

## Chapter 3. Arrays, Strings and Structs

C has only a few ways to group data: arrays, which hold many values of one type side by side, and structs, which hold named fields of different types. Strings are not a separate type at all; they are arrays of `char` with a zero byte at the end. Because these are thin layers over raw memory, understanding them means understanding exactly where each byte sits.

### 3.1 Arrays

An array is a fixed number of elements of the same type, stored **contiguously**: element `i` lives exactly `i * sizeof(element)` bytes after element 0. That layout is why indexing is fast; the address of any element is one multiply and one add away.

```c
int scores[5] = {90, 72, 85};   /* remaining elements are set to 0 */
```

Three facts about C arrays matter more than any others:

1. **The size is fixed** when the array is created. To grow, you need heap memory (Chapter 5).
2. **There is no bounds checking.** `scores[7] = 1` compiles and writes into whatever memory follows the array. This is the root of the buffer overflow, one of the most exploited bug classes in history (Chapter 6).
3. **An array does not know its own length once passed to a function.** When you pass an array, C passes a pointer to its first element, a rule called **array decay**. Inside the function, `sizeof` gives the size of a pointer, not of the array. So C functions that take arrays also take a length, as `average` does below.

Inside the scope where the array is defined, `sizeof scores / sizeof scores[0]` gives the element count. That idiom is common and correct, but only there.

Multidimensional arrays are arrays of arrays, stored in **row-major order**: all of row 0, then all of row 1. Chapter 8 shows why traversing them in that order can be many times faster than going column by column.

### 3.2 Strings

A C string is a sequence of `char` ending in a **null terminator**, the byte value 0 (written `'\0'`). The string `"hello"` takes six bytes. Every string function relies on that terminator to find the end, so a missing terminator makes them run off into unrelated memory.

The `<string.h>` library provides the basics: `strlen` (length without the terminator), `strcmp` (compare), `strchr` (find a character), `strstr` (find a substring), `memcpy` and `memmove` (copy bytes) and `memset` (fill bytes).

Copying strings safely is the hard part. `strcpy` and `strcat` write without knowing how big the destination is, and have caused countless security holes. Prefer `snprintf`, which takes the buffer size, always writes a terminator and returns the length it *wanted* to write, so you can detect truncation. C23 adds `strdup` and `strndup` to the standard library; they were already available on POSIX systems.

String literals such as `"hello"` live in read-only memory. Writing to one, for example through `char *s = "hello"; s[0] = 'J';`, is undefined behaviour and normally crashes. If you need a modifiable copy, declare an array: `char s[] = "hello";`.

### 3.3 Structs

A struct groups related fields under one name:

```c
struct reading {
    char sensor;
    int32_t value;
    char unit;
};
```

You access fields with `.` on a struct and `->` through a pointer to a struct (`p->value` means `(*p).value`). Structs can be copied with `=`, passed to functions and returned from them, all by value. For large structs, pass a pointer instead to avoid the copy.

Designated initializers make initialization readable and robust to field reordering: `struct reading r = {.sensor = 'T', .value = 21, .unit = 'C'};`

### 3.4 Alignment and padding

Processors read memory most efficiently when a value of size k sits at an address that is a multiple of k. This is called **alignment**. On x86-64 a 4-byte `int32_t` wants a 4-byte boundary and an 8-byte `double` an 8-byte boundary. Some architectures fault on misaligned access; x86-64 tolerates it but may be slower.

To keep every field aligned, the compiler inserts invisible **padding** bytes between fields and at the end of the struct. The struct above has 1 + 4 + 1 = 6 bytes of data but takes 12 bytes: three bytes of padding after `sensor` so that `value` starts at offset 4, and three after `unit` so that arrays of the struct keep `value` aligned. Ordering fields from largest to smallest usually removes most padding. With millions of structs in memory, or structs sent over a network, this matters.

### 3.5 Worked example

```c
/* aggregates.c: arrays, strings and structs, and how they sit in memory. */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

struct reading {          /* fields in a careless order */
    char sensor;
    int32_t value;
    char unit;
};

struct reading_packed {   /* the same fields, largest first */
    int32_t value;
    char sensor;
    char unit;
};

static double average(const int *values, size_t n) {
    long total = 0;
    for (size_t i = 0; i < n; i++) total += values[i];
    return n ? (double)total / (double)n : 0.0;
}

int main(void) {
    int scores[5] = {90, 72, 85};           /* the last two become 0 */
    size_t count = sizeof scores / sizeof scores[0];
    printf("scores:");
    for (size_t i = 0; i < count; i++) printf(" %d", scores[i]);
    printf("  (sizeof = %zu bytes, %zu elements, average %.1f)\n",
           sizeof scores, count, average(scores, count));

    char word[] = "hello";
    printf("\"%s\": sizeof = %zu, strlen = %zu, last byte = %d\n",
           word, sizeof word, strlen(word), word[5]);

    char buf[8];
    int needed = snprintf(buf, sizeof buf, "%s, world", word);
    printf("snprintf wanted %d chars, buffer holds \"%s\"\n", needed, buf);

    printf("strcmp(\"apple\", \"apricot\") = %d (negative means first is smaller)\n",
           strcmp("apple", "apricot") < 0 ? -1 : 1);

    int grid[3][4] = {{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}};
    printf("grid[1][2] = %d; grid[1] starts %td ints after grid[0]\n",
           grid[1][2], &grid[1][0] - &grid[0][0]);

    struct reading r = {.sensor = 'T', .value = 21, .unit = 'C'};
    printf("reading %c=%d%c\n", r.sensor, (int)r.value, r.unit);
    printf("struct reading: size %zu, offsets sensor=%zu value=%zu unit=%zu\n",
           sizeof(struct reading), offsetof(struct reading, sensor),
           offsetof(struct reading, value), offsetof(struct reading, unit));
    printf("struct reading_packed: size %zu, offsets value=%zu sensor=%zu unit=%zu\n",
           sizeof(struct reading_packed), offsetof(struct reading_packed, value),
           offsetof(struct reading_packed, sensor),
           offsetof(struct reading_packed, unit));
    return 0;
}
```

```text
scores: 90 72 85 0 0  (sizeof = 20 bytes, 5 elements, average 49.4)
"hello": sizeof = 6, strlen = 5, last byte = 0
snprintf wanted 12 chars, buffer holds "hello, "
strcmp("apple", "apricot") = -1 (negative means first is smaller)
grid[1][2] = 7; grid[1] starts 4 ints after grid[0]
reading T=21C
struct reading: size 12, offsets sensor=0 value=4 unit=8
struct reading_packed: size 8, offsets value=0 sensor=4 unit=5
```

Each line confirms a rule from this chapter. The partly initialized array has zeros at the end, and `sizeof` gives 20 bytes for five 4-byte `int`s. The string `"hello"` occupies 6 bytes, and the sixth is the terminator. `snprintf` needed 12 characters, but the buffer only holds 7 plus a terminator, so it truncated safely and told us. Row 1 of the grid starts exactly 4 `int`s after row 0, which is row-major order. And the two structs hold identical data in 12 and 8 bytes, the difference being padding.

### 3.6 Unions and enums in brief

A **union** is like a struct whose fields share the same storage; it is as large as its largest member. Unions save space when a value is one of several types, usually paired with a tag field that says which. An **enum** gives names to integer constants, such as `enum color { RED, GREEN, BLUE };`, and makes `switch` statements self-documenting.

### 3.7 Summary

- Arrays are contiguous, fixed-size and unchecked; passing one to a function passes a pointer.
- Strings are `char` arrays ending in `'\0'`; use `snprintf` for safe formatting and copying.
- Structs group fields; the compiler adds padding to keep fields aligned.
- Order struct fields from largest to smallest to reduce padding.

### Exercises

1. Write `void reverse(int *a, size_t n)` that reverses an array in place, and test it on arrays of length 0, 1, 2 and 7.
2. Implement your own `size_t my_strlen(const char *s)` and `int my_strcmp(const char *a, const char *b)`. Compare their results with the library versions on ten test strings.
3. Write a function that counts words in a string, where words are separated by any amount of whitespace (use `isspace` from `<ctype.h>`).
4. Define a struct for a 2D point with `double` coordinates and write functions that compute distance and midpoint, taking pointers to `const` points.
5. Design a struct with a `char`, a `double`, a `short` and an `int`. Predict its size and offsets, then check with `sizeof` and `offsetof`. Reorder the fields to minimize the size.
6. (Harder) Write a tagged union `struct value` that can hold an `int`, a `double` or a short string, plus a function that prints whichever it holds.

## Chapter 4. Pointers

A pointer is a variable that holds a memory address. That one idea explains how C passes data to functions, walks arrays and strings, builds linked structures and calls code chosen at run time. Pointers have a reputation for being hard, but the rules are few. The difficulty is that C does not stop you breaking them.

### 4.1 Addresses and the two operators

Every byte of memory a program can use has an address, a number. Each variable occupies one or more bytes, and its address is the address of its first byte.

- `&x` ("address of x") gives the address of `x`.
- `*p` ("what p points to") follows the address stored in `p`. This is called **dereferencing**.

A pointer's type says what it points to: `int *p` points to an `int`. The type matters because it tells the compiler how many bytes to read at that address and how to interpret them.

```c
int x = 3;
int *px = &x;   /* px holds the address of x */
*px = 4;        /* changes x to 4 */
```

On a 64-bit system every data pointer is 8 bytes, whatever it points to.

### 4.2 Passing by reference

C passes arguments by value, so a function cannot change its caller's variables directly. Passing a pointer gets around this: the function receives a copy of the address, and through that address it can change the original. `swap(&x, &y)` in the example below is the classic case.

The same mechanism lets a function return more than one result. Functions such as `strtol` return their main result normally and report extra information, such as where parsing stopped, through pointer arguments.

### 4.3 Pointer arithmetic

Adding an integer to a pointer moves it by that many *elements*, not bytes. If `p` points to `a[0]` in an `int` array, `p + 2` points to `a[2]`, which is 8 bytes further on. Subtracting two pointers into the same array gives the number of elements between them, as a `ptrdiff_t`.

Array indexing is defined in terms of pointer arithmetic: `a[i]` means exactly `*(a + i)`. That is why `i[a]` also works, though nobody should write it. Pointer arithmetic is only valid within one array (plus one position past its end). Comparing or subtracting pointers into different objects is undefined.

### 4.4 Pointers to pointers

A pointer can point to another pointer. You need this when a function must change *which address* the caller's pointer holds, not just the data it points to. In the example, `next_word` takes a `const char **cursor` so it can advance the caller's position in a string. Other common uses are arrays of strings (`char *argv[]`, which decays to `char **`) and functions that allocate memory and hand it back through a parameter.

### 4.5 const and pointers

`const` can apply to the data or to the pointer, and the position decides which:

| Declaration | Can change the data? | Can change the pointer? |
| --- | --- | --- |
| `int *p` | Yes | Yes |
| `const int *p` | No | Yes |
| `int *const p` | Yes | No |
| `const int *const p` | No | No |

Read declarations right to left: `const int *p` is "p is a pointer to an int that is const". Mark pointer parameters `const` whenever a function only reads through them. It documents intent and lets the compiler catch mistakes.

### 4.6 void pointers and function pointers

A `void *` is a pointer with no type: it can hold the address of any object, but you must convert it to a real pointer type before dereferencing. `malloc` returns `void *`, and generic library functions such as `qsort` and `memcpy` take `void *` parameters so they can work on any type.

A **function pointer** holds the address of a function. The syntax is awkward, `int (*cmp)(const void *, const void *)`, but the idea is simple: you can pass behaviour as data. `qsort` sorts any array because you pass it a comparison function. Function pointers are how C implements callbacks, plugin interfaces and the dispatch tables at the heart of operating systems and interpreters.

### 4.7 NULL and invalid pointers

`NULL` is a pointer that points to nothing. Functions return it to signal "no result" or failure. Dereferencing `NULL` is undefined behaviour; on Linux and macOS it crashes with a segmentation fault, because the operating system deliberately leaves the lowest page of memory unmapped (Chapter 10).

Worse are **dangling pointers**, which hold the address of memory that has been freed or of a local variable whose function has returned. They look valid, and reading through them may even appear to work. Chapter 6 shows how to catch them.

### 4.8 Worked example

```c
/* pointers.c: addresses, pointer arithmetic, pointers to pointers
   and function pointers. */
#include <stdio.h>
#include <stdlib.h>

static void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}

/* Find the first space-separated word starting at *cursor, store its length,
   and move the caller's cursor past it. Returns NULL when no words remain. */
static const char *next_word(const char **cursor, int *len) {
    const char *p = *cursor;
    while (*p == ' ') p++;
    if (*p == '\0') return NULL;
    const char *start = p;
    while (*p != ' ' && *p != '\0') p++;
    *len = (int)(p - start);
    *cursor = p;              /* update the caller's pointer */
    return start;
}

static int compare_ints(const void *pa, const void *pb) {
    int a = *(const int *)pa, b = *(const int *)pb;
    return (a > b) - (a < b); /* avoids the overflow of a - b */
}

static int compare_ints_desc(const void *pa, const void *pb) {
    return compare_ints(pb, pa);
}

int main(void) {
    int x = 3, y = 7;
    int *px = &x;
    printf("x = %d, *px = %d, px points to x? %s\n", x, *px, px == &x ? "yes" : "no");
    *px = 4;                  /* writes to x through the pointer */
    swap(&x, &y);
    printf("after *px = 4 and swap: x = %d, y = %d\n", x, y);

    int a[5] = {10, 20, 30, 40, 50};
    int *p = a;               /* the array name decays to &a[0] */
    printf("*(p + 2) = %d, p[2] = %d, 2[p] = %d\n", *(p + 2), p[2], 2[p]);
    printf("&a[4] - &a[0] = %td elements = %td bytes\n",
           &a[4] - &a[0], (char *)&a[4] - (char *)&a[0]);

    int sum = 0;
    for (const int *q = a; q != a + 5; q++) sum += *q;
    printf("sum by walking a pointer = %d\n", sum);

    const char *text = "  pointers   are just addresses ";
    const char *cursor = text;
    const char *w;
    int len;
    printf("words:");
    while ((w = next_word(&cursor, &len)) != NULL) printf(" [%.*s]", len, w);
    printf("\n");

    int data[] = {42, -7, 19, 0, 3, 88, -15};
    size_t n = sizeof data / sizeof data[0];
    int (*cmp)(const void *, const void *) = compare_ints;
    qsort(data, n, sizeof data[0], cmp);
    printf("ascending:");
    for (size_t i = 0; i < n; i++) printf(" %d", data[i]);
    qsort(data, n, sizeof data[0], compare_ints_desc);
    printf("\ndescending:");
    for (size_t i = 0; i < n; i++) printf(" %d", data[i]);
    printf("\n");

    int *nothing = NULL;
    printf("NULL pointer prints as %p; never dereference it\n", (void *)nothing);
    return 0;
}
```

```text
x = 3, *px = 3, px points to x? yes
after *px = 4 and swap: x = 7, y = 4
*(p + 2) = 30, p[2] = 30, 2[p] = 30
&a[4] - &a[0] = 4 elements = 16 bytes
sum by walking a pointer = 150
words: [pointers] [are] [just] [addresses]
ascending: -15 -7 0 3 19 42 88
descending: 88 42 19 3 0 -7 -15
NULL pointer prints as (nil); never dereference it
```

Trace the first lines by hand: writing through `px` changed `x` to 4, then `swap` exchanged it with `y`. Indexing and pointer arithmetic give the same element, and the distance from `a[0]` to `a[4]` is 4 elements or 16 bytes. `next_word` returns a pointer into the original string and a length rather than copying, which is the zero-copy style common in parsers; `%.*s` prints exactly `len` characters. Finally, the same `qsort` sorted in both directions because we handed it different comparison functions.

Note `compare_ints` returns `(a > b) - (a < b)` rather than the tempting `a - b`. The subtraction overflows for large values of opposite sign, which is signed overflow and therefore undefined behaviour.

### 4.9 Summary

- A pointer holds an address; `&` takes one and `*` follows one.
- Passing a pointer lets a function change the caller's data.
- Pointer arithmetic counts in elements, and `a[i]` is `*(a + i)`.
- Use `const` on pointers to data you only read.
- `void *` is generic data; function pointers pass behaviour.
- Never dereference `NULL` or a pointer to memory that no longer exists.

### Exercises

1. Write `void min_max(const int *a, size_t n, int *min, int *max)` that returns both results through pointers. What should it do when `n` is 0?
2. Rewrite `my_strlen` from Chapter 3 using only pointer arithmetic, with no index variable.
3. Write `void split_once(const char *s, char sep, const char **rest)` that sets `*rest` to the character after the first `sep`, or to `NULL` if there is none.
4. Use `qsort` to sort an array of `struct reading` from Chapter 3 by `value`, then by `sensor` for equal values.
5. Build a tiny command dispatcher: an array of structs, each holding a command name and a function pointer, and a loop that reads a command and calls the matching function.
6. (Harder) Write a generic `void *find(const void *base, size_t n, size_t size, const void *key, int (*cmp)(const void *, const void *))` that does a linear search, in the style of `qsort`.

## Chapter 5. Memory: Stack, Heap and Process Layout

When a program runs, the operating system gives it a private range of addresses called its **address space**. That space is divided into regions with different jobs and different rules: one for machine code, some for global data, one for the heap and one for the stack. Knowing which region a piece of data lives in tells you how long it lasts, who frees it and what happens if you misuse it.

### 5.1 The regions of a process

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

### 5.2 The stack

Each function call gets a **stack frame** holding its local variables, saved registers and the address to return to. Calling a function pushes a frame; returning pops it. Allocation is nearly free, just an adjustment of the stack pointer register, which is why local variables are fast.

The price is lifetime. A local variable dies when its function returns, and its memory is reused by the next call. Returning the address of a local variable therefore creates a dangling pointer:

```c
int *broken(void) {
    int x = 42;
    return &x;      /* GCC warns: function returns address of local variable */
}
```

The stack is also small. Linux gives the main thread 8 MiB by default (see `ulimit -s`), and other threads often get less. Deep recursion or a large local array, such as `double big[2000000]`, overflows it and crashes the program with a segmentation fault. Large or long-lived data belongs on the heap.

### 5.3 The heap

The heap holds memory whose size or lifetime is only known at run time. The C library manages it with four functions from `<stdlib.h>`:

| Function | Does |
| --- | --- |
| `malloc(n)` | Returns a pointer to `n` uninitialized bytes, or `NULL` on failure |
| `calloc(count, size)` | Like `malloc` but zero-fills, and checks `count * size` for overflow |
| `realloc(p, n)` | Resizes a block, moving it if needed; returns the new address |
| `free(p)` | Returns a block to the allocator; `free(NULL)` does nothing |

Every successful `malloc` must be matched by exactly one `free`. Forget it and you **leak** memory; free twice and you corrupt the allocator; use the pointer after freeing and you read memory that may now belong to something else. C gives you complete control and no safety net, which is why Chapter 6 exists.

Two habits prevent many bugs. Write the size in terms of the pointer, `malloc(n * sizeof *p)`, so it stays right if the type changes. And assign `realloc`'s result to a temporary first: if it fails it returns `NULL` and leaves the old block alive, and writing `p = realloc(p, n)` would lose your only pointer to it.

### 5.4 How malloc works, briefly

`malloc` is ordinary library code, not magic. The allocator in GNU libc (glibc) asks the kernel for large chunks of memory and carves them into blocks. Each block has a small header recording its size, and freed blocks go onto lists so they can be reused. Requests above a threshold (128 KiB by default in glibc) bypass the heap entirely and get their own fresh pages from the kernel with `mmap`.

This has practical consequences. Every allocation has a few bytes of overhead and some bookkeeping time, so millions of tiny allocations are slow and waste memory. And writing past the end of a block can corrupt the next block's header, which may only cause a crash much later, far from the bug. Programs that allocate heavily often use alternative allocators such as jemalloc or mimalloc, or **arenas** that allocate many objects from one big block and free them all at once.

### 5.5 Worked example: a map of the process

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

### 5.6 Worked example: a growable array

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

### 5.7 Summary

- A process has separate regions for code, constants, globals, heap and stack.
- Stack memory is fast and automatic but small and short-lived.
- Heap memory lives until you `free` it, exactly once.
- `malloc` has overhead per block; large blocks come straight from the kernel.
- ASLR randomizes addresses on every run.

### Exercises

1. Run `layout` several times and confirm the addresses change. Then run it under `setarch -R ./layout`, which disables ASLR for one run, and compare.
2. Write a program that recurses until it crashes, printing the depth every 10,000 calls. How deep does it get with an 8 MiB stack? Change the stack limit with `ulimit -s` and try again.
3. Add `vec_pop` and `vec_shrink_to_fit` to `vec.c`. When is shrinking worth the cost?
4. Change the growth factor in `vec.c` from 2 to 1.5 and count reallocations for a million pushes. What do you gain and lose?
5. Write a simple **arena allocator**: one large `malloc`, a function that hands out aligned chunks from it, and a function that frees everything at once. Use it to build a linked list of 100,000 nodes and compare the speed with one `malloc` per node.
6. (Harder) Read `man 3 mallopt` and find the option that controls the `mmap` threshold. Change it from your program and show that the 1 MiB block in `layout.c` moves into the heap.

## Chapter 6. Memory Bugs, Undefined Behaviour and the Tools that Catch Them

C trusts the programmer completely. It does not check array bounds, track whether memory is still allocated, or stop arithmetic from overflowing. When a program breaks one of these rules, the C standard calls the result **undefined behaviour** (UB) and places no requirements at all on what happens next. This chapter explains why that is dangerous and shows the tools that find such bugs for you.

Memory-safety bugs are not a niche concern. Microsoft and Google have each reported that around 70% of the serious security vulnerabilities in their large C and C++ codebases were memory-safety issues. That figure is a large part of why government security agencies now encourage memory-safe languages for new code, and why the tools in this chapter are standard practice for C.

### 6.1 What undefined behaviour means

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

### 6.2 Worked example: the optimizer and signed overflow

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

### 6.3 The classic memory bugs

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

### 6.4 AddressSanitizer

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

### 6.5 UndefinedBehaviorSanitizer

**UndefinedBehaviorSanitizer** (UBSan, `-fsanitize=undefined`) inserts checks for many kinds of UB that are not memory errors: signed overflow, invalid shifts, misaligned pointers, out-of-range conversions and more. By default it prints a message and carries on.

```text
$ ./bugs_ubsan signed big
bugs.c:30:9: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
y = -2147483648
```

ASan and UBSan can be combined in one build: `-fsanitize=address,undefined`. Clang also offers MemorySanitizer for uninitialized reads and ThreadSanitizer for data races, which Chapter 12 uses.

### 6.6 Valgrind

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

### 6.7 A workflow that catches bugs early

| Stage | Tool | What it catches |
| --- | --- | --- |
| Writing code | `-Wall -Wextra`, and `-Werror` in CI | Suspicious code at compile time |
| Static analysis | `gcc -fanalyzer`, `clang --analyze`, clang-tidy | Leaks, null dereferences, use-after-free on some paths |
| Testing | `-fsanitize=address,undefined` | Most memory errors and UB on the paths tests run |
| Deeper testing | Valgrind, ThreadSanitizer | Uninitialized reads, data races |
| Fuzzing | libFuzzer or AFL++ with sanitizers | Bugs on inputs nobody thought to test |

Sanitizers only find bugs on code paths that actually run, so they work best together with good tests and fuzzing. Debugging with GDB is covered in the companion *Git, the Command Line and Developer Tools* book.

### 6.8 Summary

- Undefined behaviour has no rules, and optimizers assume it never happens.
- Signed overflow, out-of-bounds access, use-after-free and uninitialized reads are the usual culprits.
- ASan catches memory errors and leaks at about 2× cost; UBSan catches arithmetic and type UB.
- Valgrind needs no rebuild and finds uninitialized reads, at much higher cost.
- Build tests with sanitizers as a matter of routine.

### Exercises

1. Run each mode of `bugs.c` without any tools and note what happens. Then run each under ASan and under Valgrind and compare the reports.
2. Add a double-free mode to `bugs.c`. What do glibc, ASan and Valgrind each report?
3. Add a stack-buffer-overflow mode, writing past a local array. Which tools catch it?
4. Rewrite `will_grow` so it is correct for every `int` without relying on `-fwrapv`. Check it with UBSan.
5. Use `__builtin_mul_overflow` to write a safe `size_t checked_mul(size_t a, size_t b, int *ok)` and use it to guard a `malloc(count * size)` call.
6. (Harder) Install libFuzzer (part of Clang) and write a fuzz target for the `next_word` function from Chapter 4. Introduce an off-by-one bug and see how quickly the fuzzer finds it with `-fsanitize=fuzzer,address`.

## Chapter 7. How a CPU Runs Code

A processor does one simple thing billions of times a second: it fetches an instruction from memory, works out what it means, does it, and moves on to the next. Everything a computer does, from a spreadsheet to a neural network, is built from these tiny steps. This chapter shows what those instructions look like, how C maps onto them, and the tricks modern processors use to run them far faster than the simple model suggests.

### 7.1 The instruction set

An **instruction set architecture** (ISA) is the contract between software and hardware: the list of instructions a processor understands, the registers it has, and how it addresses memory. Code compiled for one ISA will not run on another without translation.

Two ISAs dominate today. **x86-64** (also called AMD64) runs most desktops, laptops and servers, from Intel and AMD. **ARM64** (AArch64) runs nearly all phones, Apple's Mac processors and a growing share of servers. **RISC-V**, an open ISA anyone can implement without a licence, is spreading in embedded devices and research. x86-64 is a CISC design ("complex instruction set") with variable-length instructions that can work directly on memory; ARM64 and RISC-V are RISC designs with fixed-length instructions and a load/store discipline. Inside, modern x86 processors translate their instructions into simpler RISC-like operations, so the difference matters less than it once did.

This chapter uses x86-64, the platform our examples were tested on, but the ideas carry over directly.

### 7.2 Registers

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

### 7.3 Reading assembly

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

### 7.4 Function calls and the stack

A call is two instructions working with the stack from Chapter 5. `call f` pushes the return address (the address of the instruction after the call) and jumps to `f`. At the end, `ret` pops that address and jumps back to it. In between, the function may push callee-saved registers it intends to use and subtract from `%rsp` to make room for local variables. These rules about which registers carry arguments, who saves what and how the stack is aligned form the **calling convention**, part of the System V AMD64 **application binary interface** (ABI) used by Linux, macOS and the BSDs. Windows uses a different convention.

The ABI is what lets code from different compilers and languages call each other. When Python calls into NumPy's C code, or Rust calls a C library, both sides agree on these rules.

### 7.5 Pipelines and superscalar execution

The simple fetch–decode–execute model would finish one instruction at a time. Real processors overlap them, like an assembly line. While one instruction executes, the next is being decoded and the one after that fetched. This is **pipelining**.

Modern cores go much further:

- **Superscalar** cores issue several instructions per clock cycle to multiple execution units. Recent x86 and ARM cores can sustain four to eight or more simple instructions per cycle.
- **Out-of-order execution** lets a core run later instructions while an earlier one waits for data from memory, as long as they do not depend on it. Results are still committed in program order so the program cannot tell.
- **Register renaming** maps the 16 architectural registers onto hundreds of physical ones, removing false dependencies between instructions that happen to reuse a register name.

The useful measure of a core's speed is therefore not just its clock frequency but **instructions per cycle** (IPC). Code with long chains of dependent operations, or that waits on memory, gets low IPC however fast the clock. Chapter 8 shows that memory waits dominate in much real code.

### 7.6 Branch prediction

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

### 7.7 SIMD

**Single instruction, multiple data** (SIMD) instructions operate on several values at once. An AVX2 instruction on x86 works on 256 bits, eight 32-bit floats, in one go; AVX-512 doubles that, and ARM has NEON and SVE. Compilers **auto-vectorize** simple loops at `-O2` and above (GCC enabled basic vectorization at `-O2` from version 12), which is part of why the optimized branch example was so fast. For heavy numeric work such as matrix multiplication, SIMD and its larger cousins, GPU cores and tensor units, are where almost all the speed comes from. The *AI Hardware and On-Device AI* book picks up from here.

### 7.8 Summary

- An ISA defines the instructions and registers; x86-64 and ARM64 dominate.
- Compilers turn C into register operations, loads, stores, compares and jumps.
- The calling convention fixes which registers carry arguments and results.
- Pipelining, superscalar issue and out-of-order execution run many instructions at once.
- Mispredicted branches cost 15 to 20 cycles; unpredictable branches hurt.
- SIMD processes several values per instruction.

### Exercises

1. Compile `asm_demo.c` with `-O0` and compare the output with the `-O1` listing. What does the unoptimized code do with the stack?
2. Write a function that returns the `n`th Fibonacci number with a loop. Predict its assembly before compiling it with `-O2 -S`, then compare.
3. Use `objdump -d` on the `tour` program from Chapter 2 and find the call to `printf`. Which registers hold its arguments just before the call?
4. Write a function with seven `long` parameters. Where does the seventh argument go? Check with `-S`.
5. Rewrite the loop body in `branch.c` without an `if`, using arithmetic on the comparison result, and measure it on random data at `-O1`.
6. (Harder) Compile `sum_array` for ARM64 with Compiler Explorer (godbolt.org) and compare the instructions with the x86-64 version line by line.

## Chapter 8. The Memory Hierarchy and Caches

A modern processor core can execute several instructions every nanosecond, but fetching a value from main memory takes around a hundred nanoseconds. If every load went to main memory, the core would spend nearly all its time waiting. Computers bridge this gap with a hierarchy of smaller, faster memories called **caches**. Code that works with the caches can be many times faster than code that fights them, with no change to the algorithm.

### 8.1 The hierarchy

| Level | Typical size | Typical latency | Approximate cycles at 3 GHz |
| --- | --- | --- | --- |
| Registers | A few hundred bytes | Under 1 ns | 0 to 1 |
| L1 data cache | 32 to 64 KiB per core | About 1 ns | 4 to 5 |
| L2 cache | 1 to 3 MiB per core | 3 to 5 ns | 12 to 16 |
| L3 cache | 16 to hundreds of MiB, shared | 10 to 40 ns | 30 to 120 |
| Main memory (DRAM) | Gigabytes | 60 to 120 ns | 200 to 350 |
| NVMe SSD | Terabytes | 10 to 100 µs | Tens of thousands and up |
| Hard disk | Terabytes | 5 to 10 ms | Tens of millions |

These figures are typical of recent desktop and server processors; exact values vary by chip. The pattern is what matters: each level is roughly ten times larger and several times slower than the one above it. Faster memory costs more per byte and draws more power, so only small amounts of it fit close to the core.

### 8.2 Locality

Caches work because programs are predictable. Most programs show:

- **Temporal locality**: data used recently is likely to be used again soon, such as a loop counter or a running total.
- **Spatial locality**: data near recently used data is likely to be used soon, such as the next element of an array.

Caches exploit spatial locality by moving data in fixed-size blocks called **cache lines**, 64 bytes on x86-64 and most ARM cores. When you read one `int`, the hardware fetches the whole 64-byte line around it, so the next fifteen `int`s arrive for free. On top of that, **hardware prefetchers** watch for regular access patterns, such as walking forward through memory, and fetch lines before they are asked for.

Code with good locality gets most of its data from L1. Code that jumps randomly through a large structure gets most of its data from DRAM, at up to a hundred times the cost per access.

### 8.3 How a cache is organized

A cache is divided into **sets**, each holding a few lines called **ways**. The address of a line decides which set it goes in. An 8-way set-associative cache can keep 8 different lines that map to the same set; a ninth evicts one of them, usually the least recently used. Programs that access addresses separated by large powers of two can map many lines onto the same set and thrash it, a reason performance sometimes changes sharply when an array dimension is a power of two.

Writes normally use a **write-back** policy: a store updates the cache line and marks it dirty, and the line is written to memory only when evicted. In a multicore chip each core has its own L1 and L2, so the hardware runs a **cache coherence** protocol to keep every core's view of memory consistent. Chapter 12 shows the cost of this when two threads write to the same line.

The processor also caches address translations. Every memory access uses a virtual address that must be translated to a physical one (Chapter 10). The **translation lookaside buffer** (TLB) holds recent translations; a TLB miss requires walking page tables in memory and adds to the cost of scattered accesses across large data.

### 8.4 Worked example: measuring the hierarchy

This program does two experiments. First it sums a 64 MiB matrix row by row and then column by column. Second, it measures the latency of a single load by chasing pointers through a random cycle, where each load's address depends on the previous load, so neither out-of-order execution nor the prefetcher can hide the wait.

```c
/* cache.c: how access patterns meet the memory hierarchy. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

#define ROWS 4096
#define COLS 4096                       /* 4096 x 4096 ints = 64 MiB */

static void traversal(int (*m)[COLS]) {
    long sum = 0;
    double t0 = now();
    for (int r = 0; r < ROWS; r++)      /* row by row: consecutive addresses */
        for (int c = 0; c < COLS; c++) sum += m[r][c];
    double t1 = now();
    for (int c = 0; c < COLS; c++)      /* column by column: 16 KiB jumps */
        for (int r = 0; r < ROWS; r++) sum += m[r][c];
    double t2 = now();
    printf("row-major:    %6.1f ms\ncolumn-major: %6.1f ms  (%.1fx slower) [sum %ld]\n",
           (t1 - t0) * 1e3, (t2 - t1) * 1e3, (t2 - t1) / (t1 - t0), sum);
}

/* Follow a random cycle through `n` slots: each load depends on the last,
   so this measures the latency of whichever cache level the data fits in. */
static double chase_ns(size_t n, uint32_t *next, long steps) {
    for (size_t i = 0; i < n; i++) next[i] = (uint32_t)i;
    for (size_t i = n - 1; i > 0; i--) {         /* Sattolo's shuffle: one big cycle */
        size_t j = (size_t)rand() % i;
        uint32_t t = next[i]; next[i] = next[j]; next[j] = t;
    }
    uint32_t p = 0;
    double t0 = now();
    for (long s = 0; s < steps; s++) p = next[p];
    double t1 = now();
    if (p == UINT32_MAX) puts("");               /* keep p alive */
    return (t1 - t0) * 1e9 / steps;
}

int main(void) {
    int (*m)[COLS] = malloc(sizeof(int[ROWS][COLS]));
    if (!m) return 1;
    for (int r = 0; r < ROWS; r++)
        for (int c = 0; c < COLS; c++) m[r][c] = r ^ c;
    traversal(m);
    free(m);

    printf("\nworking set   latency per dependent load\n");
    size_t max_n = (size_t)64 << 20;             /* 64 Mi entries = 256 MiB */
    uint32_t *next = malloc(max_n * sizeof *next);
    if (!next) return 1;
    for (size_t bytes = 16 << 10; bytes <= max_n * sizeof *next; bytes *= 4) {
        size_t n = bytes / sizeof *next;
        printf("%7zu KiB   %6.1f ns\n", bytes >> 10, chase_ns(n, next, 20000000));
    }
    free(next);
    return 0;
}
```

Output on the test machine, an Intel Xeon server core reporting a 48 KiB L1 data cache and a 2 MiB L2 cache per core plus a large shared L3:

```text
row-major:       9.8 ms
column-major:  199.7 ms  (20.3x slower) [sum 68702699520]

working set   latency per dependent load
     16 KiB      1.4 ns
     64 KiB      2.4 ns
    256 KiB      4.4 ns
   1024 KiB      5.5 ns
   4096 KiB     52.0 ns
  16384 KiB     62.9 ns
  65536 KiB    175.1 ns
 262144 KiB    180.7 ns
```

**Traversal order.** Summing row by row reads consecutive addresses: each cache line serves 16 `int`s and the prefetcher streams the rest. Column by column, each access jumps 4096 × 4 = 16 KiB, so every access touches a different line, and with 4096 rows those lines are evicted before the next column could reuse them. Same data, same arithmetic, twenty times slower. This is why C stores arrays in row-major order, why you should loop over the last index innermost, and why numerical libraries are careful about matrix layout.

**Latency.** The pointer chase shows the hierarchy as steps. At 16 KiB the cycle fits in L1 and each load takes about 1.4 ns. At 64 KiB it no longer fits in the 48 KiB L1, and at 256 KiB and 1 MiB it lives in L2 at 4 to 6 ns. At 4 MiB and 16 MiB it spills into the shared L3 at 50 to 60 ns, which is slow on this server chip. At 64 MiB and beyond it is main memory, around 175 ns per load, including TLB misses. A dependent load from DRAM costs as much time as hundreds of simple instructions.

### 8.5 Writing cache-friendly code

- **Walk memory in order.** Traverse arrays sequentially and put the fastest-changing index last.
- **Keep data compact.** Smaller types and less padding (Chapter 3) mean more useful data per line.
- **Prefer arrays to linked structures.** Following a pointer to a node allocated somewhere else is a pointer chase. A linked list of a million nodes can be an order of magnitude slower to traverse than an array of the same values.
- **Group data by use.** If a loop reads only one field of a large struct, a "struct of arrays" layout keeps that field contiguous. Chapter 14 measures this.
- **Work in blocks.** Algorithms such as matrix multiplication are restructured to process tiles that fit in cache, called **blocking** or tiling. This is the single biggest optimization in high-performance linear algebra.

The same principles reach far beyond CPUs. GPUs have their own hierarchy of registers, shared memory and high-bandwidth memory, and the speed of large-model inference is often limited by how fast weights can stream from memory rather than by arithmetic.

### 8.6 Summary

- Memory is a hierarchy: registers, L1, L2, L3, DRAM, storage, each larger and slower.
- Data moves in 64-byte cache lines; sequential access uses every byte fetched.
- Dependent loads from DRAM cost around 100 ns or more; out-of-order execution cannot hide them.
- Access order alone changed the run time of the same computation by 20× in our test.
- Compact, sequential, blocked data layouts are cache-friendly.

### Exercises

1. Find your own machine's cache sizes with `lscpu` or by reading `/sys/devices/system/cpu/cpu0/cache/index*/size`, and run `cache.c`. Do the steps in latency line up with the sizes?
2. Change the matrix to `ROWS = 4096` and `COLS = 4100` and rerun the traversal test. Does the column-major time change? Explain with cache sets.
3. Replace the random cycle in `chase_ns` with a sequential one (`next[i] = i + 1`). How does the latency change, and why?
4. Build a linked list of 10 million nodes in random memory order and an array of the same values. Time a sum over each.
5. Write a naive matrix multiplication for 1024 × 1024 `double` matrices, then swap the order of the loops to `i, k, j`. Measure both.
6. (Harder) Implement blocked matrix multiplication with a tile size you can vary. Find the tile size that runs fastest and relate it to your L1 and L2 sizes.

## Chapter 9. From Source Code to Running Program

Typing `gcc -o prog prog.c` hides four separate programs working in sequence: the preprocessor, the compiler, the assembler and the linker. When the program starts, a fifth, the loader, sets it up in memory. Knowing what each stage does turns cryptic build errors into obvious ones and explains how large programs are split into files and libraries.

### 9.1 The four stages

| Stage | Tool | Input → output | GCC flag to stop after it |
| --- | --- | --- | --- |
| Preprocess | `cpp` | `.c` → expanded C text | `-E` |
| Compile | `cc1` | C → assembly (`.s`) | `-S` |
| Assemble | `as` | assembly → object file (`.o`) | `-c` |
| Link | `ld` | object files + libraries → executable | (default) |

The **preprocessor** handles every line starting with `#`. It pastes in the contents of `#include` files, replaces `#define` macros textually, and keeps or drops code inside `#if`/`#ifdef`. It knows nothing about C types or syntax; it is a text processor.

The **compiler** proper parses the C, checks types, optimizes and emits assembly, as we saw in Chapter 7. The **assembler** turns assembly into machine code inside an **object file**. The object file is incomplete: it contains code that calls functions and uses variables whose addresses are not yet known. The **linker** combines object files and libraries, decides where every function and variable will live, and patches in the final addresses.

### 9.2 Splitting a program into files

Real programs are split into modules. Each module has a **header file** (`.h`) declaring its interface and a source file (`.c`) implementing it. Other files include the header to learn what exists; the linker connects them to the implementation.

```c
/* geometry.h: the interface other files see. */
#ifndef GEOMETRY_H
#define GEOMETRY_H

struct point {
    double x, y;
};

double distance(struct point a, struct point b);
double polygon_perimeter(const struct point *pts, int n);
extern int geometry_calls;      /* defined in geometry.c */

#endif
```

```c
/* geometry.c: the implementation. */
#include "geometry.h"
#include <math.h>

int geometry_calls = 0;                 /* visible to other files */
static const double EPSILON = 1e-12;    /* private to this file */

double distance(struct point a, struct point b) {
    geometry_calls++;
    double d = hypot(a.x - b.x, a.y - b.y);
    return d < EPSILON ? 0.0 : d;
}

double polygon_perimeter(const struct point *pts, int n) {
    double total = 0.0;
    for (int i = 0; i < n; i++)
        total += distance(pts[i], pts[(i + 1) % n]);
    return total;
}
```

```c
/* main.c: uses the geometry module through its header. */
#include <stdio.h>
#include "geometry.h"

#define SQUARE_SIDE 3.0

int main(void) {
    struct point square[] = {
        {0, 0}, {SQUARE_SIDE, 0}, {SQUARE_SIDE, SQUARE_SIDE}, {0, SQUARE_SIDE}};
    printf("perimeter = %.1f after %d distance calls\n",
           polygon_perimeter(square, 4), geometry_calls);
    return 0;
}
```

Three details matter here. The `#ifndef GEOMETRY_H` **include guard** stops the header being pasted twice into one file. `extern int geometry_calls;` *declares* a variable that is *defined* (given storage) in exactly one place, `geometry.c`. And `static` on `EPSILON` gives it **internal linkage**: it is private to `geometry.c`, so another file can use the same name without a clash. Make every function and global `static` unless other files need it.

### 9.3 Worked example: each stage by hand

This script runs each stage separately and inspects the results:

```bash
#!/bin/sh
# steps.sh: walk through each stage of building the shapes program.
run() { printf '$ %s\n' "$1"; sh -c "$1" 2>&1; }

run "gcc -E main.c | grep -v '^#' | grep -v '^\$' | tail -n 7"
run "gcc -std=c17 -O2 -c main.c geometry.c"
run "nm main.o"
run "nm geometry.o"
run "gcc -o shapes main.o 2>&1 | grep -o 'undefined reference to .*' | sort -u"
run "gcc -o shapes main.o geometry.o -lm && ./shapes"
run "ar rcs libgeometry.a geometry.o && gcc -o shapes_static main.o -L. -lgeometry -lm"
run "gcc -std=c17 -O2 -fPIC -shared -o libgeometry.so geometry.c -lm"
run "gcc -o shapes_shared main.o -L. -lgeometry -lm"
run "LD_LIBRARY_PATH=. ldd ./shapes_shared | sed 's/ (0x[0-9a-f]*)//'"
run "ls -l shapes shapes_static shapes_shared | awk '{print \$5, \$9}'"
```

```text
$ gcc -E main.c | grep -v '^#' | grep -v '^$' | tail -n 7
int main(void) {
    struct point square[] = {
        {0, 0}, {3.0, 0}, {3.0, 3.0}, {0, 3.0}};
    printf("perimeter = %.1f after %d distance calls\n",
           polygon_perimeter(square, 4), geometry_calls);
    return 0;
}
$ gcc -std=c17 -O2 -c main.c geometry.c
$ nm main.o
0000000000000000 r .LC0
0000000000000000 r .LC2
0000000000000010 r .LC3
0000000000000000 r .LC4
                 U __printf_chk
                 U __stack_chk_fail
                 U geometry_calls
0000000000000000 T main
                 U polygon_perimeter
$ nm geometry.o
0000000000000000 r .LC1
0000000000000000 T distance
0000000000000000 B geometry_calls
                 U hypot
0000000000000040 T polygon_perimeter
$ gcc -o shapes main.o 2>&1 | grep -o 'undefined reference to .*' | sort -u
undefined reference to `geometry_calls'
undefined reference to `polygon_perimeter'
$ gcc -o shapes main.o geometry.o -lm && ./shapes
perimeter = 12.0 after 0 distance calls
$ ar rcs libgeometry.a geometry.o && gcc -o shapes_static main.o -L. -lgeometry -lm
$ gcc -std=c17 -O2 -fPIC -shared -o libgeometry.so geometry.c -lm
$ gcc -o shapes_shared main.o -L. -lgeometry -lm
$ LD_LIBRARY_PATH=. ldd ./shapes_shared | sed 's/ (0x[0-9a-f]*)//'
	linux-vdso.so.1
	libgeometry.so => ./libgeometry.so
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6
	/lib64/ld-linux-x86-64.so.2
$ ls -l shapes shapes_static shapes_shared | awk '{print $5, $9}'
16208 shapes
16096 shapes_shared
16208 shapes_static
```

Walk through the output:

1. **After preprocessing**, the macro `SQUARE_SIDE` has become `3.0` and the header's declarations have been pasted in above `main` (the earlier lines, including all of `stdio.h`, are cut off by `tail`).
2. **`nm` lists each object file's symbols.** `T` means a function defined in this file's text section, `B` a variable in BSS, `r` read-only data and `U` a symbol the file uses but does not define. `main.o` needs `polygon_perimeter` and `geometry_calls`; `geometry.o` defines them and itself needs `hypot` from the maths library. `EPSILON` does not appear at all: it was `static`, so the compiler folded it into the code.
3. **Linking `main.o` alone fails** with "undefined reference" errors for exactly the `U` symbols nobody defined. That message always comes from the linker, never the compiler, and it always means a missing object file or library on the command line.
4. **Linking with `geometry.o` and `-lm`** succeeds. `-lm` links `libm`, the maths library, where `hypot` lives.

The program prints `after 0 distance calls`, even though `polygon_perimeter` clearly called `distance` four times. This is the unspecified evaluation order from Chapter 6: C does not say in which order a function's arguments are evaluated, and GCC read `geometry_calls` before calling `polygon_perimeter`. The fix is to call the function in a separate statement first. A bug like this can sit unnoticed until a different compiler makes the other choice.

### 9.4 Static and shared libraries

A **library** packages object files for reuse.

- A **static library** (`libname.a`) is an archive of object files made with `ar`. The linker copies the pieces the program needs into the executable. The result is self-contained, but every program carries its own copy, and fixing a bug in the library means relinking every program.
- A **shared library** (`libname.so` on Linux, `.dylib` on macOS, `.dll` on Windows) is loaded at run time and shared by all programs using it. A security fix to the C library reaches every program after one update. The code must be compiled as **position-independent code** (`-fPIC`) because each process may load it at a different address.

`-L.` adds the current directory to the linker's search path and `-lgeometry` asks for `libgeometry`. When both a `.a` and a `.so` exist, the linker prefers the shared one. `ldd` shows which shared libraries a program will load. Our `shapes_shared` needs `libgeometry.so`, the C library `libc.so.6`, the maths library and `ld-linux-x86-64.so.2`, which is the **dynamic loader** itself. The `linux-vdso.so.1` entry is a small library the kernel maps into every process to make some system calls, such as reading the clock, faster.

Because these programs are tiny, the three executables are nearly the same size. With a large library the static version would be much bigger.

### 9.5 Loading and running

An executable on Linux is an **ELF** file (Executable and Linkable Format): headers describing the segments to load and their permissions, followed by code and data. macOS uses Mach-O and Windows uses PE, with the same ideas.

When you run a program, the kernel's `execve` system call reads the ELF headers and maps the segments into a new address space, giving the regions of Chapter 5. For a dynamically linked program it also maps the dynamic loader, which runs first: it finds and maps each shared library, then resolves the program's references into them. Calls to library functions usually go through a small table, the **procedure linkage table** (PLT), whose entries are filled in on first use or at startup. Finally control reaches the C runtime's `_start` code, which sets up `argc` and `argv` and calls `main`. When `main` returns, the runtime flushes `stdio` buffers and calls `exit`.

Modern executables are usually built as **position-independent executables** (PIE), so that ASLR can place the program itself at a random address. Running `file shapes` on our program reports `ELF 64-bit LSB pie executable, x86-64`.

### 9.6 Build automation with Make

Rebuilding everything after each change wastes time in a large project. **Make** reads a `Makefile` of rules saying which files depend on which, and rebuilds only what is out of date by comparing modification times.

```make
# Makefile: rebuild only what changed.
CC      = gcc
CFLAGS  = -std=c17 -Wall -Wextra -O2
LDLIBS  = -lm

shapes: main.o geometry.o
	$(CC) $(CFLAGS) -o $@ $^ $(LDLIBS)

main.o geometry.o: geometry.h

clean:
	rm -f shapes *.o *.a *.so
```

The first build compiles both files and links them:

```text
gcc -std=c17 -Wall -Wextra -O2   -c -o main.o main.c
gcc -std=c17 -Wall -Wextra -O2   -c -o geometry.o geometry.c
gcc -std=c17 -Wall -Wextra -O2 -o shapes main.o geometry.o -lm
```

After `touch geometry.c`, which marks it as changed, Make recompiles only that file and relinks:

```text
gcc -std=c17 -Wall -Wextra -O2   -c -o geometry.o geometry.c
gcc -std=c17 -Wall -Wextra -O2 -o shapes main.o geometry.o -lm
```

Make's built-in rules know how to turn `name.c` into `name.o`, so the Makefile only states what is specific to this project. `$@` means the target and `$^` all its prerequisites. Larger C and C++ projects often generate their build files with **CMake** or **Meson** and build with **Ninja**; the companion *Git, the Command Line and Developer Tools* book covers these.

### 9.7 Summary

- Building a C program means preprocessing, compiling, assembling and linking.
- Headers declare interfaces; exactly one source file defines each function or global.
- `static` makes a name private to its file.
- "Undefined reference" is a linker error: an object file or library is missing.
- Static libraries are copied into executables; shared libraries are loaded at run time.
- Make rebuilds only what changed.

### Exercises

1. Run `gcc -save-temps -c main.c` and look at the `.i` and `.s` files it leaves behind. How many lines does the preprocessed file have?
2. Fix the evaluation-order bug in `main.c` and confirm it prints 4 calls.
3. Remove `static` from `EPSILON` and define another global called `EPSILON` in `main.c`. What error do you get, and from which stage?
4. Add a `triangle_area` function to the geometry module and a test program for it. Extend the Makefile so `make test` builds and runs the test.
5. Use `objdump -d shapes_shared` to find the call to `polygon_perimeter`. Where does it jump to?
6. (Harder) Write a program that loads `libgeometry.so` at run time with `dlopen` and `dlsym`, looks up `distance` by name and calls it. This is how plugin systems work.

## Chapter 10. Operating Systems: Processes, Virtual Memory and System Calls

The operating system (OS) kernel is the program that owns the hardware. It decides which program runs on which core and for how long, gives each program its own memory, and controls access to disks, networks and devices. Every other program is a guest that asks the kernel for what it needs. This chapter looks at the three ideas at the centre of that relationship: processes, virtual memory and system calls. Our examples use Linux, but macOS, the BSDs and Windows rest on the same ideas.

### 10.1 User mode and kernel mode

Processors run in at least two privilege levels. The kernel runs in **kernel mode**, where it can execute any instruction and touch any memory or device. Ordinary programs run in **user mode**, where privileged instructions are forbidden and only the program's own memory is reachable. A program that tries to step outside its bounds triggers a hardware fault, and the kernel takes over, usually ending the program with a signal such as `SIGSEGV`, the familiar "segmentation fault".

This split is what makes a computer trustworthy: a buggy or malicious program cannot overwrite the kernel or another program's memory, or talk to hardware directly.

### 10.2 System calls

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

### 10.3 Processes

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

### 10.4 Virtual memory

Every address a program uses is a **virtual address**. The processor's **memory management unit** (MMU) translates each one to a **physical address** in RAM using **page tables** the kernel maintains for each process. Memory is managed in **pages**, 4 KiB on x86-64 by default, with larger "huge pages" of 2 MiB or 1 GiB available. The TLB from Chapter 8 caches recent translations so that most accesses need no table walk.

This one mechanism provides a remarkable list of features:

- **Isolation.** Each process has its own page tables, so it cannot even name another process's memory.
- **Protection.** Each page has permission bits, giving the read-only code and non-executable data of Chapter 5, and the unmapped page at address 0 that makes `NULL` dereferences crash.
- **Lazy allocation.** `malloc` of a gigabyte returns instantly. The kernel maps physical pages only when the program first touches each page, through a **page fault**.
- **Copy-on-write.** `fork` does not copy the parent's memory. Parent and child share the same physical pages, marked read-only; only when one of them writes to a page does the kernel copy that page. In our example, the child's write to `counter` triggered exactly one page copy.
- **Shared libraries and memory-mapped files.** The same physical pages of `libc.so` are mapped into every process. `mmap` can map a file into memory so that reading memory reads the file.
- **Swapping.** When RAM runs short, the kernel can write rarely used pages to disk and bring them back on demand, at a heavy cost in speed.

### 10.5 Signals

A **signal** is a small asynchronous notification sent to a process: `SIGINT` when you press Ctrl-C, `SIGSEGV` on an invalid memory access, `SIGTERM` to ask a process to stop, `SIGKILL` to force it, and `SIGCHLD` when a child exits. A process can install a handler with `sigaction` for most signals (not `SIGKILL` or `SIGSTOP`). Handlers run at arbitrary moments in the middle of other code, so they must be tiny; the safe pattern is to set a flag of type `volatile sig_atomic_t` and check it in the main loop.

### 10.6 Summary

- The kernel runs in privileged mode; programs ask it for services through system calls.
- System calls cost tens to hundreds of nanoseconds, far more than function calls.
- `fork` copies a process, `exec` replaces its program and `wait` collects its result.
- Virtual memory gives each process a private address space made of pages.
- Copy-on-write, lazy allocation and shared libraries all come from paging.

### Exercises

1. Run `strace -c` on `ls` and on `python3 -c pass`. Which system calls dominate each?
2. Remove the `fflush(stdout)` before `fork` in `processes.c` and redirect the output to a file. What changes, and why?
3. Write a tiny shell: a loop that reads a command line, splits it into words, and runs it with `fork`, `execvp` and `waitpid`. Print the exit status of each command.
4. Write a program that `malloc`s 1 GiB, touches one byte per page, and reports elapsed time and the change in `ru_maxrss` from `getrusage`. Compare with touching no pages.
5. Install a `SIGINT` handler that sets a flag, and write a loop that counts until the flag is set, then prints the count and exits cleanly.
6. (Harder) Use `mmap` to map a text file into memory and count its lines without calling `read`. Compare the speed with a `read`-based version on a large file.

## Chapter 11. Files and I/O

Unix has a famous design rule: everything is a file. Regular files, terminals, pipes between programs, network connections and many devices are all used through the same small set of system calls: `open`, `read`, `write` and `close`. This chapter covers that interface, the buffering layer the C library puts on top of it, and the plumbing that lets programs be connected together.

### 11.1 File descriptors

When a process opens a file, the kernel returns a **file descriptor**: a small non-negative integer that indexes a per-process table of open files. Each entry points to a kernel object recording the file, the current read/write position (the **offset**) and the mode it was opened in. Every process starts with three descriptors already open:

| Descriptor | Name | Default |
| --- | --- | --- |
| 0 | Standard input (`STDIN_FILENO`) | Keyboard |
| 1 | Standard output (`STDOUT_FILENO`) | Terminal |
| 2 | Standard error (`STDERR_FILENO`) | Terminal |

New descriptors take the lowest free number. A process has a limit on open descriptors (often 1,024 by default, see `ulimit -n`), so closing files you no longer need matters in long-running programs.

### 11.2 The system calls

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

### 11.3 Worked example: buffer size and system calls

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

### 11.4 Buffered I/O with stdio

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

### 11.5 Redirection and pipes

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

### 11.6 Other kinds of I/O in brief

- **Memory-mapped files.** `mmap` maps a file into the address space, so reading memory reads the file through the page cache (Chapter 10).
- **Non-blocking I/O and event loops.** With `O_NONBLOCK`, calls return at once with `EAGAIN` instead of waiting. `poll` and Linux's `epoll` let one thread wait on thousands of descriptors and handle whichever is ready; that is how high-performance servers and runtimes such as Node.js work.
- **Asynchronous I/O.** Linux's `io_uring` lets a program submit batches of I/O requests through shared memory rings and collect completions later, avoiding a system call per operation.

### 11.7 Summary

- Files, pipes, terminals and sockets are all used through file descriptors.
- `read` and `write` can transfer less than asked; loop, and handle `EINTR`.
- System calls are expensive, so buffer: 4 KiB or more per call.
- `stdio` buffers for you; flush when timing matters.
- `dup2` and `pipe` let programs be connected without knowing it.

### Exercises

1. Write `mycat`, which copies each file named on the command line to standard output, or standard input if none are given. Report errors with the file name and `strerror(errno)`.
2. Write a program that opens a file with `O_APPEND`, forks, and has parent and child each append 1,000 lines. Check that no lines are lost or interleaved mid-line. Then remove `O_APPEND` and use `lseek` to the end before each write, and explain the difference.
3. Write `tail -n N`: print the last N lines of a file, using `lseek` to read from the end in blocks.
4. Extend `pipeline.c` into a two-stage pipeline equivalent to `ls / | sort -r`, with two children and one pipe.
5. Measure `fprintf(stdout, ...)` of a million short lines to a terminal and to a file (`./prog > out.txt`). Explain the difference using buffering modes.
6. (Harder) Implement a safe "save file" function that writes to a temporary file in the same directory, calls `fsync`, and then `rename`s it over the target.

## Chapter 12. Threads and Concurrency

Processor clock speeds stopped rising quickly in the mid-2000s, and chip makers added more cores instead. A laptop today has eight or more cores and a server can have hundreds. To use them, a program must do several things at once. **Threads** are the most direct way: multiple flows of execution inside one process, sharing its memory. Sharing memory is what makes threads powerful, and also what makes them the hardest topic in this book.

### 12.1 Threads versus processes

A thread has its own registers, stack and instruction pointer, but shares everything else with the other threads of its process: the heap, globals, code and open files. Compared with processes, threads are cheaper to create and switch between, and can communicate simply by reading and writing shared data. The cost is that nothing stops one thread from corrupting data another thread is using.

On Linux and other Unix systems, C programs use **POSIX threads** (pthreads). C11 also added a standard `<threads.h>` with similar functions, but pthreads remains more widely used. Compile and link with `-pthread`.

```c
pthread_t t;
pthread_create(&t, NULL, worker, arg);   /* start worker(arg) in a new thread */
pthread_join(t, &result);                /* wait for it to finish */
```

### 12.2 Data races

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

### 12.3 Mutexes

A **mutex** (mutual exclusion lock) protects a **critical section**: code that only one thread may run at a time. `pthread_mutex_lock` waits until the mutex is free and takes it; `pthread_mutex_unlock` releases it. Every access to the shared data must happen while holding the same mutex, readers included.

Mutexes are simple and general, but they bring their own problems:

- **Contention.** Threads waiting for a lock do no useful work. Keep critical sections short, and avoid one global lock for everything.
- **Deadlock.** If thread A holds lock 1 and waits for lock 2 while thread B holds lock 2 and waits for lock 1, both wait forever. The standard prevention is to always acquire multiple locks in one fixed global order.
- **Forgetting.** The compiler does not know which lock protects which data. Clang's thread-safety annotations and careful design (keeping data and its lock together in one struct) help.

### 12.4 Atomics and the memory model

C11's `<stdatomic.h>` provides **atomic** types and operations that complete as one indivisible step, even across cores. `atomic_fetch_add` is a single hardware instruction on x86-64 (`lock xadd`), which is why it ran about twice as fast as the mutex here. Atomics are the right tool for simple shared counters and flags, and the building blocks of lock-free data structures.

Atomics also answer a subtler question: in what order do other threads *see* memory writes? Compilers reorder instructions and processors reorder memory operations, both for speed. Without synchronization, another thread may see your writes in a different order from the one in your source code. The **C memory model** defines what is guaranteed. Locking and unlocking a mutex, and atomic operations with the default `memory_order_seq_cst`, create ordering that makes earlier writes visible to the thread that synchronizes next. Weaker orders such as `memory_order_relaxed`, used in the example because only the final total matters, are faster but promise less. Use the defaults unless you have measured a need and understand the rules. Note that `volatile` is **not** a synchronization tool in C; it prevents certain compiler optimizations but provides neither atomicity nor ordering between threads.

### 12.5 Condition variables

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

### 12.6 Finding concurrency bugs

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

### 12.7 False sharing

Threads that write to *different* variables can still slow each other down if those variables sit in the same 64-byte cache line. Each write forces the line to move between cores' caches by the coherence protocol of Chapter 8, a problem called **false sharing**. The fix is to pad or align per-thread data to separate cache lines. Chapter 14 measures it.

### 12.8 Choosing a concurrency model

| Approach | Good for | Watch out for |
| --- | --- | --- |
| Separate processes | Isolation, crash safety | Higher cost to share data |
| Threads with locks | Shared in-memory state | Races, deadlocks |
| Threads with message queues | Pipelines, worker pools | Queue sizing, shutdown |
| Atomics and lock-free structures | Hot counters, low latency | Very hard to get right |
| Event loop with non-blocking I/O | Many network connections | Long tasks block everything |

Prefer the simplest model that meets your needs, share as little as possible, and pass ownership of data between threads through queues rather than sharing it.

### 12.9 Summary

- Threads share their process's memory; that is both their power and their danger.
- Unsynchronized concurrent writes are data races, which are undefined behaviour in C.
- Mutexes protect critical sections; acquire multiple locks in a fixed order.
- Atomics give indivisible operations and memory ordering; `volatile` gives neither.
- Condition variables let threads sleep until a condition changes; wait in a loop.
- ThreadSanitizer finds races that tests miss.

### Exercises

1. Run `counter` ten times and record the plain total each time. Then run it with `taskset -c 0 ./counter`, which pins it to one core. Does the race still lose updates? Why might it lose fewer?
2. Change `add_locked` to take the lock once around the whole loop. What happens to the speed, and what do you lose?
3. Write a program with two mutexes and two threads that deadlock. Then fix it by imposing a lock order.
4. Extend `queue.c` to three producers and three consumers, and check the total with ThreadSanitizer enabled.
5. Parallelize the sum of a 100-million-element array with N threads, each summing its own slice into its own local variable. Measure the speed-up for N = 1, 2, 4 and 8.
6. (Harder) Implement a thread pool: a fixed set of worker threads that take function pointers and arguments from a queue and run them, plus a function that waits until all submitted work is done.

## Chapter 13. Networking and Sockets

A network connection, seen from a C program, is one more file descriptor. You write bytes into it on one machine and read them out on another. Between those two calls sits a stack of protocols that splits your data into packets, routes them across the world, recovers from losses and reassembles them in order. This chapter explains that stack just enough to use it well, then builds a working client and server with the **sockets** API that every operating system provides.

### 13.1 Layers

Networking is organized in layers, each relying on the one below and hiding its details from the one above.

| Layer | Job | Examples |
| --- | --- | --- |
| Application | What the bytes mean | HTTP, DNS, SSH, TLS-wrapped protocols |
| Transport | Delivery between programs, identified by port | TCP, UDP, QUIC (over UDP) |
| Network | Delivery between machines, across networks | IPv4, IPv6 |
| Link | Delivery across one physical network | Ethernet, Wi-Fi |

Data from an application gets a TCP header, then an IP header, then an Ethernet header, and is sent as a **packet**. Each router along the way looks only at the IP header to decide where to forward it. At the destination the headers are removed in reverse order and the bytes are handed to the right program.

### 13.2 Addresses, ports and names

An **IP address** identifies a machine's network interface. IPv4 addresses are 32 bits, written as four bytes such as `192.0.2.10`; there are only about 4.3 billion of them, so most home and office devices share one public address through network address translation. IPv6 addresses are 128 bits, written in hex such as `2001:db8::10`. The address `127.0.0.1` (IPv6 `::1`) is **loopback**: it always means "this machine" and never leaves it.

A **port** is a 16-bit number that identifies a program on a machine. Servers listen on well-known ports, such as 443 for HTTPS and 22 for SSH; clients get a temporary port from the kernel. A connection is identified by four values: source address and port, destination address and port.

People use names, not numbers. The **Domain Name System** (DNS) translates names such as `example.com` into addresses. In C you call `getaddrinfo`, which consults DNS, the local `hosts` file and other sources, and returns a list of addresses ready to pass to `connect`. It handles IPv4 and IPv6 alike, so programs that use it work on both.

### 13.3 TCP and UDP

The two classic transport protocols make very different promises.

- **TCP** (Transmission Control Protocol) provides a reliable, ordered **byte stream** between two programs. It numbers every byte, retransmits lost packets, discards duplicates, and slows down when the network is congested. Setting up a connection takes a three-way handshake (SYN, SYN-ACK, ACK), one network round trip before any data flows. Web pages, email, file transfers and SSH use TCP.
- **UDP** (User Datagram Protocol) sends independent **datagrams** with no guarantees: they may be lost, duplicated or arrive out of order. In exchange it adds no handshake and no waiting for retransmissions. DNS queries, video calls, games and the QUIC protocol under HTTP/3 use UDP, building whatever reliability they need on top.

The most important property of TCP for programmers is that it is a stream, not a sequence of messages. If you send 100 bytes, the receiver may get them in one `recv` call, or in several, or merged with the next `send`. Message boundaries are your job: use a delimiter such as a newline, or put a length in front of each message.

### 13.4 The sockets API

A **socket** is the endpoint of a connection, represented by a file descriptor. A TCP server and client go through these steps:

| Server | Client |
| --- | --- |
| `socket()`: create the endpoint | `getaddrinfo()`: look up the server's address |
| `bind()`: attach it to an address and port | `socket()`: create the endpoint |
| `listen()`: start accepting connections | `connect()`: handshake with the server |
| `accept()`: wait for a client; returns a new descriptor for that connection | |
| `recv()`/`send()` (or `read()`/`write()`) | `send()`/`recv()` |
| `close()` | `close()` |

Addresses are passed as `struct sockaddr_in` (IPv4) or `struct sockaddr_in6` (IPv6), cast to the generic `struct sockaddr *`. Port numbers and IPv4 addresses inside these structs must be in **network byte order**, which is big-endian (Chapter 1). The functions `htons` and `htonl` ("host to network, short/long") convert, and `ntohs` and `ntohl` convert back. On a big-endian machine they do nothing; on x86-64 they swap bytes.

### 13.5 Worked example: an echo server and client

To keep the example self-contained, one program runs the server in a thread and the client in `main`, talking over loopback. The server upper-cases what it receives and sends it back.

```c
/* echo.c: a TCP server and client in one program, talking over loopback.
   The server thread upper-cases each line it receives and sends it back. */
#define _POSIX_C_SOURCE 200809L
#include <arpa/inet.h>
#include <ctype.h>
#include <netdb.h>
#include <netinet/in.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static int send_all(int fd, const char *buf, size_t n) {
    while (n > 0) {                          /* send may be partial, like write */
        ssize_t s = send(fd, buf, n, 0);
        if (s <= 0) return -1;
        buf += s;
        n -= (size_t)s;
    }
    return 0;
}

static void *server(void *arg) {
    int listener = *(int *)arg;
    int conn = accept(listener, NULL, NULL); /* wait for one client */
    char buf[256];
    ssize_t n;
    while ((n = recv(conn, buf, sizeof buf, 0)) > 0) {   /* 0: client closed */
        for (ssize_t i = 0; i < n; i++) buf[i] = (char)toupper((unsigned char)buf[i]);
        send_all(conn, buf, (size_t)n);
    }
    close(conn);
    return NULL;
}

int main(void) {
    /* 1. Server side: socket, bind to 127.0.0.1 on any free port, listen. */
    int listener = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(0);                         /* 0 = let the kernel choose */
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);    /* 127.0.0.1 */
    if (listener < 0 || bind(listener, (struct sockaddr *)&addr, sizeof addr) < 0 ||
        listen(listener, 8) < 0) {
        perror("server setup");
        return 1;
    }
    socklen_t len = sizeof addr;
    getsockname(listener, (struct sockaddr *)&addr, &len);
    char port[8];
    snprintf(port, sizeof port, "%d", ntohs(addr.sin_port));
    printf("server listening on 127.0.0.1:%s (port bytes in network order: %02x %02x)\n",
           port, ((unsigned char *)&addr.sin_port)[0], ((unsigned char *)&addr.sin_port)[1]);
    pthread_t t;
    pthread_create(&t, NULL, server, &listener);

    /* 2. Client side: resolve the name with getaddrinfo, then connect. */
    struct addrinfo hints = {0}, *res;
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    int err = getaddrinfo("localhost", port, &hints, &res);
    if (err != 0) {
        fprintf(stderr, "getaddrinfo: %s\n", gai_strerror(err));
        return 1;
    }
    char ip[INET_ADDRSTRLEN];
    inet_ntop(AF_INET, &((struct sockaddr_in *)res->ai_addr)->sin_addr, ip, sizeof ip);
    printf("client: localhost resolved to %s\n", ip);
    int sock = socket(res->ai_family, res->ai_socktype, res->ai_protocol);
    if (sock < 0 || connect(sock, res->ai_addr, res->ai_addrlen) < 0) {
        perror("connect");
        return 1;
    }
    freeaddrinfo(res);

    /* 3. Talk: send each line and read the reply. */
    const char *lines[] = {"hello, network\n", "bytes in, bytes out\n"};
    for (int i = 0; i < 2; i++) {
        send_all(sock, lines[i], strlen(lines[i]));
        char reply[256];
        size_t got = 0, want = strlen(lines[i]);
        while (got < want) {                          /* TCP is a byte stream: */
            ssize_t n = recv(sock, reply + got, want - got, 0);   /* loop for all */
            if (n <= 0) break;
            got += (size_t)n;
        }
        printf("sent: %.*s  got: %.*s", (int)want - 1, lines[i], (int)got, reply);
    }
    close(sock);                                      /* server sees end of stream */
    pthread_join(t, NULL);
    close(listener);
    return 0;
}
```

```text
server listening on 127.0.0.1:39989 (port bytes in network order: 9c 35)
client: localhost resolved to 127.0.0.1
sent: hello, network  got: HELLO, NETWORK
sent: bytes in, bytes out  got: BYTES IN, BYTES OUT
```

Points to notice:

- Binding to port 0 asks the kernel for any free port; `getsockname` then tells us which one we got. Real servers bind to a fixed, published port.
- The port's bytes in the struct come out with the most significant byte first: port 39989 is 0x9C35, stored as `9c 35`. That is network byte order, the reverse of how x86-64 stores a native integer.
- The client used `getaddrinfo` to turn the name `localhost` into an address rather than hard-coding `127.0.0.1`. The same code would connect to any host name on the internet.
- Both sides loop on partial transfers. `send_all` loops until every byte is sent, and the client keeps calling `recv` until it has the whole reply, because TCP is a byte stream.
- When the client closes its socket, the server's `recv` returns 0, meaning the other side has finished, and the server thread exits cleanly.

### 13.6 Serving many clients

The server above handles one client and stops. Real servers handle thousands at once, in one of a few patterns:

- **A process per connection**: `fork` after `accept`. Simple and robust, since a crash affects only one client, but each process costs memory.
- **A thread per connection**, or a pool of worker threads fed by a queue (Chapter 12). Efficient for moderate numbers of clients.
- **An event loop**: one thread with non-blocking sockets and `epoll` (Linux), `kqueue` (BSD and macOS) or IOCP (Windows), reacting to whichever sockets are ready. This is how nginx, Redis and Node.js handle very many connections with little memory.

Production servers also set socket options such as `SO_REUSEADDR` (so a restarted server can bind its port immediately), apply timeouts so a stalled client cannot hold a connection forever, and treat every byte received as untrusted input.

### 13.7 Latency and the speed of light

Network performance is ruled by **latency** (how long one round trip takes) as much as by **bandwidth** (bytes per second). Light in optical fibre travels about 200,000 km per second, so a round trip between London and New York, about 5,600 km each way, cannot take less than roughly 56 ms, and real routes are longer. A connection inside one data centre takes well under a millisecond per round trip. Every protocol step that waits for a reply, such as the TCP handshake and the TLS handshake that HTTPS adds on top, multiplies this cost. That is why protocols such as TLS 1.3 and QUIC work hard to cut round trips, and why sending fewer, larger requests often beats sending many small ones.

### 13.8 Security in brief

Data crossing a network can be read or altered by anyone on the path. **TLS** (Transport Layer Security) encrypts and authenticates a TCP connection and is what puts the S in HTTPS. In C you use a library such as OpenSSL, BoringSSL or wolfSSL rather than writing cryptography yourself. Network code is also a prime attack surface: a server that copies a length from a packet into `memcpy` without checking it has the classic buffer overflow of Chapter 6, reachable from anywhere in the world.

### 13.9 Summary

- Networking is layered: link, network (IP), transport (TCP or UDP), application.
- Addresses identify machines, ports identify programs, DNS maps names to addresses.
- TCP gives a reliable ordered byte stream; UDP gives fast unreliable datagrams.
- Sockets are file descriptors: `socket`, `bind`, `listen`, `accept` on the server; `getaddrinfo`, `connect` on the client.
- Convert ports and addresses to network byte order; loop on partial sends and receives.
- Round-trip latency, bounded by the speed of light, often matters more than bandwidth.

### Exercises

1. Split `echo.c` into a separate server and client program that take the port as an argument. Connect to your server with `nc localhost PORT` as well.
2. Make the server handle many clients by forking a child for each accepted connection. Reap children with `waitpid(-1, NULL, WNOHANG)` or by ignoring `SIGCHLD`.
3. Design a length-prefixed protocol: each message is a 4-byte length in network byte order followed by the bytes. Write `send_msg` and `recv_msg` functions and test them with messages of 0 bytes, 1 byte and 1 MB.
4. Write a tiny HTTP client that connects to a web server on port 80, sends `GET / HTTP/1.0` with a `Host` header, and prints the status line of the response. (Use a site that still serves plain HTTP, or a local server such as `python3 -m http.server`.)
5. Rewrite the client to use `AF_UNSPEC` in `getaddrinfo` and try each returned address in turn until one connects. Test it against `localhost`, which may resolve to both `::1` and `127.0.0.1`.
6. (Harder) Rewrite the server as a single-threaded event loop using `poll` or `epoll`, handling at least 100 simultaneous clients.

## Chapter 14. Performance: Measuring and Optimizing

Everything in this book comes together when a program is too slow. The cause might be an algorithm with the wrong complexity, cache misses, mispredicted branches, system calls in a tight loop, contention between threads, or simply a missing compiler flag. This chapter is about finding which, and fixing it without breaking the program.

### 14.1 Measure first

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

### 14.2 Profiling

A **profiler** tells you where a program spends its time, so you know what to optimize. On Linux the standard tool is **`perf`**:

```bash
perf stat ./prog            # cycles, instructions, IPC, cache and branch misses
perf record -g ./prog       # sample where time goes, with call stacks
perf report                 # browse the hottest functions
```

`perf stat` shows the hardware counters behind the effects in Chapters 7 and 8: instructions per cycle, cache misses and branch mispredictions. A low IPC with many cache misses points at memory layout; many branch misses point at unpredictable branches. Other tools include `gprof`, Valgrind's `callgrind` and `cachegrind` (slow but precise and needing no special permissions), Intel VTune, AMD uProf and Apple Instruments. Brendan Gregg's **flame graphs** turn `perf` samples into a picture where the widest bars are the hottest code paths.

### 14.3 The order of attack

When the profile shows a hot spot, work through the options roughly in this order, because the earlier ones usually give the biggest wins:

1. **Algorithm and data structure.** An O(n log n) sort beats a micro-optimized O(n²) one for any large n. See the *Data Structures and Algorithms* book.
2. **Do less work.** Avoid repeated computation, cache results, stop early, and batch system calls (Chapter 11).
3. **Memory layout.** Make access sequential and data compact (Chapter 8).
4. **Compiler help.** Optimization flags, and code the compiler can vectorize.
5. **Parallelism.** Threads or processes across cores (Chapter 12), once the single-core version is efficient.
6. **Micro-tuning.** Branch layout, intrinsics, hand-written SIMD. Rarely needed and hard to maintain.

### 14.4 Worked example: compiler flags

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

### 14.5 Worked example: data layout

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

### 14.6 Worked example: false sharing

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

### 14.7 A performance checklist

| Symptom | Likely cause | Remedy | Chapter |
| --- | --- | --- | --- |
| Time grows faster than input | Algorithm complexity | Better algorithm or data structure | DSA book |
| High system time, many small I/O calls | Unbuffered I/O | Larger buffers, `stdio`, batching | 11 |
| Low IPC, many cache misses | Scattered memory access | Sequential layout, SoA, blocking | 8 |
| Many branch misses | Unpredictable branches | Sort data, branchless code | 7 |
| Threads do not scale | Lock contention or false sharing | Finer locks, per-thread data, padding | 12, 14 |
| Slow startup | Dynamic linking, page faults | Fewer libraries, lazy loading | 9, 10 |
| Fast in tests, slow in production | Different data, cold caches | Profile with real workloads | 14 |

### 14.8 Where to go next

You now have a working model of the whole machine, from bits to sockets. Good next steps:

- Read *Computer Systems: A Programmer's Perspective* by Bryant and O'Hallaron for a deeper treatment of nearly every chapter here, and *Operating Systems: Three Easy Pieces* by Arpaci-Dusseau and Arpaci-Dusseau (free online) for operating systems.
- Write a small project that touches several layers: a key-value store with a network protocol, a memory allocator, a shell, or a simple HTTP server.
- Read real systems code: the Redis, SQLite or Lua source trees are well-written C of manageable size.
- Continue to the *AI Hardware and On-Device AI* book to see how these ideas scale to GPUs and accelerators, and *Building AI Systems* for serving and inference optimization.

### 14.9 Summary

- Measure optimized builds, repeat runs, and use a profiler before changing code.
- Fix algorithms first, then work, then memory layout, then compiler flags, then parallelism.
- Optimization flags can change floating-point results; test correctness as well as speed.
- Struct-of-arrays layout and cache-line padding gave 5× and 8× speed-ups in our tests with no change to the arithmetic.

### Exercises

1. Run `perf stat` on the random and sorted runs of `branch.c` from Chapter 7 and compare the branch-miss counts. (You may need to install `perf` and adjust `/proc/sys/kernel/perf_event_paranoid`.)
2. Change `optlevels.c` to accumulate in `double`. How do the speed and the result change at each optimization level?
3. Implement Kahan summation for the dot product and compare its accuracy and speed with the plain and `-ffast-math` versions.
4. Remove `_Alignas(64)` from `false_sharing.c` but keep each counter in its own struct. What is the size of the array now, and how fast does it run?
5. Profile the `vec.c` program from Chapter 5 with one million and one hundred million pushes. Where does the time go?
6. (Harder) Take the blocked matrix multiplication from Chapter 8's exercises and parallelize it with threads. Measure the speed-up on 1, 2 and 4 cores, then use `perf stat` to explain why it is or is not linear.

## Appendices

### Appendix A. Glossary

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

### Appendix B. Hints for selected exercises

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

### Appendix C. How the examples were tested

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

### Appendix D. References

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

