# Chapter 4. Pointers


A pointer is a variable that holds a memory address. That one idea explains how C passes data to functions, walks arrays and strings, builds linked structures and calls code chosen at run time. Pointers have a reputation for being hard, but the rules are few. The difficulty is that C does not stop you breaking them.

## 4.1 Addresses and the two operators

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

## 4.2 Passing by reference

C passes arguments by value, so a function cannot change its caller's variables directly. Passing a pointer gets around this: the function receives a copy of the address, and through that address it can change the original. `swap(&x, &y)` in the example below is the classic case.

The same mechanism lets a function return more than one result. Functions such as `strtol` return their main result normally and report extra information, such as where parsing stopped, through pointer arguments.

## 4.3 Pointer arithmetic

Adding an integer to a pointer moves it by that many *elements*, not bytes. If `p` points to `a[0]` in an `int` array, `p + 2` points to `a[2]`, which is 8 bytes further on. Subtracting two pointers into the same array gives the number of elements between them, as a `ptrdiff_t`.

Array indexing is defined in terms of pointer arithmetic: `a[i]` means exactly `*(a + i)`. That is why `i[a]` also works, though nobody should write it. Pointer arithmetic is only valid within one array (plus one position past its end). Comparing or subtracting pointers into different objects is undefined.

## 4.4 Pointers to pointers

A pointer can point to another pointer. You need this when a function must change *which address* the caller's pointer holds, not just the data it points to. In the example, `next_word` takes a `const char **cursor` so it can advance the caller's position in a string. Other common uses are arrays of strings (`char *argv[]`, which decays to `char **`) and functions that allocate memory and hand it back through a parameter.

## 4.5 const and pointers

`const` can apply to the data or to the pointer, and the position decides which:

| Declaration | Can change the data? | Can change the pointer? |
| --- | --- | --- |
| `int *p` | Yes | Yes |
| `const int *p` | No | Yes |
| `int *const p` | Yes | No |
| `const int *const p` | No | No |

Read declarations right to left: `const int *p` is "p is a pointer to an int that is const". Mark pointer parameters `const` whenever a function only reads through them. It documents intent and lets the compiler catch mistakes.

## 4.6 void pointers and function pointers

A `void *` is a pointer with no type: it can hold the address of any object, but you must convert it to a real pointer type before dereferencing. `malloc` returns `void *`, and generic library functions such as `qsort` and `memcpy` take `void *` parameters so they can work on any type.

A **function pointer** holds the address of a function. The syntax is awkward, `int (*cmp)(const void *, const void *)`, but the idea is simple: you can pass behaviour as data. `qsort` sorts any array because you pass it a comparison function. Function pointers are how C implements callbacks, plugin interfaces and the dispatch tables at the heart of operating systems and interpreters.

## 4.7 NULL and invalid pointers

`NULL` is a pointer that points to nothing. Functions return it to signal "no result" or failure. Dereferencing `NULL` is undefined behaviour; on Linux and macOS it crashes with a segmentation fault, because the operating system deliberately leaves the lowest page of memory unmapped (Chapter 10).

Worse are **dangling pointers**, which hold the address of memory that has been freed or of a local variable whose function has returned. They look valid, and reading through them may even appear to work. Chapter 6 shows how to catch them.

## 4.8 Worked example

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

## 4.9 Summary

- A pointer holds an address; `&` takes one and `*` follows one.
- Passing a pointer lets a function change the caller's data.
- Pointer arithmetic counts in elements, and `a[i]` is `*(a + i)`.
- Use `const` on pointers to data you only read.
- `void *` is generic data; function pointers pass behaviour.
- Never dereference `NULL` or a pointer to memory that no longer exists.

## Exercises

1. Write `void min_max(const int *a, size_t n, int *min, int *max)` that returns both results through pointers. What should it do when `n` is 0?
2. Rewrite `my_strlen` from Chapter 3 using only pointer arithmetic, with no index variable.
3. Write `void split_once(const char *s, char sep, const char **rest)` that sets `*rest` to the character after the first `sep`, or to `NULL` if there is none.
4. Use `qsort` to sort an array of `struct reading` from Chapter 3 by `value`, then by `sensor` for equal values.
5. Build a tiny command dispatcher: an array of structs, each holding a command name and a function pointer, and a loop that reads a command and calls the matching function.
6. (Harder) Write a generic `void *find(const void *base, size_t n, size_t size, const void *key, int (*cmp)(const void *, const void *))` that does a linear search, in the style of `qsort`.
