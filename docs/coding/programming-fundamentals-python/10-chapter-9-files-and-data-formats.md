# Chapter 9: Files and data formats


Variables vanish when a program ends. Files keep data between runs and let programs share it. This chapter covers reading and writing text files safely, working with paths and folders, and the two data formats you will meet most: CSV for tables and JSON for structured data.

## 9.1 Reading a text file

The safe way to open a file is the `with` statement. It opens the file, gives you a **file object** to work with, and closes the file automatically when the block ends, even if an error happens inside it.

```python
from pathlib import Path

notes = Path("notes.txt")
notes.write_text("First line\nSecond line\nThird line\n", encoding="utf-8")

with open(notes, encoding="utf-8") as f:
    text = f.read()               # the whole file as one string
print(repr(text))

with open(notes, encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):   # one line at a time
        print(number, line.rstrip("\n"))
```

Output:

```text
'First line\nSecond line\nThird line\n'
1 First line
2 Second line
3 Third line
```

The first two lines of the program create a small file to read; `Path` is explained in Section 9.3. `repr` shows a string with its escapes visible, so you can see the `\n` at the end of each line. When you loop over a file object you get one line per iteration, newline included, which is why the loop strips it.

Reading line by line uses very little memory, so it works on files far larger than your computer's memory. `f.read()` loads everything at once, which is simpler for small files.

## 9.2 Writing and appending

The second argument to `open` is the **mode**.

| Mode | Meaning | If the file exists | If it does not |
| --- | --- | --- | --- |
| `"r"` (default) | read | read it | `FileNotFoundError` |
| `"w"` | write | **erase it** and start again | create it |
| `"a"` | append | add to the end | create it |
| `"x"` | exclusive create | `FileExistsError` | create it |

Mode `"w"` silently destroys whatever the file held. Use `"a"` to add to a log, and `"x"` when overwriting by accident would be a disaster.

```python
from pathlib import Path

log = Path("log.txt")
with open(log, "w", encoding="utf-8") as f:
    f.write("Started\n")
    f.write("Loaded 3 records\n")

with open(log, "a", encoding="utf-8") as f:
    print("Finished", file=f)      # print can write to a file too

print(log.read_text(encoding="utf-8"))
```

Output:

```text
Started
Loaded 3 records
Finished
```

`write` does not add a newline for you; `print(..., file=f)` does.

## 9.3 Paths and folders

A **path** says where a file lives. Python's `pathlib` module represents paths as objects that work the same on Windows, macOS and Linux. The `/` operator joins path parts, whatever the operating system's separator is.

```python
from pathlib import Path

folder = Path("reports") / "2026"
folder.mkdir(parents=True, exist_ok=True)   # create it, and its parents, if needed
report = folder / "summary.txt"
report.write_text("All good\n", encoding="utf-8")

print(report)
print(report.name, report.stem, report.suffix)
print(report.parent)
print(report.exists(), Path("missing.txt").exists())
print(sorted(p.name for p in Path(".").glob("*.txt")))
```

Output:

```text
reports/2026/summary.txt
summary.txt summary .txt
reports/2026
True False
['log.txt', 'notes.txt']
```

On Windows the paths print with backslashes instead of forward slashes. The last line lists the text files in the current folder: the two created earlier in this chapter.

**Relative paths**, like `"notes.txt"`, are looked up from the **current working directory**: the folder the terminal was in when you started the program, which is not always the folder the script is in. If your program cannot find a file that is plainly there, this is usually why. `Path(__file__).parent` gives the folder of the script itself, so `Path(__file__).parent / "data.csv"` finds a file next to the script wherever you run it from.

## 9.4 CSV files

A **CSV** (comma-separated values) file stores a table as text: one row per line, values separated by commas, usually with a header row. Spreadsheets open and save CSV files, so it is the common language between programs and people. Never split CSV lines on commas yourself: a value may itself contain a comma inside quotes. Use the standard `csv` module.

This is the exam-scores problem from Exercise 1.4, solved:

```python
import csv
from pathlib import Path

Path("scores.csv").write_text(
    "name,score\nAda,91\nGrace,87\nAlan,48\nLinus,73\nKatherine,55\n",
    encoding="utf-8",
)

with open("scores.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

print(rows[0])
scores = [int(row["score"]) for row in rows]
passed = [row["name"] for row in rows if int(row["score"]) >= 50]
print(f"Average: {sum(scores) / len(scores):.1f}")
print(f"Highest: {max(scores)}")
print(f"Passed: {len(passed)} of {len(rows)}: {', '.join(passed)}")
```

Output:

```text
{'name': 'Ada', 'score': '91'}
Average: 70.8
Highest: 91
Passed: 4 of 5: Ada, Grace, Linus, Katherine
```

`csv.DictReader` turns each row into a dictionary keyed by the header. Notice that `'91'` is a string: CSV files hold only text, so you convert numbers yourself. The `newline=""` argument is what the [csv module documentation](https://docs.python.org/3/library/csv.html) asks for, so the module can handle line endings itself.

Writing is the mirror image:

```python
import csv

results = [("Ada", 91, "pass"), ("Alan", 48, "fail")]
with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "score", "result"])
    writer.writerows(results)

with open("results.csv", encoding="utf-8") as f:
    print(f.read())
```

Output:

```text
name,score,result
Ada,91,pass
Alan,48,fail
```

## 9.5 JSON files

**JSON** (JavaScript Object Notation) stores nested data: objects (like dictionaries), arrays (like lists), strings, numbers, `true`, `false` and `null`. It is the standard format of web APIs and a common choice for settings and save files. The `json` module converts between JSON text and Python values.

```python
import json
from pathlib import Path

settings = {
    "player": "Ada",
    "volume": 0.8,
    "fullscreen": True,
    "high_scores": [1200, 950, 870],
    "last_level": None,
}

path = Path("settings.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2)

print(path.read_text(encoding="utf-8"))

with open(path, encoding="utf-8") as f:
    loaded = json.load(f)
print(loaded == settings, loaded["high_scores"][0])
```

Output:

```text
{
  "player": "Ada",
  "volume": 0.8,
  "fullscreen": true,
  "high_scores": [
    1200,
    950,
    870
  ],
  "last_level": null
}
True 1200
```

Python's `True`, `False` and `None` become JSON's `true`, `false` and `null`, and come back unchanged. `json.dumps` and `json.loads` (with an s, for "string") do the same with strings instead of files, which is what you use with web APIs. JSON keys are always strings, and JSON has no tuples, sets or dates; convert those yourself.

## 9.6 When files go wrong

Files live outside your program, so things go wrong that your code cannot prevent: the file is missing, misspelt, locked or unreadable.

```python
open("no_such_file.txt", encoding="utf-8")   # raises FileNotFoundError
```

Python reports `FileNotFoundError: [Errno 2] No such file or directory: 'no_such_file.txt'`. Checking `path.exists()` first helps, but the file can still disappear between the check and the open. The robust answer is to try the operation and handle the failure, which is the subject of the next chapter.

One more danger: a program that crashes halfway through writing a file can leave it half-written. For important files, write to a temporary file in the same folder and then rename it over the original with `Path.replace`, so the old version survives until the new one is complete.

## Common mistakes

- Opening with `"w"` when you meant `"a"`, and erasing the file.
- Forgetting `encoding="utf-8"`, so files with accents or emoji break on some systems.
- Using `open` without `with`, and forgetting to close the file.
- Splitting CSV lines with `split(",")` instead of using the `csv` module.
- Forgetting that CSV values are strings: `"91" > "100"` is `True`, because strings compare character by character.
- Assuming relative paths start from the script's folder rather than the current working directory.

## Summary

- Open files with `with open(path, mode, encoding="utf-8") as f:`.
- Read with `f.read()` or by looping over lines; write with `f.write` or `print(..., file=f)`.
- Mode `"w"` erases, `"a"` appends, `"x"` refuses to overwrite.
- Use `pathlib.Path` for paths: `/` joins parts; `.exists()`, `.glob()`, `.mkdir()` and `.read_text()` cover everyday needs.
- Use the `csv` module for tables and the `json` module for nested data.

## Exercises

9.1 Write a program that counts the lines, words and characters in a text file, like the Unix `wc` command.

9.2 Write `save_list(path, items)` and `load_list(path)` that store a list of strings in a text file, one per line, and read it back. Check that loading what you saved gives the same list.

9.3 Given a CSV of expenses with columns `date`, `category` and `amount`, print the total spent in each category, largest first.

9.4 Write a program that keeps a JSON file of high scores. Each run, it adds a new score, keeps only the top five, and saves the file.

9.5 Write a program that lists every `.py` file in a folder and its subfolders (hint: `Path.rglob`), with each file's size in bytes from `path.stat().st_size`.
