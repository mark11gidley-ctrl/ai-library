# Chapter 10: Synthetic data from prompts


Prompts do not only serve users; they also manufacture data. Teams use models to write test cases, few-shot examples, evaluation rubrics, training examples for smaller models, and simulated users. Done well, synthetic data fills gaps that real data cannot: rare cases, new products with no history, adversarial inputs. Done badly, it produces thousands of near-identical, too-clean examples that make a system look better than it is. This chapter covers how to prompt for useful synthetic data and how to check it.

## 10.1 What synthetic data is good for, and what it is not

| Good use | Why it works | Watch out for |
| --- | --- | --- |
| Covering rare or edge cases in a test set | Real data has too few of them | Synthetic edges are tidier than real ones |
| Bootstrapping a new feature with no logs | Something beats nothing | Replace with real data as soon as it exists |
| Adversarial and safety test cases | You can target specific weaknesses | Keep them away from training data |
| Training a smaller model on a larger model’s outputs | Cheap labels at scale | Errors and style of the teacher are copied; check licences and terms |
| Simulated users for conversation tests (Ch. 5) | Repeatable, scalable | Simulators are more cooperative than people |

The rule that matters most: synthetic data supplements real data; it does not replace it as the final measure. Always keep a real, held-out test set and report results on it.

## 10.2 Diversity by design

Ask a model for “100 varied customer messages” and you get 100 messages in the same voice, of the same length, about the same few topics. Diversity has to be imposed from outside the model, by specifying what each example should be.

The standard technique is an *attribute grid*: list the dimensions that matter (intent, tone, language, length, noise, user expertise), take their combinations, sample from them, and generate one example per sampled specification. Self-Instruct showed that a model can bootstrap large instruction datasets from a small seed set, with filtering for quality and diversity ([Wang et al., 2022](https://arxiv.org/abs/2212.10560)); work on training small models with carefully generated, “textbook-quality” data showed how much the design of synthetic data, not just its volume, matters ([Gunasekar et al., 2023](https://arxiv.org/abs/2306.11644)).

Other diversity levers: persona seeds (“you are a retired electrician writing on a phone”), sampling real examples as style anchors, varying temperature, and generating with more than one model.

## 10.3 Filter, deduplicate, verify

Generated data needs the same quality control as scraped data:

1. **Deduplicate.** Remove exact and near-duplicates. Word-shingle similarity catches near-copies; embedding similarity catches paraphrases.
2. **Validate.** Check format, length, language and required fields in code.
3. **Judge.** Use a rubric-based model judge to score realism and label correctness, and discard low scorers. Validate the judge against human labels first (Ch. 11).
4. **Inspect.** Read a random sample of at least 50 examples yourself. Patterns that no metric catches (every message starts with “Hi,”; every angry customer uses three exclamation marks) are obvious to a reader.

```python
import itertools, random, re

# 1. Diversity by design: sample generation specs from an attribute grid
attributes = {
    "intent":   ["refund", "late delivery", "wrong item", "cancel order", "change address"],
    "tone":     ["polite", "angry", "terse", "confused"],
    "language": ["English", "Spanish", "German"],
    "noise":    ["clean", "typos", "pasted order email"],
}
grid = list(itertools.product(*attributes.values()))
rng = random.Random(3)
specs = rng.sample(grid, 12)
print(f"grid size {len(grid)}, sampled {len(specs)}; first spec: {dict(zip(attributes, specs[0]))}")

# Each spec becomes a generation prompt, for example:
prompt = ("Write one realistic customer message to an online shop. Intent: {intent}. "
          "Tone: {tone}. Language: {language}. Style: {noise}. 1 to 4 sentences. "
          "Invent plausible order details. Output the message only.")
print(prompt.format(**dict(zip(attributes, specs[0]))))

# 2. Near-duplicate filtering with word shingles and Jaccard similarity
def shingles(text, n=3):
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}

def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0

def dedupe(texts, threshold=0.5):
    kept, sigs = [], []
    for t in texts:
        s = shingles(t)
        if all(jaccard(s, k) < threshold for k in sigs):
            kept.append(t); sigs.append(s)
    return kept

generated = [
    "Hi, my order 4471 arrived with the wrong size shoes. Can I swap them?",
    "Hi, my order 4471 arrived with the wrong size shoes. Could I swap them please?",
    "Where is my parcel?? It was due Monday and the tracking hasn't moved.",
    "I want to cancel order 9902 before it ships, I ordered it by mistake.",
    "Where is my parcel? It was due on Monday and the tracking has not moved at all.",
]
kept = dedupe(generated)
print(f"kept {len(kept)} of {len(generated)}")
for t in kept:
    print(" -", t)
```

Output:

```text
grid size 180, sampled 12; first spec: {'intent': 'late delivery', 'tone': 'terse', 'language': 'German', 'noise': 'clean'}
Write one realistic customer message to an online shop. Intent: late delivery. Tone: terse. Language: German. Style: clean. 1 to 4 sentences. Invent plausible order details. Output the message only.
kept 4 of 5
 - Hi, my order 4471 arrived with the wrong size shoes. Can I swap them?
 - Where is my parcel?? It was due Monday and the tracking hasn't moved.
 - I want to cancel order 9902 before it ships, I ordered it by mistake.
 - Where is my parcel? It was due on Monday and the tracking has not moved at all.
```

The shingle filter removed the near-copy of the shoe message but kept both parcel messages, which say the same thing in different words. That is the limit of surface similarity: use embedding similarity, or a model judge asked “are these two messages substantially the same request?”, to catch paraphrases. The grid also makes coverage measurable: you know exactly which combinations you sampled and which you did not.

## 10.4 Labels and leakage

When a model writes both the input and its label (“write a message whose correct category is *refund*”), the label is right by construction only if the model followed the instruction. Check a sample with a separate judge or a person. Two further hazards:

- **Leakage into evaluation.** If the same model and prompt family generate your test set and power your product, the test set shares the product’s blind spots and will overrate it. Generate test cases with a different model or prompt, and anchor them on real data.
- **Contamination of public benchmarks.** Test items published on the web may be in a model’s training data. For decisions that matter, keep a private test set that has never been published.

## 10.5 Synthetic data for few-shot examples

Few-shot examples (PAW Ch. 3) are a small but powerful kind of synthetic data. Two advanced practices help. First, generate a large candidate pool and *select* examples by measured effect on a development set, which is what prompt optimisers do (Ch. 12). Second, when many examples fit in the context, many-shot prompting with hundreds of examples can approach the gains of fine-tuning on some tasks ([Agarwal et al., 2024](https://arxiv.org/abs/2404.11018)); combine it with prompt caching to keep the cost down.

## Worked example: a test set for a new returns assistant

A retailer launched a returns assistant for a new country with no conversation logs. The team built a starter test set in three steps. An attribute grid of 6 intents, 4 tones, 2 languages and 3 noise styles gave 144 specifications; they sampled 120 and generated one message each with a model different from the one powering the assistant. Deduplication with embeddings removed 9 paraphrases, and a rubric judge, validated against 40 human ratings, removed 14 unrealistic messages. Finally, two support agents from the new country reviewed the remaining 97, rewrote 20 to sound more local and labelled all of them.

The synthetic set caught two serious prompt problems before launch. After the first month, the team replaced half of it with real conversations and found the assistant’s real-world score was 6 points lower than on the synthetic set, mainly on messages that mixed two requests. They added a “mixed intent” attribute to the grid for the next round.

## Exercises

**10.1** Design an attribute grid (at least four dimensions) for generating test questions for a tax-help assistant. Which dimension do you expect to matter most, and why?

**10.2** Why should the model that generates your test set differ from the model that powers your product? What can still go wrong if it does differ?

**10.3** A deduplication step removed 40% of 5,000 generated examples. What does that suggest about your generation prompt, and what would you change?
