# Chapter 12: Build tools


A build tool turns source files into something you can run or ship, and does it repeatably with one command. It also knows what depends on what, so after a small change it rebuilds only what is affected. Even projects that need no compiling benefit from one place that defines "how to test, lint and package this project".

## 12.1 What a build tool does

Every build tool, from Make in 1976 to modern systems, does three things:

1. **Describes targets and their dependencies.** "The program depends on these object files, which depend on these source files."
2. **Decides what is out of date,** usually by comparing timestamps or content hashes.
3. **Runs the minimum set of commands,** in the right order, often in parallel.

| Ecosystem | Common build tools |
| --- | --- |
| C and C++ | Make, CMake with Ninja, Meson, Bazel |
| Java and Kotlin | Gradle, Maven |
| Rust | Cargo |
| Go | `go build` (built in) |
| Python | A build backend (Hatchling, setuptools, uv_build) driven by `uv build` or `python -m build` |
| JavaScript, TypeScript | npm scripts, plus bundlers such as Vite, esbuild and webpack |
| Any language | Make or `just` as a task runner |

## 12.2 Make

Make reads a `Makefile` of **rules**. Each rule names a target, the prerequisites it depends on, and the commands (the recipe) that produce it:

```
target: prerequisites
	recipe command
```

**Recipe lines must start with a tab character, not spaces.** This is Make's most famous trap:

```
$ make -f Makefile.spaces
Makefile.spaces:2: *** missing separator.  Stop.
```

Configure your editor to keep tabs in Makefiles (the EditorConfig rule in Chapter 9 does this).

Here is a complete Makefile for a small C program with two source files, `src/main.c` and `src/mathx.c`, plus a header `src/mathx.h`:

```
CC      := gcc
CFLAGS  := -Wall -Wextra -O2 -MMD -MP
SRC     := $(wildcard src/*.c)
OBJ     := $(SRC:src/%.c=build/%.o)

.PHONY: all run clean

all: build/calc

build/calc: $(OBJ)
	$(CC) $(CFLAGS) -o $@ $^

build/%.o: src/%.c | build
	$(CC) $(CFLAGS) -c -o $@ $<

build:
	mkdir -p build

run: build/calc
	./build/calc

clean:
	rm -rf build

-include $(OBJ:.o=.d)
```

| Piece | Meaning |
| --- | --- |
| `:=` | Define a variable, evaluated once |
| `$(wildcard src/*.c)` | All C files in `src` |
| `$(SRC:src/%.c=build/%.o)` | Rewrite each name, so `src/main.c` becomes `build/main.o` |
| `build/%.o: src/%.c` | A **pattern rule**: how to make any `.o` from the matching `.c` |
| `$@`, `$<`, `$^` | The target, the first prerequisite, all prerequisites |
| `\| build` | An order-only prerequisite: the folder must exist, but its timestamp does not matter |
| `.PHONY` | Targets that are names for actions, not files |
| `-MMD -MP` and `-include` | The compiler writes `.d` files listing which headers each file includes, and Make reads them |

Watch how it rebuilds only what changed (GNU Make 4.3):

```
$ make
mkdir -p build
gcc -Wall -Wextra -O2 -MMD -MP -c -o build/main.o src/main.c
gcc -Wall -Wextra -O2 -MMD -MP -c -o build/mathx.o src/mathx.c
gcc -Wall -Wextra -O2 -MMD -MP -o build/calc build/main.o build/mathx.o
$ make
make: Nothing to be done for 'all'.
$ touch src/mathx.c && make            # one source changed: one compile, one link
gcc -Wall -Wextra -O2 -MMD -MP -c -o build/mathx.o src/mathx.c
gcc -Wall -Wextra -O2 -MMD -MP -o build/calc build/main.o build/mathx.o
$ touch src/mathx.h && make            # the header changed: both files include it
gcc -Wall -Wextra -O2 -MMD -MP -c -o build/main.o src/main.c
gcc -Wall -Wextra -O2 -MMD -MP -c -o build/mathx.o src/mathx.c
gcc -Wall -Wextra -O2 -MMD -MP -o build/calc build/main.o build/mathx.o
$ make run
./build/calc
7 squared is 49
```

The header case is why the `-MMD -MP` lines matter: without them, Make would not know that `main.c` depends on `mathx.h`, and a changed header would leave stale object files. Useful options: `make -n` prints commands without running them, `make -j8` builds up to eight targets in parallel, and `make -B` forces a full rebuild. The [GNU Make manual](https://www.gnu.org/software/make/manual/make.html) is the reference.

## 12.3 Make as a task runner

Make is also popular in projects with nothing to compile, as a menu of standard commands that works the same for everyone and in CI:

```
.PHONY: install lint test check

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest -q

check: lint test
```

`make check` then runs every quality gate. Chapter 15 uses exactly this pattern. [just](https://just.systems/) is a modern alternative designed only as a command runner, without Make's file-timestamp logic and tab rules. In JavaScript projects the `scripts` section of `package.json` plays this role (`npm run lint`, `npm test`).

## 12.4 CMake for C and C++

Hand-written Makefiles do not travel well between compilers and operating systems. **CMake** is a build-system generator: you describe the project once in `CMakeLists.txt`, and CMake generates Makefiles, Ninja files or Visual Studio solutions for whichever platform you are on. It is the de facto standard for portable C and C++ projects.

```
cmake_minimum_required(VERSION 3.20)
project(calc LANGUAGES C)

set(CMAKE_C_STANDARD 17)
add_library(mathx src/mathx.c)
target_include_directories(mathx PUBLIC src)

add_executable(calc src/main.c)
target_link_libraries(calc PRIVATE mathx)

enable_testing()
add_test(NAME runs COMMAND calc)
```

Build out of the source tree, here with the fast Ninja back end (CMake 3.28, Ninja 1.11):

```
$ cmake -S . -B build-cmake -G Ninja       # configure: generate build files
-- Configuring done (0.2s)
-- Generating done (0.0s)
-- Build files have been written to: /home/user/lab/ch12/calc/build-cmake
$ cmake --build build-cmake                # build
[1/4] Building C object CMakeFiles/mathx.dir/src/mathx.c.o
[2/4] Building C object CMakeFiles/calc.dir/src/main.c.o
[3/4] Linking C static library libmathx.a
[4/4] Linking C executable calc
$ ctest --test-dir build-cmake             # run registered tests
1/1 Test #1: runs .............................   Passed    0.00 sec
100% tests passed, 0 tests failed out of 1
```

Modern CMake is **target-based**: properties such as include folders attach to a target (`mathx`) and flow to whatever links it, which keeps large projects manageable. Pass `-DCMAKE_BUILD_TYPE=Debug` or `Release` when configuring with single-configuration generators like Make and Ninja. The [CMake tutorial](https://cmake.org/cmake/help/latest/guide/tutorial/index.html) walks through the rest. Libraries from outside your project are usually brought in with `find_package`, `FetchContent`, or a C++ package manager such as vcpkg or Conan.

## 12.5 Building a Python package

Python code needs no compiling, but it does need **packaging** to be installed elsewhere. A build produces two files: a source distribution (`.tar.gz`) and a **wheel** (`.whl`), a ready-to-install zip. `uv init --package` creates the standard layout with the code under `src/`:

```
$ uv init --package greetpkg && cd greetpkg
$ find . -path ./.git -prune -o -type f -print | sort
./.gitignore
./.python-version
./README.md
./pyproject.toml
./src/greetpkg/__init__.py
```

The generated `pyproject.toml` (author lines omitted) declares the package, a command-line entry point and the build backend:

```
[project]
name = "greetpkg"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.13"
dependencies = []

[project.scripts]
greetpkg = "greetpkg:main"

[build-system]
requires = ["uv_build>=0.11.32,<0.12.0"]
build-backend = "uv_build"
```

```
$ uv build
Successfully built dist/greetpkg-0.1.0.tar.gz
Successfully built dist/greetpkg-0.1.0-py3-none-any.whl
$ uv run greetpkg
Hello from greetpkg!
```

`[project.scripts]` turned the function `main` into a `greetpkg` command. `py3-none-any` in the wheel name means pure Python that runs on any platform. The `[build-system]` table is the standard hook ([PEP 517](https://peps.python.org/pep-0517/)) that lets any front end (uv, pip, `python -m build`) drive any backend (uv_build, Hatchling, setuptools). Publishing to the Python Package Index is one more command, `uv publish` (**not run**: it needs an account and makes a public release). Use trusted publishing from CI rather than a long-lived token (Chapter 14).

## 12.6 Properties of a good build

Whatever tool you use, aim for these:

| Property | What it means | How |
| --- | --- | --- |
| One command | A new team member builds and tests with one documented command | `make check`, `npm test`, `cargo test` in the README |
| Incremental | Small changes rebuild quickly | Accurate dependencies; never hand-maintain lists the tool can compute |
| Out of tree | Build output never mixes with source | A `build/` or `dist/` folder, ignored by Git |
| Reproducible | The same source gives the same result on any machine | Pinned tool and dependency versions, lock files, containers (Chapter 13) |
| Same locally and in CI | CI runs exactly the commands developers run | CI calls `make check` rather than its own copy of the steps (Chapter 14) |

## Exercises

1. Type the Makefile from Section 12.2 yourself, run `make`, then touch each source file and the header in turn and predict what will rebuild before running `make` again.
2. Add `#define GREETING "Hi"` to the header and print it from `main.c`. Remove `-MMD -MP` and the `-include` line, run `make clean all`, then change `GREETING` and run `make`. Does the program print the new text? Restore the lines and explain the difference.
3. Add a `test` target to the Makefile that builds and runs a small test program, and make `all` depend on it.
4. Build the same project with CMake using both the Make and Ninja generators. Compare `make -j1` and `ninja` build times on a larger project.
5. Create a Python package with `uv init --package`, add a function and a test, build a wheel, and install it into a fresh virtual environment with `pip install dist/*.whl`.
6. Write a Makefile task runner for a project you have, with `install`, `lint`, `test` and `check` targets.
