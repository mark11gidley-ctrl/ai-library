# Appendix D: How the code was checked


Every Python listing in this book was extracted from the finished text and checked automatically on 2026-12-21 and 2026-12-22, using Python 3.13.18, pygame 2.6.1 and NumPy 2.5.3 on Linux. All checks passed.

| Kind of listing | How it was checked | Count |
| --- | --- | --- |
| Python programs in Chapters 1 to 15 | run as a script, each chapter in its own fresh folder, in book order | 52 |
| Module files (first line `# file: ...`) | saved to disk, run, then imported by later listings | 19 |
| Solution programs in Appendix A | run as a script in one folder that held copies of the chapter modules | 69 |
| Printed output marked **Output** | compared character for character with what the program printed | 123 |

That is 140 of the book's 145 Python listings. Programs that open a window were run with SDL's "dummy" video and audio drivers, which do everything except show pixels on a physical screen or play sound through speakers. Each game loop was ended after 90 frames by a simulated "close window" event, and drawing calls, collisions and scene changes all ran as they would on a desktop.

Five Python listings were deliberately not run by the automatic check:

- **One line shown out of context** in Section 2.6, the clamp on the frame time, which runs as part of the complete loop in Section 2.7.
- **The "before" picture** in Section 7.1, a tangle of flags shown only to explain the problem that state machines solve.
- **The music and sound-file example** in Section 12.3, which needs audio files on disk. The same calls were run with generated sounds in Section 12.2 and in the solution to Exercise 13.1.
- **Two fragments that change a longer program**, in the solutions to Exercises 2.4 and 15.1. The first was tested by adding it to `fixed_step.py`; the loading code of the second was run, and the key handler is three lines of the title scene.

Programs whose timings change from run to run, such as the profiling and NumPy comparisons in Chapter 14 and the solutions to Exercises 9.5, 14.3 and 14.5, print comparisons (such as "NumPy faster: True") rather than raw times. The times measured while checking the book are given in the text around them. Every listing that prints random results makes its own seeded `random.Random`, so those results are the same on every run and every platform.

The listings that are not Python, such as the folder layout in Section 15.2, the matrix in the solution to Exercise 4.1 and the PyInstaller command in the solution to Exercise 15.5, were not run. Packaging needs a desktop computer to test the result on, as that exercise explains.

The printed results should be the same with other recent versions of Python 3 (3.10 or newer, because a few solutions use `match`) and of pygame 2, including pygame-ce, but only the versions above were tested. pygame prints a one-line greeting with its version when it is imported; the **Output** blocks leave it out. The one feature that differs between the two pygame projects, relative mouse mode, is described in Section 5.4 without a listing.
