# Chapter 6: Reasoning and multi-step tasks


Giving a model room to reason before it answers improves accuracy on problems that need several steps. With standard models you ask for the reasoning explicitly; with reasoning models you give a clear goal and success criteria and let the model plan. For long or mixed tasks, split the work into a chain of smaller prompts.

## 6.1 Chain-of-thought prompting

A model produces its answer token by token, so it cannot “think” except by writing. Asking it to write intermediate steps gives it that space. **Chain-of-thought** prompting, which showed few-shot examples with worked reasoning, substantially improved large models on arithmetic, commonsense and symbolic reasoning benchmarks ([Wei et al., 2022](https://arxiv.org/abs/2201.11903)). A zero-shot variant found that simply adding “Let’s think step by step” produced large gains on the same kinds of task ([Kojima et al., 2022](https://arxiv.org/abs/2205.11916)).

For standard (non-reasoning) models, three levels of guidance:

1. **Basic:** “Think through the problem step by step before answering.”
2. **Guided:** name the steps. “First list the constraints, then check each option against them, then choose.”
3. **Structured:** separate reasoning from the answer so code can read the answer alone. “Write your reasoning in \&lt;thinking> tags, then the final answer in \&lt;answer> tags.”

Chain-of-thought costs tokens and time. Use it for multi-step reasoning, analysis and decisions; skip it for simple lookups, classification of obvious cases and creative writing.

## 6.2 Prompting reasoning models

Reasoning models (Chapter 1) reason internally before answering. Prompting them well means a shift in emphasis:

- **State the goal and criteria, not the method.** “Find the cheapest schedule that satisfies all constraints and explain any trade-offs” works better than dictating a step-by-step algorithm the model must follow.
- **Do not ask for “step by step” reasoning in the output** unless you want it shown; the model already reasons. Asking it to also print its reasoning can lengthen output without improving it.
- **Be generous with context and precise about success.** These models use context well and will check their work against criteria if you give them.
- **Use the effort setting** rather than prompt tricks to trade speed for depth, where your provider offers one.
- **Ask for verification when it matters:** “Before finishing, check your answer against the test cases.” Reasoning models are good at self-checking when given something concrete to check against.

If you know a good approach, you can mention it as a suggestion (“one approach that worked before is...”) without forbidding alternatives.

## 6.3 Sampling several answers

**Self-consistency** samples several reasoning paths at a moderate temperature and takes the most common final answer. It improved chain-of-thought accuracy on arithmetic and commonsense benchmarks over a single greedy answer ([Wang et al., 2022](https://arxiv.org/abs/2203.11171)). It is costly (n calls) but simple, and the level of agreement among the samples is a useful confidence signal: if five samples give five different answers, flag the case for a human.

More elaborate search methods such as **Tree of Thoughts** let the model explore and evaluate branches of partial solutions ([Yao et al., 2023](https://arxiv.org/abs/2305.10601)). They help on puzzle-like problems with clear evaluation, but most production tasks do better with a reasoning model and a good prompt.

## 6.4 Decomposition and prompt chaining

A single prompt that asks for research, analysis, writing and formatting at once usually does all four poorly. **Prompt chaining** splits the work into steps, each with its own focused prompt, and passes outputs forward.

Benefits:

- Each prompt is simpler, so each step is more reliable.
- You can test, debug and improve one step at a time.
- You can insert checks between steps (validation, a human review, a cheaper model for easy steps).

A typical chain for a research brief:

1. **Extract:** pull relevant facts and quotes from each source into a list.
2. **Analyse:** from the facts only, identify the main findings and disagreements.
3. **Draft:** write the brief from the analysis, for a named audience.
4. **Review:** check the draft against the extracted facts and flag any unsupported claim.

The related **least-to-most** strategy asks the model to break a hard problem into easier sub-problems and solve them in order, each building on the last ([Zhou et al., 2022](https://arxiv.org/abs/2205.10625)).

## 6.5 Self-review

Asking a model to critique and revise its own draft often helps, especially when you give it specific criteria (“Check each claim against the sources; check the length is under 300 words; check every action item has an owner”). Generic “review your answer” prompts help less and can cause the model to change correct answers. A separate review call, with fresh context, tends to catch more than a request to review within the same response.

## 6.6 A caution about visible reasoning

Written reasoning is useful for debugging, but it is not a guaranteed window into how the model reached its answer. Experiments have shown models giving plausible step-by-step explanations that omit factors which actually influenced the answer, such as a biased ordering of options in the prompt ([Turpin et al., 2023](https://arxiv.org/abs/2305.04388)). Judge the final answer on its merits, and do not treat a convincing explanation as proof of correctness.

## Worked example: a decision that needs reasoning

**Before.**

```text
Which of these three office leases should we choose?

{{lease_summaries}}
```

The model picks the cheapest lease and gives two sentences of justification, ignoring a clause in that lease that bans the overnight server work the company relies on.

**After** (for a standard model):

```text
<leases>
{{lease_summaries}}
</leases>

<our_requirements>
- 20 to 25 desks now, room for 35 within two years
- We run servers overnight; 24-hour access and power are essential
- Budget: up to $9,000 per month including service charges
- Lease term no longer than three years
</our_requirements>

Recommend one lease for our operations director.

In <analysis> tags: check each lease against each requirement, quoting
the relevant clause. Mark each requirement as met, not met or unclear.
Note any clause that could cause problems later.

Then in <recommendation> tags: name the lease, give the two or three
deciding reasons, and list anything we should negotiate or confirm
before signing. If no lease meets all essential requirements, say so.
```

The revision supplies the criteria the decision depends on, asks for a requirement-by-requirement check with quotes, and separates the analysis from the recommendation. For a reasoning model, you could drop the instructions inside \&lt;analysis> and simply ask for the recommendation with the requirement check shown as a short table.

## Exercises

**6.1** For each task, say whether you would add chain-of-thought instructions for a standard model: (a) translating a menu, (b) calculating a loan’s total interest from its terms, (c) deciding whether a contract clause conflicts with a company policy.

**6.2** Design a three-step prompt chain to turn 40 customer interview transcripts into a list of the top five product problems.

**6.3** You run self-consistency with five samples. Three say “approve”, two say “reject”. What would you do with this result in a loan-review assistant?
