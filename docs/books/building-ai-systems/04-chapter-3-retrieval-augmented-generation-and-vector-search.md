# Chapter 3: Retrieval-augmented generation and vector search


Retrieval-augmented generation (RAG) gives a model the right facts at question time, so it answers from your data instead of from memory. The idea was formalised by [Lewis et al. (2020)](https://arxiv.org/abs/2005.11401). In practice, most RAG quality problems are retrieval problems: if the right passage is not in the context, no prompt can fix the answer.

## 3.1 When to use RAG

| Need | Best tool |
| --- | --- |
| Answers from a large or changing body of documents | RAG |
| A small, stable reference that fits comfortably in context | Put it in the prompt and cache it (Chapter 10) |
| A new style, format or skill the model lacks | Fine-tuning (Chapter 5) |
| Live data such as prices, orders or account state | Tool calls to the system of record (Chapter 4) |
| Citations users can check | RAG with source ids in the output |

## 3.2 The pipeline

1. **Ingest and parse.** Extract clean text from PDFs, HTML, slides and tables. Keep structure: headings, lists, table rows. Parsing quality caps everything downstream.
2. **Chunk.** Split into passages small enough to be specific and large enough to stand alone. A good default is 200 to 500 tokens with 10 to 20 percent overlap, split on headings and paragraphs rather than fixed character counts. Prepend the document title and section heading to each chunk so it carries its context.
3. **Embed.** Convert each chunk to a vector with an embedding model. Bi-encoder sentence embeddings ([Reimers and Gurevych, 2019](https://arxiv.org/abs/1908.10084)) make this fast. Matryoshka-trained embeddings can be truncated to fewer dimensions with modest quality loss, cutting storage and search cost ([Kusupati et al., 2022](https://arxiv.org/abs/2205.13147)).
4. **Index.** Store vectors in an approximate nearest-neighbour index. HNSW graphs ([Malkov and Yashunin, 2016](https://arxiv.org/abs/1603.09320)) are the common default. If you already run PostgreSQL, the pgvector extension supports HNSW and IVFFlat indexes alongside your relational data ([pgvector](https://github.com/pgvector/pgvector)).
5. **Retrieve.** Run lexical and dense search together and fuse the results (Section 3.3). Apply metadata filters such as product, date and, critically, the user’s access rights.
6. **Rerank.** Rescore the top 20 to 100 candidates with a stronger model, such as a cross-encoder or a late-interaction model like ColBERT ([Khattab and Zaharia, 2020](https://arxiv.org/abs/2004.12832)). Keep the best 3 to 10.
7. **Generate with citations.** Put the passages in delimited source blocks with ids, instruct the model to cite ids and to say when the sources do not contain the answer.

## 3.3 Hybrid search

Dense embeddings capture meaning (“refund” matches “money back”). Lexical search such as BM25 catches exact terms that embeddings blur: product codes, error messages, names. Run both and merge the rankings with reciprocal rank fusion (RRF), which needs no score calibration and works well in practice ([Cormack et al., SIGIR 2009](https://doi.org/10.1145/1571941.1572114)). Each document’s fused score is the sum of 1 / (k + rank) over the rankings, with k = 60 by convention.

The example below implements chunking, BM25, dense retrieval and RRF from scratch. It uses a feature-hashing embedder as a stand-in so it runs offline; in production, call a real embedding model. **Tested**:

```python
"""Chunking, BM25, dense retrieval and reciprocal rank fusion."""
import math, re, hashlib
from collections import Counter
import numpy as np

def chunk(text: str, max_words: int = 80, overlap: int = 20) -> list[str]:
    words = text.split()
    step = max_words - overlap
    return [" ".join(words[i:i + max_words]) for i in range(0, max(len(words) - overlap, 1), step)]

def tokenize(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())

class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.toks = [tokenize(d) for d in docs]
        self.k1, self.b = k1, b
        self.avgdl = sum(map(len, self.toks)) / len(self.toks)
        df = Counter(t for doc in self.toks for t in set(doc))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
    def scores(self, query: str) -> list[float]:
        q = tokenize(query); out = []
        for doc in self.toks:
            tf = Counter(doc); s = 0.0
            for t in q:
                if t in tf:
                    s += self.idf[t] * tf[t] * (self.k1 + 1) / (
                        tf[t] + self.k1 * (1 - self.b + self.b * len(doc) / self.avgdl))
            out.append(s)
        return out

def embed(texts: list[str], dim: int = 256) -> np.ndarray:
    """Feature-hashing bag of words + bigrams, L2-normalised. Placeholder only."""
    m = np.zeros((len(texts), dim))
    for i, t in enumerate(texts):
        toks = tokenize(t)
        for g in toks + [a + "_" + b for a, b in zip(toks, toks[1:])]:
            h = int(hashlib.md5(g.encode()).hexdigest(), 16)
            m[i, h % dim] += 1 if (h >> 8) % 2 else -1
    return m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)

def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal rank fusion (Cormack et al., SIGIR 2009)."""
    score = Counter()
    for r in rankings:
        for rank, doc_id in enumerate(r):
            score[doc_id] += 1 / (k + rank + 1)
    return [d for d, _ in score.most_common()]

def hybrid_search(query: str, chunks: list[str], top_k: int = 3) -> list[int]:
    bm = BM25(chunks).scores(query)
    lexical = sorted(range(len(chunks)), key=lambda i: -bm[i])
    sims = embed(chunks) @ embed([query])[0]
    dense = list(np.argsort(-sims))
    return rrf([lexical[:20], [int(i) for i in dense[:20]]])[:top_k]

def build_prompt(query: str, chunks: list[str], ids: list[int]) -> str:
    ctx = "\n".join(f'<source id="{i}">{chunks[i]}</source>' for i in ids)
    return (f"Answer using only the sources. Cite source ids like [2]. "
            f"If the sources do not contain the answer, say so.\n{ctx}\n\nQuestion: {query}")

if __name__ == "__main__":
    docs = ["Refunds are issued within 14 days of a return being received at our warehouse.",
            "Our office is closed on public holidays; support chat remains open.",
            "To reset your password, open Settings, choose Security, then Reset password.",
            "Shipping to Canada takes 5 to 8 business days with tracked delivery."]
    ids = hybrid_search("how long do refunds take", docs)
    print(ids); assert ids[0] == 0
    print(build_prompt("how long do refunds take", docs, ids)[:160])
    assert len(chunk(" ".join(["w"] * 200), 80, 20)) == 3
```

## 3.4 Improving retrieval

- **Query rewriting.** Turn a conversational follow-up (“what about Canada?”) into a standalone query using the chat history before searching.
- **Hypothetical document embeddings (HyDE).** Have a model draft a plausible answer and search with its embedding, which often sits closer to real answer passages than the question does ([Gao et al., 2022](https://arxiv.org/abs/2212.10496)).
- **Contextual chunk headers.** Add the document title, section path and date to every chunk before embedding.
- **Parent-child retrieval.** Search small chunks for precision, then pass the surrounding larger section to the model for context.
- **Fine-tune the embedder** on your query-passage pairs when off-the-shelf models miss domain vocabulary.

## 3.5 Access control belongs in retrieval

Filter by the requesting user’s permissions inside the search query, before anything reaches the model. Never retrieve everything and ask the model to withhold what the user may not see: a model cannot be trusted to keep a secret that is in its context. Store an access-control list with each chunk and keep it in sync with the source system, including deletions.

## 3.6 Evaluating RAG

Evaluate the two halves separately so you know which one to fix.

| Stage | Metric | What it tells you |
| --- | --- | --- |
| Retrieval | Recall@k: is a relevant passage in the top k? | Whether the answer was available to the model |
| Retrieval | Mean reciprocal rank (MRR) | How high the first relevant passage ranks |
| Generation | Faithfulness: is every claim supported by the sources? | Hallucination beyond the context |
| Generation | Answer correctness against a reference | End-to-end usefulness |
| Generation | Citation accuracy | Whether cited ids actually support the claim |

Frameworks such as Ragas automate faithfulness and relevance scoring with model-based judges ([Es et al., 2023](https://arxiv.org/abs/2309.15217)). Calibrate any model judge against human labels before trusting it (Chapter 6).

## 3.7 Common failures

- Chunks that split a table or a procedure in half, so no single chunk answers the question.
- Stale indexes: documents updated or deleted at the source but not re-embedded.
- Duplicate near-identical documents crowding out diverse results (deduplicate at ingest, Chapter 7).
- Too many passages: long contexts dilute attention and raise cost. More is not always better ([Liu et al., 2023](https://arxiv.org/abs/2307.03172)).
- Mixing embedding models: query and documents must be embedded with the same model and version.
