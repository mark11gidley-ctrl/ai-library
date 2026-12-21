# Chapter 9. From Source Code to Running Program


Typing `gcc -o prog prog.c` hides four separate programs working in sequence: the preprocessor, the compiler, the assembler and the linker. When the program starts, a fifth, the loader, sets it up in memory. Knowing what each stage does turns cryptic build errors into obvious ones and explains how large programs are split into files and libraries.

## 9.1 The four stages

| Stage | Tool | Input → output | GCC flag to stop after it |
| --- | --- | --- | --- |
| Preprocess | `cpp` | `.c` → expanded C text | `-E` |
| Compile | `cc1` | C → assembly (`.s`) | `-S` |
| Assemble | `as` | assembly → object file (`.o`) | `-c` |
| Link | `ld` | object files + libraries → executable | (default) |

The **preprocessor** handles every line starting with `#`. It pastes in the contents of `#include` files, replaces `#define` macros textually, and keeps or drops code inside `#if`/`#ifdef`. It knows nothing about C types or syntax; it is a text processor.

The **compiler** proper parses the C, checks types, optimizes and emits assembly, as we saw in Chapter 7. The **assembler** turns assembly into machine code inside an **object file**. The object file is incomplete: it contains code that calls functions and uses variables whose addresses are not yet known. The **linker** combines object files and libraries, decides where every function and variable will live, and patches in the final addresses.

## 9.2 Splitting a program into files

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

## 9.3 Worked example: each stage by hand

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

## 9.4 Static and shared libraries

A **library** packages object files for reuse.

- A **static library** (`libname.a`) is an archive of object files made with `ar`. The linker copies the pieces the program needs into the executable. The result is self-contained, but every program carries its own copy, and fixing a bug in the library means relinking every program.
- A **shared library** (`libname.so` on Linux, `.dylib` on macOS, `.dll` on Windows) is loaded at run time and shared by all programs using it. A security fix to the C library reaches every program after one update. The code must be compiled as **position-independent code** (`-fPIC`) because each process may load it at a different address.

`-L.` adds the current directory to the linker's search path and `-lgeometry` asks for `libgeometry`. When both a `.a` and a `.so` exist, the linker prefers the shared one. `ldd` shows which shared libraries a program will load. Our `shapes_shared` needs `libgeometry.so`, the C library `libc.so.6`, the maths library and `ld-linux-x86-64.so.2`, which is the **dynamic loader** itself. The `linux-vdso.so.1` entry is a small library the kernel maps into every process to make some system calls, such as reading the clock, faster.

Because these programs are tiny, the three executables are nearly the same size. With a large library the static version would be much bigger.

## 9.5 Loading and running

An executable on Linux is an **ELF** file (Executable and Linkable Format): headers describing the segments to load and their permissions, followed by code and data. macOS uses Mach-O and Windows uses PE, with the same ideas.

When you run a program, the kernel's `execve` system call reads the ELF headers and maps the segments into a new address space, giving the regions of Chapter 5. For a dynamically linked program it also maps the dynamic loader, which runs first: it finds and maps each shared library, then resolves the program's references into them. Calls to library functions usually go through a small table, the **procedure linkage table** (PLT), whose entries are filled in on first use or at startup. Finally control reaches the C runtime's `_start` code, which sets up `argc` and `argv` and calls `main`. When `main` returns, the runtime flushes `stdio` buffers and calls `exit`.

Modern executables are usually built as **position-independent executables** (PIE), so that ASLR can place the program itself at a random address. Running `file shapes` on our program reports `ELF 64-bit LSB pie executable, x86-64`.

## 9.6 Build automation with Make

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

## 9.7 Summary

- Building a C program means preprocessing, compiling, assembling and linking.
- Headers declare interfaces; exactly one source file defines each function or global.
- `static` makes a name private to its file.
- "Undefined reference" is a linker error: an object file or library is missing.
- Static libraries are copied into executables; shared libraries are loaded at run time.
- Make rebuilds only what changed.

## Exercises

1. Run `gcc -save-temps -c main.c` and look at the `.i` and `.s` files it leaves behind. How many lines does the preprocessed file have?
2. Fix the evaluation-order bug in `main.c` and confirm it prints 4 calls.
3. Remove `static` from `EPSILON` and define another global called `EPSILON` in `main.c`. What error do you get, and from which stage?
4. Add a `triangle_area` function to the geometry module and a test program for it. Extend the Makefile so `make test` builds and runs the test.
5. Use `objdump -d shapes_shared` to find the call to `polygon_perimeter`. Where does it jump to?
6. (Harder) Write a program that loads `libgeometry.so` at run time with `dlopen` and `dlsym`, looks up `distance` by name and calls it. This is how plugin systems work.
