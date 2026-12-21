# Chapter 1. Bits, Bytes and Numbers


A computer stores everything as bits, and the meaning of a bit pattern comes entirely from how a program chooses to read it. The same 32 bits can be a whole number, a fraction, four letters or a machine instruction. This chapter shows the standard encodings so that the rest of the book has solid ground to stand on.

## 1.1 Bits and bytes

A **bit** is a single 0 or 1. Hardware stores bits as voltages, charges or magnetic states, but software only ever sees the two values. Eight bits make a **byte**, the smallest unit of memory that has its own address on every mainstream machine.

With n bits you can make 2^n different patterns. One byte gives 256 patterns, 16 bits give 65,536, 32 bits about 4.3 billion and 64 bits about 1.8 × 10^19. Everything that follows is a choice about which value each pattern stands for.

## 1.2 Binary and hexadecimal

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

## 1.3 Unsigned integers

An **unsigned** integer of n bits reads the pattern as a plain binary number, so it covers 0 to 2^n − 1. An 8-bit unsigned value runs from 0 to 255.

When an unsigned result does not fit, C keeps only the low n bits. Mathematically, unsigned arithmetic is done **modulo 2^n**. In 8 bits, 250 + 10 = 260, and 260 mod 256 = 4. This wraparound is defined behaviour in C and is used deliberately in hashing and checksums. It is also a classic source of bugs, for example when a loop counter counts down past zero.

## 1.4 Signed integers and two's complement

Every mainstream processor stores signed integers in **two's complement**, and the C23 standard finally requires it. In n-bit two's complement, the top bit has weight −2^(n−1) instead of +2^(n−1). For 8 bits:

- `00000101` = 5
- `11111011` = −128 + 64 + 32 + 16 + 8 + 2 + 1 = −5
- `11111111` = −1
- `10000000` = −128, the most negative value

The range is −2^(n−1) to 2^(n−1) − 1, which is −128 to 127 for 8 bits. There is one more negative number than positive, which is why `abs(INT_MIN)` cannot be represented.

To negate a number, flip every bit and add 1. For 5: `00000101` → `11111010` → `11111011`. The beauty of the scheme is that addition hardware does not need to know whether numbers are signed: the same adder circuit gives correct bit patterns for both readings.

There is one sharp difference from unsigned types. In C, **signed overflow is undefined behaviour**. If `int` arithmetic exceeds `INT_MAX`, the standard says nothing about what happens, and optimizing compilers assume it never does. Chapter 6 shows the consequences.

## 1.5 Byte order

A 32-bit integer occupies four bytes, and machines disagree about which byte goes first. A **little-endian** machine (x86-64, and ARM as normally configured) stores the least significant byte at the lowest address. A **big-endian** machine stores the most significant byte first. Network protocols use big-endian, which is why Chapter 13 needs conversion functions such as `htons`.

Byte order only matters when you look at the individual bytes of a multi-byte value: when you write binary files, send data over a network, or reinterpret memory.

## 1.6 Characters and text

Text is stored as numbers too. **ASCII** assigns 0 to 127 to English letters, digits, punctuation and control codes: `'A'` is 65, `'a'` is 97, `'0'` is 48 and newline is 10. In C, a `char` is just a small integer, so `'A' + 1` is 66.

Modern text uses **Unicode**, which assigns a number (a code point) to over 150,000 characters. Its most common encoding, **UTF-8**, stores ASCII characters as one byte and other characters as two to four bytes. UTF-8 is backward-compatible with ASCII, which is a large part of why it won. A C string is a sequence of bytes, so a UTF-8 string with an accented letter has more bytes than characters, and `strlen` counts bytes.

## 1.7 Floating-point numbers

Fractions and very large or small numbers use **floating point**, standardized by IEEE 754. A 64-bit `double` has three fields:

- 1 sign bit
- 11 exponent bits, stored with a bias of 1023
- 52 fraction bits, with an implied leading 1 for normal numbers

The value is (−1)^sign × 1.fraction × 2^(exponent − 1023). A 32-bit `float` has the same layout with 8 exponent bits (bias 127) and 23 fraction bits.

Like scientific notation, this keeps about 15 to 16 significant decimal digits for a `double` and about 7 for a `float`, across an enormous range. It cannot store most decimal fractions exactly. The value 0.1 in binary is 0.000110011001100… repeating forever, so the stored value is the closest `double`, which is slightly more than 0.1. Small errors like this are why `0.1 + 0.2 == 0.3` is false.

The format also has special values: positive and negative zero, positive and negative infinity (from overflow or division by zero), and NaN ("not a number", from operations such as 0/0). NaN is not equal to anything, including itself.

Two rules keep floating-point code honest. Compare with a tolerance, not `==`, when values come from arithmetic. And remember that the gap between neighbouring values grows with magnitude: above 2^24 a `float` can no longer represent every integer.

Machine learning uses even smaller formats such as 16-bit `bfloat16` and 8-bit and 4-bit floats. The *AI Hardware and On-Device AI* book covers them; the principles are the same as here.

## 1.8 Worked example: looking at the bits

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

## 1.9 Summary

- Bits have no meaning until a program chooses an encoding.
- Unsigned n-bit integers cover 0 to 2^n − 1 and wrap modulo 2^n.
- Signed integers use two's complement; signed overflow in C is undefined behaviour.
- x86-64 and most ARM systems are little-endian; networks are big-endian.
- `char` is a small integer; UTF-8 strings can use several bytes per character.
- IEEE 754 floating point gives about 16 significant digits in a `double` and cannot store most decimal fractions exactly.

## Exercises

1. Convert 45, 127 and 300 to binary and hex by hand, then check with `printf("%x")`.
2. Write the 8-bit two's complement patterns for −1, −2, −100 and −128. Why does −128 have no positive partner?
3. Modify `bits.c` to print the bits of a `float` and decode its sign, exponent and fraction fields. Try 1.0f, 0.5f and 3.0f.
4. Write a function `int is_little_endian(void)` without using `memcpy`, by reading the first byte of an `int` through an `unsigned char` pointer.
5. Find the smallest positive integer n for which `(float)n + 1.0f == (float)n`. Explain the answer in terms of the fraction field.
6. Write a loop that sums 0.1 ten million times into a `double` and into a `float`. Compare both results with 1,000,000 and explain the difference.
7. (Harder) Write `size_t utf8_count(const char *s)` that counts code points in a UTF-8 string by counting bytes that are not of the form `10xxxxxx`. Test it on a string containing "naïve".
