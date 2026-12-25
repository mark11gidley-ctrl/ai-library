# Chapter 2: Instruments


Most prompt engineers judge a prompt by reading a handful of outputs. That is like judging a coin by one flip. The model does not produce an answer; it produces a probability distribution over answers, and one sample is a single draw from it. This chapter shows how to measure the distribution directly: with log probabilities where you have them, with repeated sampling where you do not, and with controlled probes of how position and length change behaviour.

## 2.1 Look at the distribution, not the sample

Three instruments cover most needs:

| Instrument | What it measures | Needs | Typical use |
| --- | --- | --- | --- |
| Log probabilities | The model's probability for each candidate token or answer | Logprob access (open-weight models; some APIs) | Classification, calibration, ranking answers |
| Repeated sampling | The spread of answers at a given temperature | Only ordinary API calls | Uncertainty, consistency, finding unstable cases |
| Probes | How behaviour changes as you vary one feature (position, length, wording) | A harness and a test set | Long-context limits, sensitivity profiles |

Availability differs by provider. Open-weight models expose full token probabilities. Some hosted APIs return the top few log probabilities per output token; others return none. When you lack logprobs, sampling gives you most of the same information at higher cost. Design your tooling so that either instrument can feed the same reports.

## 2.2 Scoring answers with log probabilities

For a classification or multiple-choice task, you can skip generation entirely: put the input in the prompt, then read the probability the model assigns to each label word as the next token. This is fast, deterministic and gives a full distribution rather than one label. It has two well-documented pitfalls.

- **Prior bias.** The model may prefer one label word regardless of the input. [Zhao et al. (2021)](https://arxiv.org/abs/2102.09690) proposed *contextual calibration*: run the same prompt with a content-free input such as "N/A", treat the resulting label probabilities as the model's bias, and divide them out.
- **Surface form competition.** When answers are phrases, probability is split across ways of saying the same thing, and an answer with many paraphrases is penalised. [Holtzman et al. (2021)](https://arxiv.org/abs/2104.08315) proposed scoring each option by how much the input raises its probability over its probability with a neutral premise (domain-conditional pointwise mutual information), rather than by raw probability.

The listing applies contextual calibration to a three-way sentiment classifier whose raw scores favour "positive" for every input.

```python
import math

def softmax(scores):
    m = max(scores.values())
    exp = {k: math.exp(v - m) for k, v in scores.items()}
    z = sum(exp.values())
    return {k: v / z for k, v in exp.items()}

# Log probabilities a model assigns to each label word after a review.
# (Illustrative numbers; with a real model, read them from the API's logprobs.)
reviews = {
    "r1 (truly positive)": {"positive": -0.3, "negative": -2.4, "neutral": -1.7},
    "r2 (truly neutral)":  {"positive": -0.8, "negative": -2.3, "neutral": -1.1},
    "r3 (truly negative)": {"positive": -1.0, "negative": -1.1, "neutral": -1.4},
}
# The same prompt with a content-free input ("N/A") in place of the review:
content_free = {"positive": -0.5, "negative": -2.0, "neutral": -1.3}

prior = softmax(content_free)
print("Bias on content-free input:", {k: round(v, 2) for k, v in prior.items()})
for name, lp in reviews.items():
    raw = softmax(lp)
    # Contextual calibration (Zhao et al., 2021): divide by the content-free
    # probabilities and renormalise, so the "N/A" input would score uniformly.
    cal = {k: raw[k] / prior[k] for k in raw}
    z = sum(cal.values())
    cal = {k: v / z for k, v in cal.items()}
    print(f"{name}: raw -> {max(raw, key=raw.get):8s} calibrated -> {max(cal, key=cal.get)}"
          f"   (calibrated p={max(cal.values()):.2f})")
```

Output:

```text
Bias on content-free input: {'positive': 0.6, 'negative': 0.13, 'neutral': 0.27}
r1 (truly positive): raw -> positive calibrated -> positive   (calibrated p=0.48)
r2 (truly neutral): raw -> positive calibrated -> neutral   (calibrated p=0.45)
r3 (truly negative): raw -> positive calibrated -> negative   (calibrated p=0.62)
```

Raw scores label all three reviews positive, because the model gives "positive" 60% of its probability even when there is no review. After calibration, each review gets its correct label. Note the modest calibrated probabilities: calibration removes a bias, it does not create confidence. In practice you estimate the bias from several content-free inputs ("N/A", an empty string, "[MASK]") and average, and you check on a labelled set that calibration helps before shipping it, because for strong instruction-tuned models the bias may already be small.

## 2.3 Uncertainty without trusting the model's words

When a model says "I'm 90% sure", that number is a generated token, and its calibration has to be measured (AP Ch. 4). Probability-based signals are often better:

- **Token-level probability and entropy.** Low probability on the answer tokens, or high entropy over the label distribution, flags uncertain cases. It works best for short answers.
- **P(True).** [Kadavath et al. (2022)](https://arxiv.org/abs/2207.05221) showed that large models are fairly well calibrated when asked whether a proposed answer is true and scored on the probability of "True", especially when the model sees several of its own samples first.
- **Semantic entropy.** For free-form answers, the same meaning can be phrased many ways, so lexical variety overstates uncertainty. [Kuhn et al. (2023)](https://arxiv.org/abs/2302.09664) sample several answers, cluster them by meaning, and compute entropy over the clusters. High semantic entropy is a strong signal that the model is guessing.

Semantic entropy needs no logprobs, only samples and a way to decide whether two answers mean the same thing. The listing uses a toy normaliser; a real system would use an entailment model or a judge for the equivalence test.

```python
import math
from collections import Counter

def normalise(answer):
    """Map surface forms to a meaning class. Real systems use an entailment
    model or a judge to decide whether two answers mean the same thing."""
    a = answer.lower().strip(" .")
    for prefix in ("the answer is ", "it is ", "it's "):
        if a.startswith(prefix):
            a = a[len(prefix):]
    aliases = {"july 1969": "1969", "nineteen sixty-nine": "1969",
               "okafor": "dr okafor", "dr. okafor": "dr okafor",
               "lindqvist": "prof lindqvist", "prof. lindqvist": "prof lindqvist"}
    return aliases.get(a, a)

def entropy(counts):
    n = sum(counts.values())
    return abs(-sum(c / n * math.log2(c / n) for c in counts.values()))

# Ten sampled answers to two questions (temperature 1).
samples = {
    "When did Apollo 11 land?": ["1969", "July 1969", "The answer is 1969.",
        "It is 1969", "nineteen sixty-nine", "1969", "1969.", "July 1969",
        "It's 1969", "1969"],
    # A question about an obscure (fictional) committee the model cannot know:
    "Who chaired the 1987 Halvorsen review?": ["Dr Okafor", "Prof. Lindqvist",
        "Okafor", "Dr. Okafor", "Prof Lindqvist", "Marta Reyes", "Lindqvist",
        "J. Abernathy", "Dr Okafor", "Sven Holt"],
}
for q, answers in samples.items():
    lexical = entropy(Counter(a.lower().strip(" .") for a in answers))
    semantic = entropy(Counter(normalise(a) for a in answers))
    top, n = Counter(normalise(a) for a in answers).most_common(1)[0]
    print(f"{q}\n  lexical entropy {lexical:.2f} bits, semantic entropy {semantic:.2f} bits,"
          f" majority '{top}' ({n}/10)")
```

Output:

```text
When did Apollo 11 land?
  lexical entropy 2.32 bits, semantic entropy 0.00 bits, majority '1969' (10/10)
Who chaired the 1987 Halvorsen review?
  lexical entropy 3.12 bits, semantic entropy 2.05 bits, majority 'dr okafor' (4/10)
```

The first question has high lexical entropy (ten answers, many spellings) but zero semantic entropy: every answer means 1969. The second has high entropy on both measures, and its majority answer has only four votes in ten. That is the signature of confabulation: the model produces fluent, specific names, but different ones each time. Use semantic entropy as a routing signal: answer directly when it is low, and abstain, retrieve or escalate when it is high. Ten samples is expensive for every request, so many teams compute it offline on the test set to find question types that need a different design, and online only for high-stakes requests.

## 2.4 Probing position and length

Advertised context windows say how much a model can accept, not how well it uses it. Two findings frame the problem:

- [Liu et al. (2023)](https://arxiv.org/abs/2307.03172) found that accuracy on multi-document question answering was highest when the relevant passage sat at the start or end of the context and fell when it sat in the middle ("lost in the middle").
- [Hsieh et al. (2024)](https://arxiv.org/abs/2404.06654) built RULER, a set of synthetic long-context tasks harder than simple needle retrieval. Of 17 models claiming context sizes of 32K tokens or more, only half kept satisfactory performance at 32K.

Newer models are much better at long context than those studied, but the lesson stands: measure your model on your task at the lengths you use. A positional probe places a known fact (the "needle") at controlled depths in contexts of controlled length and measures recall. The listing runs such a probe against a simulated model with a typical shape.

```python
import random

random.seed(3)

def stand_in_model(context_tokens, needle_depth):
    """Simulated recall: strong at the start and end of the context, weaker in
    the middle, and weaker overall as the context grows (illustrative shape)."""
    middle_penalty = 0.35 * (1 - abs(2 * needle_depth - 1))       # 0 at ends, max mid
    length_penalty = 0.10 * (context_tokens / 100_000)
    return random.random() < 0.98 - middle_penalty * (context_tokens / 200_000) - length_penalty

def probe(lengths, depths, trials=200):
    grid = {}
    for L in lengths:
        for d in depths:
            grid[L, d] = sum(stand_in_model(L, d) for _ in range(trials)) / trials
    return grid

lengths = [8_000, 32_000, 128_000, 200_000]
depths = [0.0, 0.25, 0.5, 0.75, 1.0]
grid = probe(lengths, depths)
print("tokens  " + "  ".join(f"d={d:.2f}" for d in depths))
for L in lengths:
    print(f"{L:>7,} " + "  ".join(f"{grid[L, d]:6.2f}" for d in depths))
worst = min(grid, key=grid.get)
print(f"Worst cell: {worst[0]:,} tokens at depth {worst[1]} -> put critical facts elsewhere")
```

Output:

```text
tokens  d=0.00  d=0.25  d=0.50  d=0.75  d=1.00
  8,000   0.96    0.98    0.98    0.96    0.95
 32,000   0.95    0.92    0.87    0.93    0.94
128,000   0.83    0.80    0.55    0.75    0.86
200,000   0.80    0.60    0.51    0.58    0.71
Worst cell: 200,000 tokens at depth 0.5 -> put critical facts elsewhere
```

At 8,000 tokens, depth does not matter. At 128,000 tokens, a fact in the middle is recalled little more than half the time in this simulation, while facts at the edges hold up. The grid tells you three design rules for this model: keep contexts under about 32,000 tokens where accuracy matters, put critical instructions and facts at the start or end, and prefer retrieval of a few relevant passages over pasting everything. Run the same probe with your real model and with realistic distractors, not random filler: a needle among similar-looking passages is much harder than a needle in unrelated text, and that is the case your users create.

## 2.5 A sensitivity profile for your system

Combine the instruments into a one-page profile that you regenerate whenever the model or prompt changes:

1. **Format sensitivity.** Score spread across eight surface variants of the prompt (Section 1.2).
2. **Order sensitivity.** Score spread across example orders, and across the order of retrieved passages.
3. **Positional recall.** The probe grid above at the lengths your traffic actually has.
4. **Uncertainty map.** Semantic entropy by question type on the test set, with the abstention threshold marked.
5. **Calibration.** Reliability of the model's stated or probability-based confidence (AP Ch. 4).

A profile turns vague worries ("is the model reading the whole document?") into numbers you can track. Its main value shows up at model migrations: a new model with a better headline score but a worse middle-of-context recall is a regression for a long-document product, and only the profile will show it.

## Worked example: a contract classifier that was confidently biased

A legal-tech team classifies contract clauses into 12 types using next-token label probabilities from an open-weight model. Accuracy is 84%, but reviewers notice that "Indemnification" is over-predicted.

- **Measure the bias.** They run the prompt with five content-free clauses and find "Indemnification" receives 31% of the probability on average, against about 8% for a uniform prior.
- **Calibrate.** Dividing out the averaged content-free distribution raises accuracy to 88% on a held-out set of 600 clauses, and the confusion between Indemnification and Limitation of Liability drops by about half.
- **Add an uncertainty route.** Clauses whose calibrated top probability is below 0.5 (about 9% of traffic) go to a human reviewer. Accuracy on the remaining 91% is 93%.
- **Profile at upgrade.** When they move to a newer model, the content-free bias is much smaller, calibration gains only half a point, and they keep it because it costs one extra call per prompt template, not per request.

The numbers are illustrative; the pattern of measuring the prior before trusting the posterior is general.

## Exercises

**2.1** In the Section 2.2 listing, change the content-free log probabilities to `{"positive": -1.1, "negative": -1.1, "neutral": -1.1}`. What happens to the calibrated predictions, and why?

**2.2** You cannot get log probabilities from your provider. Describe how you would estimate the label prior for a classifier using only sampled outputs, and what it costs compared with logprobs.

**2.3** A positional probe on your model shows recall above 95% at every depth up to 100,000 tokens with random filler text. A user reports that the assistant missed a clause in a 60,000-token contract. Give two reasons the probe may have been too optimistic, and how you would change it.
