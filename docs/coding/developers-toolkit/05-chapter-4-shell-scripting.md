# Chapter 4: Shell scripting


A shell script is a file of commands you would otherwise type by hand. Write one the second time you repeat a task, and keep it in Git with the project it serves. This chapter teaches enough bash to write scripts that are safe, readable and easy to debug, and it tells you when to stop and use Python instead.

## 4.1 Your first script

```
#!/usr/bin/env bash
# hello.sh: greet the user
echo "Hello, $USER. Today is $(date +%A)."
```

The first line, the **shebang**, tells the operating system which interpreter runs the file. `/usr/bin/env bash` finds bash on the `PATH`, which works on Linux and macOS alike. Make the file executable and run it with a path, because the current folder is not on `PATH`:

```
$ chmod +x hello.sh
$ ./hello.sh
```

Choose the interpreter deliberately. `#!/bin/sh` promises a minimal POSIX shell, and on Debian and Ubuntu that is `dash`, which lacks bash features such as arrays and `[[ ]]`. This chapter uses bash. Note that macOS still ships bash 3.2 from 2007 for licensing reasons. Install a current bash with Homebrew if your scripts use newer features like `mapfile`.

## 4.2 Strict mode

By default bash keeps going after errors, treats a missing variable as empty, and ignores failures inside pipelines. Those defaults turn small mistakes into silent disasters. Start every script with:

```
set -euo pipefail
```

| Option | Effect |
| --- | --- |
| `-e` (errexit) | Exit when a command fails (with documented exceptions, such as commands in `if` tests) |
| `-u` (nounset) | Treat use of an unset variable as an error |
| `-o pipefail` | A pipeline fails if any stage fails, not only the last |

Tested in bash 5.2:

```
$ bash -c 'set -u; echo "$UNDEFINED_VAR"'; echo "exit=$?"
bash: line 1: UNDEFINED_VAR: unbound variable
exit=127
$ bash -c 'false | true; echo "without pipefail: $?"'
without pipefail: 0
$ bash -c 'set -o pipefail; false | true; echo "with pipefail: $?"'
with pipefail: 1
```

`set -e` has surprising corner cases, described in the [Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html#The-Set-Builtin). Treat it as a safety net, not a substitute for checking the results that matter.

## 4.3 The building blocks

This script, `demo.sh`, shows the constructs you will use most. Its output follows.

```
#!/usr/bin/env bash
set -euo pipefail

greet() {                          # a function
  local name="${1:-world}"         # local variable; first argument or a default
  printf 'Hello, %s!\n' "$name"
}
greet
greet "Ada"

for n in 1 2 3; do                 # loop over words
  if (( n % 2 == 0 )); then echo "$n is even"; else echo "$n is odd"; fi
done

files=(report.txt "my notes.md" data.csv)     # an array
echo "array has ${#files[@]} items"
for f in "${files[@]}"; do                    # quoted: one item per element
  case "$f" in                                # pattern matching
    *.txt) echo "$f: text" ;;
    *.md)  echo "$f: markdown" ;;
    *)     echo "$f: other" ;;
  esac
done

while IFS=, read -r name lang; do             # read lines, split on commas
  echo "$name writes $lang"
done <<'CSV'
ada,python
linus,c
CSV

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "script lives in $(basename "$script_dir")"
[[ -f /etc/os-release ]] && echo "os-release exists"
str="hello.tar.gz"; echo "${str%%.*} ${str#*.} ${str^^}"
```

```
Hello, world!
Hello, Ada!
1 is odd
2 is even
3 is odd
array has 3 items
report.txt: text
my notes.md: markdown
data.csv: other
ada writes python
linus writes c
script lives in ch4
os-release exists
hello tar.gz HELLO.TAR.GZ
```

Points worth noticing:

- **Tests.** `[[ ... ]]` tests strings and files: `-f` file exists, `-d` directory exists, `-z` string is empty, `==` and `!=` compare strings. `(( ... ))` does integer arithmetic and comparison.
- **Arguments.** Inside a script or function, `$1`, `$2` ... are positional arguments, `$#` is how many there are, and `"$@"` is all of them, each kept intact. Always write `"$@"`, with quotes.
- **The script's own folder.** `script_dir` above lets a script find files that ship next to it, whatever folder the user runs it from.
- **Parameter expansion** trims and transforms text without starting another program: `${str%%.*}` removes the longest suffix starting with a dot, `${str#*.}` the shortest prefix ending with one, and `${str^^}` upper-cases.
- **Here documents** (`<<'CSV' ... CSV`) feed literal text to a command's stdin. Quoting the marker stops variable expansion inside.

## 4.4 A complete, careful script

Here is a backup script of the kind every developer ends up writing. It parses options, validates input, cleans up after itself and reports errors on stderr with meaningful exit codes.

```
#!/usr/bin/env bash
# backup.sh: make a dated, compressed backup of a folder.
# Usage: ./backup.sh [-k KEEP] SOURCE_DIR DEST_DIR
set -euo pipefail

usage() {
  echo "Usage: $(basename "$0") [-k KEEP] SOURCE_DIR DEST_DIR" >&2
  exit 2
}

keep=5                                  # how many backups to keep
while getopts ":k:h" opt; do
  case "$opt" in
    k) keep="$OPTARG" ;;
    h) usage ;;
    *) usage ;;
  esac
done
shift $((OPTIND - 1))
[[ $# -eq 2 ]] || usage

src="$1"
dest="$2"
[[ -d "$src" ]] || { echo "error: '$src' is not a directory" >&2; exit 1; }
mkdir -p "$dest"

stamp="$(date +%Y%m%d-%H%M%S)"
name="$(basename "$src")-$stamp.tar.gz"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT                # clean up even if we fail

tar -czf "$tmp" -C "$(dirname "$src")" "$(basename "$src")"
mv "$tmp" "$dest/$name"
echo "created $dest/$name"

# Delete all but the newest $keep backups of this folder.
# This script names every backup itself (no newlines), so sorting ls output is acceptable.
# shellcheck disable=SC2012
mapfile -t old < <(ls -1t "$dest/$(basename "$src")"-*.tar.gz | tail -n +"$((keep + 1))")
for f in "${old[@]}"; do
  rm -- "$f"
  echo "removed old backup $f"
done
```

A test run:

```
$ ./backup.sh; echo "exit=$?"
Usage: backup.sh [-k KEEP] SOURCE_DIR DEST_DIR
exit=2
$ ./backup.sh -k 2 missing out; echo "exit=$?"
error: 'missing' is not a directory
exit=1
$ ./backup.sh -k 2 notes out      # run three times, a second apart
created out/notes-20261221-193701.tar.gz
created out/notes-20261221-193702.tar.gz
created out/notes-20261221-193703.tar.gz
removed old backup out/notes-20261221-193701.tar.gz
```

The design choices to copy into your own scripts:

1. **A usage message and distinct exit codes.** 2 for wrong usage and 1 for a runtime failure is a common convention, and callers can test for each.
2. **Errors go to stderr** (`>&2`), so they are not mixed into output another program may read.
3. **Write to a temporary file, then move it into place.** A half-written backup never appears under the final name, because `mv` within one file system is atomic.
4. **`trap ... EXIT`** runs cleanup however the script ends, including on an error under `set -e`.
5. **`rm -- "$f"`**: the `--` ends option parsing, so a file named `-rf` cannot be mistaken for an option.

## 4.5 Lint your scripts: ShellCheck

[ShellCheck](https://www.shellcheck.net/) finds the bugs that bash will not warn about: unquoted variables, loops over `ls` output, broken tests. Install it with your package manager (`apt install shellcheck`, `brew install shellcheck`, `winget install koalaman.shellcheck`), or with `pip install shellcheck-py`, which is how it was installed for this book. Version 0.12.0 on a deliberately bad script:

```
$ cat bad.sh
#!/bin/bash
for f in $(ls *.txt); do echo $f; done
$ shellcheck bad.sh
In bad.sh line 2:
for f in $(ls *.txt); do echo $f; done
         ^---------^ SC2045 (error): Iterating over ls output is fragile. Use globs.
              ^-- SC2035 (info): Use ./*glob* or -- *glob* so names with dashes won't become options.
                              ^-- SC2086 (info): Double quote to prevent globbing and word splitting.
```

The fixed loop is `for f in ./*.txt; do echo "$f"; done`. `backup.sh` passes ShellCheck cleanly. Its one deliberate exception is marked with a `# shellcheck disable=` comment and a reason, which is the honest way to silence a warning. Most editors run ShellCheck as you type (Chapter 9), and CI can run it on every push (Chapter 14).

## 4.6 Debugging scripts

| Technique | How |
| --- | --- |
| Trace every command as it runs | `bash -x script.sh`, or `set -x` ... `set +x` around a section |
| Check syntax without running | `bash -n script.sh` |
| Print a variable's exact contents | `declare -p varname` |
| Stop at a line | Add `read -rp "paused, press Enter"` temporarily |

`set -x` prints each command after expansion with a `+` in front, so you see exactly what the shell ran, quotes and all. It solves most "why did that happen" questions in seconds.

## 4.7 When to switch to Python

Shell is excellent at gluing programs together and poor at everything else. Move to Python, or another general-purpose language, when you notice any of these:

- The script is longer than about 100 lines, or has more than a few functions.
- You need data structures beyond a flat list: dictionaries of lists, nested records, JSON you have to transform rather than just query.
- You need arithmetic beyond integers, real error handling, or unit tests.
- It must run unchanged on Windows without WSL.

Python's `subprocess`, `pathlib` and `shutil` modules do everything this chapter's script did, portably. The fundamentals book in this series teaches them. PowerShell is a third option on Windows teams, with scripts saved as `.ps1` files.

## 4.8 Scheduling scripts

Scripts often need to run on their own. On Linux and macOS, **cron** runs commands on a schedule. Edit your schedule with `crontab -e`. Each line has five time fields (minute, hour, day of month, month, day of week) and a command:

```
# Back up notes every day at 02:30
30 2 * * * /home/ada/bin/backup.sh -k 7 /home/ada/notes /home/ada/backups >> /home/ada/backup.log 2>&1
```

Cron runs with a minimal environment, so use absolute paths everywhere and redirect output to a log. Modern Linux systems also offer systemd timers, and Windows has Task Scheduler (`schtasks` or `Register-ScheduledTask`). For anything tied to a code repository, a scheduled GitHub Actions workflow (Chapter 14) is often simpler.

## Exercises

1. Write `mkproject.sh NAME` that creates `NAME/{src,tests,docs}`, a `README.md` containing the name as a heading, and refuses to run if `NAME` already exists. Exit with 2 on bad usage and 1 if the folder exists.
2. Run `backup.sh` with `bash -x` and read the trace. Find the line where `keep` is used.
3. `backup.sh` breaks if the source folder's name contains a newline, and old-backup clean-up assumes `ls` sorting. Rewrite the clean-up with `find ... -printf '%T@ %p\n' | sort -rn` and check it with ShellCheck.
4. Write a script that prints, for each `.py` file in a folder, its name and number of lines, sorted by size. Then write the same thing in Python and compare which is clearer.
5. Add a `-n` (dry run) option to `backup.sh` that prints what it would do without creating or deleting anything.
6. Install ShellCheck and run it on any shell script in a project you use. Fix every warning or justify it with a comment.
