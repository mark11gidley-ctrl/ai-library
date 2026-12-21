# Chapter 3. Cleaning, Deduplication and Filtering at Scale


Raw data is mostly unusable: a typical web crawl is dominated by boilerplate, duplicates, spam and machine-generated pages. Cleaning makes data parseable, deduplication removes repeated content, and filtering removes what you do not want the model to learn. Done well, these steps improve quality and cut compute at the same time.

## 3.1 A standard pipeline

Run cheap, high-yield steps first so expensive steps see less data.

1. **Parse and extract:** decode bytes, detect encoding, extract main content from HTML, PDF or markup.
2. **Normalize:** Unicode normalization (NFKC for matching), whitespace, line endings. Keep the original alongside the normalized copy.
3. **URL and exact dedup:** drop repeated URLs and byte-identical or normalized-identical documents.
4. **Language identification:** route or drop by language, for example with a [fastText](https://arxiv.org/abs/1607.01759) classifier.
5. **Heuristic quality filters:** length, symbol ratios, repetition, stop-word presence.
6. **Near-duplicate removal:** MinHash LSH across the whole corpus.
7. **Content filters:** personal data, toxicity, adult content, known-bad domains.
8. **Model-based quality scoring:** classifiers that rank documents by usefulness (Chapter 5).
9. **Decontamination:** remove overlap with evaluation sets (Chapter 9).

Log how many documents and tokens each step removes. A step that suddenly removes twice as much as last month is usually a bug, not a change in the web.

## 3.2 Why deduplication matters

[Lee et al. (2022)](https://arxiv.org/abs/2107.06499) found a single 61-word English sentence repeated over 60,000 times in C4. After exact-substring and near-duplicate removal, their models emitted memorized training text about ten times less often and reached the same or better accuracy in fewer training steps. Duplicates waste compute, increase memorization (a privacy and copyright risk) and inflate evaluation scores when copies leak into test sets.

Deduplication works at several granularities:

| Level | Method | Catches | Cost |
| --- | --- | --- | --- |
| URL | Canonicalize and hash | Same page crawled twice | Very low |
| Exact document | Hash of normalized text | Mirrors, reposts | Low |
| Exact substring | Suffix array over the corpus | Repeated paragraphs, boilerplate, licenses | High memory |
| Line or paragraph | Hash each line, drop lines seen too often | Navigation menus, footers | Low |
| Near-duplicate | MinHash LSH over shingles | Small edits, templated pages | Moderate |
| Semantic | Embedding clustering, e.g. [SemDeDup](https://arxiv.org/abs/2303.09540) | Paraphrases, same content in new words | High |

## 3.3 MinHash and locality-sensitive hashing

Two documents are near-duplicates if the **Jaccard similarity** of their shingle sets (for example, word 5-grams) is high. Comparing every pair is impossible at billions of documents. [Broder (1997)](https://doi.org/10.1109/SEQUEN.1997.666900) showed that the probability two sets share the same minimum hash under a random permutation equals their Jaccard similarity. A signature of k such minimums estimates Jaccard, and **LSH** splits signatures into b bands of r rows so that only documents sharing at least one identical band are compared. The chance two documents become candidates is 1 − (1 − s^r)^b for similarity s, an S-curve you tune by choosing b and r.

```python
import hashlib, re, unicodedata
from datasketch import MinHash, MinHashLSH

docs = {
    "a": "The quick brown fox jumps over the lazy dog near the river bank today.",
    "b": "The quick brown fox jumps over the lazy dog near the river bank today!",
    "c": "the  QUICK brown fox jumps over the lazy dog near the river bank, today.",
    "d": "The quick brown fox leaps over a lazy dog close to the river bank today.",
    "f": "The quick brown fox jumps over the lazy dog near the river bank today. Photo: staff.",
    "e": "Gradient descent updates parameters in the direction of the negative gradient.",
}

def normalize(text):
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[^\w\s]", "", text)
    return re.sub(r"\s+", " ", text).strip()

# 1) Exact dedup on normalized text
seen, exact_kept = set(), []
for key, text in docs.items():
    h = hashlib.sha256(normalize(text).encode()).hexdigest()
    if h not in seen:
        seen.add(h)
        exact_kept.append(key)
print("after exact dedup:", exact_kept)

# 2) Near-dup with MinHash over word 3-gram shingles
def minhash(text, num_perm=128):
    words = normalize(text).split()
    m = MinHash(num_perm=num_perm, seed=1)
    for i in range(len(words) - 2):
        m.update(" ".join(words[i:i + 3]).encode())
    return m

lsh = MinHashLSH(threshold=0.5, num_perm=128)
near_kept = []
for key in exact_kept:
    m = minhash(docs[key])
    if lsh.query(m):  # a similar document is already kept
        continue
    lsh.insert(key, m)
    near_kept.append(key)
print("after near-dup:", near_kept)
```

With datasketch 2.0 this prints `['a', 'd', 'f', 'e']` after exact dedup (b and c normalize to a) and `['a', 'd', 'e']` after near-dup (f is a with a caption appended). Document d survives: it is a paraphrase with estimated Jaccard of only 0.27, which is the job of semantic dedup. Production settings commonly use 5-gram shingles, 128 to 256 permutations and thresholds around 0.7 to 0.8; tune on a hand-labeled sample of pairs from your own data.

## 3.4 Heuristic quality filters

[Rae et al. (2021)](https://arxiv.org/abs/2112.11446) (Gopher) published a widely copied set of rules: keep documents of 50 to 100,000 words with mean word length 3 to 10 characters, a symbol-to-word ratio under 0.1, at most 90% of lines starting with a bullet, at least 80% of words containing a letter, and at least two common English stop words. Rules like these are cheap and transparent and remove the worst spam and boilerplate.

```python
import re

def gopher_style_checks(text):
    words = text.split()
    n = len(words)
    lines = [l for l in text.splitlines() if l.strip()]
    mean_len = sum(len(w) for w in words) / n if n else 0
    symbols = text.count("#") + text.count("...") + text.count("\u2026")
    alpha_share = sum(bool(re.search(r"[A-Za-z]", w)) for w in words) / n if n else 0
    bullets = sum(l.lstrip().startswith(("-", "*", "\u2022")) for l in lines) / len(lines) if lines else 0
    return {
        "word_count_ok": 50 <= n <= 100_000,
        "mean_word_length_ok": 3 <= mean_len <= 10,
        "symbol_ratio_ok": (symbols / n if n else 1) < 0.1,
        "alpha_words_ok": alpha_share >= 0.8,
        "bullet_lines_ok": bullets <= 0.9,
    }
```

Run on a three-sentence article repeated three times, all checks pass; on a string of hashtags, `symbol_ratio_ok` fails. Two cautions: heuristics tuned on English misfire on other languages and on code, and every rule removes some legitimate content, often disproportionately from dialects and minority communities ([Dodge et al., 2021](https://arxiv.org/abs/2104.08758) show C4’s blocklist removed text about and by LGBTQ+ people and in African American English at higher rates). Audit what each filter removes, not just how much.

## 3.5 Content filters

- **Domain lists:** block known spam, malware and adult domains; allow-list trusted sources.
- **Toxicity and adult-content classifiers:** use thresholds, not hard bans on words, and check false positives on identity terms.
- **Personal data:** detect and remove or mask emails, phone numbers, ID numbers and addresses (Chapter 11).
- **Benchmark text:** remove evaluation sets (Chapter 9).

## 3.6 Running at scale

At terabyte scale, the hard parts are engineering: memory for dedup indices, skew (a few huge domains), and restartability. Common choices are Apache Spark, Ray or Dask for distributed compute, and purpose-built toolkits such as Hugging Face’s datatrove, AI2’s Dolma toolkit and NVIDIA’s NeMo Curator. Practical rules:

- Shard by a stable hash of the document ID so reruns are deterministic.
- Write each stage’s output and removal log separately, so you can change one filter without rerunning the crawl.
- Use Bloom filters for exact-hash membership when the hash set exceeds memory, accepting a tiny false-positive rate.
- Sample removed documents at every stage and have a person read 100 of them before trusting a new filter.

## Summary

- Order the pipeline cheap to expensive, and log what each step removes.
- Deduplicate at several levels; duplicates waste compute and raise memorization.
- MinHash LSH finds near-copies efficiently; paraphrases need semantic methods.
- Heuristic and classifier filters remove disproportionately from some groups, so audit what they drop.

## Exercises

1. Derive the candidate probability 1 − (1 − s^r)^b and plot it for b = 20, r = 5. At what similarity is it 50%?
2. Run the Gopher-style checks on 100 pages in a non-English language. Which rules misfire?

## Reading list

- Broder (1997), *On the Resemblance and Containment of Documents*.
- Lee et al. (2022), *Deduplicating Training Data Makes Language Models Better*, ACL.
- Rae et al. (2021), *Scaling Language Models: Methods, Analysis and Insights from Training Gopher*.
- Dodge et al. (2021), *Documenting Large Webtext Corpora: A Case Study on the Colossal Clean Crawled Corpus*, EMNLP.
- Abbas et al. (2023), *SemDeDup: Data-efficient learning at web-scale through semantic deduplication*.
