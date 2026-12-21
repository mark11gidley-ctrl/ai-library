# Chapter 3. Arrays, Strings and Structs


C has only a few ways to group data: arrays, which hold many values of one type side by side, and structs, which hold named fields of different types. Strings are not a separate type at all; they are arrays of `char` with a zero byte at the end. Because these are thin layers over raw memory, understanding them means understanding exactly where each byte sits.

## 3.1 Arrays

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

## 3.2 Strings

A C string is a sequence of `char` ending in a **null terminator**, the byte value 0 (written `'\0'`). The string `"hello"` takes six bytes. Every string function relies on that terminator to find the end, so a missing terminator makes them run off into unrelated memory.

The `<string.h>` library provides the basics: `strlen` (length without the terminator), `strcmp` (compare), `strchr` (find a character), `strstr` (find a substring), `memcpy` and `memmove` (copy bytes) and `memset` (fill bytes).

Copying strings safely is the hard part. `strcpy` and `strcat` write without knowing how big the destination is, and have caused countless security holes. Prefer `snprintf`, which takes the buffer size, always writes a terminator and returns the length it *wanted* to write, so you can detect truncation. C23 adds `strdup` and `strndup` to the standard library; they were already available on POSIX systems.

String literals such as `"hello"` live in read-only memory. Writing to one, for example through `char *s = "hello"; s[0] = 'J';`, is undefined behaviour and normally crashes. If you need a modifiable copy, declare an array: `char s[] = "hello";`.

## 3.3 Structs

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

## 3.4 Alignment and padding

Processors read memory most efficiently when a value of size k sits at an address that is a multiple of k. This is called **alignment**. On x86-64 a 4-byte `int32_t` wants a 4-byte boundary and an 8-byte `double` an 8-byte boundary. Some architectures fault on misaligned access; x86-64 tolerates it but may be slower.

To keep every field aligned, the compiler inserts invisible **padding** bytes between fields and at the end of the struct. The struct above has 1 + 4 + 1 = 6 bytes of data but takes 12 bytes: three bytes of padding after `sensor` so that `value` starts at offset 4, and three after `unit` so that arrays of the struct keep `value` aligned. Ordering fields from largest to smallest usually removes most padding. With millions of structs in memory, or structs sent over a network, this matters.

## 3.5 Worked example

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

## 3.6 Unions and enums in brief

A **union** is like a struct whose fields share the same storage; it is as large as its largest member. Unions save space when a value is one of several types, usually paired with a tag field that says which. An **enum** gives names to integer constants, such as `enum color { RED, GREEN, BLUE };`, and makes `switch` statements self-documenting.

## 3.7 Summary

- Arrays are contiguous, fixed-size and unchecked; passing one to a function passes a pointer.
- Strings are `char` arrays ending in `'\0'`; use `snprintf` for safe formatting and copying.
- Structs group fields; the compiler adds padding to keep fields aligned.
- Order struct fields from largest to smallest to reduce padding.

## Exercises

1. Write `void reverse(int *a, size_t n)` that reverses an array in place, and test it on arrays of length 0, 1, 2 and 7.
2. Implement your own `size_t my_strlen(const char *s)` and `int my_strcmp(const char *a, const char *b)`. Compare their results with the library versions on ten test strings.
3. Write a function that counts words in a string, where words are separated by any amount of whitespace (use `isspace` from `<ctype.h>`).
4. Define a struct for a 2D point with `double` coordinates and write functions that compute distance and midpoint, taking pointers to `const` points.
5. Design a struct with a `char`, a `double`, a `short` and an `int`. Predict its size and offsets, then check with `sizeof` and `offsetof`. Reorder the fields to minimize the size.
6. (Harder) Write a tagged union `struct value` that can hold an `int`, a `double` or a short string, plus a function that prints whichever it holds.
