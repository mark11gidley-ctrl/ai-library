# Chapter 9: Writing, marketing and brand voice


Writing is the most common thing people ask language models to do, and in business it is rarely writing from nothing. It is writing in a voice that already exists, under rules that already exist: the brand's tone, the legal team's approved claims, the style guide, the reading level of the audience, the conventions of each channel. This chapter covers how to specify a voice so that a model can hold it, how to get variety without losing consistency, how to keep claims accurate and compliant, and how to check drafts in code before a person reviews them.

## 9.1 What is different about writing for an organisation

- **There is no single right answer**, but there are many wrong ones: off-voice, inaccurate, non-compliant, too long, wrong for the channel.
- **Volume is high and sameness is a risk.** A thousand product descriptions written from one prompt tend to share sentence shapes and stock phrases, which readers and search engines notice.
- **Claims carry legal weight.** A product claim in an advertisement must be true and substantiated; regulators and competitors read marketing copy.
- **Disclosure rules may apply.** Some jurisdictions require that people are told when content is AI-generated or when they are interacting with an AI system. The EU AI Act, for example, requires providers to design AI systems that interact directly with people so that those people are informed they are interacting with an AI system, unless this is obvious from the context, and requires machine-readable marking of synthetic content from generative systems ([EU AI Act, Article 50](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50)). Check the rules that apply to your channels with the people who own compliance.

## 9.2 Specify the voice with examples and contrasts

"Friendly, confident and clear" describes almost every brand and therefore none. A usable voice specification has four parts:

1. **Values with trade-offs.** "When clarity and personality conflict, choose clarity." "We are confident about what the product does and modest about what it does not."
2. **Word lists.** Words the brand uses ("you", "set up", "battery life") and avoids ("leverage", "revolutionary", "seamless").
3. **Contrasting pairs.** The same message written on-voice and off-voice, with a sentence on why. Three to five pairs teach more than a page of adjectives (EP Ch. 9).
4. **Channel rules.** Length, structure and formality for each channel: a push notification, a product page, a support article, a social post.

Put the best real examples of the brand's writing in the prompt, chosen to vary in topic so that the model learns the voice and not the subject matter (PAW Ch. 3 on example diversity).

## 9.3 Variety without losing the voice

Generating many pieces from one template produces repetition. Three techniques help:

- **Vary the inputs, not just the temperature.** Give each piece a different angle drawn from a list (a use case, a customer type, a benefit) so that the variety is meaningful.
- **Generate several, then select.** Ask for three short variants and pick by checks and judgement; this is the test-time compute idea of EP Ch. 5 applied to style.
- **Measure similarity.** Compare drafts with each other and with recent output, and regenerate the ones that are too close.

## 9.4 Claims: approved, substantiated, exact

Every factual claim about a product should come from an approved list maintained by the people who can substantiate it, with its exact wording: "up to 12 hours of battery life in mixed use", not "all-day battery". The prompt receives the approved claims for this product and the instruction to use no others. Code then checks that every number and comparative in the draft traces to an approved claim, and that banned phrases (absolute guarantees, health claims without approval, superlatives the company cannot prove) do not appear. The listing does this for three draft product blurbs, and adds two checks that help any writing: readability and similarity between variants.

```python
import re
from itertools import combinations

APPROVED = {"12 hours", "46 grams", "2 years"}   # claim phrases legal has approved
BANNED = ["best in the world", "guaranteed", "clinically proven", "never fails"]

drafts = {
    "A": "Meet Lumen, the glasses that keep up with your day. Up to 12 hours of battery "
         "and just 46 grams on your face. Directions, messages and translation appear "
         "right where you are looking.",
    "B": "Lumen is the best in the world at keeping you informed. With 14 hours of battery "
         "and a weight of 46 grams, it is guaranteed to change the way that you experience "
         "every single moment of your busy and wonderfully complicated modern life.",
    "C": "Meet Lumen, the glasses that keep up with your day. Up to 12 hours of battery "
         "and only 46 grams on your face. Messages, directions and translation appear "
         "where you are looking.",
}

def syllables(word):
    groups = re.findall(r"[aeiouy]+", word.lower())
    n = len(groups) - (1 if word.lower().endswith("e") and len(groups) > 1 else 0)
    return max(1, n)

def flesch(text):
    sentences = max(1, len(re.findall(r"[.!?]", text)))
    words = re.findall(r"[A-Za-z]+", text)
    syl = sum(syllables(w) for w in words)
    return 206.835 - 1.015 * len(words) / sentences - 84.6 * syl / len(words)

def bigrams(text):
    w = re.findall(r"[a-z0-9]+", text.lower())
    return set(zip(w, w[1:]))

for name, text in drafts.items():
    issues = []
    for claim in re.findall(r"\d+\s*(?:hours|grams|years)", text):
        if claim not in APPROVED:
            issues.append(f"unapproved claim '{claim}'")
    issues += [f"banned phrase '{b}'" for b in BANNED if b in text.lower()]
    for s in re.split(r"(?<=[.!?])\s+", text):
        if len(s.split()) > 25:
            issues.append(f"sentence of {len(s.split())} words")
    print(f"Draft {name}: readability {flesch(text):5.1f}; " + ("; ".join(issues) or "no issues"))

print("Similarity between drafts (bigram overlap):")
for a, b in combinations(drafts, 2):
    x, y = bigrams(drafts[a]), bigrams(drafts[b])
    j = len(x & y) / len(x | y)
    print(f"  {a}-{b}: {j:.2f}" + ("  too similar: regenerate one" if j > 0.5 else ""))
```

Output:

```text
Draft A: readability  79.0; no issues
Draft B: readability  58.1; unapproved claim '14 hours'; banned phrase 'best in the world'; banned phrase 'guaranteed'; sentence of 32 words
Draft C: readability  75.4; no issues
Similarity between drafts (bigram overlap):
  A-B: 0.06
  A-C: 0.66  too similar: regenerate one
  B-C: 0.06
```

Draft B fails on substance: a battery figure that legal never approved, two banned phrases and a sentence too long for a product page. It is also the hardest to read. Drafts A and C pass the content checks but are near-duplicates, so publishing both would look careless and add nothing; one should be regenerated from a different angle. The readability score uses the standard Flesch reading ease formula with a rough syllable counter, so treat it as a comparison between drafts, not an absolute measure. None of these checks replaces a person's judgement of voice; they clear away the errors so that the person's attention goes to what only a person can judge.

## 9.5 Localisation

Translation is not localisation. A localised piece adapts examples, units, idioms, formality and sometimes claims (a claim approved in one market may not be approved in another). Give the model the target market's style guide and approved claims, ask it to flag culturally specific content rather than translating it literally, and have native speakers review a sample in every language, weighted toward the highest-traffic pages. Test sets for localisation need native-speaker labels; back-translation catches gross errors but not tone.

## 9.6 Human review that scales

Review is the bottleneck in content operations, so spend it well:

- Route by risk: claims-heavy and regulated content gets full review; low-risk content gets sampled review.
- Show reviewers what the checks found, and the approved claims beside the draft.
- Capture reviewer edits. The difference between the draft and what was published is the best training data for improving the prompt and examples, and a direct measure of quality over time (edit distance per piece, share published without edits).

## Worked example: product descriptions for an online shop

A shop with 8,000 products wants descriptions in its brand voice.

- **Inputs per product.** Structured attributes, approved claims from the supplier data feed, two customer review themes, and an angle chosen from a list per category.
- **Prompt.** Voice specification with four contrasting pairs, channel rules for product pages (60 to 90 words, first sentence says what it is and who it is for), and the instruction to use only the supplied claims.
- **Checks.** Unapproved numbers and banned phrases fail the draft; similarity above 0.5 with any of the last 200 published descriptions triggers regeneration with a new angle.
- **Review.** The highest-revenue 10% of products get full review; the rest get a 5% sample, raised if the sample finds problems.
- **Outcome (illustrative).** The first batch fails checks at 9%, mostly invented dimensions when attribute data was missing. The fix is upstream: products with missing attributes are held back rather than described.

The general lesson: in organisational writing, the model drafts within a fence of approved facts and rules, code polices the fence, and people judge what is inside it.

## Exercises

**9.1** Rewrite draft B in the listing so that it passes every check. Run it and report the readability score.

**9.2** Write a voice specification for a children's science museum's website: two values with trade-offs, five words to use, five to avoid, and one contrasting pair.

**9.3** The similarity check compares word pairs. Describe two kinds of repetition across many generated descriptions that it would miss, and how you would detect each.
