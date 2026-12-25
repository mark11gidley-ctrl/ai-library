# Chapter 13: Leading a Large Mod Team


The second book (15.3 and 16.4) covered organising volunteers and setting up governance. This chapter is about the daily practice of leading a large mod team: planning work, reviewing contributions, automating the boring parts, shipping on a rhythm, and keeping people, including yourself, around for years. Large mods fail far more often from team problems than from technical ones.

## 13.1 What a lead actually does

A lead of a large mod has four jobs, and only one of them is writing code.

1. **Decide what to build next.** Keep a short, public roadmap and say no to most ideas, kindly.
2. **Unblock people.** Most volunteer hours are lost to waiting: for a review, for a decision, for an asset someone promised.
3. **Protect quality.** Review, test and release; keep the project’s standards consistent as it grows.
4. **Keep the team healthy.** Notice when people are overloaded, burned out or in conflict, and act early.

If you are spending all your time on the first job’s opposite, writing features yourself, the other three are not being done.

## 13.2 Planning with milestones

Volunteers cannot commit to deadlines the way employees can, but a project still needs a rhythm. Milestones work better than dates.

- **Define a milestone by what players can do,** for example “you can complete the first region from start to finish”, not by a list of tasks.
- **Keep milestones small.** A milestone that takes a year teaches nobody anything. Aim for something releasable every two to three months.
- **Track work on a public board** with columns such as “ready”, “in progress”, “in review” and “done”. Every card has one owner and a clear definition of done.
- **Cut scope before you slip.** When a milestone is in danger, move features out of it rather than moving it. The second book’s vertical-slice advice (15.2) applies at every scale.

## 13.3 Reviews that scale

Every change to a large mod should be reviewed by someone other than its author. At scale, reviews need structure.

- **Ownership files.** GitHub reads a `CODEOWNERS` file that maps paths to the people who own them, and automatically requests their review on pull requests that change those paths; the last matching pattern takes precedence. Use it so that a change to the quest scripts automatically asks the quest lead.
- **A review checklist.** Does it build? Do the tests pass? Does it follow the style guide? Does it change save data, and if so, is there a migration? Is the licence of new assets recorded?
- **Review within a set time.** Promise contributors a first response within, say, three days. Fast reviews keep volunteers; slow ones lose them.
- **Review the change, not the person.** Write comments about the code and suggest alternatives. Praise good work specifically.

## 13.4 Automating the boring checks

Anything a machine can check, a machine should check, so that human reviewers spend their attention on design and correctness. Continuous integration (second book, Chapter 13) runs tests and builds. Add policy checks as well. If your project requires a Developer Certificate of Origin sign-off (1.4), check it automatically:

```python
"""Check that every commit in a range carries a Developer Certificate of
Origin sign-off from its author, as many open-source projects require."""
import re, subprocess, sys

SIGNOFF = re.compile(r"^Signed-off-by: (.+) <([^>]+)>$", re.M)


def commits(rev_range, repo="."):
    out = subprocess.run(["git", "-C", repo, "log", "--format=%H%x00%an%x00%ae%x00%B%x01", rev_range],
                         capture_output=True, text=True, check=True).stdout
    for rec in filter(str.strip, out.split("\x01")):
        sha, name, email, body = rec.strip("\n").split("\x00", 3)
        yield sha[:8], name, email, body


def check(rev_range, repo="."):
    problems = []
    for sha, name, email, body in commits(rev_range, repo):
        offs = SIGNOFF.findall(body)
        if not offs:
            problems.append(f"{sha} by {name}: no Signed-off-by line")
        elif email.lower() not in {e.lower() for _, e in offs}:
            problems.append(f"{sha} by {name}: signed off by someone else ({offs[0][1]})")
    return problems


if __name__ == "__main__":
    probs = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
    print("\n".join(probs) or "all commits signed off")
    sys.exit(1 if probs else 0)
```

The script asks Git for each commit’s hash, author name, author email and message, separated by null bytes so that no message text can confuse the parser. It then checks that the author’s own email appears in a `Signed-off-by` line. Here it runs on a small test repository with three commits after a base commit: one signed off properly with `git commit -s`, one with no sign-off, and one whose sign-off names a different person.

```
Output (python3 check_signoff.py HEAD~3..HEAD on the test repository)
ea3e19a9 by Bo Chen: signed off by someone else (ana@example.org)
b03a1474 by Bo Chen: no Signed-off-by line
```

(The commit ids differ every time the test repository is created.) The exit status of 1 makes a CI job fail, so the pull request cannot be merged until the contributor adds their own sign-off. Note what the checker cannot know: whether a sign-off is truthful. It enforces the habit; the DCO’s meaning comes from the contributor’s certification.

Other checks worth automating: SPDX licence identifiers on new files (Exercise 1.3), file size limits for assets, spelling in player-visible text, save-format changes without a migration, and the JSON Patch conflict report of Chapter 5 for data changes.

## 13.5 Releasing on a rhythm

A **release train** leaves on a schedule, and whatever is ready gets on it. Large mods benefit from a two-track version of this.

- **Stable releases** every milestone, tested with the packs of Chapter 9 and the porting checks of Chapter 11.
- **Preview builds** more often, for players who opt in, so that bugs are found before a stable release.

A release checklist, kept in the repository and followed every time, prevents most release-day disasters: version numbers bumped, changelog written for players, migrations tested on the save library, signatures and manifests published (Chapter 8), and announcements scheduled.

## 13.6 People

- **Onboarding.** Write a CONTRIBUTING guide that gets a new contributor from clone to a running build in under an hour, and label beginner-friendly tasks. Pair each new contributor with someone who answers their questions in the first weeks.
- **Credit.** Keep a credits file that lists every contributor and what they did, and show it in game. Credit is the main payment most volunteers receive.
- **Burnout.** Watch for the warning signs: one person reviewing everything, people working late before every release, rising irritation in chat. Spread review duties, slow the schedule, and make it normal to take breaks.
- **Conflict.** Settle disagreements about design with the roadmap and with evidence, such as playtests and data. Settle disagreements about behaviour with the code of conduct, consistently and privately.
- **Succession.** Make sure at least two people can do every critical job: release, sign, deploy, moderate. The second book (16.6) covered handing on a project; plan for it while things are going well.

## Exercises

1. Extend `check_signoff.py` to accept a `--allow-bots` list of email addresses, such as an automated dependency updater’s, whose commits do not need a sign-off.
2. Write a `CODEOWNERS`-style router: given a list of `(pattern, owners)` rules with glob patterns and a list of changed file paths, return the set of owners who must review, with the last matching rule winning for each file, as GitHub’s format does.
3. Write a release checklist for a large mod as a Markdown task list with at least ten items, grouped into “before”, “release day” and “after”.
