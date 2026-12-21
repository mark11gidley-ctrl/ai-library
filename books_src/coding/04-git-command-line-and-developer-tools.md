# The Developer's Toolkit: Git, the Command Line and Developer Tools

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches the tools a working developer uses every day around the code itself: the terminal and shell, Git and GitHub, editors, debuggers, profilers, package managers, build tools, containers and continuous integration. Programming languages change every few years. These tools change slowly, and the habits you build with them will serve you for a whole career.

### Who it is for

It is written for three readers. Beginners who can write a little code but freeze at a black terminal window. Self-taught developers who use Git through a few memorised commands and panic when something goes wrong. And experienced programmers who want a clean reference that fills the gaps. You need no prior command-line experience. You should be able to read a short Python script.

### Where it sits in the series

This is one of five companion books on general programming in this library. The book on programming fundamentals with Python teaches the language itself. The book on data structures and algorithms covers how to organise data and reason about speed. The book on clean code and software design covers how to structure programs that stay maintainable. The book on how computers work, using C, explains memory, compilation and the operating system from the bottom up. This book is the workshop that ties them together: where you type, how you save and share your work, and how you build, test and ship it. Where a topic belongs to another volume, the text points you there instead of repeating it.

### How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. The command line | 1 to 4 | Move around any system, handle files and processes, chain tools with pipes, and automate work with scripts |
| II. Version control | 5 to 8 | Track every change with Git, branch and merge safely, recover from mistakes, and collaborate through GitHub |
| III. The workbench | 9 to 12 | Set up an editor, find bugs with a debugger, measure speed with a profiler, manage dependencies and build projects |
| IV. Shipping | 13 to 15 | Package software in containers, test it automatically on every push, and publish it |

Read Parts I and II in order, because later chapters assume them. Parts III and IV can be read in any order. Chapter 15 is a capstone that builds one small project from an empty folder to a tested, containerised, automatically published release, using every tool in the book.

### Three operating systems

Most professional development happens on Linux and macOS, and most servers, containers and CI machines run Linux. The examples therefore use a POSIX shell (bash or zsh) by default. Windows readers have two good options. The first is the Windows Subsystem for Linux (WSL), which runs a real Linux distribution inside Windows and lets you follow every example exactly. The second is PowerShell, Windows' own modern shell. Each chapter in Part I shows the PowerShell equivalent of the important commands, and Appendix A has a side-by-side table.

### How the examples were tested

Every command and program in this book that can run on a single Linux machine was executed while the book was written, on 21 December 2026, in a sandbox running Ubuntu 24.04 with bash 5.2, Git 2.43, GNU Make 4.3, CMake 3.28, GCC 13.3, GDB 15.1, Valgrind 3.22, Python 3.13, uv 0.11, Node 22 with npm 10, Docker Engine 29.10 and the GitHub CLI 2.89. Outputs shown in the text are the real outputs from that run, trimmed only where marked with `...`. A few things could not be run there: macOS-only and Windows-only commands, graphical editors, and anything that needs a GitHub account or a remote server, such as pushing, opening a pull request or a live GitHub Actions run. Those examples are marked **not run** and follow the official documentation as of December 2026. Appendix E lists exactly what was run and what was not.

### Conventions

- `$ command` is something you type in a POSIX shell. Do not type the `$`.
- `PS> command` is something you type in PowerShell.
- Lines without a prompt are output.
- `# comment` explains a line and is ignored by the shell.
- Names in angle brackets, like `<branch>`, are placeholders you replace.

### A note on safety

A terminal does exactly what you tell it, immediately, without an undo button. A few commands in this book can delete files, rewrite shared history or expose secrets. Each one is flagged where it appears. Practise in a throwaway folder, keep your work in Git, and read a command before you press Enter, especially one copied from the internet.

## Chapter 1: The terminal and the shell

The shell is a program that reads a line of text, works out which program you mean, runs it and shows you the result. Learn its grammar once and you can drive any computer, from your laptop to a cloud server with no screen.

### 1.1 Terminal, shell and console

Three words get mixed up, and the difference matters when something breaks.

| Word | What it is | Examples |
| --- | --- | --- |
| Terminal (terminal emulator) | The window that draws text and sends your keystrokes | Windows Terminal, macOS Terminal, iTerm2, GNOME Terminal, the terminal panel inside VS Code |
| Shell | The program running inside the terminal that interprets what you type | bash, zsh, fish, PowerShell |
| Command | A program or built-in the shell runs for you | `ls`, `git`, `python3`, `cd` |

The default shell differs by system. Most Linux distributions use **bash**. macOS has used **zsh** by default since macOS Catalina (10.15) in 2019 ([Apple support](https://support.apple.com/en-us/102360)). Windows ships **Windows PowerShell 5.1**, and Microsoft's current cross-platform version is **PowerShell 7**, installed separately. On Windows you can also install **WSL** with one command, `wsl --install`, and get a real Ubuntu shell ([Microsoft Learn](https://learn.microsoft.com/en-us/windows/wsl/install)).

bash and zsh are both POSIX-style shells and behave almost identically for everything in this book. PowerShell is different in one deep way: its commands pass **objects** to each other rather than plain text. Section 1.8 shows what that means in practice.

### 1.2 Anatomy of a command

Every command line has the same shape.

```
$ ls -l --human-readable /var/log
  │  │        │              │
  │  │        │              └── argument: what to act on
  │  │        └── long option (two dashes, a whole word)
  │  └── short option (one dash, one letter)
  └── command name
```

Short options can usually be combined, so `ls -l -a` and `ls -la` mean the same. Options change how a command behaves. Arguments say what it works on. Separate everything with spaces. That is why a file name with a space in it needs quoting (Section 1.6).

When you press Enter, the shell decides what the first word is. It can be an **alias** you defined, a **function**, a **built-in** that lives inside the shell, or an **external program** found by searching the folders listed in `PATH`. The `type` command tells you which:

```
$ type cd ls echo
cd is a shell builtin
ls is /usr/bin/ls
echo is a shell builtin
```

`cd` has to be a built-in. A separate program cannot change the current folder of the shell that started it.

### 1.3 Getting help without leaving the terminal

You will never memorise every option, and nobody expects you to. Learn where the answers are.

| Need | POSIX shell | PowerShell |
| --- | --- | --- |
| Full manual for a command | `man ls` (press `q` to quit, `/word` to search) | `Get-Help Get-ChildItem -Full` |
| Quick summary of options | `ls --help` (GNU tools) | `Get-Help Get-ChildItem` |
| Help for a shell built-in | `help cd` (bash) | `Get-Help about_Location` |
| Find a command by topic | `man -k compress` (also `apropos`) | `Get-Command *zip*` |

`man` pages are dense but authoritative. The community project **tldr** gives short, example-first pages (`tldr tar`) and is worth installing alongside them.

### 1.4 Moving around

The file system is a tree. You are always standing in one folder, the **working directory**.

```
$ pwd                 # print working directory
/home/ada
$ ls                  # list what is here
notes.txt  projects
$ cd projects         # move into a folder (relative path)
$ cd /etc             # jump to an absolute path
$ cd ..               # up one level
$ cd ~                # your home folder (also just: cd)
$ cd -                # back to the previous folder
```

Chapter 2 covers paths, files and permissions in depth.

### 1.5 Keyboard shortcuts that save hours

Most shells use the same editing keys, borrowed from the Emacs editor. PowerShell 7 supports most of them through its PSReadLine module.

| Keys | Effect |
| --- | --- |
| Tab | Complete a command, file or option. Press twice to list choices |
| Up / Down | Step through previous commands |
| Ctrl+R | Search history backwards as you type. Press again for older matches |
| Ctrl+A / Ctrl+E | Jump to start / end of the line |
| Alt+B / Alt+F | Move back / forward one word |
| Ctrl+W | Delete the word before the cursor |
| Ctrl+U / Ctrl+K | Delete to the start / end of the line |
| Ctrl+C | Interrupt (stop) the running command |
| Ctrl+D | End of input. At an empty prompt it closes the shell |
| Ctrl+L | Clear the screen (or type `clear`) |
| `!!` | Repeat the last command, for example `sudo !!` |

Tab completion is the single biggest speed-up. It also prevents typos, because if Tab does not complete a path, the path does not exist.

### 1.6 Variables, quoting and expansion

The shell rewrites your line before it runs anything. Understanding that rewriting explains most surprises.

**Variables** hold text. Set them with no spaces around `=` and read them with `$`.

```
$ name="Ada Lovelace"
$ echo "Hello, $name"
Hello, Ada Lovelace
$ echo 'Hello, $name'
Hello, $name
```

Double quotes allow expansion of `$variables`. Single quotes keep text exactly as written.

**Word splitting** is the classic trap. An unquoted variable is split on spaces into separate arguments.

```
$ files="a b"
$ touch "a b"          # one file whose name contains a space
$ ls $files            # unquoted: ls receives two arguments, a and b
ls: cannot access 'a': No such file or directory
ls: cannot access 'b': No such file or directory
$ ls "$files"          # quoted: one argument
a b
```

Rule of thumb: **always double-quote variables** unless you have a reason not to.

**Brace and tilde expansion** generate text before the command runs:

```
$ echo {1..5}
1 2 3 4 5
$ echo file_{a,b,c}.txt
file_a.txt file_b.txt file_c.txt
$ echo ~
/root
```

(The last output was `/root` because the test sandbox runs as the root user. Yours will show your own home folder.)

### 1.7 Environment variables and PATH

A plain shell variable lives only in the current shell. An **environment variable** is passed down to every program the shell starts. Use `export` to promote one, or set it for a single command by writing it in front:

```
$ GREETING=hi bash -c 'echo $GREETING'
hi
$ echo "after: [${GREETING:-unset}]"
after: [unset]
```

The variable existed only for that one command. `${VAR:-default}` prints a default when the variable is empty or missing.

The most important environment variable is `PATH`: a colon-separated list of folders the shell searches, in order, for external programs. See yours one per line with:

```
$ echo "$PATH" | tr ':' '\n'
```

When you install a tool and the shell says `command not found`, the tool's folder is almost always missing from `PATH`. Add it in your startup file:

```
export PATH="$HOME/.local/bin:$PATH"
```

PowerShell reads environment variables through the `env:` drive: `$env:PATH`, and the separator on Windows is `;`.

### 1.8 Startup files, aliases and the prompt

Shells read configuration files when they start. Put your `PATH` changes, aliases and prompt settings there.

| Shell | File for interactive sessions |
| --- | --- |
| bash on Linux | `~/.bashrc` |
| bash on macOS (login shells) | `~/.bash_profile`, which usually sources `~/.bashrc` |
| zsh | `~/.zshrc` |
| PowerShell | the file named by `$PROFILE` |

An **alias** is a short name for a longer command:

```
alias ll='ls -lh'
alias gs='git status'
```

After editing a startup file, either open a new terminal or reload it in the current one with `source ~/.bashrc`.

**PowerShell's object pipeline.** In bash, `ls -l | sort -k5 -n` sorts lines of text by the fifth column and depends on that column's position. In PowerShell the same task passes objects with named properties:

```
PS> Get-ChildItem | Sort-Object Length | Select-Object Name, Length
```

This is more robust, because nothing depends on column positions, but it means bash recipes cannot be pasted into PowerShell. PowerShell does define aliases such as `ls`, `cd`, `cat` and `rm` for familiarity, but they map to its own commands with different options.

### 1.9 Exit status: how commands report success

Every command finishes with a number. **0 means success**, and anything else means some kind of failure. The shell stores the last one in `$?`.

```
$ ls /nonexistent
ls: cannot access '/nonexistent': No such file or directory
$ echo "exit status: $?"
exit status: 2
```

Two operators chain commands on that number:

```
$ true && echo "and ran"      # run the second only if the first succeeded
and ran
$ false || echo "or ran"      # run the second only if the first failed
or ran
```

A sequence like `make && ./run-tests && git push` stops at the first failure. Scripts, CI systems and Git hooks all rely on exit status, so this small idea comes back in almost every later chapter. In PowerShell, `$?` is a true/false value and `$LASTEXITCODE` holds the number from the last external program.

### 1.10 Long-running sessions: tmux

When you work on a remote server, a dropped connection kills whatever was running in your shell. A **terminal multiplexer** keeps sessions alive on the server and lets you split one window into panes. The common one is **tmux**.

| Command or keys | Effect |
| --- | --- |
| `tmux new -s work` | Start a session named `work` |
| Ctrl+B then D | Detach, leaving everything running |
| `tmux attach -t work` | Reattach later, even from another computer |
| Ctrl+B then % or " | Split the window vertically or horizontally |
| Ctrl+B then arrow key | Move between panes |

### Exercises

1. Run `type` on five commands you use. Which are built-ins and which are programs? Find the full path of `python3` with `command -v python3`.
2. Create a file named `my notes.txt` using `touch`. List it with `ls`, then delete it with `rm`. Do it once with quotes and once with a backslash before the space (`my\ notes.txt`).
3. Set `export EDITOR=nano` (or your favourite editor) in your startup file. Open a new terminal and confirm with `echo "$EDITOR"`.
4. Use Ctrl+R to find a command you ran earlier today. Then use `history | tail -20` to see your last twenty commands.
5. Write one line that creates a folder called `scratch`, moves into it and prints the working directory, but only moves in if the folder was created. Hint: `&&`.
6. Windows readers: run `Get-ChildItem | Get-Member` in PowerShell and list three properties of a file object that a bash `ls` cannot give you directly.

### Key takeaways

- The terminal draws the window. The shell interprets what you type. Know which one you are configuring.
- Every command is a name, options and arguments separated by spaces. Quote anything with spaces in it, and always double-quote variables.
- `PATH` decides which programs the shell can find. Exit status 0 means success, and `&&` and `||` build on it.
- Use Tab, Ctrl+R and `man` constantly. Speed at the terminal is mostly these three habits.

## Chapter 2: Files, paths and permissions

Everything a program reads or writes lives at a path, and every path has an owner and permissions. Most "it works on my machine" problems are really path or permission problems, so this chapter makes both visible.

### 2.1 The file system tree

On Linux and macOS there is a single tree that starts at `/`, the root. Disks and network shares are attached (mounted) somewhere inside it. Windows gives each drive its own tree (`C:\`, `D:\`) and uses backslashes, though PowerShell and most tools also accept forward slashes.

| Location | What lives there (Linux) |
| --- | --- |
| `/home/<you>` | Your files. macOS uses `/Users/<you>`, Windows `C:\Users\<you>` |
| `/etc` | System-wide configuration files |
| `/usr/bin`, `/usr/local/bin` | Installed programs |
| `/tmp` | Temporary files, often cleared on reboot |
| `/var/log` | Log files |
| `/dev`, `/proc` | Devices and live process information presented as files |

The layout is standardised in the Filesystem Hierarchy Standard, so knowing it on one Linux machine means knowing it on nearly all of them.

### 2.2 Absolute and relative paths

An **absolute path** starts at the root (`/home/ada/notes.txt`) and means the same thing wherever you are. A **relative path** (`notes.txt`, `../docs/README.md`) is interpreted from the working directory. Three special names make relative paths work:

| Name | Meaning |
| --- | --- |
| `.` | This folder |
| `..` | The parent folder |
| `~` | Your home folder (expanded by the shell, not the operating system) |

Tools that clean up and split paths:

```
$ realpath project/../project/src      # resolve to a clean absolute path
/home/user/lab/ch2/project/src
$ basename /a/b/c.txt .txt             # last part, optional suffix removed
c
$ dirname /a/b/c.txt                   # everything but the last part
/a/b
```

Scripts should usually build paths relative to the script's own location, not the user's working directory. Chapter 4 shows how.

### 2.3 Creating, copying, moving and deleting

```
$ mkdir -p project/src project/docs          # -p: create parents, no error if present
$ echo 'print("hi")' > project/src/app.py    # > writes output to a file
$ echo "# Notes" > project/docs/README.md
$ cp project/src/app.py project/src/app_backup.py
$ mv project/src/app_backup.py project/old.py   # move and rename in one step
$ ls -R project                              # list recursively
project:
docs
old.py
src

project/docs:
README.md

project/src:
app.py
```

| Task | POSIX | PowerShell |
| --- | --- | --- |
| List, including hidden files | `ls -la` | `Get-ChildItem -Force` |
| Make folder with parents | `mkdir -p a/b/c` | `New-Item -ItemType Directory a/b/c` |
| Copy a folder | `cp -r src dest` | `Copy-Item -Recurse src dest` |
| Move or rename | `mv old new` | `Move-Item old new` |
| Delete a file | `rm file` | `Remove-Item file` |
| Delete a folder and contents | `rm -r folder` | `Remove-Item -Recurse folder` |
| Show a file | `cat file`, `less file` | `Get-Content file` |
| Create an empty file | `touch file` | `New-Item file` |

**Safety: `rm` has no recycle bin.** `rm -rf` deletes a whole tree without asking. Before running it, run `ls` on exactly the same path to see what would go. Never run it with a variable you have not checked: if `$DIR` is empty, `rm -rf "$DIR"/*` becomes `rm -rf /*`, which deletes everything you have permission to delete. (GNU `rm` refuses a bare `rm -rf /`, but not `/*`.) Use `rm -i` to confirm each file while you are learning.

Files whose names start with a dot are **hidden** by convention. They are usually configuration, like `.gitignore` or `.bashrc`. `ls` hides them unless you pass `-a`.

### 2.4 Looking inside files

| Command | Use |
| --- | --- |
| `cat file` | Print a whole short file |
| `less file` | Page through a long file. Space for next page, `/text` to search, `q` to quit |
| `head -n 20 file` / `tail -n 20 file` | First or last 20 lines |
| `tail -f app.log` | Follow a log as new lines are written. Ctrl+C to stop |
| `wc -l file` | Count lines |
| `file thing` | Guess what kind of data a file holds |

```
$ file project/src/app.py project.tar.gz
project/src/app.py: ASCII text
project.tar.gz:     gzip compressed data, from Unix, original size modulo 2^32 10240
```

Text files also differ in their **line endings**. Linux and macOS end lines with LF (`\n`). Windows traditionally uses CRLF (`\r\n`). A shell script saved with CRLF fails on Linux with a confusing `bad interpreter` error. Chapter 5 shows how Git can normalise line endings for a team.

### 2.5 Finding files

`find` walks a tree and tests each entry.

```
$ find project -name "*.py"
project/src/app.py
project/old.py
$ find . -type f -size +10M               # files larger than 10 MB
$ find . -name "*.log" -mtime +7          # .log files modified more than 7 days ago
$ find . -name "__pycache__" -type d -prune -o -name "*.py" -print   # skip a folder
```

Quote the pattern (`"*.py"`) so the shell passes it to `find` instead of expanding it first. Chapter 3 shows how to act on what `find` returns with `-exec` and `xargs`, and introduces the faster `rg` (ripgrep) for searching inside files.

### 2.6 Permissions

Every file on Linux and macOS has an **owner**, a **group** and three sets of permission bits: for the owner (user), the group and everyone else (other). Each set can allow **r**ead, **w**rite and e**x**ecute.

```
$ ls -l script.sh
-rw-r--r-- 1 root root 0 Dec 21 19:34 script.sh
 └┬┘└┬┘└┬┘   └┬─┘ └┬─┘
  │  │  │     │    └── group
  │  │  │     └── owner
  │  │  └── other: read
  │  └── group: read
  └── user: read, write
```

The first character is the type: `-` for a file, `d` for a directory, `l` for a symbolic link. For a directory, `x` means permission to enter it and `r` permission to list it.

Change permissions with `chmod`, either symbolically or with octal numbers where r=4, w=2, x=1:

```
$ chmod u+x script.sh            # add execute for the owner
$ ls -l script.sh
-rwxr--r-- 1 root root 0 Dec 21 19:34 script.sh
$ chmod 640 script.sh            # user rw (6), group r (4), other nothing (0)
$ stat -c "%A %a %U %n" script.sh
-rw-r----- 640 root script.sh
```

| Octal | Typical use |
| --- | --- |
| `755` | Programs and directories everyone may use |
| `644` | Ordinary files everyone may read |
| `600` | Private files such as SSH keys. SSH refuses to use a key that others can read |
| `700` | Private directories, such as `~/.ssh` |

New files get their permissions from the **umask**, which removes bits from the default. A umask of `0022` (the common default) means new directories are `755` and new files `644`.

**`sudo`** runs one command as the administrator (root). Use it for system changes such as installing packages, and never as a fix for "permission denied" in your own project folder. That error inside your home directory usually means a file was created with `sudo` earlier and is now owned by root. Fix it with `sudo chown -R "$USER" <path>` rather than running everything as root.

Windows uses access control lists instead of permission bits. You view them with `Get-Acl` and edit them through file Properties or `icacls`. Inside WSL, Linux permissions apply as normal.

### 2.7 Links

A **symbolic link** (symlink) is a small file that points to another path, like a shortcut.

```
$ ln -s a.txt link.txt
$ ls -l link.txt
lrwxrwxrwx 1 root root 5 Dec 21 19:34 link.txt -> a.txt
$ readlink -f link.txt
/home/user/lab/ch2/a.txt
```

Symlinks are how tools switch versions: `python3` on many systems is a link to `python3.12` or similar. If the target is moved, the link breaks. A **hard link** (`ln` without `-s`) is a second name for the same data on disk and is rarely needed day to day.

### 2.8 Archives and disk space

```
$ tar -czf project.tar.gz project       # c: create, z: gzip, f: file name
$ tar -tzf project.tar.gz               # t: list contents
project/
project/docs/
project/docs/README.md
project/old.py
project/src/
project/src/app.py
$ tar -xzf project.tar.gz -C /tmp       # x: extract, -C: into a folder
$ zip -r project.zip project            # zip format, common on Windows
$ du -sh project                        # size of a folder
24K	project
$ df -h .                               # free space on this disk
```

PowerShell's `Compress-Archive` and `Expand-Archive` handle zip files. Windows 10 and later also include a `tar` command.

### Exercises

1. Build this tree in one command using `mkdir -p` and brace expansion: `site/{css,js,img}` and `site/pages/{home,about}`.
2. Copy a folder, rename the copy, list both with `ls -R`, then delete the copy. Run `ls` on the path before you delete it.
3. Create a script file, check that `./script.sh` fails with "Permission denied", fix it with `chmod`, and explain the octal number you chose.
4. Use `find` to list every file under your home folder larger than 100 MB. Then find every `.md` file changed in the last two days.
5. Make a `.tar.gz` of a project, list its contents without extracting, and extract it into `/tmp/restore`.
6. Explain why `chmod -R 777 ~/project` is a bad fix for a permission error, and what you would run instead.

## Chapter 3: Processes, pipes and text tools

Small programs that each do one thing, joined by pipes, can answer questions that would take a page of code. This idea, from the original Unix design, is why developers still live in the terminal.

### 3.1 Standard streams and redirection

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

### 3.2 Pipes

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

### 3.3 The core text tools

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

### 3.4 Acting on many files: xargs and find -exec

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

### 3.5 Processes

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

### 3.6 Job control

The shell can juggle several jobs in one terminal.

| Keys or command | Effect |
| --- | --- |
| `cmd &` | Start in the background |
| Ctrl+Z | Pause (suspend) the foreground job |
| `jobs` | List jobs in this shell |
| `bg %1` / `fg %1` | Resume job 1 in the background / bring it to the foreground |
| `nohup cmd &` | Keep running after you log out (or use tmux, Chapter 1) |

### 3.7 A worked example: finding the noisiest endpoints

Suppose a production log has a million lines and you need the five paths with the most server errors. One pipeline does it, and each stage can be checked on its own by cutting the pipe short:

```
$ awk '$2 >= 500 {print $4}' access.log | sort | uniq -c | sort -rn | head -5
```

Build pipelines one stage at a time. Run the first stage and look at its output, add the next, and look again. If a stage produces nothing, you know exactly where the problem is.

### Exercises

1. Using `access.log`, list the distinct paths requested, one per line, with no duplicates.
2. Sum the bytes sent for `GET` requests only. Hint: an `awk` condition on `$3`.
3. Save the output of `ls -R /etc` to one file and its errors to another. How many lines does each have?
4. Find every Python file under a folder that contains the word `TODO`, using `grep -rl` and then `rg -l`. Compare the speed with `time`.
5. Start `sleep 300` in the background, find its PID with `pgrep`, and stop it with `kill`. Check the exit code.
6. Fetch JSON from a public API with `curl -s` (for example `https://api.github.com/repos/git/git`) and print just the star count with `jq`.

## Chapter 4: Shell scripting

A shell script is a file of commands you would otherwise type by hand. Write one the second time you repeat a task, and keep it in Git with the project it serves. This chapter teaches enough bash to write scripts that are safe, readable and easy to debug, and it tells you when to stop and use Python instead.

### 4.1 Your first script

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

### 4.2 Strict mode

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

### 4.3 The building blocks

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

### 4.4 A complete, careful script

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

### 4.5 Lint your scripts: ShellCheck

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

### 4.6 Debugging scripts

| Technique | How |
| --- | --- |
| Trace every command as it runs | `bash -x script.sh`, or `set -x` ... `set +x` around a section |
| Check syntax without running | `bash -n script.sh` |
| Print a variable's exact contents | `declare -p varname` |
| Stop at a line | Add `read -rp "paused, press Enter"` temporarily |

`set -x` prints each command after expansion with a `+` in front, so you see exactly what the shell ran, quotes and all. It solves most "why did that happen" questions in seconds.

### 4.7 When to switch to Python

Shell is excellent at gluing programs together and poor at everything else. Move to Python, or another general-purpose language, when you notice any of these:

- The script is longer than about 100 lines, or has more than a few functions.
- You need data structures beyond a flat list: dictionaries of lists, nested records, JSON you have to transform rather than just query.
- You need arithmetic beyond integers, real error handling, or unit tests.
- It must run unchanged on Windows without WSL.

Python's `subprocess`, `pathlib` and `shutil` modules do everything this chapter's script did, portably. The fundamentals book in this series teaches them. PowerShell is a third option on Windows teams, with scripts saved as `.ps1` files.

### 4.8 Scheduling scripts

Scripts often need to run on their own. On Linux and macOS, **cron** runs commands on a schedule. Edit your schedule with `crontab -e`. Each line has five time fields (minute, hour, day of month, month, day of week) and a command:

```
# Back up notes every day at 02:30
30 2 * * * /home/ada/bin/backup.sh -k 7 /home/ada/notes /home/ada/backups >> /home/ada/backup.log 2>&1
```

Cron runs with a minimal environment, so use absolute paths everywhere and redirect output to a log. Modern Linux systems also offer systemd timers, and Windows has Task Scheduler (`schtasks` or `Register-ScheduledTask`). For anything tied to a code repository, a scheduled GitHub Actions workflow (Chapter 14) is often simpler.

### Exercises

1. Write `mkproject.sh NAME` that creates `NAME/{src,tests,docs}`, a `README.md` containing the name as a heading, and refuses to run if `NAME` already exists. Exit with 2 on bad usage and 1 if the folder exists.
2. Run `backup.sh` with `bash -x` and read the trace. Find the line where `keep` is used.
3. `backup.sh` breaks if the source folder's name contains a newline, and old-backup clean-up assumes `ls` sorting. Rewrite the clean-up with `find ... -printf '%T@ %p\n' | sort -rn` and check it with ShellCheck.
4. Write a script that prints, for each `.py` file in a folder, its name and number of lines, sorted by size. Then write the same thing in Python and compare which is clearer.
5. Add a `-n` (dry run) option to `backup.sh` that prints what it would do without creating or deleting anything.
6. Install ShellCheck and run it on any shell script in a project you use. Fix every warning or justify it with a comment.

## Chapter 5: Git fundamentals

Git records snapshots of your project so that you can see what changed, when and why, return to any earlier state, and work on several ideas at once. It is the single most important tool in this book. Every later chapter assumes your work is in a Git repository.

### 5.1 What version control gives you

Without version control, projects collect folders named `final`, `final2` and `final-really`. With Git you get:

- **History.** Every saved state, with who made it and a message saying why.
- **Safety.** You can undo almost anything, and experiments cost nothing.
- **Parallel work.** Branches let several features, or several people, move forward at once (Chapter 6).
- **Collaboration.** A shared copy on a server such as GitHub lets a team review and combine work (Chapter 8).

Git is **distributed**: every clone holds the full history, so you can commit, branch and browse history offline. It was created by Linus Torvalds in 2005 for Linux kernel development, and the free book [*Pro Git*](https://git-scm.com/book/en/v2) by Scott Chacon and Ben Straub is the best long-form reference after this chapter.

### 5.2 Install and configure

| System | Install |
| --- | --- |
| Linux (Debian, Ubuntu) | `sudo apt install git` |
| macOS | `xcode-select --install` or `brew install git` |
| Windows | Git for Windows from [git-scm.com](https://git-scm.com/downloads), or `winget install --id Git.Git -e`. It includes Git Bash |

Tell Git who you are, once per machine. This information is stamped on every commit:

```
$ git config --global user.name "Ada Lovelace"
$ git config --global user.email "ada@example.com"
$ git config --global init.defaultBranch main
$ git config --global core.editor "code --wait"     # or nano, vim
$ git config --list --show-origin                   # see everything and where it was set
```

Settings live in three places: `--system` for the machine, `--global` for your user (in `~/.gitconfig`), and `--local` for one repository (in `.git/config`). The more specific one wins.

### 5.3 The three areas

Git's central idea is that a change moves through three places before it is safely in history.

```
 working tree           staging area (index)         repository (.git)
 your files on disk ──► what will go in the ──►      committed snapshots,
                  git add    next commit      git commit   permanent history
       ◄────────────────────────────────────────────────
                   git restore / git checkout
```

The **staging area** is what makes Git different from a simple "save". It lets you choose exactly which changes go into a commit, so one commit can hold one logical change even if you edited five things at once.

### 5.4 A first repository, step by step

Every command below was run as shown, with Git 2.43.

```
$ git init greeter
Initialized empty Git repository in /home/user/lab/ch5/greeter/.git/
$ cd greeter
$ git status
On branch main

No commits yet

nothing to commit (create/copy files and use "git add" to track)
```

Create two files, `greet.py` and `README.md`:

```
def greet(name):
    return f"Hello, {name}!"

if __name__ == "__main__":
    print(greet("world"))
```

```
$ git status --short          # ?? means untracked: Git sees it but is not tracking it
?? README.md
?? greet.py
$ git add greet.py README.md
$ git status --short          # A means added to the staging area
A  README.md
A  greet.py
$ git commit -m "Add greeter script and README"
[main (root-commit) 65ca2e9] Add greeter script and README
 2 files changed, 6 insertions(+)
 create mode 100644 README.md
 create mode 100644 greet.py
```

`65ca2e9` is the start of the commit's **hash**, a 40-character fingerprint of its contents and history. Yours will differ, because the hash includes your name, email and the time.

Now change `"world"` to `"Git"` in `greet.py` and look at the difference before staging it:

```
$ git diff
diff --git a/greet.py b/greet.py
index 834c649..51dd071 100644
--- a/greet.py
+++ b/greet.py
@@ -2,4 +2,4 @@ def greet(name):
     return f"Hello, {name}!"
 
 if __name__ == "__main__":
-    print(greet("world"))
+    print(greet("Git"))
```

Lines starting `-` were removed and `+` were added. The `@@` line says where in the file the change is.

```
$ git add greet.py
$ git diff --staged --stat     # what is staged, summarised
 greet.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git commit -m "Greet Git instead of the world"
$ git log --oneline --graph --decorate
* fd037cf (HEAD -> main) Greet Git instead of the world
* 65ca2e9 Add greeter script and README
```

`HEAD` is Git's name for "where you are now". Here it points at the branch `main`, which points at the newest commit.

### 5.5 Everyday commands

| Command | What it does |
| --- | --- |
| `git status` (`-s` for short) | What is changed, staged and untracked |
| `git add <file>` | Stage a file's current contents |
| `git add -p` | Stage part of a file, hunk by hunk. Answer `y` or `n` for each change |
| `git commit -m "message"` | Record the staged snapshot |
| `git commit` | Open your editor for a longer message |
| `git diff` | Unstaged changes |
| `git diff --staged` | Staged changes, what the next commit will contain |
| `git log --oneline --graph` | Compact history |
| `git show <commit>` | One commit's message and changes |
| `git restore <file>` | Throw away unstaged changes to a file |
| `git restore --staged <file>` | Unstage a file but keep the changes |
| `git mv old new` / `git rm file` | Rename or delete a tracked file and stage that change |
| `git blame <file>` | Which commit last changed each line |

`git restore` and `git switch` (Chapter 6) arrived in Git 2.23 in 2019 to split up the overloaded `git checkout`. Older tutorials use `git checkout -- <file>` for what `git restore` does now.

**Safety:** `git restore <file>` discards uncommitted changes permanently. Git cannot recover work it never saw. Commit or stash first if in doubt (Section 5.9).

### 5.6 Exploring history

```
$ git log --follow --format='%h %s' -- greet.py    # commits that touched one file
fd037cf Greet Git instead of the world
65ca2e9 Add greeter script and README
$ git blame -s greet.py
^65ca2e9 1) def greet(name):
^65ca2e9 2)     return f"Hello, {name}!"
^65ca2e9 3) 
^65ca2e9 4) if __name__ == "__main__":
fd037cfe 5)     print(greet("Git"))
```

Other useful queries:

| Question | Command |
| --- | --- |
| What changed in the last three commits? | `git log -p -3` |
| Which commits mention "login"? | `git log --grep=login` |
| When did this string appear or disappear? | `git log -S "API_KEY" --oneline` |
| What did the file look like then? | `git show 65ca2e9:greet.py` |
| Who changed what this week? | `git log --since="1 week ago" --format="%an %s"` |

### 5.7 Ignoring files

Some files should never be committed: build output, dependency folders, editor settings, logs and, above all, secrets. List patterns in a `.gitignore` file at the root of the repository, and commit that file.

```
$ printf '__pycache__/\n*.pyc\n.env\n' > .gitignore
$ git status --short             # __pycache__ and .env no longer appear
?? .gitignore
$ git check-ignore -v .env       # which rule ignores this file?
.gitignore:3:.env	.env
```

GitHub maintains starter `.gitignore` files for most languages in the [github/gitignore](https://github.com/github/gitignore) repository.

**Never commit secrets** such as API keys, passwords or private keys. Once pushed, assume they are compromised: deleting the file in a later commit leaves it in history. Revoke and replace the secret first, then clean history if needed (Chapter 7). Keep secrets in environment variables or a `.env` file that is ignored, and see the clean code book in this series for configuration patterns.

### 5.8 Writing good commit messages

A commit message is a note to the future, often to yourself. The widely used convention:

```
Short summary in the imperative, about 50 characters

Wrap the body at about 72 characters. Explain what changed and why,
not how: the diff already shows how. Mention the issue it fixes.

Fixes #42
```

"Add retry to the upload client" reads as an instruction to the code base, matching Git's own messages such as "Merge branch". Make each commit one logical change that leaves the project working. Small, focused commits make review, `git bisect` and reverting far easier (Chapter 7). Some teams also use the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) format (`feat:`, `fix:`, `docs:`) so tools can generate changelogs.

### 5.9 Stashing work in progress

`git stash` puts uncommitted changes on a shelf and gives you a clean working tree, for example to switch tasks urgently.

```
$ git stash push -m "half-done refactor"
Saved working directory and index state On main: half-done refactor
$ git stash list
stash@{0}: On main: half-done refactor
$ git stash pop              # reapply the newest stash and remove it from the shelf
```

### 5.10 How Git stores things

Knowing a little of the internals makes Git's behaviour predictable. A repository is a database of four kinds of **objects**, each named by the hash of its contents:

| Object | Holds |
| --- | --- |
| blob | The contents of one file |
| tree | A folder listing: names, modes and the hashes of blobs and sub-trees |
| commit | A tree hash, parent commit hashes, author, committer, date and message |
| tag | A named, annotated pointer to a commit (Chapter 8) |

You can look at them directly:

```
$ git cat-file -p HEAD
tree 34ff96c9d49ef6a5ef157e4f039d252a498cfd10
parent 65ca2e92de5cda744c6d1deb734de37862b13aa2
author Ada Lovelace <ada@example.com> 1797847500 +0000
committer Ada Lovelace <ada@example.com> 1797847500 +0000
...
$ git ls-tree HEAD
100644 blob c6707f32c62c913afc80f60f8dad4cb89d265e6c	README.md
100644 blob 51dd071241741adc4c2f476bec548a0b28dc3f3e	greet.py
```

Three consequences follow. A commit is a full snapshot, not a list of changes; Git computes diffs when you ask. Changing anything in an old commit changes its hash and every hash after it, which is why rewriting shared history causes trouble (Chapter 7). And a **branch** is nothing more than a small file holding one commit hash, which is why branches in Git are instant and cheap (Chapter 6). Git has used SHA-1 hashes for most of its history. It can also create SHA-256 repositories (`git init --object-format=sha256`), and the Git project has announced plans to make SHA-256 the default in Git 3.0.

### 5.11 Line endings across systems

Windows tools write CRLF line endings and Linux tools expect LF (Chapter 2). Without care, every line of a file shows as changed when a Windows and a Linux developer edit it. Add a `.gitattributes` file to the repository so the rule travels with the project:

```
* text=auto eol=lf
*.bat text eol=crlf
*.png binary
```

`text=auto` lets Git normalise text files to LF in the repository. See the [gitattributes documentation](https://git-scm.com/docs/gitattributes) for details.

### Exercises

1. Configure your name, email and default branch. Run `git config --list --show-origin` and find where each value came from.
2. Create a repository, make three commits that each change one thing, and view them with `git log --oneline --graph`.
3. Edit two unrelated parts of one file. Use `git add -p` to commit them as two separate commits.
4. Make a change, stage it, then unstage it with `git restore --staged`. Make another change and discard it with `git restore`. Explain the difference.
5. Add a `.gitignore` that ignores `*.log` and a `build/` folder. Prove it works with `git status` and `git check-ignore -v`.
6. Use `git cat-file -p` to walk from `HEAD` to its tree to one blob, and print the file's contents from the blob hash alone.
7. Rewrite three commit messages from a project you know, following the conventions in Section 5.8.

## Chapter 6: Branching and merging

A branch lets you develop a change in isolation and combine it with the main line when it is ready. In Git a branch is just a movable label on a commit, so creating one is instant. Use them freely: one branch per feature, fix or experiment.

### 6.1 Branches are pointers

After the commits in Chapter 5, the picture looks like this. `main` is a label pointing at the newest commit, and `HEAD` says which branch you are on.

```
            HEAD
             │
             ▼
            main
             │
             ▼
  A ◄─────── B
```

`git switch -c feature/tax` creates a new label at the same commit and moves `HEAD` to it. When you commit, only the label `HEAD` points to moves forward. `main` stays where it was.

```
  A ◄── B ◄── C     ◄── feature/tax ◄── HEAD
        ▲
        └── main
```

### 6.2 Creating and switching

| Command | Effect |
| --- | --- |
| `git branch` | List local branches; `*` marks the current one |
| `git branch -v` | Also show each branch's latest commit |
| `git switch -c <name>` | Create a branch here and switch to it |
| `git switch <name>` | Switch to an existing branch |
| `git switch -` | Switch back to the previous branch |
| `git branch -d <name>` | Delete a branch that has been merged |
| `git branch -D <name>` | Force-delete an unmerged branch (its commits become unreachable) |
| `git branch -m <old> <new>` | Rename a branch |

Switching changes the files in your working tree to match the branch. If you have uncommitted changes that would be overwritten, Git refuses. Commit or stash them first (Section 5.9).

Name branches by purpose, with a prefix your team agrees on: `feature/tax`, `fix/login-timeout`, `docs/install-guide`.

### 6.3 A fast-forward merge

The examples use a small `pricing.py` module, run with Git 2.43. Starting from one commit on `main`:

```
$ git switch -c feature/tax
Switched to a new branch 'feature/tax'
$ # ...add a with_tax() function to pricing.py...
$ git commit -qam "Add with_tax"
$ git switch main
Switched to branch 'main'
$ git merge feature/tax
Updating 227d85a..58ba59c
Fast-forward
 pricing.py | 3 +++
 1 file changed, 3 insertions(+)
$ git branch -d feature/tax
Deleted branch feature/tax (was 58ba59c).
```

`main` had not moved since the branch started, so Git simply slid the `main` label forward. That is a **fast-forward**: no new commit is created and history stays a straight line.

### 6.4 A three-way merge

Usually `main` moves on while you work. Here one commit lands on `main` while `feature/discount` gets another:

```
$ git switch -qc feature/discount
$ # ...change price() so it never returns a negative number...
$ git commit -qam "Never return a negative price"
$ git switch -q main
$ # ...add version.py...
$ git commit -qm "Add version"
$ git merge --no-edit feature/discount
Merge made by the 'ort' strategy.
 pricing.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git log --oneline --graph --all
*   8e4f6fe Merge branch 'feature/discount'
|\  
| * 91c7695 Never return a negative price
* | 4d7427a Add version
|/  
* 58ba59c Add with_tax
* 227d85a Add pricing module
```

Git found the **merge base**, the last commit both branches share (`58ba59c`), compared each side with it, and combined the two sets of changes. Because they touched different lines, it could do this automatically and record a **merge commit** with two parents. `ort` is Git's default merge strategy since version 2.34.

### 6.5 Resolving a conflict

When both sides change the same lines differently, Git cannot choose and stops with a **conflict**. Here `main` sets the default tax rate to 21% and a branch sets it to 25%:

```
$ git merge feature/rate-25
Auto-merging pricing.py
CONFLICT (content): Merge conflict in pricing.py
Automatic merge failed; fix conflicts and then commit the result.
$ git status --short
UU pricing.py
$ cat pricing.py
def price(amount):
    return round(max(amount, 0), 2)

<<<<<<< HEAD
def with_tax(amount, rate=0.21):
=======
def with_tax(amount, rate=0.25):
>>>>>>> feature/rate-25
    return price(amount * (1 + rate))
```

`UU` means "unmerged, both modified". Between `<<<<<<<` and `=======` is your side (`HEAD`, the branch you are on). Between `=======` and `>>>>>>>` is the incoming branch. The lines outside the markers merged cleanly.

To resolve: edit the file to the correct final content, remove every marker, test, then stage and commit.

```
$ # ...edit pricing.py to keep rate=0.21 and delete the markers...
$ git add pricing.py
$ git commit --no-edit
$ python3 -c "import pricing; print(pricing.with_tax(100))"
121.0
```

The right answer is a decision, not a mechanical choice. Sometimes it is one side, sometimes both, sometimes new code. Talk to the author of the other change when you are not sure what they intended.

**See the original too.** Set this once and conflicts also show the merge base, so you can see what each side changed from:

```
$ git config --global merge.conflictStyle zdiff3
```

The same kind of conflict then looks like this. The section after `|||||||` is the common ancestor, which makes it obvious that one side changed 0.21 to 0.4 and the other to 0.3:

```
<<<<<<< HEAD
def with_tax(amount, rate=0.4):
||||||| f9664fa
def with_tax(amount, rate=0.21):
=======
def with_tax(amount, rate=0.3):
>>>>>>> x
```

| When resolving | Command |
| --- | --- |
| Give up and return to before the merge | `git merge --abort` |
| Take your side for a whole file | `git checkout --ours <file>` |
| Take their side for a whole file | `git checkout --theirs <file>` |
| Use a visual merge tool | `git mergetool` (configure with `merge.tool`) |
| List files still in conflict | `git diff --name-only --diff-filter=U` |

VS Code, JetBrains IDEs and most Git GUIs show conflicts with buttons to accept either side or both (Chapter 9). **Safety:** search the whole project for `<<<<<<<` before committing a resolution. Committed conflict markers are a common and embarrassing bug.

### 6.6 How to avoid painful conflicts

- **Merge small and often.** A branch that lives for a day rarely conflicts. One that lives for a month always does.
- **Bring `main` into long branches regularly** with `git merge main` (or rebase, Chapter 7), so conflicts arrive in small pieces.
- **Keep formatting automatic.** When everyone runs the same formatter, whitespace and style never conflict (Chapter 9).
- **Separate moves from edits.** Rename or move a file in one commit and change it in the next, so Git can track the rename.

### 6.7 Branching strategies

A team needs to agree how branches flow. Three common models:

| Model | How it works | Good for |
| --- | --- | --- |
| Trunk-based development | Everyone merges small changes to `main` at least daily. Unfinished features hide behind feature flags | Teams with strong automated tests and continuous deployment |
| GitHub flow | `main` is always deployable. Each change is a short-lived branch merged through a reviewed pull request | Most web and open-source projects. The default in this book |
| Git flow | Long-lived `develop` and `main`, plus `feature/`, `release/` and `hotfix/` branches | Software shipped in numbered versions with parallel maintenance |

Git flow was popular in the 2010s. Its own author, Vincent Driessen, added a note in 2020 recommending simpler workflows such as GitHub flow for continuously delivered software ([nvie.com](https://nvie.com/posts/a-successful-git-branching-model/)). Start with GitHub flow and add structure only when you need it. Chapter 8 shows the pull request side of this workflow.

### 6.8 Merge commit, squash or rebase?

When a branch is finished, there are three ways to bring it into `main`. GitHub offers all three as buttons on a pull request.

| Method | Resulting history | Trade-off |
| --- | --- | --- |
| Merge commit (`git merge --no-ff`) | All branch commits plus a merge commit | Complete record of what happened, but the graph gets busy |
| Squash (`git merge --squash`, then commit) | One new commit on `main` containing the whole branch | Clean linear history; individual branch commits are lost from `main` |
| Rebase then fast-forward | Branch commits replayed on top of `main`, no merge commit | Linear history with every commit kept; needs care (Chapter 7) |

Pick one per project and use it consistently. Squash merging is a popular default for pull requests because each change lands as one tidy, revertable commit.

### 6.9 Working on two branches at once: worktrees

Switching branches swaps your files, which is disruptive when you are mid-change and an urgent fix arrives. A **worktree** checks out a second branch in a separate folder, sharing the same repository:

```
$ git worktree add ../shop-hotfix -b hotfix
$ git worktree list
/home/user/lab/ch6/shop         6f323fe [main]
/home/user/lab/ch6/shop-hotfix  6f323fe [hotfix]
$ git worktree remove ../shop-hotfix      # when finished
```

Each branch can be checked out in only one worktree at a time. Git refuses to switch to `hotfix` in the main folder while it is checked out in `shop-hotfix`.

### Exercises

1. Create a branch, make two commits, switch back to `main` and merge it. Was it a fast-forward? Why?
2. Recreate the three-way merge in Section 6.4 and draw the resulting graph by hand before checking it with `git log --oneline --graph --all`.
3. Deliberately create a conflict in a two-line file. Resolve it once by keeping both changes and once with `git merge --abort`.
4. Turn on `merge.conflictStyle zdiff3` and create another conflict. Explain what the middle section tells you.
5. Try `git merge --squash` on a branch with three commits. How many commits appear on `main`, and what happens when you run `git branch -d` on the branch afterwards?
6. Write a one-paragraph branching policy for a three-person team that deploys a website several times a day.

## Chapter 7: Rewriting history and fixing mistakes

Almost nothing you do in Git is truly lost, because Git keeps old commits for weeks even after you move away from them. This chapter teaches the repair tools, and one rule that keeps them safe: **rewrite only commits you have not shared**. Once others have a commit, fix it with a new commit instead.

### 7.1 Which tool for which mistake

| Situation | Shared already? | Tool |
| --- | --- | --- |
| Typo in the last commit's message, or forgot a file | No | `git commit --amend` |
| Want to undo the last few commits but keep the changes | No | `git reset --soft` or `git reset` |
| Want to throw away the last few commits entirely | No | `git reset --hard` (careful) |
| A pushed commit introduced a bug | Yes | `git revert <commit>` |
| Tidy a messy branch before review | No (or only on your own branch) | `git rebase -i` |
| Bring your branch up to date with `main` | Either | `git rebase main` or `git merge main` |
| Need one commit from another branch | Either | `git cherry-pick <commit>` |
| Deleted a branch or reset too far | Either | `git reflog`, then `git branch` or `git reset` |
| Find which commit introduced a bug | Either | `git bisect` |
| Committed a secret | Yes or no | Revoke the secret first, then rewrite (Section 7.9) |

### 7.2 Amending the last commit

`git commit --amend` replaces the last commit with a new one that includes whatever is staged, and lets you change the message.

```
$ echo "c" >> notes.txt
$ git add notes.txt
$ git commit --amend -m "Add b and c"
$ git log --oneline
ab052a2 Add b and c
f55cbb0 Add notes
```

The old commit is replaced, not edited: the new one has a different hash. That is harmless locally and a problem if the old one was already pushed.

### 7.3 Reset: moving a branch backwards

`git reset <commit>` moves the current branch label to another commit. Its three modes differ in what happens to the changes from the commits you step back over:

| Mode | Branch moves | Staging area | Working files |
| --- | --- | --- | --- |
| `--soft` | Yes | Keeps the changes, staged | Unchanged |
| `--mixed` (default) | Yes | Changes unstaged | Unchanged |
| `--hard` | Yes | Reset | **Changes discarded** |

```
$ git commit -qam "Add d"
$ git reset --soft HEAD~1         # undo the commit, keep the change staged
$ git status --short
M  notes.txt
$ git reset                        # unstage it (mixed reset to HEAD)
$ git status --short
 M notes.txt
$ git reset --hard                 # discard the change entirely
$ git status --short
$
```

`HEAD~1` means "one commit before `HEAD`", and `HEAD~3` three before. `HEAD^2` is different: it means the second parent of a merge commit.

**Safety:** `git reset --hard` deletes uncommitted work with no undo. Committed work it moves past is still recoverable through the reflog (Section 7.7), but uncommitted edits are not.

### 7.4 Revert: undoing a shared commit safely

`git revert` creates a new commit that applies the exact opposite of an earlier one. History only moves forward, so it is safe on shared branches.

```
$ git commit -qam "Introduce bug"
$ git revert --no-edit HEAD
[main 85c176f] Revert "Introduce bug"
$ git log --oneline
85c176f Revert "Introduce bug"
6dd96d7 Introduce bug
ab052a2 Add b and c
```

To revert a merge commit, tell Git which parent is the main line: `git revert -m 1 <merge-commit>`.

### 7.5 Rebase: replaying commits on a new base

`git rebase main` takes the commits on your branch that are not on `main` and replays them, one by one, on top of the newest `main`. The result looks as if you had started your work from today's `main`.

```
$ git log --oneline --graph --all          # before
* 07307ec Main moves on
| * fdb39d2 Feature part 2
| * 00932e7 Feature part 1
|/  
* 1476031 Initial
$ git switch feature
$ git rebase main
Successfully rebased and updated refs/heads/feature.
$ git log --oneline --graph --all          # after
* 572a989 Feature part 2
* ef8aebb Feature part 1
* 07307ec Main moves on
* 1476031 Initial
```

Look at the hashes. `Feature part 1` was `00932e7` and is now `ef8aebb`. Rebasing creates **new** commits with the same changes and throws the old ones away. That is why the rule at the top of this chapter matters: if a teammate had built on `00932e7`, their history and yours now disagree.

If a replayed commit conflicts, Git stops. Resolve the conflict as in Chapter 6, then `git add` the file and run `git rebase --continue`. `git rebase --abort` returns everything to how it was before you started.

**Merge or rebase to update a branch?** Both are correct. Merging preserves exactly what happened and never rewrites anything. Rebasing gives a straight, easy-to-read history. A common team rule is: rebase your own unshared branch onto `main` freely; never rebase `main` or any branch others are using.

### 7.6 Interactive rebase: editing a series of commits

`git rebase -i <base>` opens an editable to-do list of the commits after `<base>`:

```
pick b43d670 Feature part 1
pick f6e4b1b Feature part 2

# Rebase 07307ec..f6e4b1b onto 07307ec (2 commands)
```

Change the word in front of each line, reorder lines, or delete them, then save and close.

| Command | Effect |
| --- | --- |
| `pick` | Keep the commit as is |
| `reword` | Keep it but edit the message |
| `edit` | Stop after it so you can change it or split it |
| `squash` | Combine with the previous commit and merge the messages |
| `fixup` | Combine with the previous commit and discard this message |
| `drop` | Remove the commit |

Changing the second `pick` to `squash` and writing a new message turned two commits into one:

```
$ git rebase -i main          # changed line 2 to "squash", message "Add the feature"
$ git log --oneline
adf5349 Add the feature
07307ec Main moves on
1476031 Initial
```

**Fixup commits** make this nearly automatic. When you spot a small mistake in an earlier commit on your branch, commit the correction with `--fixup` pointing at it, and let `--autosquash` fold it in:

```
$ git commit --fixup=<commit-to-fix>
$ git log --oneline
4585ece fixup! Feature part 1
572a989 Feature part 2
ef8aebb Feature part 1
$ git rebase -i --autosquash main     # the to-do list arrives pre-arranged; just save
$ git log --oneline
f6e4b1b Feature part 2
b43d670 Feature part 1
...
```

Set `git config --global rebase.autoSquash true` to make `--autosquash` the default.

### 7.7 The reflog: Git's safety net

Every time `HEAD` moves (a commit, switch, reset, rebase or merge), Git writes a line to the **reflog**. It is local to your clone and kept for 90 days by default. Here a branch with an unmerged commit was force-deleted, then rescued:

```
$ git branch -D experiment
Deleted branch experiment (was 257cfd4).
$ git reflog
85c176f HEAD@{0}: checkout: moving from experiment to main
257cfd4 HEAD@{1}: commit: Experimental e
85c176f HEAD@{2}: checkout: moving from main to experiment
85c176f HEAD@{3}: revert: Revert "Introduce bug"
$ git branch experiment 257cfd4
$ git log --oneline -1 experiment
257cfd4 Experimental e
```

The same technique undoes a bad reset or rebase: find the line from before it and run `git reset --hard HEAD@{n}`. When something goes wrong in Git, stop, run `git reflog`, and read before typing anything else.

### 7.8 Cherry-pick and bisect

**Cherry-pick** copies one commit from anywhere onto the current branch, as a new commit. It is the standard way to bring a bug fix from `main` to a release branch.

```
$ git switch main
$ git cherry-pick feature
[main ff67b15] Add the feature
```

**Bisect** finds the commit that introduced a bug by binary search. You name one good and one bad commit, and Git checks out the midpoint for you to test, halving the range each time. Twelve commits need about four tests, and a thousand need about ten. Better still, give it a script that exits 0 for good and non-zero for bad, and it runs unattended.

Here a 12-commit history has a broken `add()` function somewhere, and `test_calc.py` asserts that `add(2, 3) == 5`:

```
$ git bisect start HEAD HEAD~11        # bad, then good
$ git bisect run python3 -B test_calc.py
Bisecting: 5 revisions left to test after this (roughly 3 steps)
[f3e5f08...] Revision 6
running 'python3' '-B' 'test_calc.py'
ok
Bisecting: 2 revisions left to test after this (roughly 2 steps)
[f2e9b8b...] Revision 9
running 'python3' '-B' 'test_calc.py'
...
2f39094f011b94b7457ea53b467f3e7615028432 is the first bad commit
    Revision 8
$ git bisect reset                     # return to where you started
```

A real lesson from testing this example: the first run without `-B` reported the wrong commit. Python caches compiled modules in `__pycache__`, and because `git bisect` swaps files faster than the cache's timestamp check can notice, a stale cached `calc` module was used. `python3 -B` disables writing the cache. When a bisect result looks wrong, suspect build artefacts left over from another commit, and clean them in the test script (`git clean -fdx` removes everything untracked, so use it with care).

### 7.9 Removing a secret from history

If you commit a password, key or token, do these steps in this order:

1. **Revoke or rotate the secret immediately.** Assume it is already copied. Bots scan public repositories for keys within minutes. Rewriting history does not un-leak anything.
2. If the commit was never pushed, remove it with `git reset` or an interactive rebase.
3. If it was pushed, rewrite history with [git filter-repo](https://github.com/newren/git-filter-repo), which the Git project recommends over the older `git filter-branch`. For example `git filter-repo --path config/secrets.yml --invert-paths` removes a file from every commit (**not run**: it rewrites a whole repository). Then force-push and ask every collaborator to re-clone.
4. Prevent a repeat with `.gitignore`, a pre-commit secret scanner, and GitHub's push protection (Chapter 8).

### 7.10 Force-pushing safely

After rewriting commits that you have already pushed to your own branch, a normal push is rejected because the remote branch is no longer an ancestor of yours. Use:

```
$ git push --force-with-lease       # not run: needs a remote
```

`--force-with-lease` overwrites the remote branch only if it still points where your clone last saw it, so you cannot silently destroy a commit a colleague pushed in the meantime. Plain `--force` has no such check. Never force-push to `main` or any shared branch. Protect those branches on GitHub so nobody can (Chapter 8).

### Exercises

1. Make a commit, then amend it twice: once to fix the message and once to add a forgotten file. Compare the hashes with `git reflog`.
2. Make three commits. Use `git reset --soft HEAD~3` and recommit them as one. Then do it again with `git rebase -i` and `squash`. Which did you prefer?
3. Make a "bad" commit (do not push it), revert it, and look at the revert's diff with `git show`.
4. Create a branch with two commits, delete it with `git branch -D`, and recover it from the reflog.
5. Create a branch that diverges from `main`, then integrate it once with `git merge main` and once (on a copy) with `git rebase main`. Draw both resulting graphs.
6. Write a 20-commit history where one commit breaks a test, and find it with `git bisect run`. Then reproduce the stale-cache trap from Section 7.8 by removing `-B`.

## Chapter 8: Collaborating on GitHub

A remote repository is a copy of your project on a server that everyone on the team pushes to and fetches from. GitHub is the largest host. GitLab, Bitbucket, Codeberg and self-hosted Forgejo or Gitea work the same way at the Git level, with different names for some features (GitLab says "merge request" where GitHub says "pull request").

### 8.1 Remotes, push and fetch

A **remote** is a named URL. `git clone` creates one called `origin` automatically. Four commands move commits between your clone and a remote:

| Command | Direction | Effect |
| --- | --- | --- |
| `git fetch` | Remote to you | Download new commits and update `origin/*` branches. Your own branches do not change |
| `git pull` | Remote to you | `fetch`, then merge (or rebase) into your current branch |
| `git push` | You to remote | Upload your commits and move the remote branch |
| `git clone <url>` | Remote to you | Copy a whole repository and set up `origin` |

`origin/main` is a **remote-tracking branch**: your clone's memory of where `main` was on the server the last time you fetched. It is read-only from your side.

All the commands in this section were run against a local "server" made with `git init --bare server.git`, which behaves exactly like a GitHub remote without the network. Two clones, `alice` and `bob`, play two developers.

```
$ git clone server.git alice && cd alice
$ # ...create README.md and commit...
$ git push -u origin main
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
$ git remote -v
origin	/home/user/lab/ch8/server.git (fetch)
origin	/home/user/lab/ch8/server.git (push)
```

`-u` (short for `--set-upstream`) links your local `main` to `origin/main`, so later a bare `git push` or `git pull` knows where to go, and `git status` can tell you if you are ahead or behind.

### 8.2 When the remote has moved on

Alice and Bob both commit to `main`. Alice pushes first. Bob's push is then rejected, because accepting it would throw away Alice's commit:

```
$ git push
To /home/user/lab/ch8/server.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/home/user/lab/ch8/server.git'
hint: Updates were rejected because the remote contains work that you do not
...
$ git pull --rebase
Successfully rebased and updated refs/heads/main.
$ git log --oneline --graph
* c602805 Bob adds a file
* 9d9f64a Alice adds a file
* b9ec5ce Start project
$ git push
```

`git pull --rebase` fetched Alice's commit and replayed Bob's on top, giving a straight history. Plain `git pull` would have created a merge commit instead. Choose a default once:

```
$ git config --global pull.rebase true     # or false for merge
```

Rebasing here is safe because Bob's commit had never been pushed (Chapter 7's rule).

### 8.3 Authenticating to GitHub

GitHub does not accept your account password for Git operations. Use one of these (**not run**: they need a GitHub account):

| Method | Setup |
| --- | --- |
| GitHub CLI (easiest) | `gh auth login`, then choose HTTPS. It stores a token and configures Git for you |
| SSH key | `ssh-keygen -t ed25519 -C "you@example.com"`, add the `.pub` file in GitHub's settings under SSH keys, then use `git@github.com:owner/repo.git` URLs |
| Personal access token | Create a fine-grained token in settings and use it as the password for HTTPS. Git Credential Manager (bundled with Git for Windows) can store it |

GitHub's guide to [connecting with SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) covers each step. Keep private keys private (`chmod 600`, Chapter 2), protect them with a passphrase, and never commit them. Turn on two-factor authentication for your GitHub account.

### 8.4 The pull request workflow

The **pull request** (PR) is how most teams and almost all open-source projects review and merge changes. It is GitHub flow from Chapter 6 in practice:

```
  1. branch      2. commit and push      3. open PR       4. review + CI      5. merge
  main ──┬──────────────────────────────────────────────────────────────────►●──►
         │                                                                   ▲
         └─► fix/readme ──●──●── push ──► PR #12 ──► comments, fixes, ✓ ────┘
```

With the GitHub CLI (**not run**: needs an account and network):

```
$ git switch -c fix/readme
$ # ...edit, commit...
$ git push -u origin fix/readme
$ gh pr create --title "Explain how to run" --body "Adds run instructions. Closes #11."
$ gh pr status                  # PRs involving you
$ gh pr checks                  # CI results for this branch's PR
$ gh pr merge --squash --delete-branch
```

The same steps work entirely in the browser: after you push a branch, GitHub offers a "Compare & pull request" button.

**A good pull request** is small (a few hundred changed lines at most), does one thing, and explains itself:

- **What and why** in the description, with a link to the issue it addresses. Writing `Closes #11` closes that issue automatically when the PR merges.
- **How it was tested**, and screenshots for visual changes.
- **Draft status** (`gh pr create --draft`) when you want early feedback before it is ready.

### 8.5 Reviewing code

Reviews catch bugs, spread knowledge and keep a code base consistent. On GitHub a reviewer can comment on lines, suggest an exact change the author applies with one click, and finish with **Comment**, **Approve** or **Request changes**.

As a reviewer:

1. Read the description first, then the tests, then the code.
2. Check correctness, clarity and missing tests before style. Leave style to automated formatters and linters.
3. Ask questions rather than issue orders ("What happens if `items` is empty?").
4. Label optional points as such ("nit:") so the author knows what blocks merging.
5. Review promptly. A pull request waiting two days slows the whole team.

As an author, reply to every comment, push fixes as new commits during review (easier to re-review), and squash at merge time. The clean code book in this series covers what to look for in well-designed code.

### 8.6 Forks: contributing to projects you do not own

For open-source projects where you cannot push, you **fork**: GitHub makes a copy of the repository under your account. You push branches to your fork and open pull requests to the original, called **upstream**.

```
$ gh repo fork owner/project --clone       # not run: forks and clones in one step
$ git remote -v                            # origin = your fork, upstream = the original
$ git fetch upstream
$ git rebase upstream/main                 # keep your branch current
```

Read the project's `CONTRIBUTING.md` before you start. It says how to set up, test and format, and what the maintainers will accept.

### 8.7 Issues, projects and discussions

Beyond code, a repository is a coordination space:

| Feature | Use |
| --- | --- |
| Issues | Bug reports and feature requests, with labels, assignees and milestones. Issue templates in `.github/ISSUE_TEMPLATE/` collect the details you need |
| Projects | Boards and tables that track issues and PRs across repositories |
| Discussions | Questions and open-ended conversation that should not clutter issues |
| Wiki | Long-form documentation, though many teams prefer a `docs/` folder in the repository |

From the terminal: `gh issue list`, `gh issue create`, `gh issue view 11`.

### 8.8 Protecting main and keeping the repository safe

Settings that every shared repository should have:

| Setting | Why |
| --- | --- |
| Branch protection or a ruleset on `main` | Require pull requests, at least one approval and passing CI before merging. Block force-pushes and deletion |
| `CODEOWNERS` file | Automatically requests review from the owners of the paths a PR touches |
| Secret scanning and push protection | GitHub detects known token formats and can block a push that contains one. Free for public repositories |
| Dependabot | Opens PRs to update vulnerable or outdated dependencies (Chapter 11) |
| Required signed commits (optional) | Proves commits really came from their stated author |

Rulesets are GitHub's newer, more flexible form of branch protection ([GitHub Docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).

### 8.9 Tags and releases

A **tag** marks a specific commit permanently, usually a released version. Use **annotated** tags for releases: they store a message, the tagger and a date.

```
$ git tag -a v1.0.0 -m "First release"
$ git push origin v1.0.0            # tags are not pushed by default
$ git tag -n
v1.0.0          First release
$ git describe
v1.0.0
```

`git describe` names the current commit relative to the nearest tag, for example `v1.0.0-3-g946d347` three commits later (the `g` prefixes an abbreviated commit hash), which makes a handy build version string. Most projects number releases with [Semantic Versioning](https://semver.org/): MAJOR.MINOR.PATCH, where a major bump signals breaking changes. A **GitHub release** attaches notes and downloadable files to a tag (`gh release create v1.0.0 --generate-notes`). Chapter 14 automates it.

### 8.10 A clean collaboration routine

The daily loop that keeps a team out of trouble:

```
$ git switch main && git pull           # start from the latest main
$ git switch -c feature/thing           # one branch per change
$ # ...small commits...
$ git fetch && git rebase origin/main   # stay current while working
$ git push -u origin feature/thing      # back up and share
$ gh pr create --fill                   # open the PR; CI runs; ask for review
$ # ...after merge...
$ git switch main && git pull && git branch -d feature/thing
$ git fetch --prune                     # forget remote branches deleted on GitHub
```

### Exercises

1. Recreate the two-developer setup from this chapter with a bare repository and two clones. Produce a rejected push and fix it with `git pull --rebase`.
2. Create a GitHub account if you do not have one, authenticate with `gh auth login`, and create a private repository from an existing local project with `gh repo create --private --source=. --push`.
3. Open a pull request against your own repository, review it yourself in the browser, leave a suggestion, apply it, and squash-merge.
4. Fork a small open-source project, read its `CONTRIBUTING.md`, and make a documentation fix on a branch. You need not open the PR.
5. Turn on a ruleset for `main` in a test repository that requires a pull request. Try to push to `main` directly and read the error.
6. Tag a commit `v0.1.0`, make two more commits, and run `git describe`. Explain each part of the output.

## Chapter 9: Editors and IDEs

Your editor is where you spend most of your working day, so a small investment in setting it up pays back every hour. This chapter explains what modern editors do, compares the main choices, and shows the setup that matters most: automatic formatting, linting and the language features that catch mistakes as you type.

### 9.1 Editor or IDE?

The line has blurred. A **text editor** edits files and is extended with plugins. An **integrated development environment** (IDE) bundles editing, running, debugging, testing and refactoring for particular languages out of the box.

| Tool | Kind | Strengths | Cost |
| --- | --- | --- | --- |
| Visual Studio Code | Extensible editor | Huge extension ecosystem, good for nearly every language, built-in Git and terminal, remote development | Free |
| JetBrains IDEs (PyCharm, IntelliJ IDEA, CLion, WebStorm, Rider) | IDEs | Deep code understanding and refactoring for their language | Free community or limited editions for some; paid for full versions |
| Visual Studio | IDE | C#, .NET and C++ on Windows | Free Community edition; paid editions for companies |
| Vim and Neovim | Terminal editors | Fast, keyboard-driven, available on every server, endlessly configurable | Free |
| Emacs | Extensible editor | Programmable in Lisp, strong for text and many languages | Free |
| Zed, Sublime Text, Helix and others | Editors | Speed and focused design | Varies |

There is no single right answer. A sound default for a beginner is VS Code, plus enough Vim to edit a file on a server. Whatever you pick, learn it deeply rather than switching every few months.

### 9.2 What a modern editor should do for you

| Feature | What it gives you |
| --- | --- |
| Syntax highlighting | Colours that make structure and typos visible |
| Code intelligence | Completion, go to definition, find all references, rename across files, hover documentation |
| Inline diagnostics | Errors and warnings underlined as you type |
| Format on save | Consistent layout with no effort and no arguments in code review |
| Integrated terminal | Run commands without leaving the window |
| Git integration | See changed lines in the margin, stage hunks, resolve conflicts with buttons |
| Debugger | Breakpoints and variable inspection (Chapter 10) |
| Test runner | Run and debug individual tests from the editor |

### 9.3 The Language Server Protocol

Code intelligence used to be rebuilt by every editor for every language. The [Language Server Protocol](https://microsoft.github.io/language-server-protocol/) (LSP), published by Microsoft in 2016, split the work: a **language server** understands one language, and any editor that speaks LSP can use it.

```
   VS Code ─┐                         ┌─ pyright / basedpyright (Python)
   Neovim  ─┼──── LSP (JSON-RPC) ─────┼─ clangd (C, C++)
   Helix   ─┤                         ├─ rust-analyzer (Rust)
   Emacs   ─┘                         └─ gopls (Go), typescript-language-server ...
```

The practical consequence: whichever editor you choose, you get similar completion, navigation and diagnostics, as long as the right language server is installed. When "go to definition" stops working, the language server has usually crashed or cannot find your project's virtual environment (Chapter 11).

### 9.4 Setting up VS Code well

A few steps give you most of the benefit.

1. **Learn the Command Palette:** Ctrl+Shift+P (Cmd+Shift+P on macOS). Every command is searchable there, so you never need to hunt through menus.
2. **Learn Quick Open:** Ctrl+P, then type part of a file name.
3. **Install the language extension** for each language you use (for example the Python extension, which brings the Pylance language server and debugger).
4. **Turn on format on save** and pick a formatter.
5. **Open folders, not files**, so the editor understands the whole project.
6. **Commit shared settings** in `.vscode/settings.json` and recommended extensions in `.vscode/extensions.json`, so the team gets the same setup.

A project-level `settings.json` for a Python project using Ruff:

```
{
  "editor.formatOnSave": true,
  "editor.rulers": [88],
  "files.trimTrailingWhitespace": true,
  "files.insertFinalNewline": true,
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": { "source.organizeImports": "explicit" }
  }
}
```

**Remote development.** VS Code's Remote extensions run the editor's back end inside WSL, a container or a server over SSH, while the window stays on your machine. Dev Containers go a step further: a `.devcontainer/devcontainer.json` file in the repository describes a container with every tool the project needs, so a new team member can start coding in minutes (Chapter 13). GitHub Codespaces runs the same configuration in the cloud.

### 9.5 Formatters and linters

A **formatter** rewrites code into a standard layout. A **linter** reports likely bugs and bad patterns. Run both automatically: in the editor on save, in a pre-commit hook before each commit (Section 9.7), and in CI on every push (Chapter 14).

| Language | Formatter | Linter |
| --- | --- | --- |
| Python | Ruff (`ruff format`) or Black | Ruff (`ruff check`), plus a type checker such as mypy or pyright |
| JavaScript, TypeScript | Prettier or Biome | ESLint or Biome |
| C, C++ | clang-format | clang-tidy |
| Go | `gofmt` (built in) | `go vet`, staticcheck |
| Rust | `rustfmt` (`cargo fmt`) | Clippy (`cargo clippy`) |
| Shell | shfmt | ShellCheck (Chapter 4) |

A worked example with [Ruff](https://docs.astral.sh/ruff/) 0.17.8, run on this deliberately messy file:

```
import os, sys
def area( w,h ):
    unused = 1
    return w*h
print(area(2,3))
```

```
$ ruff check --output-format concise messy.py
messy.py:1:1: I001 [*] Import block is un-sorted or un-formatted
messy.py:1:8: F401 [*] `os` imported but unused
messy.py:1:12: F401 [*] `sys` imported but unused
messy.py:3:5: F841 Local variable `unused` is assigned to but never used
Found 4 errors.
[*] 3 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
$ ruff check --fix messy.py
Found 3 errors (2 fixed, 1 remaining).
$ ruff format messy.py
1 file reformatted
$ cat messy.py
def area(w, h):
    unused = 1
    return w * h


print(area(2, 3))
```

Ruff removed the unused imports and fixed the layout. It left the unused variable alone because deleting an assignment could change behaviour if the right-hand side had side effects. That one is for a human to decide, which is exactly the right division of labour.

### 9.6 EditorConfig: settings that work in every editor

Teams rarely all use the same editor. An `.editorconfig` file at the repository root sets the basics for VS Code (with an extension), JetBrains IDEs, Vim, Visual Studio and many others ([editorconfig.org](https://editorconfig.org/)):

```
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{js,ts,json,yml,yaml}]
indent_size = 2

[Makefile]
indent_style = tab
```

The `Makefile` rule matters: Make requires tabs, and an editor that silently converts them to spaces breaks the build (Chapter 12).

### 9.7 Pre-commit hooks

Git can run scripts at points in its workflow, called **hooks**. A `pre-commit` hook runs before each commit and aborts it if the script fails, which stops unformatted code or accidental secrets from ever entering history. Hooks live in `.git/hooks/` and are not shared through the repository, so most teams use the [pre-commit](https://pre-commit.com/) framework, which installs hooks from a committed `.pre-commit-config.yaml`:

```
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-added-large-files
```

Then run `pre-commit install` once per clone. This configuration was tested with pre-commit 4.7 on a file containing unused imports and trailing spaces. The first commit attempt was stopped and the files were fixed in place:

```
$ pre-commit install
pre-commit installed at .git/hooks/pre-commit
$ git add a.py && git commit -m "Add a.py"
ruff check...............................................................Failed
- hook id: ruff-check
- files were modified by this hook

Found 2 errors (2 fixed, 0 remaining).

ruff format..............................................................Failed
- hook id: ruff-format
- files were modified by this hook
...
$ git add a.py && git commit -qm "Add a.py"     # stage the fixes and try again
ruff check...............................................................Passed
ruff format..............................................................Passed
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check for added large files..............................................Passed
```

Pin `rev` to real release tags (the ones above existed in December 2026) and update them with `pre-commit autoupdate`. Hooks can be skipped in an emergency with `git commit --no-verify`, which is exactly why CI must run the same checks again (Chapter 14).

### 9.8 Enough Vim to survive

Sooner or later you will be on a server where the only editor is Vim, or Git will open it for a commit message. Vim is **modal**: keys type text in Insert mode and run commands in Normal mode.

| Keys | Effect |
| --- | --- |
| `i` | Enter Insert mode before the cursor (start typing) |
| Esc | Return to Normal mode |
| `:w` Enter | Save |
| `:q` Enter | Quit |
| `:wq` or `ZZ` | Save and quit |
| `:q!` | Quit without saving |
| `h j k l` | Left, down, up, right in Normal mode |
| `dd` / `yy` / `p` | Delete (cut) line / copy line / paste |
| `u` / Ctrl+R | Undo / redo |
| `/text` Enter, then `n` | Search, then next match |
| `:%s/old/new/g` | Replace throughout the file |

Vim can also run non-interactively, which is handy in scripts:

```
$ printf 'hello world\n' > v.txt
$ vim -es -c '%s/world/vim/' -c 'wq' v.txt
$ cat v.txt
hello vim
```

Run `vimtutor` for a 30-minute interactive lesson. If you never want to see Vim, set `git config --global core.editor "nano"` or your editor of choice (Chapter 5).

### 9.9 AI coding assistants

By late 2026 most editors offer AI assistance: inline completion, chat about the code base, and agents that can edit several files and run commands. Used well, they speed up boilerplate, tests and unfamiliar APIs. Three habits keep them safe:

- **Review every change as if a stranger wrote it.** Generated code can look right and be subtly wrong. Your tests, linters and the review steps in Chapter 8 apply in full.
- **Keep changes small and committed**, so you can see exactly what an assistant changed and revert it with Git.
- **Mind secrets and licences.** Know what code and data your tool sends to its provider, and follow your organisation's policy.

The AI library in this collection, especially the volume on building AI systems and the one on AI agents, covers how these tools work.

### Exercises

1. Learn ten keyboard shortcuts in your editor for actions you use daily: open file, find in project, go to definition, rename symbol, toggle terminal, comment line. Use only the keyboard for one hour.
2. Configure format on save for one language. Introduce bad formatting, save, and check that it is fixed.
3. Run Ruff (or your language's linter) on an existing project. Fix or explain every warning.
4. Add an `.editorconfig` to a project and open a file in two different editors to confirm both obey it.
5. Install pre-commit in a test repository with the trailing-whitespace hook. Try to commit a file with trailing spaces and watch the hook fix it.
6. Complete `vimtutor`. Then edit a file over SSH or in a container using only Vim.

## Chapter 10: Debuggers and profilers

A debugger lets you stop a running program and look inside it. A profiler tells you where the time and memory go. Both replace guessing with evidence, and both are underused: many developers debug only with `print` and optimise by intuition. This chapter shows the core tools for Python and C, which between them cover the ideas you need for any language.

### 10.1 A method for debugging

Tools help only inside a method. This one works for nearly every bug:

1. **Reproduce it reliably.** Find the smallest input or the shortest sequence of steps that shows the bug. Write it down, ideally as a failing test.
2. **Read the error.** The last line of a traceback says what went wrong. The lines above say where. Read them all before changing anything.
3. **Form one hypothesis and test it.** "The list is empty when `mean` is called" can be checked in seconds with a debugger.
4. **Narrow the search.** Halve the code, the input or the history. `git bisect` (Chapter 7) halves history automatically.
5. **Fix the cause, not the symptom,** then keep the failing test so the bug cannot return.

The book on clean code and software design in this series covers testing in depth. Here we focus on the instruments.

### 10.2 Debugging Python with pdb

This program crashes:

```
def mean(values):
    total = 0
    for v in values:
        total += v
    return total / len(values)


def summarise(groups):
    return {name: mean(vals) for name, vals in groups.items()}


if __name__ == "__main__":
    data = {"north": [3, 5, 7], "south": [], "east": [10]}
    print(summarise(data))
```

```
$ python3 stats.py
...
  File "/home/user/lab/ch10/stats.py", line 5, in mean
    return total / len(values)
           ~~~~~~^~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

Python's built-in debugger, **pdb**, can stop on a condition instead of on every call. Here a breakpoint on `mean` fires only when `values` is empty (Python 3.13):

```
$ python3 -m pdb stats.py
> /home/user/lab/ch10/stats.py(1)<module>()
-> def mean(values):
(Pdb) b mean, not values
Breakpoint 1 at /home/user/lab/ch10/stats.py:2
(Pdb) c
> /home/user/lab/ch10/stats.py(2)mean()
-> total = 0
(Pdb) p values
[]
(Pdb) up
> /home/user/lab/ch10/stats.py(9)summarise()
-> return {name: mean(vals) for name, vals in groups.items()}
(Pdb) p list(groups)
['north', 'south', 'east']
```

So the "south" group has no values. The fix is a design decision: skip empty groups, return `None` for them, or raise a clearer error.

| pdb command | Effect |
| --- | --- |
| `b file:line` or `b func` | Set a breakpoint, optionally with `, condition` |
| `c` | Continue to the next breakpoint |
| `n` | Next line, stepping over calls |
| `s` | Step into a call |
| `r` | Run until the current function returns |
| `p expr` / `pp expr` | Print / pretty-print an expression |
| `l` / `ll` | List source around the current line / the whole function |
| `w` | Where: print the call stack |
| `u` / `d` | Move up / down the stack to inspect callers |
| `q` | Quit |

Three more ways in:

- Put `breakpoint()` anywhere in your code. Running the program stops there in pdb.
- `python3 -m pdb -c continue script.py` runs normally and drops into the debugger **post-mortem** at the crash, with all variables intact.
- `pytest --pdb` does the same for a failing test.

Editors wrap the same machinery in a friendlier interface: click in the margin to set a breakpoint, press F5, and inspect variables in a panel (Chapter 9). Learn the commands anyway. They work over SSH, inside containers and in CI logs, where there is no editor.

### 10.3 Debugging C with GDB

Compiled languages need debug information. Compile with `-g` (and `-O0` while debugging, so the optimiser does not reorder your code). This C program has two bugs:

```
#include <stdio.h>
#include <stdlib.h>

int sum(const int *xs, int n) {
    int total = 0;
    for (int i = 0; i <= n; i++)   /* bug: should be i < n */
        total += xs[i];
    return total;
}

int main(void) {
    int *xs = malloc(4 * sizeof *xs);
    for (int i = 0; i < 4; i++) xs[i] = i + 1;
    printf("sum = %d\n", sum(xs, 4));
    return 0;                      /* bug: xs is never freed */
}
```

```
$ gcc -g -O0 -Wall -o sum sum.c && ./sum
sum = 10
```

The output is right by luck: the read past the end of the array happened to find a zero. A debugger shows what is happening (GDB 15.1, run in batch mode here so the session could be recorded; interactively you type the same commands at the `(gdb)` prompt):

```
$ gdb -q ./sum
(gdb) break sum
Breakpoint 1 at 0x1178: file sum.c, line 5.
(gdb) run
Breakpoint 1, sum (xs=0x5555555592a0, n=4) at sum.c:5
5	    int total = 0;
(gdb) info args
xs = 0x5555555592a0
n = 4
(gdb) next
6	    for (int i = 0; i <= n; i++)   /* bug: should be i < n */
(gdb) next
7	        total += xs[i];
(gdb) print xs[0]@4
$2 = {1, 2, 3, 4}
(gdb) bt
#0  sum (xs=0x5555555592a0, n=4) at sum.c:7
#1  0x000055555555520c in main () at sum.c:14
```

`print xs[0]@4` prints four elements starting at `xs[0]`. Stepping on until `i` is 4 would show the loop reading `xs[4]`, one past the end.

| GDB command | Effect |
| --- | --- |
| `break file.c:12`, `break func` | Set a breakpoint |
| `run [args]` | Start the program |
| `next` / `step` / `finish` | Step over / into / out of a function |
| `continue` | Run to the next breakpoint |
| `print expr`, `display expr` | Show a value once / after every step |
| `bt` | Backtrace: the call stack |
| `watch expr` | Stop when a value changes |
| `info locals` | All local variables |

On macOS the equivalent is **LLDB**, with similar commands (`b`, `r`, `n`, `s`, `p`, `bt`). The book on how computers work, using C, explains the stack, the heap and pointers that these tools display.

### 10.4 Finding memory errors: sanitizers and Valgrind

Memory bugs in C and C++ often produce no visible symptom until much later. Two tools catch them at the moment they happen.

**AddressSanitizer** is built into GCC and Clang. Recompile with a flag and run:

```
$ gcc -g -fsanitize=address,undefined -o sum_asan sum.c && ./sum_asan
==4528==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x502000000020 ...
READ of size 4 at 0x502000000020 thread T0
    #0 0x55d898b74353 in sum /home/user/lab/ch10/sum.c:7
    #1 0x55d898b744f4 in main /home/user/lab/ch10/sum.c:14
...
```

It names the bug, the exact line, and where the memory was allocated. It also reports leaks at exit on Linux.

**Valgrind** needs no recompilation, at the cost of running the program many times slower (often 10 to 50 times):

```
$ valgrind --leak-check=full ./sum
==4517== Invalid read of size 4
==4517==    at 0x10919C: sum (sum.c:7)
==4517==    by 0x10920B: main (sum.c:14)
...
==4517== 16 bytes in 1 blocks are definitely lost in loss record 1 of 1
==4517==    at 0x4846828: malloc (in /usr/libexec/valgrind/vgpreload_memcheck-amd64-linux.so)
==4517==    by 0x1091C7: main (sum.c:12)
==4517== ERROR SUMMARY: 2 errors from 2 contexts (suppressed: 0 from 0)
```

Both bugs found: the out-of-bounds read and the missing `free`. Run your C test suite under a sanitizer in CI (Chapter 14) and most of these bugs never reach users.

### 10.5 Watching a program from outside: strace

Sometimes the question is what a program asks the operating system to do: which files it opens, which network connections it makes. `strace` on Linux (`dtruss` on macOS, Process Monitor on Windows) lists every system call:

```
$ strace -e trace=openat python3 -c "open('/etc/hostname').read()" 2>&1 | grep hostname
openat(AT_FDCWD, "/etc/hostname", O_RDONLY|O_CLOEXEC) = 3
```

`strace -c` summarises counts instead. When a program fails with a vague "file not found" or hangs silently, `strace` usually shows exactly which path or call is the problem.

### 10.6 Measure before you optimise

Programs are usually slow in one or two places, and those places are rarely where you would guess. Profile first. This program is noticeably slow:

```
def is_prime(n):
    if n < 2:
        return False
    for d in range(2, n):
        if n % d == 0:
            return False
    return True


def count_primes(limit):
    return sum(1 for n in range(limit) if is_prime(n))


def has_duplicates(items):
    seen = []
    for x in items:
        if x in seen:
            return True
        seen.append(x)
    return False


if __name__ == "__main__":
    print(count_primes(20_000))
    print(has_duplicates(list(range(5_000))))
```

**Wall-clock time** first, with the shell's `time` built-in:

```
$ time python3 slow.py
2262
False

real	0m0.786s
```

**cProfile**, in the standard library, counts calls and time per function:

```
$ python3 -m cProfile -s cumulative slow.py
         27271 function calls in 0.766 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.720    0.720 slow.py:10(count_primes)
    20000    0.714    0.000    0.714    0.000 slow.py:1(is_prime)
        1    0.045    0.045    0.046    0.046 slow.py:14(has_duplicates)
...
```

`tottime` is time inside the function itself, and `cumtime` includes everything it calls. Over 93% of the time is in `is_prime`. A divisor larger than the square root of `n` always pairs with one smaller than it, so the loop can stop at the square root:

```
    for d in range(2, int(n**0.5) + 1):
```

```
$ time python3 fast.py
2262
False

real	0m0.086s
```

Nine times faster, from one changed line, found in one profiling run. The data structures and algorithms book in this series explains why: the loop went from about n steps to about √n.

**timeit** compares small alternatives precisely. `has_duplicates` searches a list for every item, which is quadratic. A set does the same job in linear time:

```
$ python3 -m timeit -s "items=list(range(5000))" "len(set(items)) != len(items)"
5000 loops, best of 5: 50.7 usec per loop
```

The list-based loop took 56 milliseconds on the same data, about a thousand times slower.

### 10.7 Sampling profilers and flame graphs

cProfile adds overhead to every call and needs you to start the program under it. A **sampling profiler** instead looks at the running program many times a second and records where it is, with little slowdown. It can even attach to a process that is already running in production.

| Language | Sampling profiler |
| --- | --- |
| Python | py-spy (`py-spy record`, `py-spy top --pid <pid>`), Scalene |
| C, C++, Rust, Go on Linux | `perf record` and `perf report` |
| Any, on macOS | Instruments (bundled with Xcode) |
| Any, on Windows | Visual Studio profiler, Windows Performance Analyzer |
| Go | `pprof` (built in) |

```
$ pip install py-spy
$ py-spy record -o profile.svg -- python3 slow.py
py-spy> Stopped sampling because process exited
py-spy> Wrote flamegraph data to 'profile.svg'. Samples: 86 Errors: 0
```

The output is a **flame graph**: each box is a function, its width is the share of samples it appeared in, and boxes stack on top of the functions that called them. Wide boxes near the top are where time goes. Open the SVG in a browser and click to zoom.

### 10.8 Memory profiling

Memory problems show up as a program that grows until it is killed. In Python, `tracemalloc` from the standard library reports what allocated the memory:

```
import tracemalloc
tracemalloc.start()
data = [str(i) * 10 for i in range(100_000)]
current, peak = tracemalloc.get_traced_memory()
print(f"current={current/1e6:.1f} MB peak={peak/1e6:.1f} MB")
for stat in tracemalloc.take_snapshot().statistics("lineno")[:1]:
    print(stat)
```

```
current=9.8 MB peak=9.8 MB
<stdin>:3: size=9561 KiB, count=100002, average=98 B
```

For C and C++, Valgrind's `massif` tool and the heap profilers in Instruments and Visual Studio play the same role.

### Exercises

1. Run `stats.py` under `python3 -m pdb -c continue` and explore the post-mortem session with `w`, `u` and `p`. Fix the bug two different ways and justify one.
2. Add a `breakpoint()` inside a loop in your own code and step through three iterations with `n`, printing a variable each time.
3. Compile `sum.c` with `-g`, set a breakpoint on line 7 with the condition `i == 4`, and print `xs[i]`. Then fix both bugs and confirm Valgrind reports zero errors.
4. Write a C program that uses memory after freeing it. Catch it with AddressSanitizer and with Valgrind and compare the reports.
5. Profile a slow script of your own with cProfile. Make one change that addresses the top entry and measure the speed-up with `time`.
6. Generate a flame graph with py-spy (or `perf` for a compiled program) and identify the widest box.

## Chapter 11: Package managers and virtual environments

Modern software is mostly other people's code. A typical web application pulls in hundreds of open-source packages. Package managers fetch them, record exactly which versions you used, and keep each project's dependencies separate, so that "it works on my machine" also means "it works on yours".

### 11.1 Three kinds of package manager

| Kind | Installs | Examples |
| --- | --- | --- |
| System | Programs and libraries for the whole machine | `apt` and `dnf` (Linux), Homebrew (macOS, Linux), winget, Chocolatey and Scoop (Windows) |
| Language | Libraries for one project in one language | pip and uv (Python), npm, pnpm and Yarn (JavaScript), Cargo (Rust), Go modules, Maven and Gradle (Java), NuGet (.NET) |
| Version manager | Several versions of a language side by side | uv's Python management, pyenv, nvm and fnm (Node), rustup |

Use system package managers for tools (Git, ShellCheck, Docker), language package managers for a project's libraries, and version managers when projects need different versions of a language.

```
$ sudo apt install ripgrep           # Debian, Ubuntu
$ brew install ripgrep               # macOS with Homebrew
PS> winget install BurntSushi.ripgrep.MSVC
```

**Avoid installing project libraries system-wide.** On recent Debian and Ubuntu releases, among others, `pip install` outside a virtual environment is refused with an "externally-managed-environment" error ([PEP 668](https://peps.python.org/pep-0668/)), precisely because mixing pip and the system's own Python packages broke systems.

### 11.2 Why isolation matters

Project A needs version 1 of a library and project B needs version 2. Installed globally, only one can win. Each project therefore gets its own isolated set of packages:

| Ecosystem | Isolation mechanism |
| --- | --- |
| Python | A **virtual environment**: a folder (usually `.venv`) with its own `python` and `site-packages` |
| JavaScript | A `node_modules` folder inside each project |
| Rust, Go | A shared cache keyed by exact version, so projects never interfere |

Isolation folders are generated and machine-specific. Add `.venv/` and `node_modules/` to `.gitignore` and never commit them. Commit the files that describe how to rebuild them.

### 11.3 Python with venv and pip

The standard library's `venv` module and pip are available everywhere Python is. Run with Python 3.13:

```
$ python3 -m venv .venv               # create the environment
$ source .venv/bin/activate           # Windows PowerShell: .venv\Scripts\Activate.ps1
(.venv) $ command -v python
/home/user/lab/ch11/venvdemo/.venv/bin/python
(.venv) $ python -m pip install requests==2.32.3
(.venv) $ python -m pip freeze
certifi==2026.11.20
charset-normalizer==3.5.3
idna==3.22
requests==2.32.3
urllib3==2.8.1
(.venv) $ deactivate
$ command -v python3
/usr/bin/python3
```

Activation only changes `PATH` so that `python` and `pip` mean the environment's copies. You can skip it and call `.venv/bin/python` directly, which is what scripts and CI usually do.

Installing one package brought in four more: these are **transitive dependencies**. `pip freeze > requirements.txt` records the full list with exact versions, and `pip install -r requirements.txt` recreates it. Prefer `python -m pip` over bare `pip`: it guarantees the pip you run belongs to the Python you mean.

### 11.4 Python with uv and pyproject.toml

Modern Python projects describe themselves in a `pyproject.toml` file ([Python Packaging User Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)). [uv](https://docs.astral.sh/uv/) is a fast project manager that creates the environment, resolves dependencies, writes a lock file and can even install Python itself. Run with uv 0.11:

```
$ uv init uvdemo && cd uvdemo
$ ls -A
.git  .gitignore  .python-version  README.md  main.py  pyproject.toml
$ uv add requests
 + idna==3.22
 + requests==2.34.2
 + urllib3==2.8.1
$ grep -A2 dependencies pyproject.toml
dependencies = [
    "requests>=2.34.2",
]
$ uv run python -c "import requests; print(requests.__version__)"
2.34.2
$ uv add --dev pytest
 + pytest==9.2.0
$ uv tree --depth 1
uvdemo v0.1.0
├── requests v2.34.2
└── pytest v9.2.0 (group: dev)
```

`uv add` updated `pyproject.toml` with a **range** (`>=2.34.2`), created `.venv`, and wrote `uv.lock` with the **exact** version and hash of every package. `uv run` makes sure the environment matches the lock file before running the command, so there is no activation step to forget. A teammate who clones the repository runs `uv sync` and gets an identical environment. pip, Poetry, PDM and Hatch remain common, and the ideas carry over directly.

### 11.5 JavaScript with npm

npm comes with Node.js. Run with Node 22 and npm 10:

```
$ npm init -y                         # create package.json
$ npm install lodash@4                # a runtime dependency
$ npm install --save-dev prettier     # a development-only tool
$ cat package.json
{
  ...
  "dependencies": {
    "lodash": "^4.18.1"
  },
  "devDependencies": {
    "prettier": "^3.10.3"
  }
}
$ npm ls --depth=0
npmdemo@1.0.0 /home/user/lab/ch11/npmdemo
+-- lodash@4.18.1
`-- prettier@3.10.3
$ npx prettier a.js                   # run a tool installed in this project
const x = { a: 1, b: 2 };
$ npm audit
found 0 vulnerabilities
```

`package-lock.json` is npm's lock file. In CI use `npm ci` instead of `npm install`: it installs exactly what the lock file says and fails if `package.json` and the lock file disagree. The `scripts` section of `package.json` holds project commands (`npm test`, `npm run build`), a role Chapter 12 gives to build tools.

### 11.6 Versions, ranges and lock files

Packages are versioned, mostly with Semantic Versioning (Chapter 8): MAJOR.MINOR.PATCH. Manifests usually declare a **range** of acceptable versions:

| Range | Meaning | Allows |
| --- | --- | --- |
| `^4.17.0` (npm) | Compatible: same major version | 4.17.21 and 4.18.0, not 5.0.0 |
| `~4.17.0` (npm) | Same minor version | 4.17.21, not 4.18.0 |
| `>=2.34,<3` (Python) | Explicit bounds | Anything from 2.34 up to, not including, 3 |
| `==2.32.3` (Python) | Exactly one version | 2.32.3 only |

The caret rule was checked with the `semver` package that npm itself uses:

```
$ npx semver -r '^4.17.0' 4.17.21 4.18.0 5.0.0
4.17.21
4.18.0
```

Ranges in the manifest say what *should* work. The **lock file** says what *was* installed, down to the exact version and a checksum of every transitive dependency. Together they give you both flexibility and reproducibility.

| Ecosystem | Manifest (edit by hand) | Lock file (generated, commit it) |
| --- | --- | --- |
| Python (uv) | `pyproject.toml` | `uv.lock` |
| Python (pip) | `requirements.in` or `pyproject.toml` | `requirements.txt` from `pip freeze` or pip-tools |
| JavaScript (npm) | `package.json` | `package-lock.json` |
| Rust | `Cargo.toml` | `Cargo.lock` |
| Go | `go.mod` | `go.sum` |

**Commit lock files for applications.** For a library that others install, the lock file pins only your own development environment, and your published ranges decide what users get.

### 11.7 Managing language versions

Your project may need Python 3.12 while another needs 3.13, or Node 20 alongside Node 22. Version managers install several side by side and pick one per project, usually from a small file in the repository:

| Tool | Install a version | Per-project file |
| --- | --- | --- |
| uv | `uv python install 3.12` | `.python-version` |
| pyenv | `pyenv install 3.12` | `.python-version` |
| nvm / fnm | `nvm install 22` | `.nvmrc` or `.node-version` |
| rustup | `rustup toolchain install stable` | `rust-toolchain.toml` |

Containers (Chapter 13) take this further by fixing the operating system and every tool along with the language version.

### 11.8 Supply-chain safety

Every dependency is code you run with your own permissions, written by people you have not met. Treat adding one as a decision:

1. **Check it is the package you meant.** Attackers publish look-alike names (typosquatting) such as `reqeusts`. Copy names from official documentation.
2. **Prefer maintained, widely used packages.** Look at recent releases, open issues and the number of maintainers.
3. **Commit lock files** so a compromised new release cannot slip in unnoticed between installs.
4. **Audit regularly.** `npm audit` and `pip-audit` check installed versions against vulnerability databases. GitHub's Dependabot opens pull requests for vulnerable and outdated dependencies automatically.
5. **Update on purpose, a little at a time,** with tests to catch breakage. A project that never updates accumulates known vulnerabilities. One that updates everything at once cannot tell which update broke it.
6. **Be wary of install scripts.** npm packages can run code at install time. `npm install --ignore-scripts` disables that where you do not need it.

### Exercises

1. Create a virtual environment, install two packages, save `requirements.txt`, delete the environment, and recreate it from the file.
2. Start a project with `uv init`, add a dependency and a development dependency, and look at `uv.lock`. Find the hash for one package.
3. Explain, using the table in Section 11.6, which of these satisfy `^1.4.2`: 1.4.9, 1.10.0, 2.0.0, 1.4.1. Check your answer with `npx semver`.
4. Run `npm audit` or `pip-audit` on a project you have. Read one advisory and decide whether it affects how you use the package.
5. Make two projects that need different Python versions and switch between them with uv or pyenv. Confirm with `python --version` in each.
6. Write three rules your team will follow before adding a new dependency.

## Chapter 12: Build tools

A build tool turns source files into something you can run or ship, and does it repeatably with one command. It also knows what depends on what, so after a small change it rebuilds only what is affected. Even projects that need no compiling benefit from one place that defines "how to test, lint and package this project".

### 12.1 What a build tool does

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

### 12.2 Make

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

### 12.3 Make as a task runner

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

### 12.4 CMake for C and C++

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

### 12.5 Building a Python package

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

### 12.6 Properties of a good build

Whatever tool you use, aim for these:

| Property | What it means | How |
| --- | --- | --- |
| One command | A new team member builds and tests with one documented command | `make check`, `npm test`, `cargo test` in the README |
| Incremental | Small changes rebuild quickly | Accurate dependencies; never hand-maintain lists the tool can compute |
| Out of tree | Build output never mixes with source | A `build/` or `dist/` folder, ignored by Git |
| Reproducible | The same source gives the same result on any machine | Pinned tool and dependency versions, lock files, containers (Chapter 13) |
| Same locally and in CI | CI runs exactly the commands developers run | CI calls `make check` rather than its own copy of the steps (Chapter 14) |

### Exercises

1. Type the Makefile from Section 12.2 yourself, run `make`, then touch each source file and the header in turn and predict what will rebuild before running `make` again.
2. Add `#define GREETING "Hi"` to the header and print it from `main.c`. Remove `-MMD -MP` and the `-include` line, run `make clean all`, then change `GREETING` and run `make`. Does the program print the new text? Restore the lines and explain the difference.
3. Add a `test` target to the Makefile that builds and runs a small test program, and make `all` depend on it.
4. Build the same project with CMake using both the Make and Ninja generators. Compare `make -j1` and `ninja` build times on a larger project.
5. Create a Python package with `uv init --package`, add a function and a test, build a wheel, and install it into a fresh virtual environment with `pip install dist/*.whl`.
6. Write a Makefile task runner for a project you have, with `install`, `lint`, `test` and `check` targets.

## Chapter 13: Containers

A container packages a program together with everything it needs to run: the right language version, libraries, system tools and configuration. The same container image runs identically on your laptop, a colleague's machine, a CI runner and a production server. That is the most complete answer to "it works on my machine" yet invented.

### 13.1 Containers, images and virtual machines

| Term | What it is |
| --- | --- |
| Image | A read-only template: a file system plus instructions for how to start. Built from a `Dockerfile` |
| Container | A running (or stopped) instance of an image, with its own writable layer, processes and network |
| Registry | A server that stores and shares images: Docker Hub, GitHub Container Registry (ghcr.io), cloud providers' registries |
| Dockerfile | A text recipe that builds an image step by step |

A container is not a virtual machine. A virtual machine emulates a whole computer with its own operating system kernel, takes gigabytes of memory and boots in tens of seconds. A container is a group of ordinary processes on the host's own Linux kernel, isolated with kernel features (namespaces for what a process can see, cgroups for what it can use). It starts in well under a second and costs little more than the program itself.

On macOS and Windows, Docker Desktop runs containers inside a small hidden Linux virtual machine, because containers need a Linux kernel. Linux containers are the standard; Windows containers exist but are a separate, much smaller world.

The format is an open standard from the [Open Container Initiative](https://opencontainers.org/), so images built with Docker also run under Podman, containerd and Kubernetes. This chapter uses Docker, the most common tool, at Docker Engine 29.10. Podman's command line is designed to be compatible: `podman build`, `podman run` and so on.

### 13.2 Running containers

Every example in this chapter was run as shown.

```
$ docker run --rm python:3.13-slim python -c "print('hello from a container')"
hello from a container
```

| Command | Effect |
| --- | --- |
| `docker run IMAGE [CMD]` | Create and start a container |
| `docker run -d` | Detached: run in the background |
| `docker run --rm` | Delete the container when it exits |
| `docker run -p 8080:8000` | Publish container port 8000 on host port 8080 |
| `docker run -e NAME=value` | Set an environment variable |
| `docker run -v "$PWD":/data` | Mount a host folder into the container |
| `docker run -it IMAGE bash` | Interactive shell inside a new container |
| `docker ps` / `docker ps -a` | Running / all containers |
| `docker logs NAME` | A container's output (`-f` to follow) |
| `docker exec -it NAME bash` | Open a shell inside a running container |
| `docker stop NAME` / `docker rm NAME` | Stop / delete a container |
| `docker images` / `docker rmi IMAGE` | List / delete images |
| `docker system df` / `docker system prune` | Disk use / remove stopped containers and unused data |

### 13.3 Writing a Dockerfile

Here is a tiny web service in `app.py`, using only Python's standard library:

```
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"message": "hello from a container",
                           "user": os.getenv("USER_NAME", "anonymous")}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("listening on port 8000", flush=True)
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
```

And its `Dockerfile`:

```
# syntax=docker/dockerfile:1
FROM python:3.13-slim

# Run as an unprivileged user rather than root.
RUN useradd --create-home appuser
WORKDIR /app
COPY app.py .
USER appuser

EXPOSE 8000
CMD ["python", "app.py"]
```

| Instruction | Purpose |
| --- | --- |
| `FROM` | The base image to start from. Pin a version tag, never rely on `latest` |
| `RUN` | Run a command at build time, creating a new layer |
| `WORKDIR` | Set the working folder for later instructions and the container |
| `COPY` | Copy files from the build context into the image |
| `USER` | Run later steps and the container as this user |
| `EXPOSE` | Document the port the program listens on (it does not publish it) |
| `ENV` | Set an environment variable in the image |
| `CMD` | The default command when the container starts |
| `ENTRYPOINT` | A fixed executable; `CMD` then supplies its default arguments |

The server listens on `0.0.0.0`, all network interfaces, not `127.0.0.1`. Inside a container, `localhost` means the container itself, so a server bound to it is unreachable from outside. This is the most common "my container runs but I cannot connect" bug.

Add a `.dockerignore` file so the build does not send unneeded or secret files to the builder:

```
.git
__pycache__/
.venv/
*.log
```

Build, run and test it:

```
$ docker build -t hello-web:1.0 .
$ docker run -d --name web -p 8080:8000 -e USER_NAME=Ada hello-web:1.0
$ curl -s localhost:8080
{"message": "hello from a container", "user": "Ada"}
$ docker ps --format '{{.Names}} {{.Image}} {{.Status}} {{.Ports}}'
web hello-web:1.0 Up 2 seconds 0.0.0.0:8080->8000/tcp
$ docker logs web
listening on port 8000
172.17.0.1 - - [21/Dec/2026 19:54:06] "GET / HTTP/1.1" 200 -
$ docker exec web whoami
appuser
$ docker stop web && docker rm web
```

### 13.4 Layers and caching

Each `RUN`, `COPY` and similar instruction creates a **layer**. Docker caches layers and reuses them when an instruction and its inputs have not changed. `docker history` shows them:

```
$ docker history hello-web:1.0 --format '{{.CreatedBy}} {{.Size}}'
CMD ["python" "app.py"] 0B
EXPOSE 8000/tcp 0B
USER appuser 0B
COPY app.py . # buildkit 12.3kB
WORKDIR /app 8.19kB
...
```

Once a layer changes, every layer after it is rebuilt. So **order instructions from least to most frequently changed**. For a project with dependencies, copy the dependency list and install it before copying the source code:

```
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev        # cached until dependencies change
COPY src/ ./src/                     # code changes only rebuild from here
```

Editing your code then rebuilds in seconds instead of reinstalling every package.

### 13.5 Multi-stage builds: small, safe images

Compilers and build tools are needed to build software but not to run it. A **multi-stage build** compiles in one stage and copies only the result into a minimal final image. Here is the C program from Chapter 12:

```
# syntax=docker/dockerfile:1

# Stage 1: compile with a full toolchain (gcc image, about 2 GB).
FROM gcc:14 AS build
WORKDIR /src
COPY src/ .
RUN gcc -O2 -static -o calc main.c mathx.c

# Stage 2: ship only the binary, on an empty base image.
FROM scratch
COPY --from=build /src/calc /calc
ENTRYPOINT ["/calc"]
```

```
$ docker build -t calc:static .
$ docker run --rm calc:static
7 squared is 49
$ docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}'
calc:static 1.36MB
gcc:14 2.16GB
...
```

The final image is 1.36 MB, against 2.16 GB for the build image, because `scratch` is completely empty and the binary was linked statically. Smaller images download faster, start faster and contain far less software that could have vulnerabilities. For languages that need a runtime, use a slim or distroless base image for the final stage.

### 13.6 Data, configuration and secrets

A container's writable layer disappears when the container is removed. Keep anything that must last outside it:

| Need | Use |
| --- | --- |
| Persistent data, such as a database's files | A **named volume**: `-v pgdata:/var/lib/postgresql/data` |
| Edit code on the host and run it in a container | A **bind mount** of a host folder: `-v "$PWD":/app` |
| Configuration | Environment variables (`-e`, `--env-file`) |
| Secrets | Runtime secrets from your platform or `docker run --env-file` kept out of Git. Never `COPY` secrets or put them in `ENV` or build arguments, because they stay readable in the image layers |

A bind mount in action. The container writes a file that appears on the host:

```
$ docker run --rm -v "$PWD":/data python:3.13-slim sh -c 'echo written-in-container > /data/from_container.txt'
$ cat from_container.txt
written-in-container
```

### 13.7 Several containers: Docker Compose

Real applications have several parts: a web service, a database, a cache. **Docker Compose** describes them in one `compose.yaml` and starts them together on a shared network where each service can reach the others by name.

```
services:
  web:
    build: .
    image: hello-web:1.0
    ports:
      - "8080:8000"
    environment:
      USER_NAME: Ada
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000')"]
      interval: 5s
      retries: 3

  checker:
    image: python:3.13-slim
    depends_on:
      web:
        condition: service_healthy
    command: ["python", "-c", "import urllib.request; print(urllib.request.urlopen('http://web:8000').read().decode())"]
```

```
$ docker compose up -d web
$ docker compose ps --format '{{.Service}} {{.Status}}'
web Up 7 seconds (healthy)
$ docker compose run --rm checker
{"message": "hello from a container", "user": "Ada"}
$ docker compose down
```

The `checker` container reached the web service at `http://web:8000`: Compose's network gives each service a DNS name. The health check lets other services wait until `web` is actually ready, not just started. Compose (here Docker Compose 5.8) is ideal for local development and simple deployments. Larger production systems usually move to an orchestrator such as Kubernetes, which runs the same images across many machines.

### 13.8 Development containers

The same idea can define a whole development environment. A `.devcontainer/devcontainer.json` file in a repository tells VS Code, JetBrains IDEs or GitHub Codespaces which image to use and which tools and extensions to install ([containers.dev](https://containers.dev/)):

```
{
  "name": "greeter",
  "image": "mcr.microsoft.com/devcontainers/python:3.13",
  "postCreateCommand": "pip install uv && uv sync",
  "customizations": {
    "vscode": { "extensions": ["charliermarsh.ruff", "ms-python.python"] }
  }
}
```

(**Not run**: it needs VS Code or Codespaces.) A new contributor opens the repository and gets a ready environment, identical to everyone else's, without installing anything but the editor and Docker.

### 13.9 Image security checklist

1. **Pin base images** to a version tag (`python:3.13-slim`), or to a digest (`@sha256:...`) for full reproducibility. Rebuild regularly to pick up security fixes.
2. **Use minimal bases**: slim, Alpine, distroless or `scratch`.
3. **Run as a non-root user** (`USER`), as in Section 13.3.
4. **Keep secrets out of images** (Section 13.6).
5. **Scan images** for known vulnerabilities with tools such as Docker Scout, Trivy or Grype, ideally in CI (Chapter 14).
6. **Use official or verified images** from trusted publishers.

### Exercises

1. Run `docker run -it --rm python:3.13-slim bash`, look around (`cat /etc/os-release`, `whoami`, `ps`), and exit. Confirm the container is gone with `docker ps -a`.
2. Build and run the `hello-web` image. Change the message in `app.py`, rebuild, and note which steps came from the cache.
3. Change the server to listen on `127.0.0.1` instead of `0.0.0.0`, rebuild, and try `curl`. Explain the result.
4. Write a Dockerfile for a Python project with dependencies that copies `pyproject.toml` first, and measure rebuild time after a code-only change.
5. Build the multi-stage C image. Then change the final stage to `FROM debian:stable-slim` and compare image sizes.
6. Write a `compose.yaml` with your app and a PostgreSQL database that keeps its data in a named volume. Stop and restart everything and check the data survived.

## Chapter 14: Continuous integration, GitHub Actions and Pages

Continuous integration (CI) means every change is automatically built and tested the moment it is pushed, on a clean machine, before it can merge. It turns "I think it works" into a green tick that everyone can see. Continuous delivery (CD) extends the same automation to packaging, releasing and deploying.

### 14.1 What CI gives you

- **A clean-machine test.** CI starts from nothing each time, so it catches files you forgot to commit and setup steps that exist only on your laptop.
- **Every platform.** One push can test on Linux, macOS and Windows and on several language versions.
- **A gate on `main`.** With branch protection (Chapter 8), a pull request cannot merge until CI passes.
- **Checks humans skip.** Linters, formatters, type checkers and security scanners run every time, even when someone used `git commit --no-verify`.
- **Repeatable releases.** Building and publishing from CI means every release is made the same way, from a known commit.

GitHub Actions is built into GitHub and free for public repositories, with a monthly allowance of minutes for private ones. GitLab CI/CD, CircleCI, Jenkins, Buildkite and Azure Pipelines use the same ideas with different file formats.

### 14.2 Anatomy of a GitHub Actions workflow

A **workflow** is a YAML file in `.github/workflows/`. GitHub runs it when one of its trigger events happens.

| Concept | Meaning |
| --- | --- |
| Event (`on:`) | What starts the workflow: `push`, `pull_request`, `schedule` (cron), `workflow_dispatch` (a manual button), a tag, a release |
| Job | A set of steps that run on one machine. Jobs run in parallel unless one `needs` another |
| Runner (`runs-on:`) | The machine: GitHub-hosted `ubuntu-latest`, `macos-latest`, `windows-latest`, or your own self-hosted runner |
| Step | One shell command (`run:`) or one reusable action (`uses:`) |
| Action | A packaged, reusable step, such as `actions/checkout` to fetch the code |
| Matrix | Run the same job across combinations of values, such as operating systems and versions |
| Secrets and `GITHUB_TOKEN` | Encrypted values for credentials. `GITHUB_TOKEN` is created per run with only the permissions you grant |

The full syntax is in the [workflow syntax reference](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

### 14.3 A CI workflow for a Python project

This is the CI workflow of the capstone project in Chapter 15, `.github/workflows/ci.yml`:

```
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["3.13", "3.14"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
        with:
          python-version: ${{ matrix.python-version }}
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest -q

  image:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uv build
      - run: docker build -t tally:ci .
      - run: docker run --rm tally:ci --version
```

Reading it top to bottom:

1. It runs on every push to `main` and on every pull request.
2. `permissions: contents: read` gives the automatic token read-only access. Grant more only where a job needs it.
3. The `test` job expands into six jobs: three operating systems times two Python versions. `fail-fast: false` lets all six finish, so you see every failure, not just the first.
4. `uv sync --locked` fails if `uv.lock` is out of date with `pyproject.toml`, so CI catches a forgotten lock update (Chapter 11).
5. The `image` job runs only after all tests pass (`needs: test`), and proves the container builds and starts (Chapter 13).

Every `run:` command is exactly what a developer runs locally. That is deliberate: when CI fails, you reproduce it with the same command on your own machine. Many projects go one step further and have CI call `make check` directly (Chapter 12).

**Testing status of this chapter.** Workflows run only on GitHub, so none of the workflows in this chapter were executed on GitHub's runners (**not run**). Instead: each workflow was checked with [actionlint](https://github.com/rhysd/actionlint) 1.7.12, a static checker for workflow files, which reported no problems; every shell command inside them was run locally; the action versions (`@v7` and so on) were confirmed to exist as release tags in December 2026; and the documentation build in Section 14.7 was run locally with MkDocs 1.6.1.

### 14.4 Speed: caching and artifacts

CI time is developer waiting time. Three habits keep pipelines fast:

| Technique | How |
| --- | --- |
| Cache dependencies | `astral-sh/setup-uv` and `actions/setup-node` have built-in caching options; `actions/cache` caches any folder, keyed on a hash of the lock file |
| Run independent jobs in parallel | Split lint, tests and builds into separate jobs; only add `needs` where order matters |
| Run only what changed | Path filters such as `on: push: paths: ["src/**"]`, or skipping docs-only changes |

**Artifacts** pass files between jobs or keep them after a run, such as test reports, coverage data or built packages: `actions/upload-artifact` and `actions/download-artifact`.

### 14.5 Workflow security

A workflow runs code with access to your repository and secrets, so treat it like production code.

1. **Least privilege.** Set `permissions:` at the top to read-only and widen per job.
2. **Never put untrusted input straight into a script.** Issue titles, branch names and pull request text are written by outsiders. `${{ ... }}` is pasted into the script before the shell sees it, so a crafted title can run commands. actionlint catches this:

```
$ actionlint bad.yml
bad.yml:6:23: "github.event.pull_request.title" is potentially untrusted. avoid
using it directly in inline scripts. instead, pass it through an environment
variable. ...
  |
6 |       - run: echo ${{ github.event.pull_request.title }}
```

The fix is to pass it through an environment variable, which the shell treats as data:

```
      - env:
          TITLE: ${{ github.event.pull_request.title }}
        run: echo "$TITLE"
```

3. **Pin third-party actions.** A tag like `@v7` can be moved by the action's owner. For actions outside GitHub's own organisations, pin to a full commit SHA with the version in a comment (`uses: owner/action@<40-char-sha> # v2.1.0`) and let Dependabot update it.
4. **Keep secrets in GitHub's secret store**, never in the workflow file. They are masked in logs, but a script can still leak them, so expose them only to the steps that need them.
5. **Prefer short-lived credentials.** OpenID Connect (`id-token: write`) lets a workflow prove its identity to a cloud provider or to the Python Package Index without storing any long-lived token. PyPI calls this [trusted publishing](https://docs.pypi.org/trusted-publishers/).
6. **Be careful with `pull_request_target`.** It runs with write permissions in the context of the base repository, even for pull requests from forks. Never check out and run a fork's code in it.

### 14.6 Releasing from a tag

The capstone's release workflow runs when a version tag is pushed (Chapter 8). It tests, builds the Python package, pushes a container image to GitHub Container Registry, and creates a GitHub release with the files attached:

```
name: Release

on:
  push:
    tags: ["v*"]

permissions:
  contents: write   # create the GitHub release
  packages: write   # push to GitHub Container Registry

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uv sync --locked
      - run: uv run pytest -q
      - run: uv build

      - name: Log in to GitHub Container Registry
        uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push the image
        run: |
          image="ghcr.io/${GITHUB_REPOSITORY,,}:${GITHUB_REF_NAME}"
          docker build -t "$image" .
          docker push "$image"

      - name: Create the GitHub release
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "$GITHUB_REF_NAME" dist/* --generate-notes
```

`${GITHUB_REPOSITORY,,}` is bash's lower-casing expansion, needed because image names must be lower case while GitHub owner names may not be. Run locally with sample values, it gives `ghcr.io/ada/tally:v0.1.0` for a repository named `Ada/Tally` and the tag `v0.1.0`. Releasing then takes two commands on a developer's machine:

```
$ git tag -a v0.2.0 -m "Release 0.2.0"
$ git push origin v0.2.0
```

### 14.7 Publishing a website with GitHub Pages

**GitHub Pages** hosts a static website (HTML, CSS, JavaScript) directly from a repository, free for public repositories, at `https://<owner>.github.io/<repo>/`. It suits documentation, project sites, portfolios and books. This library's own website is built and deployed with this exact approach.

Choose the source under the repository's Settings, Pages:

| Source | How it works | Use when |
| --- | --- | --- |
| Deploy from a branch | GitHub serves the files in a branch (often `gh-pages`, or `/docs` on `main`) | Plain HTML, or Jekyll sites GitHub builds for you |
| GitHub Actions | Your workflow builds the site and deploys the result | Any static site generator: MkDocs, Sphinx, Hugo, Astro, Docusaurus |

The capstone documents itself with [MkDocs](https://www.mkdocs.org/) and the Material theme. Two small files define the site:

```
# mkdocs.yml
site_name: tally
theme:
  name: material
nav:
  - Home: index.md
```

`docs/index.md` holds the page in Markdown. The workflow builds the site and deploys it:

```
name: Docs

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uvx --with mkdocs-material mkdocs build --strict
      - uses: actions/upload-pages-artifact@v5
        with:
          path: site

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
```

The build step was run locally:

```
$ uvx --with mkdocs-material mkdocs build --strict
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: /home/user/lab/ch15/tally/site
INFO    -  Documentation built in 0.28 seconds
```

`--strict` turns warnings, such as a broken internal link, into errors, so a broken site fails CI instead of being published. `uvx` runs a tool in a temporary environment without installing it. The `concurrency` group stops two deployments from racing. To switch it on, set Settings, Pages, Source to "GitHub Actions". On a free plan, Pages requires a public repository, and anything you publish there is visible to everyone ([GitHub Docs: What is GitHub Pages?](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)).

### 14.8 From CI to continuous deployment

Once tests and builds are automatic, deployment can be too. A typical progression:

1. **CI**: every push is built and tested.
2. **Continuous delivery**: every merge to `main` produces a release-ready artifact, such as a container image, and deploying it is one button.
3. **Continuous deployment**: every merge that passes all checks goes to production automatically, often first to a staging environment, then gradually to all users.

GitHub **environments** (like `github-pages` above) add protection rules to deployments: required reviewers, wait timers and environment-specific secrets. Pair automatic deployment with monitoring and a fast rollback, so that a bad release is a minor event rather than an outage.

### Exercises

1. Add the CI workflow from Section 14.3 to a project of yours on GitHub. Push a commit that breaks a test, watch the run fail, read the log, and fix it.
2. Install actionlint and run it on every workflow in a repository you use. Fix or explain each finding.
3. Add a matrix entry for an older Python version that your code does not support. What happens? Use `exclude:` to remove one combination.
4. Write a workflow that runs `shellcheck` on every `.sh` file in a repository on each pull request.
5. Publish a one-page site with GitHub Pages using MkDocs, Sphinx or plain HTML. Break an internal link and confirm `--strict` fails the build.
6. Rewrite one workflow step that uses `${{ github.event... }}` inside `run:` so that it passes the value through `env:` instead, and explain why that is safer.

## Chapter 15: Capstone, a project from zero

This chapter builds one small but complete project, `tally`, a command-line tool that counts the most common words in text files. Along the way it uses every part of the book: the shell, Git, an editor's formatter and linter, tests, a package manager, a build, a container, CI, a release and a documentation site. Every local step below was run as shown on 21 December 2026. The GitHub steps are marked **not run**, for the reasons given in Chapter 14.

The finished repository has this shape:

```
tally/
├── .github/workflows/
│   ├── ci.yml            # lint, test on 3 OSes x 2 Pythons, build the image (Ch 14)
│   ├── release.yml       # on a v* tag: package, image to ghcr.io, GitHub release (Ch 14)
│   └── pages.yml         # build and publish the docs site (Ch 14)
├── docs/index.md         # documentation source (Ch 14)
├── src/tally/__init__.py # the program
├── tests/test_tally.py   # pytest tests (Ch 10)
├── .dockerignore  Dockerfile           # container (Ch 13)
├── .gitignore  .python-version         # Git and uv (Ch 5, 11)
├── Makefile                            # one-command tasks (Ch 12)
├── mkdocs.yml  README.md
├── pyproject.toml  uv.lock             # metadata, dependencies, lock (Ch 11)
```

### 15.1 Create the project

```
$ uv init --package --vcs git tally
$ cd tally
$ git config user.email ada@example.com      # if not set globally (Ch 5)
```

`--package` creates the `src/` layout and a `tally` command entry point (Chapter 12). `--vcs git` runs `git init` and writes a Python `.gitignore`. Set a real description in `pyproject.toml` and add the development tools:

```
$ uv add --dev pytest ruff
```

Configure Ruff in `pyproject.toml` with a few extra rule sets beyond the defaults (import sorting, likely bugs and modern syntax):

```
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

### 15.2 Write the code

`src/tally/__init__.py`, in its final form:

```
"""tally: count the most common words in text files."""

import argparse
import re
import sys
from collections import Counter
from collections.abc import Iterable

__version__ = "0.2.0"

WORD = re.compile(r"[a-z']+")


def count_words(lines: Iterable[str], min_length: int = 1) -> Counter[str]:
    """Count lower-cased words of at least min_length letters across lines of text."""
    counts: Counter[str] = Counter()
    for line in lines:
        counts.update(w for w in WORD.findall(line.lower()) if len(w) >= min_length)
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tally", description=__doc__)
    parser.add_argument("files", nargs="*", help="files to read (default: stdin)")
    parser.add_argument("-n", "--top", type=int, default=10, help="how many words to show")
    parser.add_argument(
        "-m", "--min-length", type=int, default=1, help="ignore words shorter than this"
    )
    parser.add_argument("--version", action="version", version=f"tally {__version__}")
    args = parser.parse_args(argv)

    counts: Counter[str] = Counter()
    if not args.files:
        counts = count_words(sys.stdin, args.min_length)
    for name in args.files:
        try:
            with open(name, encoding="utf-8") as f:
                counts += count_words(f, args.min_length)
        except OSError as err:
            print(f"tally: {err}", file=sys.stderr)
            return 1

    for word, n in counts.most_common(args.top):
        print(f"{n:>6}  {word}")
    return 0
```

It follows the conventions of a good command-line tool from Part I: it reads files or standard input, so it works in pipelines; it writes results to stdout and errors to stderr; and it returns exit status 0 or 1 (Chapters 1 and 3). The design ideas, such as keeping the pure counting logic separate from input and output so it is easy to test, are covered in depth by the clean code book in this series.

### 15.3 Test it

`tests/test_tally.py`:

```
from tally import count_words, main


def test_counts_are_case_insensitive():
    counts = count_words(["The cat", "the CAT sat"])
    assert counts["the"] == 2
    assert counts["cat"] == 2
    assert counts["sat"] == 1


def test_main_prints_top_words(tmp_path, capsys):
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be\n", encoding="utf-8")
    assert main([str(sample), "--top", "2"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ["     2  to", "     2  be"]


def test_missing_file_returns_error(capsys):
    assert main(["does-not-exist.txt"]) == 1
    assert "does-not-exist.txt" in capsys.readouterr().err


def test_min_length_skips_short_words():
    counts = count_words(["a cat and a dog"], min_length=3)
    assert "a" not in counts
    assert counts["cat"] == 1
```

`tmp_path` and `capsys` are pytest fixtures: a fresh temporary folder, and a way to capture printed output.

### 15.4 One command for every check

The `Makefile` (Chapter 12) gives the project a standard menu. Remember that recipe lines start with a tab:

```
.PHONY: install lint format test check build image clean

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest -q

check: lint test

build:
	rm -rf dist
	uv build

image: build
	docker build -t tally:dev .

clean:
	rm -rf dist .pytest_cache .ruff_cache
```

```
$ make check
uv run ruff check .
All checks passed!
uv run ruff format --check .
4 files already formatted
uv run pytest -q
....                                                                     [100%]
4 passed in 0.03s
```

Try the tool itself:

```
$ uv run tally -n 3 -m 4 dickens.txt
     2  times
     1  best
     1  worst
$ uv run tally --version
tally 0.2.0
```

To catch problems before they are even committed, add the `.pre-commit-config.yaml` from Chapter 9 and run `pre-commit install`.

### 15.5 Package it in a container

The `Dockerfile` installs the wheel that `make build` produces, as a non-root user (Chapter 13):

```
# syntax=docker/dockerfile:1
# Build the wheel first with `uv build`; this image installs it.
FROM python:3.13-slim

RUN useradd --create-home tally
COPY dist/*.whl /tmp/
RUN pip install --no-cache-dir --no-index /tmp/*.whl && rm /tmp/*.whl
USER tally
WORKDIR /data

ENTRYPOINT ["tally"]
CMD ["--help"]
```

`ENTRYPOINT` makes the container behave like the command, and `CMD` supplies a default argument. `--no-index` means pip installs only the copied wheel and never reaches the network, so the image contains exactly what was tested. That is also why `make build` starts by removing `dist/`: two wheels in the folder would both be copied in.

```
$ make image
$ echo "the cat and the hat" | docker run --rm -i tally:dev -n 2
     2  the
     1  cat
$ docker run --rm -v "$PWD":/data tally:dev -n 3 sample.txt     # read files from the host
```

### 15.6 Record the history

The project's history after the first release and one feature, as `git log` shows it:

```
$ git log --oneline --decorate
52d98de (HEAD -> main, tag: v0.2.0) Release 0.2.0
998e7db Rebuild dist cleanly before building the image
ddd213e Add --min-length option to skip short words (#2)
174f146 (tag: v0.1.0) Add tally CLI, tests, tooling, container and CI
```

The `--min-length` feature was developed the GitHub-flow way (Chapters 6 and 8): on its own branch, checked with `make check`, then squash-merged so it lands on `main` as one commit, with the pull request number in its message.

```
$ git switch -c feature/min-length
$ # ...edit code, add a test...
$ make check
$ git commit -am "Add --min-length option to skip short words"
$ git push -u origin feature/min-length       # not run: needs a GitHub remote
$ gh pr create --fill                         # not run; CI runs on the PR
$ gh pr merge --squash --delete-branch        # not run; after review and green CI
```

Locally, the same result came from `git merge --squash feature/min-length` followed by a commit. Releasing was a version bump in `pyproject.toml` and `__version__`, `uv lock` to record it, a commit, and an annotated tag:

```
$ git tag -a v0.2.0 -m "Release 0.2.0"
$ git push origin main v0.2.0                 # not run: triggers release.yml on GitHub
```

### 15.7 Automate it on GitHub

The three workflows from Chapter 14 complete the project (**not run** on GitHub; all three passed actionlint, and their commands were run locally):

| Workflow | Trigger | What it does |
| --- | --- | --- |
| `ci.yml` | Every push to `main` and every pull request | Ruff and pytest on Linux, macOS and Windows with Python 3.13 and 3.14, then builds and smoke-tests the container |
| `release.yml` | Pushing a tag such as `v0.2.0` | Tests, builds the wheel, pushes `ghcr.io/<owner>/tally:v0.2.0`, creates a GitHub release with the files and generated notes |
| `pages.yml` | Every push to `main` | Builds the MkDocs site with `--strict` and deploys it to GitHub Pages |

To put the project on GitHub (**not run**: needs an account):

```
$ gh repo create tally --private --source=. --push
$ git push origin --tags
```

Then, in the repository settings: add a ruleset on `main` that requires a pull request and a passing CI check (Chapter 8); set Pages to deploy from GitHub Actions if you make the repository public (Chapter 14); and turn on Dependabot alerts and secret scanning. Note that GitHub Pages on a free plan requires a public repository.

### 15.8 What you have built

Look back at what now happens without anyone remembering to do it:

- Every edit is formatted on save and linted before commit (Chapter 9).
- Every change has a reviewed, reversible history (Chapters 5 to 8).
- Every push is tested on three operating systems and two Python versions (Chapter 14).
- Every dependency is pinned in a lock file and audited (Chapter 11).
- Every release is built the same way, from a tag, into a tested wheel and container image (Chapters 12 to 14).
- The documentation publishes itself (Chapter 14).

That is a professional development workflow. The tools will change over the years; uv, Ruff and Actions may give way to something else. The habits, small commits, automated checks, reproducible builds, one command to do the right thing, will not.

### Exercises

1. Build `tally` yourself from an empty folder, following this chapter, without copying the files. Compare your result with the listing at the start.
2. Add a `--json` option that prints the counts as JSON. Write the test first, watch it fail, then implement it on a branch and merge it.
3. Add a type checker (`mypy` or `pyright`) as a development dependency, a `typecheck` target in the Makefile, and a step in `ci.yml`.
4. Make `tally` handle a file that is not valid UTF-8 with a clear error message and exit status 1, and add a test for it.
5. Push the project to a GitHub repository of your own, watch the CI run, and publish a `v0.3.0` release with a container image.
6. Write a `CONTRIBUTING.md` that tells a newcomer how to set up, test, format and submit a change, using only commands from this book.

## Appendix A: Cheat sheets

### A.1 Shell commands: bash/zsh and PowerShell

| Task | bash / zsh | PowerShell |
| --- | --- | --- |
| Where am I? | `pwd` | `Get-Location` (`pwd`) |
| List files, including hidden | `ls -la` | `Get-ChildItem -Force` (`ls`, `dir`) |
| Change folder | `cd path` | `Set-Location path` (`cd`) |
| Make folder with parents | `mkdir -p a/b` | `New-Item -ItemType Directory a/b` |
| Copy folder | `cp -r src dst` | `Copy-Item -Recurse src dst` |
| Move or rename | `mv a b` | `Move-Item a b` |
| Delete folder and contents | `rm -r dir` | `Remove-Item -Recurse dir` |
| Show a file | `cat f`, `less f` | `Get-Content f` |
| Search inside files | `grep -rn text .` or `rg text` | `Select-String -Pattern text -Path *.txt` |
| Find files by name | `find . -name "*.py"` | `Get-ChildItem -Recurse -Filter *.py` |
| Environment variable | `echo "$HOME"`, `export X=1` | `$env:HOME`, `$env:X = 1` |
| Last exit status | `$?` | `$LASTEXITCODE` (programs), `$?` (true/false) |
| Which program runs? | `type cmd`, `command -v cmd` | `Get-Command cmd` |
| Processes | `ps aux`, `kill PID` | `Get-Process`, `Stop-Process -Id PID` |
| Help | `man cmd`, `cmd --help` | `Get-Help cmd` |
| Startup file | `~/.bashrc`, `~/.zshrc` | `$PROFILE` |

### A.2 Redirection and pipes

| Syntax | Meaning |
| --- | --- |
| `a \| b` | Pipe a's output into b |
| `> f`, `>> f` | Write, append stdout to f |
| `2> f`, `> f 2>&1` | stderr to f; both to f |
| `< f` | Read stdin from f |
| `a && b`, `a \|\| b` | Run b if a succeeded; if a failed |
| `$(cmd)` | Insert cmd's output |
| `cmd &` | Run in the background |

### A.3 Git

| Task | Command |
| --- | --- |
| Start or copy a repository | `git init`, `git clone URL` |
| See what changed | `git status`, `git diff`, `git diff --staged` |
| Stage and commit | `git add -p`, `git commit -m "message"` |
| History | `git log --oneline --graph --all`, `git show COMMIT`, `git blame FILE` |
| Branches | `git switch -c NAME`, `git switch NAME`, `git branch -d NAME` |
| Combine | `git merge NAME`, `git rebase main`, `git cherry-pick COMMIT` |
| Remotes | `git fetch`, `git pull --rebase`, `git push -u origin NAME` |
| Undo, unshared | `git restore FILE`, `git restore --staged FILE`, `git commit --amend`, `git reset --soft HEAD~1` |
| Undo, shared | `git revert COMMIT` |
| Rescue | `git reflog`, then `git branch NAME COMMIT` or `git reset --hard HEAD@{n}` |
| Put work aside | `git stash push -m "msg"`, `git stash pop` |
| Find a bad commit | `git bisect start BAD GOOD`, `git bisect run CMD`, `git bisect reset` |
| Tag a release | `git tag -a v1.0.0 -m "msg"`, `git push origin v1.0.0` |
| Safe force-push | `git push --force-with-lease` |

### A.4 Debugging and profiling

| Need | Python | C / C++ |
| --- | --- | --- |
| Stop and inspect | `breakpoint()`, `python -m pdb script.py` | `gcc -g -O0`, `gdb ./prog` (LLDB on macOS) |
| Post-mortem | `python -m pdb -c continue script.py`, `pytest --pdb` | `gdb ./prog core` |
| Memory errors | `tracemalloc` | `-fsanitize=address,undefined`, `valgrind --leak-check=full` |
| Where time goes | `python -m cProfile -s cumulative`, `py-spy record` | `perf record` / `perf report` |
| Compare snippets | `python -m timeit` | a benchmark harness |
| System calls | `strace -f python script.py` | `strace -f ./prog` |

### A.5 Docker

| Task | Command |
| --- | --- |
| Build | `docker build -t name:tag .` |
| Run | `docker run --rm -it -p 8080:8000 -e K=V -v "$PWD":/data name:tag` |
| Inspect | `docker ps -a`, `docker logs -f NAME`, `docker exec -it NAME sh` |
| Clean up | `docker stop NAME`, `docker rm NAME`, `docker system prune` |
| Multi-container | `docker compose up -d`, `docker compose ps`, `docker compose down` |

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Absolute path | A path from the root of the file system, such as `/home/ada/notes.txt` |
| Action (GitHub) | A reusable step in a GitHub Actions workflow |
| Alias | A short name the shell expands into a longer command |
| Annotated tag | A Git tag with a message, author and date, used for releases |
| Artifact (CI) | A file produced by a CI run and kept or passed between jobs |
| Bind mount | A host folder made visible inside a container |
| Branch | A movable pointer to a commit in Git |
| Build backend | The tool that turns a Python project into a wheel and source distribution |
| CI (continuous integration) | Automatically building and testing every change |
| Commit | A snapshot of the project in Git, with a message, author and parent |
| Container | An isolated group of processes started from an image |
| Dependency (transitive) | A package needed by a package you depend on |
| Exit status | The number a program returns: 0 for success, non-zero for failure |
| Fast-forward | A merge that only moves a branch pointer, creating no new commit |
| Fixture (pytest) | A reusable piece of test setup, such as `tmp_path` |
| Flame graph | A visual summary of profiler samples, showing where time is spent |
| Fork | Your own server-side copy of someone else's repository |
| HEAD | Git's name for the commit or branch you are currently on |
| Hook | A script Git runs at a point in its workflow, such as before a commit |
| Image | A read-only template from which containers are started |
| Language server | A program that gives editors code intelligence for one language via LSP |
| Linter | A tool that reports likely bugs and style problems |
| Lock file | A generated file recording the exact versions of every dependency |
| Merge base | The most recent commit two branches share |
| Merge conflict | Changes to the same lines that Git cannot combine automatically |
| Multi-stage build | A Dockerfile that builds in one stage and ships only results from another |
| PATH | The list of folders the shell searches for programs |
| Pipe | Connecting one program's output to another's input with `\|` |
| Pull request | A request to merge a branch, with review and CI, on GitHub |
| Rebase | Replaying commits on top of a different base commit |
| Reflog | Git's local log of where HEAD has pointed, used for recovery |
| Remote | A named URL of another copy of a repository, such as `origin` |
| Runner | The machine that executes a CI job |
| Sanitizer | Compiler instrumentation that detects memory or undefined-behaviour bugs at run time |
| Semantic Versioning | MAJOR.MINOR.PATCH version numbers where MAJOR signals breaking changes |
| Shebang | The `#!` first line of a script naming its interpreter |
| Signal | A message from the operating system to a process, such as SIGTERM |
| Staging area (index) | Where you assemble the next Git commit |
| Standard streams | stdin, stdout and stderr |
| Symbolic link | A file that points to another path |
| Virtual environment | An isolated folder of Python packages for one project |
| Volume | Docker-managed storage that outlives containers |
| Wheel | A built, ready-to-install Python package (`.whl`) |
| Working tree | The files on disk that you edit |
| Workflow (GitHub) | A YAML file in `.github/workflows/` describing automated jobs |

## Appendix C: Hints for selected exercises

- **1.5:** `mkdir scratch && cd scratch && pwd`.
- **2.1:** `mkdir -p site/{css,js,img} site/pages/{home,about}`.
- **2.6:** `chmod -R 777` lets every user on the machine change or replace your files, and makes SSH refuse keys inside. Find the real cause (often a file owned by root) and fix ownership with `chown`, or give only the permission needed.
- **3.1:** `cut -d" " -f4 access.log | sort -u`.
- **3.2:** `awk '$3 == "GET" {s += $5} END {print s}' access.log` gives 1758.
- **4.1:** Test with `[[ -e "$1" ]]` and exit early; remember `mkdir -p "$1"/{src,tests,docs}`.
- **6.5:** One new commit appears on `main`. `git branch -d` then refuses, because the branch's own commits were not merged as such; use `-D` once you are sure.
- **7.3:** `git show` on the revert commit shows exactly the opposite diff of the bad commit.
- **11.3:** 1.4.9 and 1.10.0 satisfy `^1.4.2`; 2.0.0 (new major) and 1.4.1 (too low) do not.
- **12.2:** Without dependency files, Make sees that `main.c` itself has not changed and does not recompile it, so the program prints the old text.
- **13.3:** The server then accepts connections only from inside the container, so `curl` from the host fails even though the port is published.
- **14.6:** Values in `env:` reach the shell as data in a variable. Values in `${{ }}` are pasted into the script text before the shell parses it, so they can become commands.

## Appendix D: References

Official documentation was preferred throughout. Pages were checked in December 2026; versions move, so check the source before relying on a specific number.

**Shell and command line**

- [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html), including [The Set Builtin](https://www.gnu.org/software/bash/manual/bash.html#The-Set-Builtin)
- [Apple Support: Use zsh as the default shell on Mac](https://support.apple.com/en-us/102360)
- [Microsoft Learn: Install WSL](https://learn.microsoft.com/en-us/windows/wsl/install)
- [ShellCheck](https://www.shellcheck.net/)

**Git and GitHub**

- Scott Chacon and Ben Straub, [*Pro Git*, 2nd edition](https://git-scm.com/book/en/v2) (free online)
- [Git downloads](https://git-scm.com/downloads) and the [gitattributes documentation](https://git-scm.com/docs/gitattributes)
- [git filter-repo](https://github.com/newren/git-filter-repo), recommended by the [git filter-branch documentation](https://git-scm.com/docs/git-filter-branch)
- Vincent Driessen, [A successful Git branching model](https://nvie.com/posts/a-successful-git-branching-model/), with the 2020 note of reflection
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) and [Semantic Versioning](https://semver.org/)
- [GitHub Docs: Connecting to GitHub with SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)
- [GitHub Docs: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [github/gitignore templates](https://github.com/github/gitignore)

**Editors and code quality**

- [Language Server Protocol](https://microsoft.github.io/language-server-protocol/)
- [Ruff documentation](https://docs.astral.sh/ruff/)
- [EditorConfig](https://editorconfig.org/)
- [pre-commit](https://pre-commit.com/)

**Packaging and builds**

- [uv documentation](https://docs.astral.sh/uv/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [PEP 517](https://peps.python.org/pep-0517/) (build system interface) and [PEP 668](https://peps.python.org/pep-0668/) (externally managed environments)
- [GNU Make manual](https://www.gnu.org/software/make/manual/make.html)
- [CMake tutorial](https://cmake.org/cmake/help/latest/guide/tutorial/index.html) (the current CMake release in December 2026 was 4.5; this book's examples used 3.28 and work unchanged on newer versions)
- [just](https://just.systems/)

**Containers, CI and publishing**

- [Open Container Initiative](https://opencontainers.org/)
- [Development Containers](https://containers.dev/)
- [GitHub Docs: Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [actionlint](https://github.com/rhysd/actionlint)
- [PyPI: Trusted publishers](https://docs.pypi.org/trusted-publishers/)
- [GitHub Docs: What is GitHub Pages?](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- [MkDocs](https://www.mkdocs.org/)

## Appendix E: How the examples were tested

All local examples were run on 21 December 2026 in a sandbox running Ubuntu 24.04 (x86-64) as the root user, which is why some outputs show `/root` or `root root` as owner. Commit hashes, process IDs, memory addresses and timings will differ on your machine.

| Tool | Version used |
| --- | --- |
| bash | 5.2.21 |
| Git | 2.43.0 |
| GitHub CLI | 2.89.0 (help output only) |
| GNU Make / CMake / Ninja | 4.3 / 3.28.3 / 1.11.1 |
| GCC / GDB / Valgrind | 13.3.0 / 15.1 / 3.22.0 |
| Python / uv | 3.13.18 / 0.11.32 |
| Node / npm | 22.24.0 / 10.9.9 |
| Ruff / pre-commit / ShellCheck | 0.17.8 / 4.7.0 / 0.12.0 |
| py-spy / actionlint / MkDocs | 0.4.4 / 1.7.12 / 1.6.1 |
| Docker Engine / Docker Compose | 29.10.1 / 5.8.1 |

**Run and checked:** every shell, text-tool, scripting, Git (local and against a local bare "server"), Python, C, Make, CMake, uv, npm, Ruff, pre-commit, ShellCheck, debugger, profiler, Docker and Docker Compose example in Chapters 1 to 15, including the whole `tally` capstone (tests, lint, wheel build, container build and run).

**Checked but not run:** the three GitHub Actions workflows (validated with actionlint; their commands run locally; action version tags confirmed to exist).

**Not run:**

- Anything that needs a GitHub account or network remote: `gh auth login`, `gh pr`, `gh repo create`, `gh repo fork`, `gh release create`, pushing to GitHub, force-pushing, and live Actions or Pages runs.
- `ssh-keygen` (not installed in the sandbox), `git filter-repo` (rewrites a whole repository), `uv publish` (makes a public release).
- macOS-only, Windows-only and PowerShell commands, graphical editors (VS Code, JetBrains), Dev Containers and Codespaces.
- `perf` (not available in the sandbox; py-spy was used instead) and cron schedules.

