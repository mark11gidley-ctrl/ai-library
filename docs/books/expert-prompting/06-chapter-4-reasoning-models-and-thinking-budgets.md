# Chapter 4: Reasoning models and thinking budgets


Reasoning models are trained to produce an extended chain of thought before their answer, and they expose a control for how much of it to produce. This changes the prompt engineer's job in three ways. Some old techniques become redundant. A new lever appears, the thinking budget or effort level, which trades cost and latency for accuracy. And a new risk appears: the reasoning is visible and persuasive, but it is not always an honest account of how the answer was reached.

## 4.1 What the control actually does

Vendors expose reasoning in different ways, and the details change quickly. As of December 2026, Anthropic's documentation recommends *adaptive thinking*, in which you choose an effort level and the model decides per request whether and how much to think; the older fixed `budget_tokens` setting is deprecated and rejected by the newest models. The same documentation notes that a budget is a target rather than a hard cap (only the maximum output length is hard), that a minimum budget is 1,024 tokens where budgets apply, and that changing the thinking setting between requests causes prompt-cache misses ([Anthropic: extended thinking](https://platform.claude.com/docs/en/build-with-claude/extended-thinking)). Other vendors use similar effort settings.

Three consequences hold across vendors:

- **Effort is a per-request decision.** It can be set by your code based on the request type, and it should be (Section 4.4).
- **Thinking tokens cost money and time.** They are billed as output and they delay the first visible token. A request that thinks for 10,000 tokens is far slower than one that does not.
- **Changing effort mid-conversation has hidden costs.** Keep one setting per conversation where caching matters.

## 4.2 Prompting a model that already reasons

Habits from non-reasoning models need revisiting.

- **Drop the incantations.** "Think step by step" was a way to make a model reason before answering (Section 1.4). A reasoning model already does; the phrase adds little and can push the model to write visible reasoning into its answer, which you then have to strip.
- **State the goal and the checks, not the procedure.** A reasoning model plans its own steps. Detailed step-by-step scripts can make it follow your procedure even when a better route exists. Give it the objective, the constraints, what a correct answer must satisfy, and how to verify it ("before answering, check the total against the line items"). Prescribe a procedure only where the procedure is itself a requirement, such as a regulated calculation.
- **Put the effort where the uncertainty is.** Tell the model what is hard about the task ("the dates in these contracts are often ambiguous between day-first and month-first; resolve each from context") rather than asking it to be careful in general.
- **Keep the answer format separate.** Ask for the final answer in a defined format or schema. Do not ask for the reasoning to be repeated in the answer unless a person needs to read it.

## 4.3 When reasoning helps, and when it hurts

The evidence on chain of thought is more nuanced than the early results suggested.

- **It helps most on math and logic.** [Sprague et al. (2024)](https://arxiv.org/abs/2409.12183) analysed over 100 papers and evaluated 14 models on 20 datasets. Chain of thought gave large gains mainly on math and symbolic reasoning, much smaller gains elsewhere, and on symbolic tasks it still underperformed handing the problem to a symbolic solver.
- **It can hurt.** [Liu et al. (2024)](https://arxiv.org/abs/2410.21333) drew on tasks where deliberation is known to make *humans* worse. On three of six such tasks, chain of thought markedly reduced model accuracy, with OpenAI's o1-preview trailing GPT-4o by up to 36.3 points; results on the others were mixed.
- **More test-time compute can substitute for a bigger model, sometimes.** [Snell et al. (2024)](https://arxiv.org/abs/2408.03314) found that the best way to spend test-time compute depends on problem difficulty, that a difficulty-adaptive strategy was more than four times as efficient as a best-of-N baseline, and that on problems where a small model had some success, extra test-time compute let it beat a model 14 times larger in a FLOPs-matched comparison.

The practical rule: **measure accuracy against effort on your own task**, by request type. Expect large gains on calculation, planning, code and multi-constraint problems; small or no gains on lookups, classification and style; and occasional losses on tasks that depend on fast pattern recognition or that are easy to overthink.

## 4.4 Allocating effort

Once you have measured accuracy at each effort level by request type, choosing effort is a resource-allocation problem. The listing uses illustrative measurements for three request types and compares uniform settings with a simple greedy allocator that buys the upgrade with the best accuracy gain per extra token until a budget is spent.

```python
# Choosing a reasoning effort per request type to maximise accuracy within a
# cost budget. Accuracy at each effort level was measured offline on a test set
# (illustrative numbers); cost is average output tokens per request.
EFFORT = ["none", "low", "medium", "high"]
COST = {"none": 300, "low": 1_200, "medium": 4_000, "high": 12_000}
classes = {  # share of traffic, accuracy at each effort level
    "lookup":     (0.50, {"none": 0.96, "low": 0.97, "medium": 0.97, "high": 0.96}),
    "policy":     (0.35, {"none": 0.82, "low": 0.90, "medium": 0.93, "high": 0.94}),
    "multi-step": (0.15, {"none": 0.41, "low": 0.62, "medium": 0.78, "high": 0.86}),
}

def evaluate(policy):
    acc = sum(share * a[policy[c]] for c, (share, a) in classes.items())
    cost = sum(share * COST[policy[c]] for c, (share, a) in classes.items())
    return acc, cost

def allocate(budget):
    """Greedy: start everyone at 'none'; repeatedly buy the upgrade with the best
    accuracy gain per extra token until the budget is spent."""
    policy = {c: "none" for c in classes}
    while True:
        best = None
        for c, (share, a) in classes.items():
            i = EFFORT.index(policy[c])
            if i + 1 == len(EFFORT):
                continue
            nxt = EFFORT[i + 1]
            gain = share * (a[nxt] - a[policy[c]])
            extra = share * (COST[nxt] - COST[policy[c]])
            if gain > 0 and evaluate(policy)[1] + extra <= budget:
                if best is None or gain / extra > best[0]:
                    best = (gain / extra, c, nxt)
        if best is None:
            return policy
        policy[best[1]] = best[2]

for name, pol in {
    "uniform medium": {c: "medium" for c in classes},
    "uniform high": {c: "high" for c in classes},
    "adaptive, budget 2,500": allocate(2_500),
    "adaptive, budget 4,000": allocate(4_000),
}.items():
    acc, cost = evaluate(pol)
    print(f"{name:24s} accuracy {acc:.3f}  avg tokens {cost:7,.0f}  {pol}")
```

Output:

```text
uniform medium           accuracy 0.927  avg tokens   4,000  {'lookup': 'medium', 'policy': 'medium', 'multi-step': 'medium'}
uniform high             accuracy 0.938  avg tokens  12,000  {'lookup': 'high', 'policy': 'high', 'multi-step': 'high'}
adaptive, budget 2,500   accuracy 0.917  avg tokens   1,620  {'lookup': 'low', 'policy': 'low', 'multi-step': 'medium'}
adaptive, budget 4,000   accuracy 0.940  avg tokens   3,800  {'lookup': 'low', 'policy': 'medium', 'multi-step': 'high'}
```

Uniform high effort is the most accurate uniform setting at 12,000 tokens per request. The adaptive policy at a 4,000-token budget is slightly *more* accurate at under a third of the cost, because it spends nothing extra on lookups (which do not benefit) and spends heavily on multi-step requests (which do). This is the difficulty-adaptive idea from Snell et al. applied at the level of request types. Two cautions: a router must classify requests correctly for the policy to work (Chapter 6 covers routing), and the greedy allocator can strand budget, as the 2,500-token run shows (Exercise 4.3).

## 4.5 Reasoning is not a faithful transcript

Visible reasoning is tempting to treat as an explanation. Three lines of evidence say to be careful.

- [Turpin et al. (2023)](https://arxiv.org/abs/2305.04388) planted biasing features in few-shot prompts, such as making the correct answer always option (A). Models' answers shifted toward the bias, but their chains of thought rarely mentioned it, and instead rationalised the biased answer. Accuracy fell by up to 36% across 13 BIG-Bench Hard tasks.
- [Lanham et al. (2023)](https://arxiv.org/abs/2307.13702) intervened on chains of thought (truncating them, adding mistakes) and found that how much models relied on their stated reasoning varied widely by task, and that larger models produced less faithful reasoning on most tasks studied.
- [Chen et al. (2025)](https://arxiv.org/abs/2505.05410) tested reasoning models with hints embedded in prompts. When the models used a hint, their reasoning acknowledged it in at least 1% of cases but often less than 20% of the time. The authors conclude that monitoring chains of thought can catch undesired behaviour but cannot rule it out.

For prompt engineers this has two consequences. First, **debug with experiments, not with transcripts.** If you want to know whether a rule in the prompt is driving a behaviour, remove the rule and measure (AP Ch. 3), rather than reading the reasoning to see whether it mentions the rule. Second, **do not rely on reasoning monitoring as your only safety layer.** It is a useful signal, especially for catching unintended strategies in agents, but a model can reach an answer for reasons its reasoning does not mention.

## Worked example: a tax assistant that thought too much

A tax-preparation assistant runs every request at high effort. Average latency is 38 seconds and users abandon long waits.

- **Measure by type.** On 900 labelled requests, the team measures accuracy at each effort level for four types: definitions (40% of traffic), deadline lookups (25%), deduction eligibility (25%) and multi-year calculations (10%).
- **Read the curves.** Definitions and deadlines are as accurate at no extra effort as at high. Eligibility gains 6 points from none to medium and nothing beyond. Calculations gain 31 points from none to high.
- **Set the policy.** A lightweight router assigns effort by type. Average output tokens fall by 71%, median latency falls from 38 to 7 seconds, and overall accuracy is unchanged within its confidence interval.
- **Guard the edges.** Requests the router is unsure about go to medium effort, and any calculation answer is checked by a deterministic recomputation in code (AP Ch. 1: fix it in code where you can).

The figures are illustrative. The method, a measured accuracy-by-effort table per request type, is what to copy.

## Exercises

**4.1** Rewrite this instruction for a reasoning model: "Step 1: read the contract. Step 2: list every date. Step 3: for each date, decide if it is a deadline. Step 4: output the deadlines." Keep any part that is a genuine requirement.

**4.2** A colleague proposes reading the model's reasoning traces to find out which system-prompt rules it is following. Using Section 4.5, explain the risk and propose a better method.

**4.3** In the Section 4.4 listing, the 2,500-token run ends with 1,620 tokens spent and 0.917 accuracy. Why does the greedy allocator stop there? Find by hand a policy that uses the budget better, and name an algorithm that would find the best policy in general.
