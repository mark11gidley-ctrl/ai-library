# Chapter 1: The evidence base


Most prompting advice is folklore that worked once for someone. An expert knows which parts of it rest on evidence, how strong that evidence is, and how quickly it goes out of date. This chapter surveys what research has actually established about why prompts work, shows how fragile many published comparisons are, and gives you a procedure for judging a new claim before you build on it.

## 1.1 Three kinds of knowledge about prompts

Claims about prompting come in three grades, and it pays to label them as you read:

| Grade | What it is | Example | How far to trust it |
| --- | --- | --- | --- |
| Mechanism | An account of what the model does internally, backed by interpretability or controlled experiments | Induction heads copy patterns from earlier in the context (Chapter 3) | High for the models studied; transfers in broad shape |
| Regularity | An effect replicated across many models, tasks and labs | Few-shot results depend heavily on format and example order | High, but the size of the effect changes by model generation |
| Tip | A phrase or trick that improved one benchmark on one model | Adding an emotional appeal to the prompt | Low until you have tested it on your own task |

The useful habit is to ask, of any piece of advice, which grade it belongs to. A tip that has not been replicated is a hypothesis for your test set, not a rule for your system prompt.

## 1.2 Sensitivity to surface form is a regularity

The best-replicated finding in prompting research is that models are sensitive to features of a prompt that should not matter.

- **Formatting.** [Sclar et al. (2023)](https://arxiv.org/abs/2310.11324) varied meaning-preserving features of few-shot prompts (separators, casing, spacing) and found accuracy gaps of up to 76 points for LLaMA-2-13B. The sensitivity persisted with larger models, more examples and instruction tuning.
- **Example order.** [Lu et al. (2021)](https://arxiv.org/abs/2104.08786) showed that reordering the same few-shot examples could move GPT-3-family models from near state of the art to near chance, and that good orders did not transfer between models.
- **Label bias.** [Zhao et al. (2021)](https://arxiv.org/abs/2102.09690) traced much of this instability to the model's prior preference for certain answer words, and corrected it by measuring the model's output on a content-free input such as "N/A" (contextual calibration, used again in Chapter 2).
- **Benchmarks.** [Mizrahi et al. (2023)](https://arxiv.org/abs/2401.00595) evaluated 20 models on 39 tasks with many paraphrased instructions and concluded that single-prompt evaluations are brittle: model rankings change with the instruction wording.

Modern instruction-tuned models are far less sensitive than the base models in the early papers, but the effect has not gone away, and it is largest exactly where you least expect it: on small models, unusual formats, and tasks near the edge of a model's ability. The practical consequence is about measurement rather than wording. **A comparison of two prompts under one surface format is a sample of one format.** If the two prompts differ by less than the format effect, the winner may be an accident of formatting.

The listing below makes this concrete. Prompt B is truly three points better than prompt A on average, but each prompt-and-format pair has its own small quirk. We compare the two prompts the usual way, on one format, and then with the same number of test cases spread across eight formats.

```python
import random
from statistics import mean

random.seed(7)
FORMATS = [f"fmt{i}" for i in range(8)]   # separators, casing, spacing, label words...
TRUE = {"A": 0.78, "B": 0.81}             # B really is 3 points better on average

# Each (prompt, format) pair has its own quirk: the interaction that makes
# single-format comparisons unreliable. Spread similar in size to the gap.
quirk = {(p, f): random.gauss(0, 0.04) for p in TRUE for f in FORMATS}

def run_eval(prompt, fmt, n_cases=600):
    p = TRUE[prompt] + quirk[(prompt, fmt)]
    return sum(random.random() < p for _ in range(n_cases)) / n_cases

# 1. Single-format comparisons: how often does A appear to win?
trials, a_wins = 2000, 0
for _ in range(trials):
    f = random.choice(FORMATS)
    a_wins += run_eval("A", f) > run_eval("B", f)
print(f"Single format, 600 cases: A wrongly wins {a_wins / trials:.0%} of comparisons")

# 2. Same budget of 600 cases, spread over all 8 formats (75 each)
a_wins = 0
for _ in range(trials):
    a = mean(run_eval("A", f, 75) for f in FORMATS)
    b = mean(run_eval("B", f, 75) for f in FORMATS)
    a_wins += a > b
print(f"8 formats x 75 cases:      A wrongly wins {a_wins / trials:.0%} of comparisons")

# 3. Spread of one prompt's score across formats (what a paper rarely reports)
scores = sorted(round(run_eval("B", f, 2000), 3) for f in FORMATS)
print("Prompt B across formats:", scores, f"range {scores[-1] - scores[0]:.3f}")
```

Output:

```text
Single format, 600 cases: A wrongly wins 13% of comparisons
8 formats x 75 cases:      A wrongly wins 4% of comparisons
Prompt B across formats: [0.749, 0.806, 0.811, 0.827, 0.829, 0.835, 0.846, 0.85] range 0.101
```

With 600 cases on one format, the worse prompt wins about one comparison in eight. Spreading the same 600 cases over eight formats cuts that to about one in twenty-five, at no extra cost. The third line shows why: one prompt's score ranges over about ten points depending on format alone, more than three times the true difference between the prompts. When you compare prompts, vary the incidental features too (delimiter style, field order, example order, label words) and average over them. Chapter 14 turns this into a design rule for prompt experiments.

## 1.3 What demonstrations actually teach

Few-shot examples work, but not always for the reason people assume.

- [Min et al. (2022)](https://arxiv.org/abs/2202.12837) replaced the correct labels in demonstrations with random labels and found little loss on many classification and multiple-choice tasks across 12 models. The demonstrations mattered mainly because they showed the label space, the distribution of inputs and the format.
- [Wei et al. (2023)](https://arxiv.org/abs/2303.03846) found that this depends on scale: large models can follow flipped or arbitrary labels in the examples and override their prior knowledge, while small models largely cannot.
- [Agarwal et al. (2024)](https://arxiv.org/abs/2404.11018) showed that with long context windows, hundreds or thousands of examples ("many-shot" prompting) keep improving many tasks, and that model-generated rationales can stand in for human-written ones.

Read together, these results suggest a working model. Examples tell a model **what kind of task this is and what the output looks like** almost for free; teaching it **a new input-to-label mapping** needs a capable model, consistent examples and often many of them. So when examples seem to help, check which job they are doing. If they only set format, a schema (*Advanced Prompting*, Ch. 7) may do the job more cheaply; if they teach a mapping, the number and coverage of examples matter more than their wording.

## 1.4 Magic phrases and their half-life

Some of the most cited prompting results are single phrases.

- **"Let's think step by step."** [Kojima et al. (2022)](https://arxiv.org/abs/2205.11916) found this phrase raised InstructGPT (text-davinci-002) from 17.7% to 78.7% on MultiArith and from 10.4% to 40.7% on GSM8K.
- **Emotional appeals.** [Li et al. (2023)](https://arxiv.org/abs/2307.11760) reported that adding emotional stimuli ("This is very important to my career") improved results on instruction-induction and BIG-Bench tasks.

Both results were real for the models tested. Neither is a reliable rule today. Zero-shot chain of thought helped because the model would otherwise answer immediately; reasoning models already reason before answering, and instruction-tuned models often do so unprompted. [Sprague et al. (2024)](https://arxiv.org/abs/2409.12183), analysing over 100 papers and 20 datasets, found chain of thought helps mainly on math and symbolic reasoning, with much smaller gains elsewhere. [Liu et al. (2024)](https://arxiv.org/abs/2410.21333) found tasks where it hurts (Chapter 4).

A phrase effect is a fact about a particular model's training, so it has a half-life: it decays as training methods change. Treat any phrase-level tip as a hypothesis with an expiry date, test it on your task with your current model, and remove it if the gain is not measurable. A long system prompt full of incantations that once helped is a common source of unexplained behaviour after a model upgrade.

## 1.5 Reading a prompting paper

Before you adopt a technique from a paper, run through this checklist. Each question has caught real errors.

1. **Which models, and when?** Results on 2022 base models may not transfer to 2026 instruction-tuned or reasoning models. Note the model snapshot and the paper's date.
2. **How many prompt variants?** One template per condition means the result may reflect format luck (Section 1.2).
3. **How strong is the baseline?** A new method compared with a deliberately weak prompt shows only that the weak prompt was weak.
4. **Is there an uncertainty estimate?** A two-point gain on 200 items is within noise (*Advanced Prompting*, Ch. 11).
5. **Is the compute matched?** A method that samples twenty times should be compared with other ways of spending twenty samples (Chapter 5).
6. **Could the benchmark be contaminated?** Public test sets may be in training data (Chapter 13).
7. **Does the task resemble yours?** A gain on grade-school math says little about legal summarisation.
8. **Is the effect consistent across models, or carried by one?** Look at per-model results, not only the average.

A paper that passes all eight is rare and valuable. Most papers fail several, which does not make them wrong; it tells you how much testing you still owe before relying on them.

## Worked example: should we add the magic phrase?

A team lead reads that an emotional appeal improves output quality and asks whether to add "This task is critical to our customers" to a support-reply system prompt.

- **Grade the claim.** It is a tip (Section 1.1): one paper, older models, benchmark tasks unlike support replies.
- **Design the test.** The team takes 300 real tickets from the current test set, writes the phrase in three positions (start of system prompt, end of system prompt, before the ticket) and three wordings, and runs both the original and the nine variants. Following Section 1.2, they also vary two incidental features (ticket delimiter style and field order), so each variant is measured across four formats.
- **Read the result.** The best phrase variant beats the original by 0.8 points with a 95% interval of −1.4 to +3.0; the average of all nine variants is −0.2. There is no evidence of a gain, and one variant made replies slightly more effusive, which reviewers disliked.
- **Decide.** The phrase is not added. The team records the test in its prompt changelog so that the question is not re-litigated after the next model upgrade without new evidence.

The numbers here are illustrative. The procedure is the point: grade the claim, test it across variants and formats, and decide on the interval, not the best variant.

## Exercises

**1.1** Classify each statement as mechanism, regularity or tip, and say what evidence would move it up a grade: (a) "Putting the question after a long document works better than before it." (b) "Models copy patterns from earlier in the context using specific attention heads." (c) "Telling the model it will be tipped improves answers."

**1.2** A paper reports that a new prompting method beats chain of thought by 4 points on one benchmark with one template per method, using greedy decoding on one model. List three checks from Section 1.5 that the result fails and what you would run before adopting the method.

**1.3** Modify the Section 1.2 listing so that the quirk spread is 0.01 instead of 0.04. Predict, then check, how the two wrong-win rates change. What does this tell you about when multi-format evaluation matters most?
