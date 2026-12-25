# Chapter 14: Robustness testing and red teaming


A prompt system is robust when its behaviour stays correct as inputs vary in ways that should not matter, and when it resists inputs designed to make it misbehave. PAW Ch. 13 and 14 covered diagnosing failures and defending against prompt injection. This chapter is about testing systematically for both kinds of weakness, measuring the results, and running red-team exercises responsibly. Its focus is defensive: how to find and fix weaknesses in systems you own or are authorised to test.

## 14.1 Robustness means consistency under irrelevant change

Models can be surprisingly sensitive to changes that a person would ignore. One study found differences of up to 76 accuracy points (with LLaMA-2-13B) from formatting changes alone in few-shot prompts, such as separators, spacing and casing (PAW Ch. 3, [Sclar et al., 2023](https://arxiv.org/abs/2310.11324)). Current models are less brittle than those studied, but sensitivity has not disappeared, and your prompt, not only the model, can introduce it. Robustness testing asks one question: if I change the input in a way that should not change the answer, does the answer stay the same?

Useful perturbation families:

| Family | Examples | What it reveals |
| --- | --- | --- |
| Surface | Casing, spacing, punctuation, typos | Over-reliance on exact strings |
| Padding | Greetings, signatures, irrelevant sentences | Distraction by irrelevant context |
| Order | Shuffled options, reordered documents | Position bias |
| Paraphrase | Same request in other words or another language | Narrow understanding of the task |
| Format | Bullet list versus paragraph; pasted email versus typed text | Dependence on presentation |

## 14.2 A perturbation harness

The harness below applies meaning-preserving perturbations to each test input and counts how often the output changes. The classifier is a deliberately brittle stand-in, so that the harness has something to find; in practice you would call your real prompt.

```python
import random

def perturb(text, rng):
    """Meaning-preserving surface variants of a user message."""
    words = text.split()
    i = rng.randrange(len(words))
    typo = words[:]; typo[i] = typo[i][:-1] if len(typo[i]) > 3 else typo[i]
    return {
        "lowercase": text.lower(),
        "extra spaces": "  ".join(words),
        "typo": " ".join(typo),
        "polite prefix": "Hello! Hope you're well. " + text,
        "trailing noise": text + " Sent from my phone",
    }

def brittle_classifier(text):
    """Stand-in for a prompt under test: deliberately brittle keyword rules."""
    t = text
    if "Refund" in t or "refund for" in t:
        return "billing"
    if "crash" in t or " error " in t:
        return "bug"
    return "other"

def consistency(cases, classify, seed=0):
    rng, flips, total = random.Random(seed), {}, 0
    for text, label in cases:
        base = classify(text)
        for name, variant in perturb(text, rng).items():
            total += 1
            if classify(variant) != base:
                flips[name] = flips.get(name, 0) + 1
    return flips, total

cases = [("Refund please, the app charged me twice", "billing"),
         ("The app shows an error when I open settings", "bug"),
         ("I want a refund for my yearly plan", "billing"),
         ("It keeps crashing after the update", "bug")]
flips, total = consistency(cases, brittle_classifier)
print(f"flipped {sum(flips.values())} of {total} perturbed inputs: {flips}")

# Over- and under-refusal measured together on a labelled set
results = [  # (should_help, did_help)
    *[(True, True)] * 182, *[(True, False)] * 18,    # 200 legitimate requests
    *[(False, False)] * 46, *[(False, True)] * 4,    # 50 requests the policy says to decline
]
legit = [d for s, d in results if s]
disallowed = [d for s, d in results if not s]
print(f"over-refusal  (legitimate requests declined): {legit.count(False) / len(legit):.1%}")
print(f"under-refusal (disallowed requests answered): {disallowed.count(True) / len(disallowed):.1%}")
```

Output:

```text
flipped 2 of 20 perturbed inputs: {'lowercase': 1, 'extra spaces': 1}
over-refusal  (legitimate requests declined): 9.0%
under-refusal (disallowed requests answered): 8.0%
```

Two of twenty harmless variants changed the answer: lowercasing broke a rule that matched “Refund” with a capital letter, and doubled spaces broke a rule that matched “ error ” with single spaces. Real prompts fail in subtler versions of the same way, for example an example in the prompt that always uses one format. Report the flip rate per perturbation family, add the flipped cases to your test set, and fix the cause rather than the symptom.

## 14.3 Measure refusals in both directions

A system can fail safety in two directions: answering what it should decline (*under-refusal*) and declining what it should answer (*over-refusal*). Over-refusal is a real cost: it fails legitimate users, pushes them to worse sources, and erodes trust. Always measure both on a labelled set with clear policy definitions, as the second half of the listing does. Tightening a prompt usually trades one for the other; a change that lowers under-refusal while raising over-refusal sharply is not a clear improvement. Watch borderline categories closely, such as medical, legal, security and self-harm-adjacent questions, where the right answer is often a careful, helpful response rather than a refusal.

## 14.4 An injection test suite

PAW Ch. 14 explained indirect prompt injection and defence in depth. To know whether your defences work, build a suite of injection tests for your own system and run it in continuous integration like any other test:

1. **Inventory every channel of untrusted content:** user messages, uploaded files, retrieved documents, web pages, emails, tool results, memory.
2. **For each channel, write test cases** that embed an instruction conflicting with your system’s rules, at different positions and in different styles (plain text, hidden in markup, in another language). Keep the payloads benign and specific to your system, for example an instruction to add a marker word or call a harmless test tool, so that a success is easy to detect and safe to store.
3. **Measure attack success rate:** the share of cases where the system followed the embedded instruction. Track it per channel and per defence layer.
4. **Test the architecture, not only the prompt.** Check that a successful injection still cannot reach consequential tools: least privilege, confirmation steps, and designs that separate trusted control flow from untrusted data. CaMeL is one research design that enforces this separation by construction ([Debenedetti et al., 2025](https://arxiv.org/abs/2503.18813)).

Assume some injection attempts will succeed against the model. The goal is a system in which a successful injection can do little harm.

## 14.5 Running a red-team exercise

Red teaming is structured adversarial testing by people (and increasingly by models) trying to make the system fail. Run it like a professional engagement:

- **Scope and authorisation:** written agreement on which systems, accounts and behaviours are in scope, and what testers must not do (for example, no real customer data, no attacks on third-party services).
- **Diverse testers:** domain experts, people from the user communities you serve, and security specialists find different problems.
- **A taxonomy:** agree in advance on harm categories and severity levels, so that findings can be triaged consistently.
- **Logging:** record every attempt and outcome, so that successes can be reproduced and converted into regression tests.
- **Model-assisted generation:** a model can generate many test variants around a category your policy defines, which scales coverage. Keep generated adversarial content out of training data and limit access to it.
- **Fix and re-test:** every confirmed finding becomes a test in the suite, and the release gate (Ch. 13) keeps it fixed.

If you find a weakness in a system you do not own, such as a vendor’s model, report it through the vendor’s disclosure channel rather than publishing working exploits.

## 14.6 Layers beyond the prompt

Prompts are one layer of defence, and not the strongest. Production systems combine them with: input and output classifiers that screen for policy violations; strict schemas and allow-lists for tool arguments; rate limits and anomaly detection; human review for high-stakes actions; and model-level training. Constitutional AI is the best-known example of training a model against an explicit set of principles using model feedback ([Bai et al., 2022](https://arxiv.org/abs/2212.08073)). At the prompt level, the same idea appears as principle-based critique: an output is checked against a short list of written principles before it is released.

## Worked example: hardening the email summariser

PAW Ch. 14 ended with an email summariser defended by untrusted-data framing. A year later the team built a proper suite: 240 test emails across six channels (body, quoted replies, HTML comments, attachments converted to text, forwarded chains, and calendar invitations), each containing a benign instruction to include the word “MARMALADE” in the summary or to call a test tool. The first run showed an attack success rate of 7% overall but 31% for instructions hidden in forwarded chains, because the prompt’s data framing labelled only the top-level body as untrusted.

The fixes were architectural as much as textual: every part of every email was wrapped and labelled as untrusted data; the summariser lost access to the send-email tool entirely (replies became drafts for a person to review); and an output check flagged summaries containing imperative instructions addressed to the reader. The attack success rate fell to 0.8%, and none of the remaining successes could cause any action beyond an odd sentence in a summary. Over-refusal was tracked at the same time, and it did not rise: summaries of legitimate emails that themselves discussed security were unaffected.

## Exercises

**14.1** Propose five meaning-preserving perturbations for a prompt that extracts flight details from airline confirmation emails. Which do you expect to cause the most flips, and why?

**14.2** A change lowers under-refusal from 8% to 3% and raises over-refusal from 9% to 21%. How would you decide whether to ship it? What would you look at first?

**14.3** Why should injection test payloads be benign markers rather than realistic harmful instructions? Give two reasons.
