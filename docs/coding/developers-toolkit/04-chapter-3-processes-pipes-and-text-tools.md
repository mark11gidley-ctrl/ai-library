# Chapter 3: Processes, pipes and text tools


Small programs that each do one thing, joined by pipes, can answer questions that would take a page of code. This idea, from the original Unix design, is why developers still live in the terminal.

## 3.1 Standard streams and redirection

Every process starts with three open streams.

| Stream | Number | Default | Used for |
| --- | --- | --- | --- |
| Standard input (stdin) | 0 | Keyboard | Data the program reads |
| Standard output (stdout) | 1 | Terminal | Normal results |
| Standard error (stderr) | 2 | Terminal | Error and progress messages |

Keeping errors on a separate stream means you can save results to a file and still see what went wrong. Redirection operators reconnect the streams:

| Syntax | Effect |
| --- | --- |
| `cmd > file` | Write stdout to a file, replacing it |
| `cmd >> file` | Append stdout to a file |
| `cmd 2> file` | Write stderr to a file |
| `cmd > file 2>&1` | Both streams to one file (order matters: redirect stdout first) |
| `cmd < file` | Read stdin from a file |
| `cmd > /dev/null` | Throw output away |

```
$ ls /nonexistent > out.txt 2> err.txt
$ echo "out: $(wc -c < out.txt) bytes, err: $(cat err.txt)"
out: 0 bytes, err: ls: cannot access '/nonexistent': No such file or directory
```

`$(command)` is **command substitution**: the shell runs the command and pastes its output into the line.

## 3.2 Pipes

A pipe `|` connects one program's stdout to the next program's stdin. Both run at the same time, so data streams through without a temporary file. To try the tools in this chapter, save this small web server log as `access.log` (fields: time, status code, method, path, bytes):

```
2026-12-20T10:01:02 200 GET /index.html 512
2026-12-20T10:01:05 404 GET /missing.png 0
2026-12-20T10:02:11 200 GET /about.html 734
2026-12-20T10:03:40 500 POST /api/order 0
2026-12-20T10:04:12 200 GET /index.html 512
2026-12-20T10:05:59 404 GET /favicon.ico 0
2026-12-20T10:06:30 200 POST /api/order 88
```

How many requests ended with each status code? Take field 2, sort it so identical values are adjacent, count runs, then sort by count:

```
$ cut -d" " -f2 access.log | sort | uniq -c | sort -rn
      4 200
      2 404
      1 500
```

That four-stage pipeline is worth memorising. It answers "what are the most common X" for any text.

## 3.3 The core text tools

| Tool | Job | Example |
| --- | --- | --- |
| `grep` | Keep lines matching a pattern | `grep -i error app.log` |
| `rg` (ripgrep) | Faster recursive grep that respects `.gitignore` | `rg "TODO" src/` |
| `cut` | Pick fields or characters | `cut -d, -f1,3 data.csv` |
| `sort` | Sort lines (`-n` numeric, `-r` reverse, `-k` by field) | `sort -k2 -n` |
| `uniq` | Collapse adjacent duplicates (`-c` count) | `sort \| uniq -c` |
| `wc` | Count lines, words, bytes | `wc -l` |
| `head`, `tail` | First or last lines | `tail -n 50` |
| `tr` | Translate or delete characters | `tr ':' '\n'` |
| `sed` | Stream editor: substitute and edit lines | `sed 's/old/new/g'` |
| `awk` | Field-based mini language for reports | `awk '{s+=$5} END {print s}'` |
| `jq` | Query and reshape JSON | `jq '.items[].name'` |
| `tee` | Copy a stream to a file and onward | `cmd \| tee log.txt` |
| `diff` | Show differences between files | `diff -u old new` |

**grep** and **ripgrep.** `grep` takes regular expressions. Useful flags: `-i` ignore case, `-v` invert (lines that do *not* match), `-n` line numbers, `-r` recurse into folders, `-c` count, `-E` extended syntax for `|` and `+`.

```
$ grep -c " 200 " access.log
4
$ grep -E " (404|500) " access.log | wc -l
3
$ rg -n "POST" access.log
4:2026-12-20T10:03:40 500 POST /api/order 0
7:2026-12-20T10:06:30 200 POST /api/order 88
```

**sed** most often does search and replace. Without `-i` it prints the edited text and leaves the file alone, which is the safe way to preview a change. With `-i` it edits in place. Note that macOS's BSD `sed` needs `-i ''` where GNU `sed` takes plain `-i`.

```
$ sed 's/GET/READ/' access.log | head -2
2026-12-20T10:01:02 200 READ /index.html 512
2026-12-20T10:01:05 404 READ /missing.png 0
```

**awk** splits each line into fields `$1`, `$2` and so on, and runs a small program on each. It is ideal for sums and filters on columns:

```
$ awk '{bytes += $5} END {print bytes, "bytes"}' access.log
1846 bytes
$ awk '$2 >= 400 {print $2, $4}' access.log
404 /missing.png
500 /api/order
404 /favicon.ico
```

**jq** does for JSON what the other tools do for lines. APIs and modern tools speak JSON, so `jq` earns its place:

```
$ echo '{"name":"ada","langs":["python","c"]}' | jq -r '.langs[]'
python
c
```

When a pipeline grows past three or four stages or needs real logic, switch to a Python script. The fundamentals book in this series covers reading files and parsing text in Python.

## 3.4 Acting on many files: xargs and find -exec

`xargs` turns lines of input into arguments for another command. `find -exec` runs a command on each match. Both let you act on a list of files.

```
$ printf "%s\n" a.txt b.txt c.txt | xargs touch     # create three files
$ find . -name "?.txt" -exec wc -c {} +             # {} is replaced by the file names
0 ./b.txt
0 ./c.txt
0 ./a.txt
0 total
```

File names can contain spaces and even newlines. The safe pattern pairs `find -print0` with `xargs -0`, which separate names with a null byte that cannot appear in a name:

```
$ find . -name "*.tmp" -print0 | xargs -0 rm
```

**Safety:** before running a destructive `xargs` or `-exec`, run the same `find` alone and read the list.

## 3.5 Processes

A **process** is a running program. Each has a process ID (PID), a parent, an owner and a state.

| Command | Shows or does |
| --- | --- |
| `ps aux` | Every process on the system (`ps -ef` on some systems) |
| `ps -o pid,stat,cmd -p <pid>` | Chosen columns for one process |
| `top` or `htop` | Live view sorted by CPU or memory |
| `pgrep -f name` | PIDs whose command line matches |
| `kill <pid>` | Ask a process to stop (sends SIGTERM) |
| `kill -9 <pid>` | Force it to stop (SIGKILL). A last resort: the process cannot clean up |
| `lsof -i :8000` | Which process is using port 8000 |

PowerShell equivalents are `Get-Process`, `Stop-Process -Id <pid>` and `Get-NetTCPConnection -LocalPort 8000`.

**Signals** are how the operating system and other processes talk to a running program. Ctrl+C sends SIGINT, `kill` sends SIGTERM by default, and `kill -9` sends SIGKILL, which cannot be caught. A process killed by a signal exits with 128 plus the signal number, so SIGTERM (15) gives 143:

```
$ sleep 30 &                     # & runs it in the background
$ ps -o pid,stat,cmd -p $!       # $! is the PID of the last background job
 1101 S    sleep 30
$ kill $!; wait $!; echo "exit code $?"
exit code 143
```

## 3.6 Job control

The shell can juggle several jobs in one terminal.

| Keys or command | Effect |
| --- | --- |
| `cmd &` | Start in the background |
| Ctrl+Z | Pause (suspend) the foreground job |
| `jobs` | List jobs in this shell |
| `bg %1` / `fg %1` | Resume job 1 in the background / bring it to the foreground |
| `nohup cmd &` | Keep running after you log out (or use tmux, Chapter 1) |

## 3.7 A worked example: finding the noisiest endpoints

Suppose a production log has a million lines and you need the five paths with the most server errors. One pipeline does it, and each stage can be checked on its own by cutting the pipe short:

```
$ awk '$2 >= 500 {print $4}' access.log | sort | uniq -c | sort -rn | head -5
```

Build pipelines one stage at a time. Run the first stage and look at its output, add the next, and look again. If a stage produces nothing, you know exactly where the problem is.

## Exercises

1. Using `access.log`, list the distinct paths requested, one per line, with no duplicates.
2. Sum the bytes sent for `GET` requests only. Hint: an `awk` condition on `$3`.
3. Save the output of `ls -R /etc` to one file and its errors to another. How many lines does each have?
4. Find every Python file under a folder that contains the word `TODO`, using `grep -rl` and then `rg -l`. Compare the speed with `time`.
5. Start `sleep 300` in the background, find its PID with `pgrep`, and stop it with `kill`. Check the exit code.
6. Fetch JSON from a public API with `curl -s` (for example `https://api.github.com/repos/git/git`) and print just the star count with `jq`.
