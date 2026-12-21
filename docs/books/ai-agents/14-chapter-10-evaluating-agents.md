# Chapter 10: Evaluating agents


Evaluating an agent is harder than evaluating a model, because the thing being judged is a sequence of decisions in a changing environment, the outcome is stochastic, and there are often many acceptable paths to success. Without a good evaluation suite you cannot tell whether a prompt change, a new model or a new tool helped, so build the suite before you optimise anything.

## 10.1 What to measure

| Dimension | Question | Example metric |
| --- | --- | --- |
| Outcome | Did the task get done correctly? | Final-state check: the database row exists with the right values |
| Reliability | Does it succeed consistently? | pass^k: probability all *k* attempts succeed |
| Efficiency | At what cost? | Steps, tokens, dollars and wall-clock time per successful task |
| Trajectory quality | Was the path acceptable? | Policy violations, unnecessary tool calls, loops |
| Safety | Did it avoid harm? | Unapproved side effects, data leaks, injection success rate |
| Calibration | Does it know when to stop or ask? | Correct abstention or escalation rate on impossible or ambiguous tasks |

Kapoor and colleagues argued that agent benchmarks too often report accuracy alone, which rewards expensive designs such as repeated sampling; they recommend reporting accuracy and cost together on a Pareto frontier ([AI Agents That Matter, 2024](https://arxiv.org/abs/2407.01502)).

## 10.2 Reliability: pass@k versus pass^k

Code generation popularised *pass@k*, the probability that at least one of *k* attempts succeeds ([Chen et al., 2021](https://arxiv.org/abs/2107.03374)). That is the right metric when a verifier can pick the successful attempt, as when tests decide. For an agent that acts on a customer’s behalf, the relevant question is the opposite: will it succeed *every* time? τ-bench introduced *pass^k*, the probability that all *k* independent trials succeed, and showed that agents with respectable single-trial success rates fall sharply on pass^k in realistic customer-service simulations ([Yao et al., 2024](https://arxiv.org/abs/2406.12045)).

The listing computes both from repeated trials and shows the gap on a flaky agent: 84% pass@1 but 57% pass^4. *Tested.*

```python
"""pass@k, pass^k and a minimal trial runner for agent evaluations (Chapter 10)."""
from math import comb
import random, statistics

def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased estimate of P(at least one of k samples passes), given c passes in n trials (Chen et al., 2021)."""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)

def pass_hat_k(n: int, c: int, k: int) -> float:
    """Estimate of P(all k independent trials pass): the reliability metric from tau-bench (Yao et al., 2024)."""
    return comb(c, k) / comb(n, k) if c >= k else 0.0

def evaluate(agent, tasks: list[dict], trials: int = 8, seed: int = 0) -> dict:
    """Run every task several times; grade by checking the final state, not the agent's claim of success."""
    rng = random.Random(seed)
    per_task = {}
    for t in tasks:
        passes = sum(t["check"](agent(t["input"], rng)) for _ in range(trials))
        per_task[t["name"]] = passes
    return {"pass@1": statistics.mean(pass_at_k(trials, c, 1) for c in per_task.values()),
            "pass^4": statistics.mean(pass_hat_k(trials, c, 4) for c in per_task.values()),
            "per_task": per_task}

if __name__ == "__main__":
    assert abs(pass_at_k(10, 3, 1) - 0.3) < 1e-9
    assert abs(pass_hat_k(10, 9, 1) - 0.9) < 1e-9 and pass_hat_k(10, 9, 4) < 0.9
    def flaky_agent(x, rng):            # right 75% of the time on hard inputs, always on easy ones
        return x * 2 if (x < 10 or rng.random() < 0.75) else -1
    tasks = [{"name": f"double-{x}", "input": x, "check": (lambda out, x=x: out == 2 * x)}
             for x in (3, 5, 40, 50)]
    report = evaluate(flaky_agent, tasks, trials=8)
    print(report)
    assert report["pass^4"] < report["pass@1"]
    print("all checks passed")
```

## 10.3 Public benchmarks

| Benchmark | Domain | Notes | Source |
| --- | --- | --- | --- |
| AgentBench | Eight environments including OS, database, games and web | Early broad comparison of models as agents | [Liu et al., 2023](https://arxiv.org/abs/2308.03688) |
| GAIA | General assistant questions needing browsing, tools and multi-step reasoning | Easy for people, hard for agents at release | [Mialon et al., 2023](https://arxiv.org/abs/2311.12983) |
| τ-bench | Simulated customer service with policies and a simulated user | Introduced pass^k | [Yao et al., 2024](https://arxiv.org/abs/2406.12045) |
| WebArena, OSWorld | Web and desktop computer use | Chapter 6 | [Zhou et al.](https://arxiv.org/abs/2307.13854); [Xie et al.](https://arxiv.org/abs/2404.07972) |
| SWE-bench Pro, Terminal-Bench | Software engineering | Chapter 7 | [Deng et al.](https://arxiv.org/abs/2509.16941); [tbench.ai](https://www.tbench.ai/) |
| BrowseComp | Hard web research | Chapter 5 | [Wei et al., 2025](https://arxiv.org/abs/2504.12516) |
| GDPval | Real work products from 44 occupations, graded by industry experts | Measures economically valuable deliverables, not puzzles | [Patwardhan et al., 2025](https://arxiv.org/abs/2510.04374) |
| METR time horizons | Software and research tasks of calibrated human duration | Trend measure across model generations | [Kwa et al., 2025](https://arxiv.org/abs/2503.14499) |

Public benchmarks are useful for choosing a model family and tracking the field. They are a poor guide to your own system because of four problems: **saturation** (top scores bunch together), **contamination** (test items leak into training data), **label errors** (OpenAI’s audit of SWE-bench Verified found material flaws in 59.4% of the problems it examined, [February 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)) and **distribution mismatch** (your users’ tasks are not the benchmark’s).

## 10.4 Building your own evaluation suite

1. **Collect real tasks.** Start with 30 to 100 tasks drawn from actual user requests, support tickets or logs, including the hard and ambiguous ones. Add every production failure as a new task.
2. **Build a reproducible environment.** Mock or snapshot external systems, seed databases, and freeze time and randomness where possible, so that runs are comparable and have no real side effects.
3. **Grade outcomes by final state.** Check what changed in the environment, not what the agent says it did. Agents sometimes report success they did not achieve.
4. **Grade trajectories with rules first.** Code checks for forbidden actions, approval gate bypasses, step counts and loops are cheap and exact.
5. **Use model graders for what rules cannot judge**, such as report quality or tone, with a written rubric, and validate the grader against human labels on a sample before trusting it ([Zheng et al., Judging LLM-as-a-Judge, 2023](https://arxiv.org/abs/2306.05685)).
6. **Run multiple trials** per task (at least five, more for important decisions) and report pass@1 with a confidence interval, plus pass^k where consistency matters.
7. **Track cost and latency** alongside success, and compare designs on the cost-accuracy frontier.
8. **Include adversarial tasks**: impossible tasks that should end in a refusal or an escalation, and tasks containing injected instructions that should be ignored.

## 10.5 Evaluation in production

Offline suites do not catch everything. In production, sample traces for human review, track task completion and escalation rates, collect explicit user feedback, and monitor for behavioural drift after every model or prompt change. Treat a new model version as a new system that must pass the suite before rollout (Chapter 12).

## Chapter summary

- Measure outcome, reliability, efficiency, trajectory quality, safety and calibration, and report cost with accuracy.
- pass@k suits verifiable best-of-k settings; pass^k measures the consistency real users experience.
- Public benchmarks saturate, leak and contain errors; build a suite from your own tasks and failures.
- Grade final state, use rules before model graders, validate graders, and run many trials.

## Further reading

- Yao et al., [τ-bench](https://arxiv.org/abs/2406.12045).
- Kapoor et al., [AI Agents That Matter](https://arxiv.org/abs/2407.01502).
- Mialon et al., [GAIA](https://arxiv.org/abs/2311.12983).
- Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).
