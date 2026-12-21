# Chapter 1: The terminal and the shell


The shell is a program that reads a line of text, works out which program you mean, runs it and shows you the result. Learn its grammar once and you can drive any computer, from your laptop to a cloud server with no screen.

## 1.1 Terminal, shell and console

Three words get mixed up, and the difference matters when something breaks.

| Word | What it is | Examples |
| --- | --- | --- |
| Terminal (terminal emulator) | The window that draws text and sends your keystrokes | Windows Terminal, macOS Terminal, iTerm2, GNOME Terminal, the terminal panel inside VS Code |
| Shell | The program running inside the terminal that interprets what you type | bash, zsh, fish, PowerShell |
| Command | A program or built-in the shell runs for you | `ls`, `git`, `python3`, `cd` |

The default shell differs by system. Most Linux distributions use **bash**. macOS has used **zsh** by default since macOS Catalina (10.15) in 2019 ([Apple support](https://support.apple.com/en-us/102360)). Windows ships **Windows PowerShell 5.1**, and Microsoft's current cross-platform version is **PowerShell 7**, installed separately. On Windows you can also install **WSL** with one command, `wsl --install`, and get a real Ubuntu shell ([Microsoft Learn](https://learn.microsoft.com/en-us/windows/wsl/install)).

bash and zsh are both POSIX-style shells and behave almost identically for everything in this book. PowerShell is different in one deep way: its commands pass **objects** to each other rather than plain text. Section 1.8 shows what that means in practice.

## 1.2 Anatomy of a command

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

## 1.3 Getting help without leaving the terminal

You will never memorise every option, and nobody expects you to. Learn where the answers are.

| Need | POSIX shell | PowerShell |
| --- | --- | --- |
| Full manual for a command | `man ls` (press `q` to quit, `/word` to search) | `Get-Help Get-ChildItem -Full` |
| Quick summary of options | `ls --help` (GNU tools) | `Get-Help Get-ChildItem` |
| Help for a shell built-in | `help cd` (bash) | `Get-Help about_Location` |
| Find a command by topic | `man -k compress` (also `apropos`) | `Get-Command *zip*` |

`man` pages are dense but authoritative. The community project **tldr** gives short, example-first pages (`tldr tar`) and is worth installing alongside them.

## 1.4 Moving around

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

## 1.5 Keyboard shortcuts that save hours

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

## 1.6 Variables, quoting and expansion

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

## 1.7 Environment variables and PATH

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

## 1.8 Startup files, aliases and the prompt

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

## 1.9 Exit status: how commands report success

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

## 1.10 Long-running sessions: tmux

When you work on a remote server, a dropped connection kills whatever was running in your shell. A **terminal multiplexer** keeps sessions alive on the server and lets you split one window into panes. The common one is **tmux**.

| Command or keys | Effect |
| --- | --- |
| `tmux new -s work` | Start a session named `work` |
| Ctrl+B then D | Detach, leaving everything running |
| `tmux attach -t work` | Reattach later, even from another computer |
| Ctrl+B then % or " | Split the window vertically or horizontally |
| Ctrl+B then arrow key | Move between panes |

## Exercises

1. Run `type` on five commands you use. Which are built-ins and which are programs? Find the full path of `python3` with `command -v python3`.
2. Create a file named `my notes.txt` using `touch`. List it with `ls`, then delete it with `rm`. Do it once with quotes and once with a backslash before the space (`my\ notes.txt`).
3. Set `export EDITOR=nano` (or your favourite editor) in your startup file. Open a new terminal and confirm with `echo "$EDITOR"`.
4. Use Ctrl+R to find a command you ran earlier today. Then use `history | tail -20` to see your last twenty commands.
5. Write one line that creates a folder called `scratch`, moves into it and prints the working directory, but only moves in if the folder was created. Hint: `&&`.
6. Windows readers: run `Get-ChildItem | Get-Member` in PowerShell and list three properties of a file object that a bash `ls` cannot give you directly.

## Key takeaways

- The terminal draws the window. The shell interprets what you type. Know which one you are configuring.
- Every command is a name, options and arguments separated by spaces. Quote anything with spaces in it, and always double-quote variables.
- `PATH` decides which programs the shell can find. Exit status 0 means success, and `&&` and `||` build on it.
- Use Tab, Ctrl+R and `man` constantly. Speed at the terminal is mostly these three habits.
