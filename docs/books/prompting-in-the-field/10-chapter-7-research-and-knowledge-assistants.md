# Chapter 7: Research and knowledge assistants


Research assistants answer questions by finding and synthesising sources: a company's internal documents, the scientific literature, case law, or the open web. Users ask them precisely the questions they cannot easily answer themselves, which means users are poorly placed to notice errors. So the central property of a research assistant is verifiability: every claim should lead to a source that supports it. This chapter covers planning searches, judging sources, synthesising with claim-level citations, measuring citation quality, and saying honestly what is not known.

## 7.1 What is different about research

- **The user cannot easily check the answer.** That is why they asked.
- **Sources disagree, age and vary in quality.** A good answer reports disagreement and dates, rather than averaging them away.
- **Fluency hides gaps.** An answer can read as authoritative while resting on nothing.

An audit of four generative search engines found that their responses were fluent and appeared informative but frequently contained unsupported statements and inaccurate citations: on average, only 51.5% of generated sentences were fully supported by their citations, and only 74.5% of citations supported their associated sentence ([Liu, Zhang and Liang, 2023](https://arxiv.org/abs/2304.09848)). The ALCE benchmark, built to evaluate citation generation automatically, reported that on one dataset even the best models lacked complete citation support 50% of the time ([Gao et al., 2023](https://arxiv.org/abs/2305.14627)). Systems have improved since these studies, but they define what to measure.

## 7.2 Plan before searching

Good human researchers do not type the question into a search box and summarise the first page. Ask the model to plan:

1. **Decompose.** Break the question into the sub-questions an answer needs. "Should we switch our build system to X?" needs: what X does, how migration works, known problems, and what teams like ours report.
2. **Choose sources per sub-question.** Official documentation for features, issue trackers for known problems, the literature for claims about effects.
3. **Search broadly, then narrowly.** Several phrasings, then follow the best leads; record queries so that the search can be audited and repeated.
4. **Stop on evidence, not on count.** Stop when each sub-question has an answer from a source of adequate quality, or when further searches return nothing new; report which sub-questions remain open.

For long investigations, an agent with search and reading tools follows these steps over many turns (EP Ch. 7 covers harness design for long tasks).

## 7.3 Judge sources explicitly

Give the model a written source policy for the domain, because "reliable source" means different things in medicine, law, engineering and news:

| Prefer | Use with care | Avoid as sole support |
| --- | --- | --- |
| Primary sources: the paper, the statute, the official documentation, the dataset | Reputable secondary summaries, review articles | Unattributed content, content farms, copies of other pages |
| The most recent version | Older versions, with their date stated | Undated pages for time-sensitive facts |
| Sources with methods or evidence | Expert opinion, clearly labelled | Marketing claims as evidence of effect |

Ask the model to record, for each source it uses, what kind of source it is and its date. This costs a few tokens and makes the synthesis step far better, because the model can weigh a 2026 primary source against a 2019 blog post explicitly.

## 7.4 Synthesise with claim-level citations

Ask for citations at the level of claims, not paragraphs, and for the answer to distinguish three kinds of statement: what sources state, what the assistant infers from them, and what is unknown or disputed.

```text
Write the answer as short paragraphs. After every factual sentence, cite the
source numbers that support it, like [2] or [1][3]. A citation means the cited
passage states the claim, not merely discusses the topic. If you combine
sources to reach a conclusion that none states directly, say "Taken together..."
and cite all of them. If sources disagree, say so and cite each side. End with
"Open questions" listing what the sources do not settle.
```

## 7.5 Measure citation quality

Citation quality has two halves, as in the audit above. **Citation recall**: the share of claims that are supported by at least one of their citations. **Citation precision**: the share of citations that actually support the claim they are attached to. The listing computes both. As a stand-in for a judge, it uses word overlap between the sentence and the cited passage, which is crude and easily fooled; real systems use an entailment model or a calibrated model judge (AP Ch. 11) for the same two numbers.

```python
import re

passages = {
    1: "The library's new branch opened in March 2026 and has 40 study rooms.",
    2: "Membership is free for residents; non-residents pay 25 dollars a year.",
    3: "The branch is open until 9 pm on weekdays and until 5 pm on weekends.",
}
answer = [
    ("The new branch opened in March 2026 and offers 40 study rooms.", [1]),
    ("Residents join for free, while non-residents pay 25 dollars a year.", [2, 3]),
    ("It stays open until 9 pm on weekdays.", [1]),
    ("Parking is free for library members.", []),
]
STOP = set("the a an and is are for in on of to it its while has have until "
           "with at by this that offers join pay".split())

def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

def supports(sentence, passage, threshold=0.6):
    s = words(sentence)
    return len(s & words(passage)) / len(s) >= threshold

supported_claims, good_cites, total_cites = 0, 0, 0
for sentence, cites in answer:
    verdicts = {c: supports(sentence, passages[c]) for c in cites}
    total_cites += len(cites)
    good_cites += sum(verdicts.values())
    ok = any(verdicts.values())
    supported_claims += ok
    status = "supported" if ok else ("NO CITATION" if not cites else "NOT SUPPORTED by its citations")
    print(f"{status:31s} {sentence}  cites={verdicts}")
print(f"Citation recall:    {supported_claims}/{len(answer)} claims supported")
print(f"Citation precision: {good_cites}/{total_cites} citations support their claim")
```

Output:

```text
supported                       The new branch opened in March 2026 and offers 40 study rooms.  cites={1: True}
supported                       Residents join for free, while non-residents pay 25 dollars a year.  cites={2: True, 3: False}
NOT SUPPORTED by its citations  It stays open until 9 pm on weekdays.  cites={1: False}
NO CITATION                     Parking is free for library members.  cites={}
Citation recall:    2/4 claims supported
Citation precision: 2/4 citations support their claim
```

The report shows the three failures that matter most in practice. One sentence is right but cites the wrong passage, so a reader who checks will conclude the claim is unsupported. One carries an extra citation that adds nothing. And one claim, about parking, has no source at all: it may be a reasonable guess, but nothing in the retrieved material says it. In production, unsupported sentences are either removed, marked as the assistant's inference, or sent back for another search.

## 7.6 Say what is not known

A research assistant earns trust by being exact about the limits of its answer:

- **Dates.** State the date of time-sensitive facts and of the sources ("as of the vendor's documentation in December 2026").
- **Coverage.** Say what was searched: "internal wiki and the last two years of support tickets; not the sales team's drive".
- **Disagreement.** Present it with the strength of each side, rather than choosing silently.
- **No answer.** "I found no source that states this" is a valid and valuable result, and should be rewarded in evaluation rather than penalised (AP Ch. 4).

## 7.7 Internal knowledge bases

Inside organisations, research assistants answer questions from wikis, tickets, chat archives and documents. Three extra problems appear. **Permissions**: the assistant must only retrieve documents the asking user may read, enforced in retrieval, not in the prompt. **Staleness**: internal pages are often outdated, so prefer recently updated sources and show dates. **Conflicting authority**: the official policy page and a team's chat message disagree; the source policy should say which wins.

## Worked example: a literature assistant for a product team

A team building wearable devices asks: "What is known about how long people can read text on a head-worn display before eye strain sets in?"

- **Plan.** Sub-questions: measured comfort limits, display factors (brightness, focal distance), individual differences, and design guidance. Sources: peer-reviewed studies first, then standards and manufacturer guidance.
- **Search record.** Twelve queries, 31 candidate sources, 9 used. Each used source is recorded with type, date and population studied.
- **Synthesis.** The answer reports the range of findings with their study conditions, notes that most studies are small and short, and flags that results from one display type may not transfer to another.
- **Checks.** Every sentence passes the citation checker or is labelled as inference; two sentences are rewritten after the checker finds them unsupported.
- **Open questions.** Long-term effects and effects on children are listed as not settled by the sources found.

The details are illustrative and the question is deliberately one where honest uncertainty is the right answer. The general pattern: plan, search with a record, synthesise with claim-level citations, verify citations, and state the limits.

## Exercises

**7.1** Fix the answer in the listing so that citation recall and precision are both 4 out of 4 or the claim is removed. What did you do with the parking sentence?

**7.2** Construct a sentence that the word-overlap judge marks as supported by passage 2 even though it contradicts it. What does this show about the stand-in, and what property must a real judge have?

**7.3** Write a source policy, in the table format of Section 7.3, for a research assistant that answers questions about tax rules for small businesses in one country.
