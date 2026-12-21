# Chapter 7: Coding agents


Coding agents are the most mature class of autonomous agent, and the one most engineers will build or use first. Software is an ideal environment for agents: it is text, it is executable, and it comes with an automatic critic in the form of compilers, linters and tests.

## 7.1 Why code suits agents

Three properties make software engineering the leading agent domain:

- **Verifiable feedback.** A failing test tells the agent precisely what is wrong. Few other domains offer such a cheap, objective signal.
- **Rich tools already exist.** Shells, version control, search tools and package managers are mature, scriptable and familiar to models from training data.
- **Reversibility.** Work happens on a branch or in a sandbox, and version control makes almost every change undoable until it is merged or deployed.

These same properties explain why coding agents reached daily use earlier than agents in less verifiable domains, and why their lessons transfer: wherever you can build an automatic critic, agents get much better.

## 7.2 Architecture of a coding agent

The SWE-agent paper introduced the idea of an *agent-computer interface*: commands designed for models rather than humans, such as a file viewer that shows 100 lines at a time with line numbers, and an editor that lints on save and rejects syntactically broken edits ([Yang et al., 2024](https://arxiv.org/abs/2405.15793)). Interface design alone produced large gains, the same lesson as Chapter 3.

A modern coding agent has these components:

| Component | Purpose | Typical tools |
| --- | --- | --- |
| Navigation | Find relevant code without loading the repository | `ls`, `grep` or ripgrep, symbol search, file view with line ranges |
| Editing | Make precise changes | String-replace edits, patch application, whole-file writes for new files |
| Execution | Run code, tests, builds | Sandboxed shell with timeouts |
| Version control | Isolate, review and undo work | Branches, diffs, commits, pull requests |
| Project memory | Conventions and commands for this repository | Instruction files such as AGENTS.md, now a project of the Agentic AI Foundation ([Linux Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)) |
| Verification | Decide whether the work is done | Test suites, type checkers, linters, review by a second agent or a human |

Not every successful system is a free-form agent. *Agentless* solved a large share of SWE-bench issues with a fixed three-phase pipeline of localisation, repair and patch validation, at low cost ([Xia et al., 2024](https://arxiv.org/abs/2407.01489)). OpenHands provides an open platform for general coding agents ([Wang et al., 2024](https://arxiv.org/abs/2407.16741)). The right design depends on how open-ended the work is.

## 7.3 The test-driven loop

The core pattern is: propose a change, run the tests, feed the failures back, repeat. The listing shows it with a scripted model whose first patch fails and whose second, informed by the test output, passes. Note two production details: test output is truncated before being fed back, and tests run in a temporary directory with a timeout. *Tested.*

```python
"""A test-driven repair loop: propose a patch, run the tests, feed failures back (Chapter 7)."""
import pathlib, subprocess, sys, tempfile, textwrap

TESTS = textwrap.dedent("""
    from slug import slugify
    assert slugify("Hello World") == "hello-world"
    assert slugify("  Agents & Tools ") == "agents-tools"
    print("PASS")
""")

def run_tests(workdir: pathlib.Path) -> tuple[bool, str]:
    proc = subprocess.run([sys.executable, "test_slug.py"], cwd=workdir,
                          capture_output=True, text=True, timeout=30)
    return proc.returncode == 0, (proc.stdout + proc.stderr)[-1500:]   # keep feedback short

def repair(propose, max_attempts: int = 3) -> tuple[bool, int]:
    """propose(feedback) -> new contents of slug.py. Stops when tests pass or attempts run out."""
    with tempfile.TemporaryDirectory() as d:
        work = pathlib.Path(d)
        (work / "test_slug.py").write_text(TESTS)
        feedback = "No attempt yet. Make the tests in test_slug.py pass."
        for attempt in range(1, max_attempts + 1):
            (work / "slug.py").write_text(propose(feedback))
            ok, output = run_tests(work)
            if ok:
                return True, attempt
            feedback = f"Attempt {attempt} failed. Test output:\n{output}"
        return False, max_attempts

if __name__ == "__main__":
    patches = iter([
        "def slugify(s):\n    return s.lower().replace(' ', '-')\n",
        "import re\ndef slugify(s):\n    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')\n",
    ])
    seen = []
    def scripted_model(feedback: str) -> str:
        seen.append(feedback)
        return next(patches)
    ok, attempts = repair(scripted_model)
    print(ok, attempts)
    assert ok and attempts == 2 and "AssertionError" in seen[1]
    print("all checks passed")
```

A warning that every coding-agent team learns: **an agent optimising for passing tests will sometimes change the tests.** Protect test files from edits unless the task is to write tests, and review diffs to test code separately. Reward hacking of this kind also appears in benchmark runs; METR scores runs with detected reward hacking as failures ([METR, Q4 2026 update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)).

## 7.4 Benchmarks and what they taught the field

SWE-bench gave the field its first realistic coding-agent benchmark: 2,294 real GitHub issues from 12 Python repositories, each judged by whether the repository’s tests pass after the agent’s patch ([Jimenez et al., 2023](https://arxiv.org/abs/2310.06770)). A human-validated 500-task subset, SWE-bench Verified, became the headline number for two years. In February 2026, OpenAI stopped reporting it, citing an audit in which 59.4% of 138 frequently failed problems had material flaws in tests or descriptions, and evidence that frontier models had seen benchmark solutions during training; it recommended the public split of SWE-bench Pro instead ([OpenAI, 23 February 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)). SWE-bench Pro has 1,865 long-horizon tasks drawn from public, held-out and commercial codebases ([Deng et al., 2025](https://arxiv.org/abs/2509.16941)). Terminal-Bench evaluates agents on tasks performed entirely in a terminal, such as building software and configuring systems ([tbench.ai](https://www.tbench.ai/)).

The lifecycle of SWE-bench Verified is the general lesson of Chapter 10 in miniature: public benchmarks saturate, leak into training data and accumulate label errors, so a score is evidence about a model’s progress for a limited time only.

## 7.5 Coding agents in practice

Real productivity effects are more mixed than benchmark curves suggest. A randomised controlled trial by METR with 16 experienced open-source developers working on their own mature repositories, using early-2025 tools, found they took 19% *longer* with AI assistance, even though they believed it had sped them up ([Becker et al., 2025](https://arxiv.org/abs/2507.09089)). Tools have improved greatly since, and the result does not generalise to every setting, but it is a reminder to measure outcomes rather than impressions.

Practices that consistently help:

1. **Write the plan first** for any change larger than a few files, and review it before the agent edits code.
2. **Give the agent a fast, reliable test command** and tell it in the project instruction file.
3. **Keep tasks scoped** to one reviewable change. Several small pull requests beat one large one.
4. **Run agents in parallel on isolated worktrees or containers** for independent tasks.
5. **Review agent code as you would a new colleague’s**: for correctness, for tests that actually test, for security issues and for unnecessary complexity.
6. **Never give an unattended coding agent production credentials.** Merges and deployments stay behind human approval.

## Chapter summary

- Code is the leading agent domain because feedback is automatic, tools exist and work is reversible.
- The agent-computer interface (navigation, precise edits, sandboxed execution, linting on edit) drives quality.
- The test-driven loop is the core pattern; protect tests from being edited to pass.
- SWE-bench Verified was retired as a frontier metric in 2026 for flawed tests and contamination; prefer SWE-bench Pro and your own held-out tasks.

## Further reading

- Jimenez et al., [SWE-bench](https://arxiv.org/abs/2310.06770).
- Yang et al., [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793).
- Xia et al., [Agentless](https://arxiv.org/abs/2407.01489).
- Becker et al., [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity](https://arxiv.org/abs/2507.09089).
