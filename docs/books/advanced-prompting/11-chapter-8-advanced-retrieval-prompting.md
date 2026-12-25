# Chapter 8: Advanced retrieval prompting


PAW Ch. 7 showed how to prompt a model to answer from retrieved sources: put the sources first, quote before answering, cite ids, and say when the answer is not there. That covers the generation half of retrieval-augmented generation (RAG). In practice most RAG failures happen earlier: the right passage was never retrieved, so no prompt could have produced a grounded answer. This chapter covers the prompts that improve retrieval itself, and how to measure and verify both halves.

## 8.1 Retrieval sets the ceiling

Split every RAG failure into one of three kinds, because each has a different fix:

| Failure | Test | Fix |
| --- | --- | --- |
| Retrieval miss | The supporting passage is not in the retrieved set | Better queries, chunking, indexing, reranking (this chapter) |
| Grounding failure | The passage was retrieved, but the answer ignores or contradicts it | Generation prompt: quote first, cite, permission to say not found (PAW Ch. 7) |
| Knowledge gap | The answer is not in the corpus at all | Abstain correctly (Ch. 4); add content |

To tell them apart, your test set needs, for each question, the ids of the passages that support the answer. Then you can measure retrieval directly.

- **Recall@k:** of the passages that support the answer, what share appear in the top *k* retrieved? This is the ceiling on grounded accuracy at that *k*.
- **Mean reciprocal rank (MRR):** how high the first supporting passage ranks, on average. Matters because models use early context more reliably and because you may truncate.

## 8.2 Rewrite the query

User questions are poor search queries: they are conversational (“and what about for part-timers?”), vague, or ask several things at once. A rewriting prompt turns them into good queries before retrieval.

```text
Rewrite the user's latest question as standalone search queries for our HR
policy index. Resolve references using the conversation (for example, "they"
or "that policy"). If the question asks more than one thing, write one query
per part. Use the vocabulary policy documents use (for example, "annual leave"
rather than "vacation"). Return 1 to 3 queries, one per line, nothing else.

<conversation>{{recent_turns}}</conversation>
<question>{{question}}</question>
```

Three variations are worth knowing:

- **Multi-query:** generate several phrasings, retrieve for each, and merge the results (reciprocal rank fusion is a simple, robust merge). This raises recall at the cost of more retrieval calls.
- **Decomposition for multi-hop questions:** “Which of our suppliers had a late delivery and is also up for renewal this quarter?” needs two retrievals whose results are joined. Ask the model to plan the sub-questions, retrieve for each, then answer.
- **Hypothetical document embeddings (HyDE):** ask the model to write a short, plausible answer passage and search with that, since it resembles the target documents more than the question does ([Gao et al., 2022](https://arxiv.org/abs/2212.10496)). The hypothetical passage is used only as a query and is never shown as an answer.

## 8.3 Prompt the index, not only the query

Chunks lose meaning when separated from their documents: “The limit is raised to 10 days” is unsearchable without knowing which policy and which year. *Contextual retrieval* fixes this at indexing time: a model writes a one- or two-sentence description of where each chunk sits in its document, and that description is prepended to the chunk before it is embedded and keyword-indexed. Anthropic reported large reductions in failed retrievals from combining contextual embeddings with keyword (BM25) search and reranking ([Anthropic, 2024](https://www.anthropic.com/news/contextual-retrieval)). Because the same document is the prefix for each of its chunks, this indexing step is a natural fit for prompt caching (Ch. 2).

```text
<document>{{whole_document}}</document>
Here is a chunk from the document above:
<chunk>{{chunk}}</chunk>
Write one or two sentences that situate this chunk within the document, to
improve search retrieval of the chunk. Name the document, the section and any
entity or period the chunk refers to implicitly. Answer with the sentences only.
```

## 8.4 Rerank with a model

Embedding search is fast but coarse. A second stage that scores the top 50 to 100 candidates with a stronger model (a dedicated reranker, or a language model prompted to judge relevance) usually improves the top few results substantially. Prompting tips for language-model reranking: judge relevance to the *question*, not general quality; score each candidate on a small anchored scale (“2: directly answers; 1: related background; 0: not relevant”); and when comparing candidates in one prompt, shuffle their order across runs, because position biases affect judges here as everywhere (PAW Ch. 11).

## 8.5 Verify citations

A citation is only useful if the cited passage supports the sentence. Check this automatically. A cheap first screen compares content words; the final check should be an entailment judge (“Does the passage support the claim? Answer supported, partially supported or not supported, and quote the supporting words”). The listing shows both retrieval metrics and a cheap citation screen.

```python
import re

def recall_at_k(ranked, relevant, k):
    return len(set(ranked[:k]) & relevant) / len(relevant)

def mrr(ranked, relevant):
    for i, doc in enumerate(ranked, 1):
        if doc in relevant:
            return 1 / i
    return 0.0

def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - {"the", "a", "of", "and", "to", "is", "in", "for", "on"}

def check_citations(answer_sentences, passages, min_overlap=0.5):
    """Each sentence cites passage ids like [p2]. A citation is 'supported'
    when enough of the sentence's content words appear in a cited passage.
    This is a cheap screen; use an entailment judge for the final check."""
    report = []
    for s in answer_sentences:
        cited = re.findall(r"\[(p\d+)\]", s)
        body = re.sub(r"\[p\d+\]", "", s)
        if not cited:
            report.append(("uncited", s)); continue
        best = max(len(words(body) & words(passages.get(c, ""))) / max(1, len(words(body)))
                   for c in cited)
        report.append(("ok" if best >= min_overlap else f"weak ({best:.2f})", s))
    return report

# Retrieval metrics for two queries (doc ids are illustrative)
runs = {"q1": (["d4", "d9", "d1", "d7"], {"d1", "d7"}),
        "q2": (["d2", "d5", "d8", "d3"], {"d2"})}
for q, (ranked, rel) in runs.items():
    print(q, f"recall@2={recall_at_k(ranked, rel, 2):.2f}", f"recall@4={recall_at_k(ranked, rel, 4):.2f}",
          f"MRR={mrr(ranked, rel):.2f}")

passages = {
    "p1": "Annual leave: full-time staff receive 25 days of paid annual leave per year.",
    "p2": "Unused leave of up to 5 days may be carried over to the next year with manager approval.",
}
answer = [
    "Full-time staff receive 25 days of paid annual leave each year [p1].",
    "Up to 5 unused days can be carried over with manager approval [p2].",
    "Carried-over days expire at the end of March [p2].",
    "Part-time staff get leave in proportion to their hours.",
]
for status, s in check_citations(answer, passages):
    print(f"{status:12s} {s}")
```

Output:

```text
q1 recall@2=0.00 recall@4=1.00 MRR=0.33
q2 recall@2=1.00 recall@4=1.00 MRR=1.00
ok           Full-time staff receive 25 days of paid annual leave each year [p1].
ok           Up to 5 unused days can be carried over with manager approval [p2].
weak (0.43)  Carried-over days expire at the end of March [p2].
uncited      Part-time staff get leave in proportion to their hours.
```

For q1, both supporting documents are retrieved but only in positions 3 and 4: with a top-2 cut they would be lost, which a reranker should fix. In the answer, the third sentence cites a real passage that does not say what the sentence claims (an invented expiry rule), and the fourth makes an uncited claim. Both should be removed or sent for review. Word overlap is crude: it can pass a sentence that reverses a passage’s meaning, which is why the entailment judge is the real check.

## 8.6 Measure the whole pipeline

RAG evaluation frameworks such as Ragas separate the quantities you need: *faithfulness* (are the answer’s claims supported by the retrieved context?), *answer relevance* (does it address the question?), and *context precision and recall* (did retrieval bring the right material, and little else?) ([Es et al., 2023](https://arxiv.org/abs/2309.15217)). Whatever tool you use, track retrieval metrics and answer metrics separately, so that you know which half to work on.

## Worked example: the policy bot with good prompts and bad retrieval

An HR policy assistant scored 74% on a 150-question test set despite a careful grounded-answer prompt. Labelling the supporting passages for each question showed recall@5 of only 79%: most failures were retrieval misses, not prompting problems. Questions used everyday words (“vacation”, “sick days”) while policies used formal ones (“annual leave”, “absence due to illness”), and many chunks never named the policy they came from.

The team added a query-rewriting step with a short vocabulary list, re-indexed with contextual descriptions on every chunk, combined keyword and embedding search, and reranked the top 40 with a model. Recall@5 rose to 95%, and end-to-end accuracy to 89%, without any change to the answering prompt. The remaining failures split evenly between real gaps in the policies (now answered with “not covered; contact HR”) and multi-part questions, which the decomposition step was then added to handle.

## Exercises

**8.1** A RAG system answers 20% of test questions wrongly. Describe how you would find out what share are retrieval misses, grounding failures and knowledge gaps.

**8.2** Write a query-rewriting prompt for a product-support assistant whose users often paste error messages along with a question.

**8.3** Why must a HyDE passage never be shown to the user as an answer?
