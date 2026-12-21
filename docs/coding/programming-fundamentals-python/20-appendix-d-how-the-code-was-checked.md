# Appendix D: How the code was checked


Every code listing in this book was extracted from the finished text and checked automatically on 2026-12-21, using Python 3.13.18 and pytest 9.1.1 on Linux. All checks passed.

| Kind of listing | How it was checked | Count |
| --- | --- | --- |
| Python programs | run as a script, each chapter in its own fresh folder, in book order | 152 |
| Module and test files (first line `# file: ...`) | saved to disk, then imported by later listings or run by pytest | 23 |
| Terminal commands | run in the same folder (`python wordfreq.py ...`, `python -m pytest -q`) | 7 |
| Printed output marked **Output** | compared character for character with what the program printed | 115 |
| Listings meant to fail (comment `# raises ...`) | checked to stop with exactly the named exception | 7 |

Some listings were deliberately not run by the automatic check:

- **Interactive or installing commands:** `pip install`, creating a virtual environment, and the `breakpoint()` example, which waits for a person at the debugger prompt (4 terminal listings, 1 Python listing).
- **Exercise code with bugs for you to find** in Exercises 14.1 and 14.2 (2 listings). Their fixed versions in Appendix A were run.
- **Fragments that extend earlier code** in the solutions to Exercises 11.4, 15.1, 15.2 and 15.3 (4 listings). Each was tested by adding it to the code it extends (the shapes listing of Section 11.7 and the Chapter 15 project files) and running that code and its tests.

Programs that read keyboard input were run with typed answers supplied automatically: the sample runs printed after them show what a person would see. Output that changes from run to run, such as memory addresses and test timings, is described in the text rather than compared.

The printed results should be the same on Python 3.10 to 3.15, although tracebacks are laid out slightly differently in older versions. Two things can differ on your computer: file paths print with backslashes on Windows, and pytest reports its own version and timings. The numbers produced by `random` with a fixed seed are the same on every platform for these versions of Python.
