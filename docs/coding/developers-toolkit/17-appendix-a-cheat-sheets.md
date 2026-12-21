# Appendix A: Cheat sheets


## A.1 Shell commands: bash/zsh and PowerShell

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

## A.2 Redirection and pipes

| Syntax | Meaning |
| --- | --- |
| `a \| b` | Pipe a's output into b |
| `> f`, `>> f` | Write, append stdout to f |
| `2> f`, `> f 2>&1` | stderr to f; both to f |
| `< f` | Read stdin from f |
| `a && b`, `a \|\| b` | Run b if a succeeded; if a failed |
| `$(cmd)` | Insert cmd's output |
| `cmd &` | Run in the background |

## A.3 Git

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

## A.4 Debugging and profiling

| Need | Python | C / C++ |
| --- | --- | --- |
| Stop and inspect | `breakpoint()`, `python -m pdb script.py` | `gcc -g -O0`, `gdb ./prog` (LLDB on macOS) |
| Post-mortem | `python -m pdb -c continue script.py`, `pytest --pdb` | `gdb ./prog core` |
| Memory errors | `tracemalloc` | `-fsanitize=address,undefined`, `valgrind --leak-check=full` |
| Where time goes | `python -m cProfile -s cumulative`, `py-spy record` | `perf record` / `perf report` |
| Compare snippets | `python -m timeit` | a benchmark harness |
| System calls | `strace -f python script.py` | `strace -f ./prog` |

## A.5 Docker

| Task | Command |
| --- | --- |
| Build | `docker build -t name:tag .` |
| Run | `docker run --rm -it -p 8080:8000 -e K=V -v "$PWD":/data name:tag` |
| Inspect | `docker ps -a`, `docker logs -f NAME`, `docker exec -it NAME sh` |
| Clean up | `docker stop NAME`, `docker rm NAME`, `docker system prune` |
| Multi-container | `docker compose up -d`, `docker compose ps`, `docker compose down` |
