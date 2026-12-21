# Chapter 7: Data pipelines for AI systems


An AI system is only as good as the data flowing into it. Four flows need engineering: documents into the retrieval index, examples into fine-tuning, production logs into monitoring, and failures into the evaluation set. Each flow needs the same disciplines: clean inputs, privacy controls, deduplication, versioning and the ability to delete.

## 7.1 The standard stages

1. **Collect** with provenance: record source, timestamp, licence and owner for every item.
2. **Parse** to clean text and structure. Use layout-aware parsers for PDFs and keep tables as tables.
3. **Normalise** Unicode, whitespace and encodings, so identical content looks identical.
4. **Redact or tokenise personal data** that the downstream use does not need.
5. **Deduplicate,** both exact and near-duplicate.
6. **Filter for quality:** language, length, boilerplate, machine-generated spam, toxic content.
7. **Label or enrich:** categories, metadata, access-control lists, embeddings.
8. **Version and publish** an immutable snapshot that training and evaluation runs can reference by id.

## 7.2 Deduplication matters more than it looks

Duplicates waste index space, crowd out diverse retrieval results and, in training data, make models memorise and regurgitate text. Deduplicating training data reduces memorised output and lets models reach the same quality with fewer training steps ([Lee et al., 2021](https://arxiv.org/abs/2107.06499)). Remove exact duplicates with a content hash. Remove near-duplicates with MinHash: represent each document as a set of word shingles, compute compact signatures, and treat documents with high estimated Jaccard similarity as duplicates. Always deduplicate your training data against your evaluation data, or your scores will be inflated.

## 7.3 A small pipeline

This example normalises text, redacts emails, card numbers and phone numbers, and drops near-duplicates with MinHash. The pairwise comparison is O(n²) for clarity; at scale, use locality-sensitive hashing (LSH) banding, which libraries such as datasketch provide. **Tested**:

```python
"""Normalise, redact PII and near-duplicate filter with MinHash (pure Python)."""
import hashlib, re, unicodedata

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[ .-]?)?(?:\(?\d{3}\)?[ .-]?)\d{3}[ .-]?\d{4}(?!\d)")
CARD  = re.compile(r"\b(?:\d[ -]?){13,16}\b")

def normalise(t: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t)).strip()

def redact(t: str) -> str:
    t = EMAIL.sub("[EMAIL]", t)
    t = CARD.sub("[CARD]", t)      # before phones, so long digit runs are cards
    return PHONE.sub("[PHONE]", t)

def shingles(t: str, k: int = 5) -> set[str]:
    w = t.lower().split()
    return {" ".join(w[i:i + k]) for i in range(max(len(w) - k + 1, 1))}

def minhash(s: set[str], n: int = 128) -> list[int]:
    return [min(int.from_bytes(hashlib.blake2b(f"{i}:{x}".encode(), digest_size=8).digest(), "big")
                for x in s) for i in range(n)]

def similarity(a: list[int], b: list[int]) -> float:
    return sum(x == y for x, y in zip(a, b)) / len(a)

def dedup(docs: list[str], threshold: float = 0.8) -> list[str]:
    kept, sigs = [], []
    for d in docs:   # O(n^2) for clarity; use LSH banding (e.g. the datasketch library) at scale
        s = minhash(shingles(d))
        if all(similarity(s, k) < threshold for k in sigs):
            kept.append(d); sigs.append(s)
    return kept

if __name__ == "__main__":
    raw = ["Contact jo@example.com or 555-123-4567 about card 4111 1111 1111 1111.",
           "The quick brown fox jumps over the lazy dog near the river bank today.",
           "The quick brown fox jumps over the lazy dog near the river bank today!",
           "A completely different sentence about vector databases and retrieval."]
    clean = [redact(normalise(d)) for d in raw]
    print(clean[0]); assert "[EMAIL]" in clean[0] and "[CARD]" in clean[0] and "[PHONE]" in clean[0]
    out = dedup(clean); print(len(out), "kept"); assert len(out) == 3
```

Regular expressions catch well-formatted identifiers and miss names, addresses and free-text details. In production, combine patterns with a named-entity recognition model or a dedicated PII detection service, and measure its recall on your own data.

## 7.4 Keeping the retrieval index in sync

- Process changes incrementally, keyed by a stable document id and a content hash, so unchanged documents are not re-embedded.
- Propagate deletions and permission changes promptly. A document removed at the source but still retrievable is both a correctness bug and a privacy incident.
- Re-embed everything when you change the embedding model, into a new index, and switch over only after the retrieval evaluation passes.
- Store the parser version, chunker settings and embedding model id with each chunk.

## 7.5 Versioning and lineage

Every trained model and every evaluation result should point to the exact data snapshot it used. Snapshot datasets immutably (a content-addressed store, a lakehouse table format with time travel, or a data versioning tool), and keep a short data card for each: sources, collection dates, filters applied, known gaps and licence terms. When a user asks for their data to be erased, lineage tells you which indexes, datasets and models it reached.

## 7.6 Treat external data as untrusted

Anyone who can edit a source you ingest can try to influence your system. Poisoning web-scale training data is practical at low cost, for example by buying expired domains that datasets still reference ([Carlini et al., 2023](https://arxiv.org/abs/2302.10149)). For retrieval, a single planted document can carry instructions for the model (Chapter 11). Prefer sources you control or trust, pin snapshots with integrity hashes, and log where each retrieved passage came from.
