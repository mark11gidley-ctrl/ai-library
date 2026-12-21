# Chapter 15: Working in large and legacy codebases


Most professional programming happens in code someone else wrote, often long ago, often without tests. The skills that matter there are reading before writing, making the code safe to change before changing it, and replacing old parts gradually instead of rewriting everything at once.

## 15.1 Software that is used must change

In 1980 Meir Lehman set out his **laws of software evolution**, drawn from studying large systems over many years ([Lehman, 1980](https://doi.org/10.1109/PROC.1980.11805)). Two matter most here. A program used in the real world must keep changing or become progressively less useful (**continuing change**). And as it changes, its complexity grows unless work is done to reduce it (**increasing complexity**). Legacy code is not a failure; it is what successful software becomes. The question is whether you keep paying down the complexity as you go.

## 15.2 Reading an unfamiliar codebase

Reading comes before changing, and it can be done systematically.

1. **Run it.** Get the project building and its tests passing on your machine first. If you cannot, that is your first finding and your first fix.
2. **Start at the entry points.** The `main` function, the web routes, the command-line commands and the scheduled jobs show what the system does for the outside world.
3. **Read the tests,** where they exist. They are executable examples of intended behaviour.
4. **Follow one real request end to end** with a debugger, setting breakpoints and stepping through, rather than reading files in alphabetical order.
5. **Use version control history.** `git log` on a confusing file and `git blame` on a confusing line usually lead to the commit and the ticket that explain why (the Git book in this series covers these tools).
6. **Write down what you learn** as you go, and turn it into documentation for the next person (Chapter 14).

## 15.3 Find the hotspots

Not all legacy code deserves attention. Code that is complex but never changes is cheap to leave alone. Code that is simple and changes often is fine. The expensive code is complex **and** frequently changed. Adam Tornhill calls these **hotspots** and finds them by combining version-control history with a complexity measure ([Tornhill, 2024](https://pragprog.com/titles/atcrime2/your-code-as-a-crime-scene-second-edition/)).

```python
from collections import Counter

# In practice: git log --format= --name-only --since=12.months | grep '\.py$'
changed_files = """
billing/invoice.py
billing/invoice.py
orders/api.py
billing/invoice.py
reports/monthly.py
orders/api.py
billing/invoice.py
billing/tax.py
""".split()

# In practice: lines of code or a complexity tool such as radon, per file.
complexity = {
    "billing/invoice.py": 48,
    "orders/api.py": 12,
    "reports/monthly.py": 35,
    "billing/tax.py": 9,
}


def hotspots(changes: list[str], complexity: dict[str, int], top: int = 3) -> list[tuple[str, int]]:
    churn = Counter(changes)
    scores = {path: churn[path] * complexity.get(path, 0) for path in churn}
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top]


assert hotspots(changed_files, complexity) == [
    ("billing/invoice.py", 192),
    ("reports/monthly.py", 35),
    ("orders/api.py", 24),
]
```

Spend refactoring and testing effort on the top of that list. It is where the team loses most time, so it is where improvement pays back fastest.

## 15.4 The legacy code change algorithm

Michael Feathers gives a step-by-step method for changing code without tests ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)):

1. Identify the points you need to change.
2. Find where you can test them.
3. Break the dependencies that stop you testing (the safe, mechanical moves of Chapter 8).
4. Write tests that pin down the current behaviour.
5. Make your change and refactor, with those tests protecting you.

Step 4 often uses a **golden master**, also called an approval or snapshot test: run the existing code over many inputs, save its outputs, and assert that the new code produces the same outputs. You do not need to know whether the current behaviour is right, only that you have not changed it by accident.

```python
import json
from pathlib import Path
import tempfile


def legacy_shipping_label(order: dict) -> str:
    """Old code nobody fully understands; we must not change its output."""
    name = order["name"].upper()
    if order.get("express"):
        name = "** " + name + " **"
    lines = [name] + [l.strip() for l in order["address"].split(",")]
    if order["country"] != "GB":
        lines.append(order["country"])
    return "\n".join(lines)


SAMPLE_ORDERS = [
    {"name": "Ada Lovelace", "address": "12 St James's Sq, London", "country": "GB"},
    {"name": "Grace Hopper", "address": "1 Navy Way, Arlington", "country": "US", "express": True},
    {"name": "Linus", "address": "Kalevankatu 1,Helsinki", "country": "FI"},
]


def check_against_golden_master(render, orders, path: Path) -> None:
    actual = [render(order) for order in orders]
    if not path.exists():                       # first run records the master
        path.write_text(json.dumps(actual, indent=2))
    expected = json.loads(path.read_text())
    mismatches = [i for i, (a, e) in enumerate(zip(actual, expected)) if a != e]
    assert not mismatches and len(actual) == len(expected), f"changed outputs: {mismatches}"


def refactored_shipping_label(order: dict) -> str:
    name = order["name"].upper()
    header = f"** {name} **" if order.get("express") else name
    address_lines = [part.strip() for part in order["address"].split(",")]
    country = [] if order["country"] == "GB" else [order["country"]]
    return "\n".join([header, *address_lines, *country])


with tempfile.TemporaryDirectory() as tmp:
    master = Path(tmp) / "labels.golden.json"
    check_against_golden_master(legacy_shipping_label, SAMPLE_ORDERS, master)      # record
    check_against_golden_master(refactored_shipping_label, SAMPLE_ORDERS, master)  # verify
```

In real projects, record outputs from a large sample of production-like inputs, and keep the golden file in version control so that any intended change in output is visible in review.

## 15.5 Replace gradually: strangler fig and branch by abstraction

Rewriting a large system from scratch is tempting and usually a mistake. The old system encodes years of bug fixes and edge cases nobody remembers, and while the rewrite catches up, the business keeps asking for features in the old one. Joel Spolsky's 2000 essay on Netscape's rewrite is the best-known warning ([Spolsky, 2000](https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/)).

Two techniques let you replace a system piece by piece while it keeps running.

**Strangler fig.** Named by Martin Fowler after vines that grow around a tree until they replace it ([Fowler, 2004](https://martinfowler.com/bliki/StranglerFigApplication.html)). Put a routing layer in front of the old system. Build new functionality, or rebuild one old feature at a time, in the new system, and route those requests there. The old system shrinks until it can be switched off.

**Branch by abstraction.** For a component deep inside the code, introduce an interface in front of the old implementation, move all callers onto the interface, build the new implementation behind it, switch over (often with a flag), and finally delete the old one ([Hammant, 2007](https://paulhammant.com/blog/branch_by_abstraction.html)). Every step is small and merged to the main branch, so there is no long-lived branch to merge at the end.

```python
from typing import Protocol


class TaxCalculator(Protocol):
    def tax(self, net_cents: int, country: str) -> int: ...


class LegacyTax:                                   # step 1: old code behind the interface
    RATES = {"GB": 20, "DE": 19}

    def tax(self, net_cents: int, country: str) -> int:
        return net_cents * self.RATES[country] // 100


class NewTax:                                      # step 3: new implementation
    RATES = {"GB": 20, "DE": 19, "FR": 20}

    def tax(self, net_cents: int, country: str) -> int:
        return (net_cents * self.RATES[country] + 50) // 100    # rounds half up


class ComparingTax:
    """Step 4: run both, serve the old result, record any disagreement."""

    def __init__(self, old: TaxCalculator, new: TaxCalculator):
        self.old, self.new, self.mismatches = old, new, []

    def tax(self, net_cents: int, country: str) -> int:
        expected = self.old.tax(net_cents, country)
        try:
            candidate = self.new.tax(net_cents, country)
            if candidate != expected:
                self.mismatches.append((net_cents, country, expected, candidate))
        except Exception as err:                   # the new code must never break production
            self.mismatches.append((net_cents, country, expected, repr(err)))
        return expected


def tax_calculator(flags: dict) -> TaxCalculator:  # step 2: callers depend on this factory
    mode = flags.get("tax_engine", "legacy")
    if mode == "new":
        return NewTax()
    if mode == "compare":
        return ComparingTax(LegacyTax(), NewTax())
    return LegacyTax()


calc = tax_calculator({"tax_engine": "compare"})
assert [calc.tax(1000, "GB"), calc.tax(999, "GB")] == [200, 199]
assert calc.mismatches == [(999, "GB", 199, 200)]   # a rounding difference found safely
assert tax_calculator({"tax_engine": "new"}).tax(1000, "FR") == 200
```

The comparing mode is a **parallel run**: the new code sees real traffic, but users still get the old answers until the mismatches are understood. GitHub's open-source *Scientist* library popularised this approach for risky rewrites ([GitHub, Scientist](https://github.com/github/scientist)). Here it found that the new engine rounds half up where the old one truncated. Whether that is a bug fix or a regression is a business decision, and now it can be made deliberately.

## 15.6 Changes across a large codebase

At scale, some changes touch thousands of files: renaming a widely used function, upgrading a library, removing a deprecated API. Google keeps most of its code in a single repository and has written about the tools and habits that make such **large-scale changes** possible ([Potvin and Levenberg, 2016](https://doi.org/10.1145/2854146); [Winters, Manshreck and Wright, 2020](https://abseil.io/resources/swe-book)). The ideas apply at any size.

- **Find every use mechanically.** Text search misses dynamic uses and finds false matches. Parsing the code is more reliable. Python's `ast` module can find calls precisely.
- **Change mechanically.** Automated rewriting tools, often called **codemods**, apply the same edit everywhere; for Python, LibCST preserves formatting and comments while rewriting ([LibCST](https://libcst.readthedocs.io/)).
- **Split the change** into independently reviewable and revertible pieces, usually by directory or owning team.
- **Make old and new coexist** during the migration, as with deprecation in Chapter 12, so the change never needs to land all at once.

```python
import ast

SOURCE = '''
from reports import legacy_export, export

def nightly():
    legacy_export("sales", fmt="csv")

def adhoc(kind):
    data = export(kind)
    text = "legacy_export is deprecated"      # a string, not a call
    return legacy_export(kind)
'''


def find_calls(source: str, function_name: str) -> list[tuple[int, str]]:
    """Return (line, enclosing function) for each call to function_name."""
    found = []
    for func in ast.walk(ast.parse(source)):
        if isinstance(func, ast.FunctionDef):
            for node in ast.walk(func):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == function_name):
                    found.append((node.lineno, func.name))
    return sorted(found)


assert find_calls(SOURCE, "legacy_export") == [(5, "nightly"), (10, "adhoc")]
```

A plain text search for `legacy_export` would also have matched the import line and the string; the parser finds exactly the two calls that need migrating.

## 15.7 Ownership and knowledge

Large codebases fail socially before they fail technically. Make ownership explicit: a `CODEOWNERS` file maps directories to the teams who review changes there ([GitHub Docs, about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)). Watch for areas only one person understands, and spread that knowledge deliberately through review (Chapter 13), pairing and written explanation (Chapter 14). And keep paying down complexity in the hotspots every sprint, a little at a time, as Lehman's second law says you must.

## 15.8 Exercises

1. Run the hotspot analysis on a real repository you have access to, using `git log` for churn and line counts or `radon cc` for complexity. Are the top three files the ones your team complains about?
2. Write a golden-master test for an untested function in a codebase you know. Use at least 50 inputs, including edge cases. Then refactor the function with the test protecting you.
3. Extend `find_calls` to also find calls written as `reports.legacy_export(...)` after `import reports`. Then sketch how a codemod would rewrite each call to the new API.
4. Plan a strangler-fig migration for a system you know: what is the routing layer, which feature moves first and why, and how will you know when the old system can be switched off?
