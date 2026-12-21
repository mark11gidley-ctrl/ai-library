# Chapter 9: Long-horizon tasks and reliability


The value of an agent grows with the length of task it can complete unsupervised, and so does the chance that something goes wrong along the way. Reliability over long horizons comes less from a better model than from engineering that detects errors early, recovers from them and never repeats a side effect.

## 9.1 The arithmetic of compounding errors

If each step of a task succeeds independently with probability *p*, a task of *n* steps succeeds with probability p to the power n. The table shows why small per-step improvements matter so much for long tasks.

| Per-step success | 10 steps | 50 steps | 100 steps |
| --- | --- | --- | --- |
| 95% | 60% | 8% | 0.6% |
| 99% | 90% | 61% | 37% |
| 99.9% | 99% | 95% | 90% |

Real agents do better than this model predicts, because they notice and correct many errors, and worse in another way, because errors are correlated: one wrong assumption early can invalidate everything after it. The practical lesson is that **error recovery is a capability to design for**, not a side effect of a good model.

## 9.2 Measuring horizon length

METR measures an agent’s *time horizon*: the length of task, measured by how long it takes skilled humans, that an agent completes with 50% probability. Its original study found this horizon doubling about every seven months from 2019 to 2025 ([Kwa et al., 2025](https://arxiv.org/abs/2503.14499)). METR’s November 2026 update, using a newer and harder task suite, estimated that public frontier models reach up to about 27 hours on its verifiable task subset, with horizons doubling roughly every 3.6 months across its combined suites (95% confidence interval 2.1 to 4.9 months) ([METR, 20 November 2026](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)). METR itself flags important caveats: most task durations in the new suite are researcher estimates rather than measured human times, the newer suite covers a narrower range of software work, and 50% reliability is far below what most production uses need. Treat time horizon as a trend indicator, not a promise about your workload.

## 9.3 Harness patterns for long tasks

Anthropic described a harness for agents that build software across many context windows ([Effective harnesses for long-running agents, November 2025](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents)). Its techniques generalise to most long tasks:

- **An initialisation phase** that sets up the environment, a progress log and a machine-readable list of acceptance criteria, all initially marked as failing.
- **One unit of work per session**, leaving the system in a clean, working state at the end.
- **Commit and note after each unit**, so a later session can read the log, revert a bad change and continue.
- **A startup routine** in every session: read the notes and the history, run the setup script, and check that the existing work still passes before adding more.
- **End-to-end verification** as a user would experience the result, not only unit-level checks.

The acceptance-criteria list deserves emphasis. Agents are prone to declaring victory early. A list that only the verifier can mark as passing, against criteria fixed before the work began, is the simplest defence.

## 9.4 Durable execution

A task that runs for hours will meet crashes, deploys, rate limits and network failures. Borrow from distributed systems:

1. **Checkpoint state after every step** to durable storage, so a restart resumes rather than restarts.
2. **Make side effects idempotent.** Give every external action an idempotency key so that a retry after a crash does not send the email or charge the card twice. Many payment and messaging APIs accept such keys directly.
3. **Separate deciding from doing.** Record the decision (“send invoice to Acme”) before executing it, and record completion after. On restart, finish recorded-but-incomplete actions only after checking whether they already happened.
4. **Use compensations for multi-step changes.** If step 4 of 5 fails, run defined undo actions for steps 1 to 3 (the saga pattern) rather than leaving a half-finished state.
5. **Use a workflow engine for production.** Durable execution frameworks such as [Temporal](https://docs.temporal.io/) persist each step and replay history after failures, and several agent frameworks build on them.

The listing shows checkpointing with step keys that double as idempotency keys. After a simulated crash, the resumed run invoices only the remaining customer. *Tested.*

```python
"""Checkpointed, idempotent execution so a long task can resume after a crash (Chapter 9)."""
import json, pathlib, tempfile

class Run:
    """Records each completed step's result; on restart, completed steps are skipped, not repeated."""
    def __init__(self, path: pathlib.Path):
        self.path = path
        self.done: dict[str, object] = json.loads(path.read_text()) if path.exists() else {}

    def step(self, key: str, fn, *args):
        if key in self.done:                       # already done before a crash: reuse the result
            return self.done[key]
        result = fn(*args)
        self.done[key] = result
        tmp = self.path.with_suffix(".tmp")        # write-then-rename so a crash never leaves half a file
        tmp.write_text(json.dumps(self.done))
        tmp.replace(self.path)
        return result

SENT: list[str] = []                               # stands in for an external system

def send_invoice(customer: str) -> str:
    SENT.append(customer)
    return f"invoice-{customer}"

def job(run: Run, customers: list[str], crash_after: int | None = None) -> list[str]:
    out = []
    for i, c in enumerate(customers):
        if crash_after is not None and i == crash_after:
            raise SystemExit("simulated crash")
        out.append(run.step(f"invoice:{c}", send_invoice, c))   # the key doubles as an idempotency key
    return out

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        ckpt = pathlib.Path(d) / "run.json"
        try:
            job(Run(ckpt), ["acme", "globex", "initech"], crash_after=2)
        except SystemExit:
            pass
        result = job(Run(ckpt), ["acme", "globex", "initech"])    # resume from the checkpoint
        print(result, SENT)
        assert SENT == ["acme", "globex", "initech"]              # nobody was invoiced twice
        print("all checks passed")
```

One gap remains in this simple version: a crash *between* the side effect and the checkpoint write would repeat the action on restart. Closing that gap requires the external system to honour the idempotency key, which is why rule 2 matters.

## 9.5 Detecting that an agent is off track

Cheap monitors catch most runaway behaviour before it does damage:

- **Budget monitors**: steps, tokens, money and elapsed time against per-task limits.
- **Loop detectors**: the same tool call with the same arguments, or the same error, repeated.
- **Progress monitors**: no change to the acceptance-criteria list for a set number of steps.
- **Scope monitors**: actions outside the expected set of tools, files or domains for this task.
- **Model-based monitors**: a separate model periodically reads the recent trajectory and judges whether the agent is still pursuing the user’s goal.

When a monitor fires, the safe default is to pause and escalate to a human with a summary of the state, not to kill the run silently and not to let it continue.

## 9.6 Checkpoints with humans

For long tasks, decide in advance where the human comes in: approving the plan, reviewing at milestones, and approving any irreversible action. Batch questions so that the human is interrupted rarely and can answer quickly, and let the agent continue with independent work while it waits. Chapter 11 covers approval design in detail.

## Chapter summary

- Per-step reliability compounds: 99% per step gives only 37% success over 100 steps without recovery.
- METR’s time horizon is the best available trend measure: up to about 27 hours on its newest verifiable tasks by late 2026, doubling every few months, with substantial caveats.
- Long-task harnesses need an initialisation phase, fixed acceptance criteria, one unit of work per session, commits and notes, and a startup check.
- Make execution durable: checkpoints, idempotency keys, separate decision from action, compensations, and monitors that pause and escalate.

## Further reading

- Kwa et al., [Measuring AI Ability to Complete Long Software Tasks](https://arxiv.org/abs/2503.14499).
- METR, [Q4 2026 capability update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/).
- Anthropic, [Effective harnesses for long-running agents](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents).
- Garcia-Molina and Salem, [Sagas](https://doi.org/10.1145/38713.38742), 1987, the origin of the compensation pattern.
