# Appendix E: How the code was tested


All 132 runnable Python blocks in this book passed when the finished manuscript was tested on 21 December 2026 with CPython 3.13.18 on Linux. The test exported the book to Markdown, pulled out every block marked as Python, and ran the blocks exactly as printed.

## Method

- **Chapters:** each chapter’s blocks run in order in one fresh namespace, the same as typing them into one file. A block may use anything an earlier block in its chapter defined, never anything from another chapter.
- **Solutions:** the solutions for each chapter in Appendix A run in a copy of that chapter’s namespace, because they reuse its helpers.
- **Checks:** a block passes if it runs without raising an exception. Because examples end in `assert` statements, running a block also checks its stated results. Several examples go further and compare a fast algorithm with a brute-force reference on hundreds of random inputs (sorting, inversion counting, Karatsuba multiplication, closest pair, quickselect, the AVL tree, the median of two sorted lists and trapping rain water).
- **Repeatability:** every randomised test uses a fixed seed, so the same inputs are generated on every run. The one timing comparison (Section 1.9) asserts only an ordering that holds by a factor of roughly a thousand.
- **Not run:** the three plain-text diagrams, the formulas, and the testing script below.

## Results

| Part | Python blocks | Passed |
| --- | --- | --- |
| Chapter 1: Complexity and Big-O | 4 | 4 |
| Chapter 2: Arrays, dynamic arrays and strings | 11 | 11 |
| Chapter 3: Linked lists | 8 | 8 |
| Chapter 4: Stacks and queues | 8 | 8 |
| Chapter 5: Hash tables | 8 | 8 |
| Chapter 6: Recursion | 10 | 10 |
| Chapter 7: Trees and binary search trees | 8 | 8 |
| Chapter 8: Heaps, priority queues, tries and balanced trees | 7 | 7 |
| Chapter 9: Sorting and searching | 10 | 10 |
| Chapter 10: Divide and conquer | 4 | 4 |
| Chapter 11: Graphs: representation and traversal | 9 | 9 |
| Chapter 12: Shortest paths, spanning trees and union-find | 8 | 8 |
| Chapter 13: Greedy algorithms | 5 | 5 |
| Chapter 14: Dynamic programming | 11 | 11 |
| Chapter 15: Problem solving and interview technique | 4 | 4 |
| Appendix A: Solutions | 17 | 17 |
| **Total** | **132** | **132** |

## The testing script

This is a shortened version of the script, for readers who want to test their own notes the same way. Run it as `python run_book.py book.md`.

````python
import contextlib, io, re, sys, traceback

BLOCK = re.compile(r"^```python\n(.*?)^```", re.S | re.M)

def run_blocks(label, text, namespace):
    passed = 0
    blocks = BLOCK.findall(text)
    for i, code in enumerate(blocks, 1):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, f"{label} block {i}", "exec"), namespace)
            passed += 1
        except Exception:
            traceback.print_exc()
    print(f"{label}: {passed}/{len(blocks)}")


def main(path):
    sections = re.split(r"(?m)^(?=## )", open(path, encoding="utf-8").read())
    chapters = {}
    for sec in sections:
        title = sec.partition("\n")[0]
        if m := re.match(r"## Chapter (\d+)", title):
            chapters[int(m[1])] = ns = {"__name__": "__main__"}
            run_blocks(title[3:], sec, ns)
        elif title.startswith("## Appendix A"):
            for part in re.split(r"(?m)^(?=### Chapter \d+ solutions)", sec):
                if m := re.match(r"### Chapter (\d+) solutions", part):
                    run_blocks(f"Solutions {m[1]}", part, dict(chapters[int(m[1])]))


if __name__ == "__main__" and len(sys.argv) > 1:
    main(sys.argv[1])
````
