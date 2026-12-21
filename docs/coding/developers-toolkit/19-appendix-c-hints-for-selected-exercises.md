# Appendix C: Hints for selected exercises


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
