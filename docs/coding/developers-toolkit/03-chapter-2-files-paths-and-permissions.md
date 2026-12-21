# Chapter 2: Files, paths and permissions


Everything a program reads or writes lives at a path, and every path has an owner and permissions. Most "it works on my machine" problems are really path or permission problems, so this chapter makes both visible.

## 2.1 The file system tree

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

## 2.2 Absolute and relative paths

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

## 2.3 Creating, copying, moving and deleting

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

## 2.4 Looking inside files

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

## 2.5 Finding files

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

## 2.6 Permissions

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

## 2.7 Links

A **symbolic link** (symlink) is a small file that points to another path, like a shortcut.

```
$ ln -s a.txt link.txt
$ ls -l link.txt
lrwxrwxrwx 1 root root 5 Dec 21 19:34 link.txt -> a.txt
$ readlink -f link.txt
/home/user/lab/ch2/a.txt
```

Symlinks are how tools switch versions: `python3` on many systems is a link to `python3.12` or similar. If the target is moved, the link breaks. A **hard link** (`ln` without `-s`) is a second name for the same data on disk and is rarely needed day to day.

## 2.8 Archives and disk space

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

## Exercises

1. Build this tree in one command using `mkdir -p` and brace expansion: `site/{css,js,img}` and `site/pages/{home,about}`.
2. Copy a folder, rename the copy, list both with `ls -R`, then delete the copy. Run `ls` on the path before you delete it.
3. Create a script file, check that `./script.sh` fails with "Permission denied", fix it with `chmod`, and explain the octal number you chose.
4. Use `find` to list every file under your home folder larger than 100 MB. Then find every `.md` file changed in the last two days.
5. Make a `.tar.gz` of a project, list its contents without extracting, and extract it into `/tmp/restore`.
6. Explain why `chmod -R 777 ~/project` is a bad fix for a permission error, and what you would run instead.
