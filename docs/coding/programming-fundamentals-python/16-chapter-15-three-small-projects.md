# Chapter 15: Three small projects


This chapter puts everything together in three complete programs: a command-line word frequency tool, a to-do list manager that saves its data, and a word-guessing game. Each follows the same path: state the requirements, decompose the problem, design pure functions or classes for the logic, keep input and output at the edges, write tests, and run it. Read the code closely, type it in, run it, then try the extensions at the end of each project.

## 15.1 Project 1: word frequency report

**Requirements.** Section 1.3 decomposed this problem: given a text file, report the most common words. The tool should run from the command line, let the user choose how many words to show, ignore case and punctuation, optionally skip very common words such as “the”, show each word’s share of the total, and fail with a clear message if the file is missing.

**Design.** Following the decomposition, each step becomes a function, and only `main` deals with the outside world:

| Function | Job | Pure? |
| --- | --- | --- |
| `words(text)` | split and clean the text into a list of words | yes |
| `top_words(word_list, n, skip)` | count and rank, ignoring the skip set | yes |
| `format_report(pairs, total)` | build the output table as a string | yes |
| `main(argv)` | read options and the file, print the report | no |

Command-line options are handled by the standard `argparse` module, which also generates a `--help` message automatically.

```python
# file: wordfreq.py
"""Report the most common words in a text file."""
import argparse
import string
from collections import Counter
from pathlib import Path

STOP_WORDS = {"the", "a", "an", "and", "of", "to", "in", "is", "it", "that", "was", "i"}


def words(text: str) -> list[str]:
    """Split text into lower-case words with surrounding punctuation removed."""
    cleaned = (word.strip(string.punctuation).lower() for word in text.split())
    return [word for word in cleaned if word]


def top_words(word_list: list[str], n: int = 10, skip: set[str] = frozenset()) -> list[tuple[str, int]]:
    """Return the n most common words and their counts, ignoring words in skip."""
    counts = Counter(word for word in word_list if word not in skip)
    return counts.most_common(n)


def format_report(pairs: list[tuple[str, int]], total: int) -> str:
    """Return a table of words, counts and percentages of the total."""
    lines = [f"{'Word':<12}{'Count':>6}{'Share':>8}"]
    for word, count in pairs:
        lines.append(f"{word:<12}{count:>6}{count / total:>8.1%}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="a UTF-8 text file")
    parser.add_argument("-n", type=int, default=10, help="how many words to show")
    parser.add_argument("--keep-stop-words", action="store_true",
                        help="count common words such as 'the' and 'and'")
    args = parser.parse_args(argv)

    try:
        text = args.path.read_text(encoding="utf-8")
    except FileNotFoundError:
        parser.exit(1, f"error: {args.path} not found\n")
    all_words = words(text)
    if not all_words:
        parser.exit(1, f"error: {args.path} contains no words\n")
    skip = set() if args.keep_stop_words else STOP_WORDS
    print(f"{len(all_words)} words, {len(set(all_words))} different")
    print(format_report(top_words(all_words, args.n, skip), len(all_words)))


if __name__ == "__main__":
    main()
```

**Tests.** The three pure functions are easy to test because they take values and return values:

```python
# file: test_wordfreq.py
from wordfreq import format_report, top_words, words


def test_words_strips_punctuation_and_case():
    assert words("The cat, the HAT!") == ["the", "cat", "the", "hat"]


def test_words_drops_pure_punctuation():
    assert words("wait -- what?") == ["wait", "what"]


def test_top_words_counts_and_orders():
    assert top_words(["b", "a", "b", "c", "b", "a"], n=2) == [("b", 3), ("a", 2)]


def test_top_words_skips_stop_words():
    assert top_words(["the", "the", "cat"], skip={"the"}) == [("cat", 1)]


def test_format_report_shows_share():
    report = format_report([("cat", 1)], total=4)
    assert report.splitlines()[1] == "cat              1   25.0%"
```

**Run it.** First create a sample file, the opening of Charles Dickens’s *A Tale of Two Cities* (1859), which is in the public domain:

```python
from pathlib import Path

Path("sample.txt").write_text(
    "It was the best of times, it was the worst of times, it was the age of\n"
    "wisdom, it was the age of foolishness, it was the epoch of belief, it was\n"
    "the epoch of incredulity, it was the season of Light, it was the season of\n"
    "Darkness, it was the spring of hope, it was the winter of despair.\n",
    encoding="utf-8",
)
```

```console
$ python wordfreq.py sample.txt -n 5
$ python wordfreq.py sample.txt -n 3 --keep-stop-words
```

Output:

```text
60 words, 20 different
Word         Count   Share
times            2    3.3%
age              2    3.3%
epoch            2    3.3%
season           2    3.3%
best             1    1.7%
60 words, 20 different
Word         Count   Share
it              10   16.7%
was             10   16.7%
the             10   16.7%
```

Try `python wordfreq.py --help` to see the help text `argparse` built from the option descriptions, and `python wordfreq.py missing.txt` to see the error message. Ties, such as the four words with a count of 2, appear in the order the words first occur, because `Counter.most_common` keeps that order for equal counts.

**Extensions.** Run it on a whole novel from Project Gutenberg. Add a `--min-length` option to skip short words. Add an option to write the report to a CSV file. Show a simple bar of `#` characters next to each count.

## 15.2 Project 2: a to-do list that remembers

**Requirements.** An interactive program to manage a list of tasks: add a task, mark one done by its number, clear finished tasks, and list them. The list must survive between runs, so it is saved to a JSON file after every change.

**Design.** A `Task` dataclass holds one task. A `TodoList` class owns the list and the rules (no blank titles, valid task numbers) and knows how to save and load itself. A separate script handles the conversation with the user. Users count from 1, Python from 0, so the class converts at its boundary: the user’s task 1 is `self.tasks[0]`.

```python
# file: todo.py
"""A small to-do list manager that saves tasks to a JSON file."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Task:
    title: str
    done: bool = False


class TodoList:
    def __init__(self, tasks: list[Task] | None = None):
        self.tasks = tasks if tasks is not None else []

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("a task needs a title")
        task = Task(title)
        self.tasks.append(task)
        return task

    def complete(self, number: int) -> Task:
        """Mark task `number` (counting from 1, as shown to users) as done."""
        if not 1 <= number <= len(self.tasks):
            raise IndexError(f"there is no task {number}")
        task = self.tasks[number - 1]
        task.done = True
        return task

    def remove_done(self) -> int:
        """Delete finished tasks and return how many were removed."""
        before = len(self.tasks)
        self.tasks = [task for task in self.tasks if not task.done]
        return before - len(self.tasks)

    def lines(self) -> list[str]:
        if not self.tasks:
            return ["Nothing to do."]
        return [f"{n}. [{'x' if task.done else ' '}] {task.title}"
                for n, task in enumerate(self.tasks, start=1)]

    def save(self, path: Path) -> None:
        data = [asdict(task) for task in self.tasks]
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "TodoList":
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls([Task(**item) for item in data])
```

Two new pieces appear. `asdict` turns a dataclass into a dictionary that `json` can save, and `Task(**item)` does the reverse: `**` unpacks a dictionary into keyword arguments, so `Task(**{"title": "milk", "done": True})` means `Task(title="milk", done=True)`. `@classmethod` makes `load` a method of the class rather than of an instance, so you call `TodoList.load(path)` to build a new list. This is a common pattern for alternative constructors.

**Tests:**

```python
# file: test_todo.py
import pytest

from todo import TodoList


def test_add_and_list():
    todo = TodoList()
    todo.add("buy milk")
    assert todo.lines() == ["1. [ ] buy milk"]


def test_add_rejects_blank_title():
    with pytest.raises(ValueError):
        TodoList().add("   ")


def test_complete_marks_task_done():
    todo = TodoList()
    todo.add("a")
    todo.add("b")
    todo.complete(2)
    assert todo.lines() == ["1. [ ] a", "2. [x] b"]


@pytest.mark.parametrize("number", [0, 3, -1])
def test_complete_rejects_bad_numbers(number):
    todo = TodoList()
    todo.add("a")
    todo.add("b")
    with pytest.raises(IndexError):
        todo.complete(number)


def test_remove_done():
    todo = TodoList()
    for title in ["a", "b", "c"]:
        todo.add(title)
    todo.complete(1)
    todo.complete(3)
    assert todo.remove_done() == 2
    assert todo.lines() == ["1. [ ] b"]


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "tasks.json"
    todo = TodoList()
    todo.add("write report")
    todo.complete(1)
    todo.add("call Sam")
    todo.save(path)
    assert TodoList.load(path).lines() == todo.lines()


def test_load_missing_file_gives_empty_list(tmp_path):
    assert TodoList.load(tmp_path / "none.json").lines() == ["Nothing to do."]
```

The test for task numbers 0, 3 and −1 matters. Without the range check in `complete`, task −1 would silently mark the last task done, because negative indexes are valid in Python. The test pins down the rule.

**The program.** The conversation loop is short, because the class does the work. `str.partition` splits a command into the first word and the rest.

```python
from pathlib import Path

from todo import TodoList

PATH = Path("tasks.json")
HELP = "Commands: add <task>, done <number>, clear, list, quit"

todo = TodoList.load(PATH)
print(HELP)
while True:
    command = input("> ").strip()
    action, _, rest = command.partition(" ")
    try:
        if action == "add":
            print(f"Added: {todo.add(rest).title}")
        elif action == "done":
            print(f"Done: {todo.complete(int(rest)).title}")
        elif action == "clear":
            print(f"Removed {todo.remove_done()} finished tasks")
        elif action == "list":
            print("\n".join(todo.lines()))
        elif action == "quit":
            break
        else:
            print(HELP)
    except (ValueError, IndexError) as error:
        print(f"Sorry: {error}")
    todo.save(PATH)
print("Saved. Goodbye.")
```

A sample run:

```text
Commands: add <task>, done <number>, clear, list, quit
> add milk
Added: milk
> add bread
Added: bread
> list
1. [ ] milk
2. [ ] bread
> done 1
Done: milk
> list
1. [x] milk
2. [ ] bread
> quit
Saved. Goodbye.
```

Run the program again and the list is still there, loaded from `tasks.json`.

**Extensions.** Add due dates (store them as ISO strings such as `"2027-01-15"` and convert with `date.fromisoformat`) and list overdue tasks first. Add a `delete <number>` command. Write the save to a temporary file and rename it, as Section 9.6 suggests, so a crash mid-save cannot lose the list.

## 15.3 Project 3: a word-guessing game

**Requirements.** The computer picks a secret word. The player guesses one letter at a time and sees the word with unguessed letters hidden. The player wins by revealing every letter and loses after six wrong guesses. Invalid guesses (more than one character, digits, blanks) are rejected without penalty, and repeated guesses are not counted twice.

**Design.** All the rules live in a `WordGame` class with no `input` or `print`, so it can be tested completely. Randomness is passed in as a `random.Random` object, so tests can fix the seed. A `play` function runs a list of guesses and returns what the player would see, which makes the whole game testable, and `main` is the interactive version.

```python
# file: wordgame.py
"""Guess the word: find a hidden word one letter at a time."""
import random

WORDS = ["python", "variable", "function", "keyboard", "library", "debugger"]


class WordGame:
    def __init__(self, secret: str, max_misses: int = 6):
        if not secret.isalpha():
            raise ValueError("the secret must contain letters only")
        self.secret = secret.lower()
        self.max_misses = max_misses
        self.guessed: set[str] = set()
        self.misses: list[str] = []

    def masked(self) -> str:
        """Return the word with unguessed letters shown as underscores."""
        return " ".join(ch if ch in self.guessed else "_" for ch in self.secret)

    def guess(self, letter: str) -> str:
        """Record a guess and return 'hit', 'miss' or 'repeat'."""
        letter = letter.strip().lower()
        if len(letter) != 1 or not letter.isalpha():
            raise ValueError("guess a single letter")
        if self.is_over():
            raise RuntimeError("the game is already over")
        if letter in self.guessed or letter in self.misses:
            return "repeat"
        if letter in self.secret:
            self.guessed.add(letter)
            return "hit"
        self.misses.append(letter)
        return "miss"

    def won(self) -> bool:
        return all(ch in self.guessed for ch in self.secret)

    def lost(self) -> bool:
        return len(self.misses) >= self.max_misses

    def is_over(self) -> bool:
        return self.won() or self.lost()


def pick_word(words: list[str], rng: random.Random) -> str:
    return rng.choice(words)


def play(game: WordGame, guesses: list[str]) -> list[str]:
    """Play a sequence of guesses and return what the player would see."""
    lines = [game.masked()]
    for letter in guesses:
        result = game.guess(letter)
        lines.append(f"{letter}: {result:<6} {game.masked()}  misses: {''.join(game.misses)}")
        if game.is_over():
            break
    lines.append(f"You {'won' if game.won() else 'lost'}! The word was {game.secret}.")
    return lines


def main() -> None:
    game = WordGame(pick_word(WORDS, random.Random()))
    print(game.masked())
    while not game.is_over():
        try:
            result = game.guess(input("Letter: "))
        except ValueError as error:
            print(error)
            continue
        print(f"{result}: {game.masked()}  misses: {''.join(game.misses)}")
    print(f"You {'won' if game.won() else 'lost'}! The word was {game.secret}.")


if __name__ == "__main__":
    main()
```

**Tests:**

```python
# file: test_wordgame.py
import random

import pytest

from wordgame import WordGame, pick_word, play


def test_masked_hides_unguessed_letters():
    game = WordGame("level")
    game.guess("e")
    assert game.masked() == "_ e _ e _"


def test_guess_results():
    game = WordGame("cat")
    assert game.guess("a") == "hit"
    assert game.guess("z") == "miss"
    assert game.guess("A") == "repeat"


@pytest.mark.parametrize("bad", ["", "ab", "3", " "])
def test_guess_rejects_invalid_input(bad):
    with pytest.raises(ValueError):
        WordGame("cat").guess(bad)


def test_win_and_loss():
    winner = WordGame("ab")
    winner.guess("a")
    winner.guess("b")
    assert winner.won() and winner.is_over()

    loser = WordGame("ab", max_misses=2)
    loser.guess("x")
    loser.guess("y")
    assert loser.lost() and not loser.won()


def test_no_guesses_after_game_over():
    game = WordGame("a")
    game.guess("a")
    with pytest.raises(RuntimeError):
        game.guess("b")


def test_pick_word_is_repeatable_with_a_seed():
    words = ["one", "two", "three"]
    assert pick_word(words, random.Random(1)) == pick_word(words, random.Random(1))


def test_play_reports_a_win():
    assert play(WordGame("hi"), ["h", "i"])[-1] == "You won! The word was hi."
```

**Run it.** `play` shows a whole game without anyone typing:

```python
from wordgame import WordGame, play

for line in play(WordGame("python"), ["e", "o", "n", "t", "a", "p", "h", "y"]):
    print(line)
for line in play(WordGame("debugger", max_misses=3), ["e", "x", "q", "z"]):
    print(line)
```

Output:

```text
_ _ _ _ _ _
e: miss   _ _ _ _ _ _  misses: e
o: hit    _ _ _ _ o _  misses: e
n: hit    _ _ _ _ o n  misses: e
t: hit    _ _ t _ o n  misses: e
a: miss   _ _ t _ o n  misses: ea
p: hit    p _ t _ o n  misses: ea
h: hit    p _ t h o n  misses: ea
y: hit    p y t h o n  misses: ea
You won! The word was python.
_ _ _ _ _ _ _ _
e: hit    _ e _ _ _ _ e _  misses:
x: miss   _ e _ _ _ _ e _  misses: x
q: miss   _ e _ _ _ _ e _  misses: xq
z: miss   _ e _ _ _ _ e _  misses: xqz
You lost! The word was debugger.
```

To play for real, run `python wordgame.py` and type letters.

**Extensions.** Load the word list from a text file. Add difficulty levels that change the word length and the number of misses allowed. Keep a JSON file of wins and losses across games. Draw a simple picture with text that grows with each miss.

## 15.4 Running every test

With all three projects in one folder, a single command runs all 24 of their tests:

```console
$ python -m pytest -q
```

Output (the timing will differ):

```text
........................                                                 [100%]
24 passed in 0.05s
```

## 15.5 What the projects have in common

Look back at the three designs. They share a shape you can reuse for almost any program you write:

1. **Decompose first.** Each started from a list of steps or rules written in plain words.
2. **Pure core, thin shell.** The logic lives in functions and classes that take values and return values. `input`, `print`, files and randomness stay at the edges, in `main` or the conversation loop.
3. **Validate at the boundary.** Bad user input is caught where it enters, with clear messages, and the core can trust its data.
4. **Test the core.** Because the core is pure, every rule has a quick automated test, including the edge cases.
5. **Small, named pieces.** No function is long, and each name says what it does.

That shape scales. Larger programs add more layers and more modules, and the *Clean Code and Software Design* book shows how to organise them, but the habits are the ones in this chapter.

## Where to go next

You now have the fundamentals: you can design, write, test and debug complete small programs. Good next steps, in roughly this order:

1. **Build things you care about.** A script that renames your photos, a tracker for a hobby, a small game. Projects teach faster than exercises.
2. **Read other people’s code.** Browse the source of well-known projects and of the standard library (Python’s own modules are written in readable Python).
3. **Learn your tools.** Version control with Git, the command line and your editor’s debugger: the *Git, the Command Line and Developer Tools* book.
4. **Study data structures and algorithms**, to make programs fast and to reason about speed: the *Data Structures and Algorithms* book.
5. **Learn to design larger programs** that stay readable as they grow: the *Clean Code and Software Design* book.
6. **Look under the hood** at memory, processors and operating systems: the *How Computers Work, with C* book.

## Exercises

15.1 Extend the word frequency tool with a `--min-length` option, with tests for the new behaviour.

15.2 Add a `delete <number>` command to the to-do list, with tests for valid and invalid numbers.

15.3 Add a `hint()` method to `WordGame` that reveals one hidden letter at the cost of one miss. Write the tests first.

15.4 Design and build a fourth project of your own choosing: a quiz that reads questions from a JSON file, a budget tracker that reads a CSV of transactions, or a unit converter. Write down the requirements and the decomposition before writing any code, keep a pure core with tests, and keep `input` and `print` at the edges.
