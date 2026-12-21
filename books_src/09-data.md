# Data for AI: A Practitioner’s Guide

Dec 19, 2026 · @Mark Gidley

## Preface

Models are built from data, and most of the work, cost and risk in a real AI project sits in the data. This book teaches how to collect, clean, label, curate, audit, document, protect and license the data that AI systems learn from, at every scale from a spreadsheet to a multi-trillion-token pretraining corpus.

### Who this book is for

- Students and engineers specializing in AI who already know basic machine learning and want to become the person who can be trusted with a dataset.
- Researchers who need rigorous evaluation sets and want to avoid contamination and leakage.
- Product, policy and legal readers who need to understand what data decisions commit an organization to.

You should be comfortable with Python, basic probability and the train/validation/test idea. The companion *Mathematics for AI* workbook covers the math used here; *Building AI Systems* covers serving and operations; *AI Safety and Governance* covers the regulatory picture in breadth. This book stays on the data itself.

### How the book is organized

1. **Foundations (Chapters 1 to 2):** why data dominates outcomes and where data comes from.
2. **Making data usable (Chapters 3 to 4):** cleaning, deduplication, filtering and labeling.
3. **Data for large models (Chapters 5 to 7):** pretraining corpora, synthetic data, and data for fine-tuning and preference learning.
4. **Trustworthy data (Chapters 8 to 10):** quality and bias audits, contamination and leakage, versioning and documentation.
5. **Obligations (Chapters 11 to 12):** privacy, licensing, copyright and consent.
6. **Modalities (Chapter 13):** what changes for code, images, audio, video, tabular, time series and robotics data.

Each chapter ends with a summary, exercises and a reading list. The appendices hold checklists you can copy into real projects, a glossary and the full reference list.

### Conventions

- **Code** is Python 3.10 or later. Snippets use only the standard library or widely used packages (NumPy, scikit-learn, pandas, datasketch) and were run before inclusion unless marked *sketch*.
- **Citations** name real, published work. Where a claim rests on news reporting or a source I could not open, it is marked **\[unverified\]** or **\[news report\]**.
- **Legal content** describes the situation as of December 2026. It is an orientation for engineers, not legal advice, and the law in this area changes month to month.
- **Numbers** about specific datasets (token counts, sizes) are taken from the papers that released them and are dated by that paper.

## Chapter 1. Why Data Matters

For a fixed model architecture and compute budget, the data you train on is the largest lever you control over quality, cost, safety and legal risk. Architectures converge and are widely published; datasets, and the judgment that built them, are what separate systems.

### 1.1 Data-centric AI

*Model-centric* work holds the dataset fixed and iterates on the model. *Data-centric* work holds the model fixed and iterates on the data: fixing labels, rebalancing coverage, removing duplicates, sharpening guidelines, adding the hard cases. Andrew Ng popularized the term in 2021; [Zha et al. (2023)](https://arxiv.org/abs/2303.10158) survey the field and split it into training-data development, inference-data development and data maintenance.

The case for data-centric work rests on three observations:

- **Data problems compound silently.** [Sambasivan et al. (2021)](https://dl.acm.org/doi/10.1145/3411764.3445518) interviewed 53 practitioners on high-stakes projects and found that 92% had experienced at least one *data cascade*: a data issue upstream that caused harm downstream, often discovered late.
- **Benchmarks themselves are noisy.** [Northcutt, Athalye and Mueller (2021)](https://arxiv.org/abs/2103.14749) estimated an average of at least 3.3% label errors across the test sets of 10 widely used benchmarks, enough to change which model ranks first.
- **Curation beats raw volume.** Models trained on filtered, higher-quality text consistently beat models trained on more unfiltered text at the same compute; Chapter 5 gives the evidence from FineWeb, DataComp-LM and the *phi* series.

### 1.2 Data and scaling

Scaling-law work made data a first-class budget item. [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361) showed loss falling as a power law in parameters, data and compute. [Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) (“Chinchilla”) found that compute-optimal training scales parameters and tokens roughly equally, about 20 tokens per parameter, implying earlier large models were undertrained on data.

Three refinements matter in practice:

- **Data is finite.** [Villalobos et al. (2024)](https://arxiv.org/abs/2211.04325) estimate the stock of public human-generated text at roughly 300 trillion tokens and project it could be fully used by frontier training between 2026 and 2032. This drives interest in repetition, synthetic data (Chapter 6) and other modalities.
- **Repetition has limits.** [Muennighoff et al. (2023)](https://arxiv.org/abs/2305.16264) found that up to about 4 epochs of repeated data is nearly as good as fresh data, with returns falling off sharply after that.
- **Pruning can bend the curve.** [Sorscher et al. (2022)](https://arxiv.org/abs/2206.14486) showed, in theory and on vision benchmarks, that selecting informative examples can beat power-law scaling, provided you have a good pruning metric.

### 1.3 The data lifecycle

Every dataset in this book passes through the same stages. Each later chapter takes one stage in depth.

1. **Specify:** write down the task, the population the model will serve, and what a good example looks like.
2. **Source and collect** (Chapter 2): crawl, license, log or measure.
3. **Clean, deduplicate and filter** (Chapters 3 and 5).
4. **Label or generate** (Chapters 4, 6 and 7).
5. **Audit** for quality, coverage, bias and contamination (Chapters 8 and 9).
6. **Version, document and govern** (Chapter 10), under privacy and licensing constraints (Chapters 11 and 12).
7. **Train, evaluate, monitor**, then feed failures back into step 1.

The loop in step 7 is the point. Production data drifts, users find failure modes, and laws change. A dataset is a maintained asset, not a one-off deliverable.

### 1.4 Worked example: label noise versus model choice

The snippet below trains the same logistic regression on the scikit-learn digits dataset while corrupting a growing share of training labels. Nothing about the model changes.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
rng = np.random.default_rng(0)

def with_label_noise(labels, rate):
    noisy = labels.copy()
    flip = rng.random(len(labels)) < rate
    noisy[flip] = rng.integers(0, 10, flip.sum())  # random label, sometimes still correct
    return noisy

for rate in [0.0, 0.1, 0.2, 0.4]:
    model = LogisticRegression(max_iter=2000).fit(X_tr, with_label_noise(y_tr, rate))
    print(f"label noise {rate:.0%}: test accuracy {model.score(X_te, y_te):.3f}")
```

On scikit-learn 1.10 this printed 0.961, 0.898, 0.878 and 0.881. Ten percent random label noise cost about six points of accuracy, more than the gap between many competing architectures on this task. Noise in real datasets is rarely uniform: it clusters on hard, ambiguous or minority examples, so its real cost is usually concentrated where you can least afford it.

### 1.5 Where the cost and risk sit

| Concern | Where data decides it | Chapter |
| --- | --- | --- |
| Accuracy | Label quality, coverage of hard cases, deduplication | 3, 4, 8 |
| Honest evaluation | Clean, uncontaminated, representative test sets | 9 |
| Fairness | Who is represented and how they are labeled | 8 |
| Safety | Toxic, dangerous or private content in training data | 3, 5, 11 |
| Legal exposure | Source licenses, consent, personal data | 11, 12 |
| Reproducibility | Versioning, lineage, documentation | 10 |

### Summary

- With architecture and compute fixed, data is the main lever on quality, and data problems compound silently.
- Compute-optimal training needs on the order of 20 tokens per parameter, and the public human text stock is finite.
- Treat a dataset as a maintained asset that moves through a repeating lifecycle.

### Exercises

1. Rerun the worked example with noise applied only to digits 3, 5 and 8. How does per-class accuracy change?
2. Pick a dataset you use. Write the one-paragraph *specification* from step 1 of the lifecycle. What does it reveal that you had not written down?

### Reading list

- Sambasivan et al. (2021), *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI*, CHI.
- Zha et al. (2023), *Data-centric Artificial Intelligence: A Survey*.
- Hoffmann et al. (2022), *Training Compute-Optimal Large Language Models*.
- Villalobos et al. (2024), *Will we run out of data? Limits of LLM scaling based on human-generated data*.

## Chapter 2. Sourcing and Collection

How you collect data fixes its ceiling: no later cleaning can add a population you never sampled, recover consent you never asked for, or restore a timestamp you never logged. Decide what you need, where it legitimately comes from, and what you will record about it before collecting a single example.

### 2.1 Start with a collection specification

Write one page before collecting. It should answer:

- **Task and unit:** what one example is (a document, a click session, a 10-second audio clip) and what the label or target is.
- **Target population:** who and what the deployed model will see. Every gap between this and your sample is a future failure.
- **Volume and budget:** how many examples, at what cost per example, by when.
- **Provenance fields:** source URL or device ID, collection time, license or consent basis, collector version.
- **Exclusions:** content you must not collect (personal data you have no basis for, minors’ data, sites that opt out).

### 2.2 Source types compared

| Source | Typical scale | Main strengths | Main risks |
| --- | --- | --- | --- |
| Web crawls | Billions of pages | Breadth, diversity, low cost per token | Quality, duplication, personal data, licensing, opt-outs |
| Licensed corpora | Thousands to millions of items | Clear rights, often high quality | Cost, narrow coverage, contract limits on use |
| Public APIs | Varies | Structured, fresh | Terms of service, rate limits, revocation |
| Sensors and devices | Continuous streams | Real-world signal, rich metadata | Calibration drift, synchronization, privacy |
| User and product data | Millions of interactions | Matches the deployment distribution | Consent, purpose limits, feedback loops |
| Human-created to order | Hundreds to millions | Exactly targeted | Cost, annotator effects (Chapter 4) |
| Synthetic | Unlimited | Cheap, controllable | Distribution shift, collapse (Chapter 6) |

### 2.3 Web crawls

Most large text corpora start from [Common Crawl](https://commoncrawl.org/), a nonprofit that has published regular web crawls since 2008. Each crawl ships in three formats: **WARC** (raw HTTP responses), **WAT** (metadata and links) and **WET** (extracted plain text). Serious pipelines start from WARC and run their own text extraction, because WET extraction keeps boilerplate and loses structure; Chapter 5 shows the measured gains.

If you run your own crawler:

- **Honor robots.txt.** The protocol was standardized as [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309) in 2022. Many sites now name AI crawlers specifically, such as OpenAI’s `GPTBot` or Google’s `Google-Extended` token.
- **Identify yourself** with a descriptive user agent and a contact page.
- **Rate-limit** per host and respect `Crawl-delay` where given.
- **Record the robots.txt and terms you saw**, with a timestamp. Permissions change, and you will need to show what applied when you collected.

```python
from urllib.robotparser import RobotFileParser

robots_txt = """
User-agent: GPTBot
Disallow: /

User-agent: *
Crawl-delay: 5
Disallow: /private/
"""

rp = RobotFileParser()
rp.parse(robots_txt.splitlines())
for agent in ["GPTBot", "ExampleResearchBot"]:
    for path in ["https://example.org/articles/1", "https://example.org/private/x"]:
        print(agent, path, rp.can_fetch(agent, path))
print("crawl delay:", rp.crawl_delay("ExampleResearchBot"))
```

This prints `False` for both GPTBot paths, `True` then `False` for the research bot, and a crawl delay of 5. In production, fetch robots.txt once per host, cache it with its fetch time, and store that copy alongside your crawl.

The open web is closing. [Longpre et al. (2024)](https://arxiv.org/abs/2407.14933) audited 14,000 domains behind C4, RefinedWeb and Dolma and found that in a single year (2023 to 2024), robots.txt restrictions made about 5% of all C4 tokens, and 28% or more of tokens from the most actively maintained, critical sources, fully restricted. Counting terms-of-service restrictions, 45% of C4 was restricted. Plan for shrinking access and record permissions carefully; Chapter 12 covers the legal weight of these signals.

### 2.4 APIs and licensed data

APIs give structured, fresh data, but access is a contract. Read the terms for limits on machine learning use, storage duration, redistribution and deletion obligations. Licensed corpora (news archives, book collections, stock media, scientific publishers) offer clear rights in exchange for money and restrictions; the contract usually controls which models, products and territories may use the data and what happens at termination. Store the contract identifier with every record so you can find and remove the data if a license ends.

### 2.5 Sensors and devices

Sensor data fails in ways text does not:

- **Calibration drift:** two cameras or microphones of the same model produce measurably different data, and both change with age and temperature. Log device IDs and calibration versions.
- **Clock synchronization:** multimodal data (camera, LiDAR, IMU) is useless if timestamps disagree. Record the clock source and measured offsets.
- **Environmental coverage:** day and night, weather, geography, device models. Coverage gaps here are the main cause of field failures in perception systems.
- **Edge filtering:** on-device triggers that decide what gets uploaded silently shape your dataset. Version the trigger logic as carefully as the model.

### 2.6 User and product data

Interaction data best matches what a deployed model sees, and it carries the most obligations.

- **Design the logging up front.** Log the model input, output, model version, the user action that followed, and a pseudonymous user ID. Missing fields cannot be recovered later.
- **Purpose and consent.** Under laws such as the GDPR, data collected for one purpose cannot simply be reused for training. Record the legal basis per record (Chapter 11).
- **Feedback loops.** A recommender trained on clicks it caused learns its own biases. Keep a small randomized exploration slice so you can estimate what users would have done otherwise.
- **Implicit labels are proxies.** A click is not satisfaction and a skipped song is not dislike. Validate proxies against a small set of explicit judgments.

### 2.7 Sampling and selection bias

Every collection method selects. Crawls overrepresent English, well-linked sites and recent pages. Opt-in programs overrepresent enthusiasts. Sensor fleets overrepresent where the fleet drives. Measure your sample against the target population on the dimensions that matter (language, region, device, demographic group where lawful), and use stratified collection to fill gaps rather than hoping volume will.

### Summary

- Write a collection specification, including provenance fields, before collecting.
- Crawl politely: honor robots.txt, identify yourself, rate-limit, and archive the permissions you saw.
- Access to the open web is shrinking quickly; licensed and first-party data are growing in importance.
- User data best matches deployment but needs consent, purpose limits and protection against feedback loops.

### Exercises

1. Fetch the robots.txt of five news sites. Which AI crawlers does each block?
2. Draft the provenance schema (field names and types) for a dataset of customer-support conversations.

### Reading list

- Longpre et al. (2024), *Consent in Crisis: The Rapid Decline of the AI Data Commons*.
- IETF RFC 9309 (2022), *Robots Exclusion Protocol*.
- Sambasivan et al. (2021), *Data Cascades in High-Stakes AI*.

## Chapter 3. Cleaning, Deduplication and Filtering at Scale

Raw data is mostly unusable: a typical web crawl is dominated by boilerplate, duplicates, spam and machine-generated pages. Cleaning makes data parseable, deduplication removes repeated content, and filtering removes what you do not want the model to learn. Done well, these steps improve quality and cut compute at the same time.

### 3.1 A standard pipeline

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

### 3.2 Why deduplication matters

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

### 3.3 MinHash and locality-sensitive hashing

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

### 3.4 Heuristic quality filters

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

### 3.5 Content filters

- **Domain lists:** block known spam, malware and adult domains; allow-list trusted sources.
- **Toxicity and adult-content classifiers:** use thresholds, not hard bans on words, and check false positives on identity terms.
- **Personal data:** detect and remove or mask emails, phone numbers, ID numbers and addresses (Chapter 11).
- **Benchmark text:** remove evaluation sets (Chapter 9).

### 3.6 Running at scale

At terabyte scale, the hard parts are engineering: memory for dedup indices, skew (a few huge domains), and restartability. Common choices are Apache Spark, Ray or Dask for distributed compute, and purpose-built toolkits such as Hugging Face’s datatrove, AI2’s Dolma toolkit and NVIDIA’s NeMo Curator. Practical rules:

- Shard by a stable hash of the document ID so reruns are deterministic.
- Write each stage’s output and removal log separately, so you can change one filter without rerunning the crawl.
- Use Bloom filters for exact-hash membership when the hash set exceeds memory, accepting a tiny false-positive rate.
- Sample removed documents at every stage and have a person read 100 of them before trusting a new filter.

### Summary

- Order the pipeline cheap to expensive, and log what each step removes.
- Deduplicate at several levels; duplicates waste compute and raise memorization.
- MinHash LSH finds near-copies efficiently; paraphrases need semantic methods.
- Heuristic and classifier filters remove disproportionately from some groups, so audit what they drop.

### Exercises

1. Derive the candidate probability 1 − (1 − s^r)^b and plot it for b = 20, r = 5. At what similarity is it 50%?
2. Run the Gopher-style checks on 100 pages in a non-English language. Which rules misfire?

### Reading list

- Broder (1997), *On the Resemblance and Containment of Documents*.
- Lee et al. (2022), *Deduplicating Training Data Makes Language Models Better*, ACL.
- Rae et al. (2021), *Scaling Language Models: Methods, Analysis and Insights from Training Gopher*.
- Dodge et al. (2021), *Documenting Large Webtext Corpora: A Case Study on the Colossal Clean Crawled Corpus*, EMNLP.
- Abbas et al. (2023), *SemDeDup: Data-efficient learning at web-scale through semantic deduplication*.

## Chapter 4. Labeling and Annotation

A label is a human judgment frozen into data, and its quality is set by three things: how clearly the task is defined, who makes the judgment, and how disagreements are handled. Most labeling failures are specification failures, not worker failures.

### 4.1 Writing annotation guidelines

Good guidelines are a product you iterate on. A strong set contains:

- **Purpose:** what the labels will train or evaluate, in one paragraph.
- **Label definitions:** each class with a crisp definition, two or three positive examples and the most confusable negative examples.
- **Decision rules for edge cases:** ordered rules for ambiguous items ("if both bug and billing apply, choose the one the customer asks to fix first").
- **An escape hatch:** an "unsure" or "cannot judge" option, so annotators are not forced to guess.
- **Change log:** every rule change dated, so you can tell which labels used which version.

Pilot the guidelines on 50 to 200 items with several annotators, read every disagreement, and revise. Two or three pilot rounds usually raise agreement more than any later quality control.

### 4.2 Measuring agreement

Raw percent agreement overstates quality because annotators agree by chance. Chance-corrected coefficients fix this:

- **Cohen's kappa** ([Cohen, 1960](https://doi.org/10.1177/001316446002000104)): two annotators, categorical labels.
- **Fleiss' kappa:** a fixed number of annotators per item.
- **Krippendorff's alpha:** any number of annotators, missing data, and nominal, ordinal or interval labels. It is the most general choice.

```latex
\kappa = \frac{p_o - p_e}{1 - p_e}
```

Here p\_o is observed agreement and p\_e is agreement expected by chance from each annotator's label frequencies.

```python
import numpy as np
from sklearn.metrics import cohen_kappa_score

a = ["bug","bug","billing","other","bug","billing","other","other","bug","billing","bug","other"]
b = ["bug","billing","billing","other","bug","billing","bug","other","bug","billing","bug","bug"]
print(np.mean([x == y for x, y in zip(a, b)]), cohen_kappa_score(a, b))
```

This prints raw agreement 0.75 and kappa 0.62. [Landis and Koch (1977)](https://doi.org/10.2307/2529310) call 0.61 to 0.80 "substantial", but such labels are conventions, not laws. The right bar depends on the task: medical triage needs far more than sentiment does. Report the coefficient, the number of items and annotators, and the confusion between classes, which shows *where* people disagree.

Disagreement is also information. [Aroyo and Welty (2015)](https://doi.org/10.1609/aimag.v36i1.2564) argue that for subjective tasks (offensiveness, sentiment, relevance) there is no single truth, and averaging away disagreement discards signal. Consider keeping the full label distribution as a soft target.

### 4.3 Who labels

| Workforce | Strengths | Weaknesses | Good for |
| --- | --- | --- | --- |
| Domain experts | Accuracy on hard, specialist items | Expensive, slow, scarce | Medicine, law, code review, evaluation sets |
| Managed vendor teams | Training, consistency, QA processes | Cost, less domain depth | Large, stable labeling programs |
| Open crowdsourcing | Fast, cheap, diverse | Noise, low motivation, LLM use by workers | Simple, well-specified tasks with redundancy |
| LLM annotators | Very cheap, instant, consistent | Systematic biases, shared blind spots with the model being trained | Pre-labeling, triage, easy cases with human audit |
| Users (implicit) | Free, matches deployment | Proxy labels, feedback loops | Ranking, recommendation |

Evidence to know:

- [Snow et al. (2008)](https://aclanthology.org/D08-1027/) found that for several NLP tasks, combining the labels of a few non-expert crowd workers approached expert quality.
- [Gilardi, Alizadeh and Kubli (2023)](https://doi.org/10.1073/pnas.2305016120) reported ChatGPT beating crowd workers on several text-annotation tasks at a fraction of the cost.
- [Veselovsky, Ribeiro and West (2023)](https://arxiv.org/abs/2306.07899) estimated that 33% to 46% of crowd workers on one summarization task used LLMs, so "human" crowd labels may not be human.

Treat LLM labels as a strong baseline that still needs a human-labeled audit sample, and never let the model being evaluated label its own test set. Pay and treat annotators fairly: rushed, underpaid workers produce worse data, and exposure to harmful content requires wellbeing support.

### 4.4 Quality control

- **Gold questions:** seed items with known answers; flag annotators who fall below a threshold.
- **Redundancy:** label each item two to five times for noisy tasks, then aggregate.
- **Adjudication:** route disagreements to a senior annotator, and feed their reasoning back into the guidelines.
- **Drift checks:** re-label a fixed sample monthly; falling agreement signals fatigue or guideline drift.

### 4.5 Aggregating noisy labels

Majority vote treats every annotator as equally reliable. The [Dawid-Skene (1979)](https://doi.org/10.2307/2346806) model instead learns a confusion matrix per annotator with expectation-maximization, so reliable annotators count for more.

```python
import numpy as np

def dawid_skene(labels, n_classes, iters=50):
    """labels: (items, annotators) int array, -1 = missing. Returns item posteriors."""
    n_items, n_ann = labels.shape
    T = np.zeros((n_items, n_classes))
    for i in range(n_items):
        for j in range(n_ann):
            if labels[i, j] >= 0:
                T[i, labels[i, j]] += 1
    T /= T.sum(1, keepdims=True)  # start from soft majority vote
    for _ in range(iters):
        prior = T.mean(0)
        conf = np.full((n_ann, n_classes, n_classes), 1e-6)  # conf[j, true, given]
        for i in range(n_items):
            for j in range(n_ann):
                if labels[i, j] >= 0:
                    conf[j, :, labels[i, j]] += T[i]
        conf /= conf.sum(2, keepdims=True)
        logT = np.tile(np.log(prior), (n_items, 1))
        for i in range(n_items):
            for j in range(n_ann):
                if labels[i, j] >= 0:
                    logT[i] += np.log(conf[j, :, labels[i, j]])
        T = np.exp(logT - logT.max(1, keepdims=True))
        T /= T.sum(1, keepdims=True)
    return T

rng = np.random.default_rng(0)
truth = rng.integers(0, 2, 200)
acc = [0.95, 0.9, 0.85, 0.55, 0.55]  # two near-random annotators
L = np.array([[t if rng.random() < p else 1 - t for p in acc] for t in truth])
print(np.mean((L.sum(1) >= 3) == truth), np.mean(dawid_skene(L, 2).argmax(1) == truth))
```

In this simulation majority vote scored 0.955 and Dawid-Skene 0.975, because the model learned to discount the two near-random annotators. Gains are largest when annotator quality varies widely; the model can fail with very few labels per annotator.

### 4.6 Labeling less: active learning

Active learning lets the model choose which unlabeled items to label next ([Settles, 2009](https://burrsettles.com/pub/settles.activelearning.pdf)). Common strategies:

- **Uncertainty sampling:** label items where the model is least confident.
- **Query by committee:** label items where an ensemble disagrees most.
- **Diversity sampling:** pick items that cover the embedding space, so batches are not redundant.

In practice, combine uncertainty with diversity, keep a random slice for unbiased evaluation, and remember that actively selected data is not a random sample of anything: never use it alone as a test set.

### 4.7 Labeling without labelers: weak supervision

Weak supervision replaces hand labels with many noisy *labeling functions*: keyword rules, regular expressions, knowledge-base lookups, other models. [Snorkel (Ratner et al., 2017)](https://arxiv.org/abs/1711.10160) learns each function's accuracy and correlations without ground truth and outputs probabilistic labels to train a final model. It works best when experts can write rules faster than they can label, and when a small hand-labeled set is available to check the result.

### Summary

- Iterate on guidelines with pilots; most label noise is a specification problem.
- Report chance-corrected agreement and the confusion between classes, and treat disagreement on subjective tasks as signal.
- Match the workforce to the task; audit LLM and crowd labels with expert samples.
- Aggregate with annotator-aware models, and use active learning and weak supervision to label less.

### Exercises

1. Rerun the Dawid-Skene simulation with three near-random annotators out of five. When does it stop beating majority vote?
2. Write guidelines for labeling "toxic" comments. List the five edge cases you expect to cause most disagreement.

### Reading list

- Dawid and Skene (1979), *Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm*.
- Snow et al. (2008), *Cheap and Fast, But is it Good? Evaluating Non-Expert Annotations for Natural Language Tasks*.
- Aroyo and Welty (2015), *Truth Is a Lie: Crowd Truth and the Seven Myths of Human Annotation*.
- Settles (2009), *Active Learning Literature Survey*.
- Ratner et al. (2017), *Snorkel: Rapid Training Data Creation with Weak Supervision*.

## Chapter 5. Pretraining Data Curation for Large Models

At equal compute, a carefully filtered and mixed corpus beats a larger unfiltered one, and the open-data work of 2023 to 2024 showed exactly how large that gap is. Pretraining curation means choosing sources, extracting text, filtering for quality, deduplicating, and setting the mixture and schedule.

### 5.1 Landmark open corpora

| Corpus | Year | Size (as released) | What it taught the field |
| --- | --- | --- | --- |
| [C4](https://arxiv.org/abs/1910.10683) | 2019 | About 750 GB of English text | Simple heuristic cleaning of Common Crawl works; later audits showed what it removed |
| [The Pile](https://arxiv.org/abs/2101.00027) | 2020 | 825 GiB from 22 sources | Diverse, domain-specific sources (papers, code, law) improve breadth |
| [RefinedWeb](https://arxiv.org/abs/2306.01116) | 2023 | 600B tokens released of 5T extracted | Well-filtered, deduplicated web data alone can match curated mixtures |
| [Dolma](https://arxiv.org/abs/2402.00159) | 2024 | 3T tokens | A fully documented, open pipeline and toolkit |
| [FineWeb](https://arxiv.org/abs/2406.17557) | 2024 | 15T tokens from 96 Common Crawl snapshots | Each filtering choice validated by training ablation models |
| [DCLM](https://arxiv.org/abs/2406.11794) | 2024 | 240T-token pool; DCLM-Baseline subset | A controlled benchmark for comparing data recipes at fixed compute |

### 5.2 Text extraction is a quality decision

FineWeb’s ablations found that extracting text from raw WARC files with a dedicated extractor (trafilatura) produced better models than using Common Crawl’s own WET text, because WET keeps navigation menus and boilerplate. The lesson generalizes: for PDFs, code repositories and scientific papers, the parser often matters more than any later filter. Evaluate extractors by training small models, not by eyeballing output.

### 5.3 Model-based quality filtering

Heuristics (Chapter 3) remove junk. Classifiers select for *usefulness*.

- **Reference-similarity classifiers.** GPT-3’s data pipeline trained a classifier to separate curated reference text from raw Common Crawl and kept documents that looked more like the reference ([Brown et al., 2020](https://arxiv.org/abs/2005.14165)).
- **LLM-annotated educational value.** FineWeb-Edu used Llama-3-70B-Instruct to score about 450,000 web pages for educational value, trained a small classifier on those scores and applied it to the whole corpus, yielding a 1.3T-token subset that substantially improved knowledge and reasoning benchmarks such as MMLU and ARC.
- **Instruction-like positives.** DCLM’s best filter was a fastText classifier trained with instruction-style data (OpenHermes and Reddit ELI5 answers) as positives. DCLM-Baseline trained a 7B model to 64% five-shot MMLU on 2.6T tokens.

A minimal version of the idea:

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

pos = ["Photosynthesis converts light energy into chemical energy stored in glucose.",
       "A prime number has exactly two distinct positive divisors: one and itself.",
       "The French Revolution began in 1789 and transformed European politics.",
       "In statistics, the median is the middle value of an ordered sample."]
neg = ["CLICK HERE best deals cheap cheap buy now free shipping!!!",
       "login | register | cart (0) | wishlist | home > shop > sale",
       "lol omg u wont believe what happened next #viral #fyp",
       "Copyright 2024 all rights reserved privacy policy terms cookies"]
vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
clf = LogisticRegression().fit(vec.fit_transform(pos + neg), [1] * 4 + [0] * 4)

pool = ["The mitochondrion is the site of aerobic respiration in eukaryotic cells.",
        "buy now cheap deals free free free click here",
        "home > blog > page 2 | login | register"]
for score, doc in sorted(zip(clf.predict_proba(vec.transform(pool))[:, 1], pool), reverse=True):
    print(f"{score:.2f}  {doc}")
```

Even with eight training examples, the biology sentence ranks first (0.57 against 0.44 and 0.43). Real filters train on hundreds of thousands of examples and keep a top fraction, often 10% to 30%, chosen by ablation.

Three risks come with classifier filtering:

- **Homogenization:** a narrow positive set throws away informal, regional and creative writing. Mix in data from looser filters.
- **Benchmark targeting:** positives that resemble benchmark questions can raise scores without raising general ability. Check against held-out evaluations the filter never saw.
- **Bias inheritance:** an LLM annotator’s preferences become your corpus’s preferences. Audit removed data by language, dialect and topic (Chapter 8).

### 5.4 Mixtures and schedules

A corpus is a mixture of domains (web, code, books, papers, math, conversation, many languages), and the weights matter as much as the contents.

- **Temperature sampling.** Sample domain i with probability proportional to n\_i raised to a power alpha below 1, which up-weights small domains. Multilingual models such as XLM-R used alpha = 0.3 ([Conneau et al., 2020](https://arxiv.org/abs/1911.02116)).
- **Learned weights.** [DoReMi (Xie et al., 2023)](https://arxiv.org/abs/2305.10429) tunes domain weights with a small proxy model and reported 6.5 points higher average few-shot accuracy than The Pile’s default weights, reaching baseline accuracy with 2.6 times fewer steps. [RegMix (Liu et al., 2024)](https://arxiv.org/abs/2407.01492) fits a regression over many small mixture runs.
- **Annealing on high-quality data.** Many recent models finish training with a short phase that up-weights the best data (curated math, code, reference text) while the learning rate decays; the Llama 3 report describes this ([Grattafiori et al., 2024](https://arxiv.org/abs/2407.21783)).

The table shows what temperature sampling does to four hypothetical sources:

| Source | Tokens available | Share at alpha 1.0 | Share at alpha 0.5 | Share at alpha 0.3 |
| --- | --- | --- | --- | --- |
| English web | 2,000B | 85.0% | 63.4% | 49.4% |
| Code | 300B | 12.8% | 24.6% | 28.0% |
| Books | 50B | 2.1% | 10.0% | 16.4% |
| Swahili web | 2B | 0.1% | 2.0% | 6.2% |

Up-weighting has a cost: at alpha 0.3, a 1T-token run draws 62B tokens from a 2B-token Swahili source, about 31 epochs. Returns fall off sharply after roughly 4 epochs of repetition ([Muennighoff et al., 2023](https://arxiv.org/abs/2305.16264)), so cap repetition per source and invest in collecting more low-resource data instead.

### 5.5 Running data ablations

Treat every curation decision as an experiment:

1. Fix a small model (for example, 1B parameters) and a token budget (for example, 20 to 50B tokens).
2. Change one data decision at a time.
3. Evaluate on a broad suite of benchmarks that give signal at small scale (FineWeb used tasks such as HellaSwag, ARC and PIQA), with several seeds.
4. Confirm the winning recipes at a larger scale before committing.

Small-scale rankings mostly, but not always, hold at larger scale; DCLM studied this transfer explicitly and found strong but imperfect agreement across scales.

### 5.6 Safety and legal curation

Pretraining is where most personal data, copyrighted text and harmful content enters a model. At this stage:

- honor opt-outs and record provenance per document (Chapters 2 and 12);
- remove or mask personal data (Chapter 11);
- filter content that is illegal everywhere, such as child sexual abuse material, using hash-matching services and classifiers, and report it as the law requires;
- decide deliberately how much toxic text to keep: some is needed for a model to recognize and refuse harmful content.

### Summary

- Extraction, filtering, deduplication and mixture each change model quality measurably; validate each with ablations.
- Model-based filters drive the largest gains and carry homogenization and benchmark-targeting risks.
- Up-weighting small domains costs repetition; cap epochs per source.

### Exercises

1. Using the temperature formula, find the alpha at which Swahili reaches 4 epochs in a 1T-token run.
2. Design a three-run ablation to decide whether to include a new 100B-token forum dataset.

### Reading list

- Penedo et al. (2024), *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*.
- Li et al. (2024), *DataComp-LM: In Search of the Next Generation of Training Sets for Language Models*.
- Soldaini et al. (2024), *Dolma: An Open Corpus of Three Trillion Tokens for Language Model Pretraining Research*.
- Xie et al. (2023), *DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining*.
- Longpre et al. (2024), *A Pretrainer’s Guide to Training Data: Measuring the Effects of Data Age, Domain Coverage, Quality, and Toxicity*.

## Chapter 6. Synthetic Data and Its Risks

Synthetic data works when something outside the generator checks it: an executor, a verifier, a simulator, real data mixed back in, or human review. Without that anchor, models trained on their own outputs drift and lose the rare parts of the distribution.

### 6.1 What synthetic data is used for

| Use | Example | Anchor that keeps it honest |
| --- | --- | --- |
| Instruction tuning | Self-Instruct, Alpaca | Filtering, human spot checks |
| Reasoning and math | Sample many solutions, keep the correct ones (STaR) | Answer checking |
| Code | Generate programs and tests | Execution and test results |
| Pretraining enrichment | “Textbook” rewrites of web content (phi series) | Downstream benchmarks, decontamination |
| Safety and preference | AI feedback against written principles (Constitutional AI) | Human-written principles, human audits |
| Rare events | Fraud cases, accidents, rare diseases | Expert review, simulation physics |
| Privacy | Synthetic tables instead of real records | Formal privacy guarantees, if any |
| Robotics and vision | Rendered scenes with domain randomization | Real-world validation |

Key results:

- [Self-Instruct (Wang et al., 2023)](https://arxiv.org/abs/2212.10560) bootstrapped an instruction dataset from 175 seed tasks using the model itself, then filtered by similarity and heuristics. Stanford’s Alpaca applied the recipe to produce 52,000 instructions from OpenAI’s text-davinci-003.
- [Gunasekar et al. (2023)](https://arxiv.org/abs/2306.11644), *Textbooks Are All You Need*, trained phi-1, a 1.3B-parameter code model, on about 7B tokens of filtered web code and synthetic textbook-style text and exercises, reaching 50.6% pass@1 on HumanEval.
- [STaR (Zelikman et al., 2022)](https://arxiv.org/abs/2203.14465) generated rationales, kept those leading to correct answers, and fine-tuned on them repeatedly: verification turned model outputs into useful training data.
- [Constitutional AI (Bai et al., 2022)](https://arxiv.org/abs/2212.08073) replaced most human harmlessness labels with model critiques guided by a short list of written principles.
- [Tobin et al. (2017)](https://arxiv.org/abs/1703.06907) trained object detectors entirely in simulation by randomizing textures, lighting and camera positions, and transferred them to a real robot.

### 6.2 Model collapse

[Shumailov et al. (2024)](https://doi.org/10.1038/s41586-024-07566-y), in *Nature*, showed that models trained recursively on data generated by earlier models lose the tails of the original distribution first and eventually converge to a narrow, distorted version of it. [Alemohammad et al. (2023)](https://arxiv.org/abs/2307.01850) found the same for image generators and called it Model Autophagy Disorder. The cause is compounding estimation error: each generation underrepresents rare events, and the next generation cannot recover what it never saw.

The effect appears even in the simplest model. Here each generation fits a Gaussian to samples drawn from the previous generation’s fit:

```python
import numpy as np

def run(generations=200, n=50, accumulate=False, seed=0):
    rng = np.random.default_rng(seed)
    real = rng.normal(0.0, 1.0, n)            # generation 0: real data
    pool, mu, sigma = real.copy(), real.mean(), real.std()
    for _ in range(generations):
        synthetic = rng.normal(mu, sigma, n)  # sample from the current model
        pool = np.concatenate([pool, synthetic]) if accumulate else synthetic
        mu, sigma = pool.mean(), pool.std()   # refit on the training pool
    return sigma

for mode in (False, True):
    sigmas = [run(accumulate=mode, seed=s) for s in range(20)]
    print("accumulate" if mode else "replace", round(np.mean(sigmas), 3))
```

Averaged over 20 seeds, the fitted standard deviation after 200 generations was 0.023 when each generation *replaced* the data with synthetic samples, against a true value of 1.0. When each generation *accumulated* synthetic data on top of the original real data, it stayed at 0.939. This mirrors [Gerstgrasser et al. (2024)](https://arxiv.org/abs/2404.01413), who found that keeping real data and adding synthetic data, rather than replacing it, avoids collapse in language, diffusion and autoencoder models.

Practical consequences:

- **Keep real data in every generation of training**, and never discard original sources in favor of synthetic rewrites.
- **Track provenance.** Web crawls after late 2022 contain growing amounts of model-generated text. Record crawl dates and use detectors and source signals to estimate the synthetic share.
- **Measure diversity**, not just quality: distinct n-grams, embedding spread, coverage of rare categories.

### 6.3 Other risks

- **Inherited errors and bias:** the generator’s mistakes and blind spots become labels. Verified domains (math, code) suffer less.
- **Mode collapse in style:** synthetic instructions converge on the generator’s phrasing, so the trained model sounds like the generator.
- **Contamination:** generators can reproduce benchmark items they memorized. Decontaminate synthetic data as carefully as real data (Chapter 9).
- **Licensing:** many model providers’ terms restrict using outputs to train competing models; check the generator’s terms before you build a dataset from it (Chapter 12).
- **False privacy:** synthetic data is not automatically anonymous. [Stadler, Oprisanu and Troncoso (2022)](https://arxiv.org/abs/2011.07018) showed synthetic tables can either leak records or lose utility, and that only formal guarantees such as differential privacy give predictable protection (Chapter 11).

### 6.4 A recipe for generating synthetic data well

1. **Define the gap:** which skills, topics or cases are missing from real data? Synthetic data should fill a measured gap.
2. **Seed with real data:** condition generation on real documents, questions or personas to keep diversity.
3. **Generate more than you need,** varying prompts, temperatures and generator models.
4. **Verify:** execute code, check answers, run classifiers, use a second model as a critic, and have experts review a random sample.
5. **Deduplicate and decontaminate** against your corpus and evaluations.
6. **Mix and ablate:** train with and without the synthetic slice and keep it only if held-out, real-data evaluations improve.
7. **Label it:** mark synthetic records in metadata, permanently.

### Summary

- Synthetic data is most reliable where outputs can be checked automatically.
- Recursive training on model outputs loses the tails of the distribution; accumulating real and synthetic data avoids the worst of it.
- Synthetic data inherits the generator’s errors, style, memorized benchmarks and license terms, and is not private by default.

### Exercises

1. Change n from 50 to 500 in the collapse simulation. How does the decline change, and why?
2. Design a verifier for synthetic SQL question-answer pairs over a known database schema.

### Reading list

- Shumailov et al. (2024), *AI models collapse when trained on recursively generated data*, Nature.
- Gerstgrasser et al. (2024), *Is Model Collapse Inevitable? Breaking the Curse of Recursion by Accumulating Real and Synthetic Data*.
- Gunasekar et al. (2023), *Textbooks Are All You Need*.
- Wang et al. (2023), *Self-Instruct: Aligning Language Models with Self-Generated Instructions*, ACL.
- Stadler, Oprisanu and Troncoso (2022), *Synthetic Data: Anonymisation Groundhog Day*, USENIX Security.

## Chapter 7. Data for Fine-Tuning and Preference Learning

Post-training data is small, expensive and decisive: a few thousand excellent examples can change a model’s behavior more than billions of pretraining tokens. Quality, diversity and consistency matter far more than volume here, and every flaw in the data becomes a habit of the model.

### 7.1 The post-training data stack

| Stage | Data format | Typical size | Who or what produces it |
| --- | --- | --- | --- |
| Supervised fine-tuning (SFT) | Prompt and ideal response, often multi-turn | Thousands to a few million | Expert writers, curated public sets, filtered synthetic data |
| Reward modeling | Prompt with two or more ranked responses | Tens of thousands to millions of comparisons | Human raters, AI feedback |
| Direct preference optimization | Prompt, chosen, rejected | Same as reward modeling | Same |
| Unpaired feedback (KTO) | Prompt, response, thumbs up or down | Any | Product feedback |
| RL with verifiable rewards | Prompt plus a checkable answer or test suite | Thousands to hundreds of thousands | Math and code problem sets, generated tasks |
| Process supervision | Step-by-step solutions with per-step labels | Hundreds of thousands of steps | Expert raters |

Landmarks:

- [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155) used about 13,000 SFT prompts and 33,000 comparison prompts from a team of about 40 contractors; labelers preferred outputs of the 1.3B InstructGPT model over the 175B GPT-3 base model.
- [LIMA (Zhou et al., 2023)](https://arxiv.org/abs/2305.11206) fine-tuned a 65B model on just 1,000 carefully curated examples and proposed the *superficial alignment hypothesis*: most knowledge comes from pretraining, and fine-tuning mainly teaches format and style.
- [The Flan Collection (Longpre et al., 2023)](https://arxiv.org/abs/2301.13688) showed that mixing many tasks and prompt templates, including few-shot and chain-of-thought formats, improves generalization.
- [DPO (Rafailov et al., 2023)](https://arxiv.org/abs/2305.18290) trains directly on preference pairs without a separate reward model, and [KTO (Ethayarajh et al., 2024)](https://arxiv.org/abs/2402.01306) learns from unpaired good and bad labels.
- [Lightman et al. (2023)](https://arxiv.org/abs/2305.20050) released PRM800K, about 800,000 step-level labels, and found process supervision beat outcome supervision for math reward models.
- [DeepSeek-R1 (Guo et al., 2025)](https://arxiv.org/abs/2501.12948) showed that reinforcement learning with rule-checked rewards on math and code prompts can elicit long chains of reasoning, which put large, verified problem sets at the center of reasoning-model data.

### 7.2 SFT data: what good looks like

- **Correct and complete:** every response is something you would be proud to ship. One wrong answer teaches the model to be confidently wrong.
- **Diverse:** cover task types, domains, lengths, languages and difficulty. Cluster prompts by embedding and fill thin clusters.
- **Consistent style:** a written style guide (tone, formatting, when to ask clarifying questions, when to refuse) applied by all writers.
- **Honest about limits:** include examples where the right answer is “I don’t know”, a clarifying question, or a refusal of a harmful request, and examples of *not* refusing benign requests that look risky.
- **Formatted for training:** apply the model’s chat template exactly, and compute the loss only on response tokens, not on the prompt.

A typical record in JSON Lines:

```json
{"messages": [{"role": "system", "content": "You are a concise assistant."}, {"role": "user", "content": "Is 91 prime?"}, {"role": "assistant", "content": "No. 91 = 7 x 13."}], "source": "expert-v3", "license": "internal", "created": "2026-11-02"}
```

### 7.3 Preference data: collecting comparisons

Preferences are usually modeled with the Bradley-Terry model: the probability that response A beats response B is a logistic function of the difference in their latent rewards.

```latex
P(A \succ B) = \sigma\big(r(A) - r(B)\big)
```

Design choices that change the data:

- **Where responses come from.** Sample both responses from the current model (on-policy) for the most useful signal; comparing a strong model against a weak one teaches little.
- **Rating scheme.** Pairwise choice is easiest and most reliable; add a “tie” and a strength-of-preference scale; collect per-criterion ratings (helpfulness, honesty, harmlessness) when they conflict.
- **Rater expertise.** Raters must be able to verify correctness. For code, math, medicine or law, use domain experts or give raters tools such as execution and search.
- **AI feedback.** Datasets such as [UltraFeedback (Cui et al., 2023)](https://arxiv.org/abs/2310.01377) use a strong model as rater. This scales cheaply but imports the judge’s biases, including preference for its own style.

### 7.4 Known biases in preference data

- **Length bias.** Raters and reward models favor longer answers. [Singhal et al. (2023)](https://arxiv.org/abs/2310.03716) found that much of the reward improvement in several RLHF setups could be explained by increased length alone.
- **Sycophancy.** Raters prefer answers that agree with them. [Sharma et al. (2023)](https://arxiv.org/abs/2310.13548) showed that human preference data rewards sycophantic responses and that models trained on it learn the behavior.
- **Confident wrong answers.** Fluent, assertive text wins over hedged, correct text when raters cannot check facts.

Audit before training. This check measures how often the chosen response is longer:

```python
import numpy as np

def length_audit(pairs):
    diffs = np.array([len(p["chosen"].split()) - len(p["rejected"].split()) for p in pairs])
    return {"pairs": len(pairs),
            "chosen_longer_share": float(np.mean(diffs > 0)),
            "median_word_diff": float(np.median(diffs))}
```

On a balanced four-pair sample it returned a chosen-longer share of 0.5. On a real dataset, a share well above 0.5 combined with a large median difference suggests length is driving preferences; rebalance with pairs where the shorter answer wins, or control for length when training the reward model.

### 7.5 Data for reinforcement learning with verifiable rewards

When rewards come from checks (unit tests, exact-match answers, proof checkers), the data work shifts to the problems:

- **Verifier correctness:** a wrong answer key or weak test suite rewards wrong behavior. Audit keys and add adversarial tests.
- **Difficulty calibration:** problems the model always solves or never solves give no learning signal. Filter to the band where the current model sometimes succeeds, and refresh as it improves.
- **Reward hacking:** models exploit loopholes, such as editing tests or printing expected output. Sandbox execution and review samples of high-reward trajectories by hand.
- **Breadth:** math and code dominate because they are easy to check; deliberately build verifiable tasks in other domains.

### 7.6 Product feedback

Thumbs up and down, edits, regenerations and abandonment are cheap and plentiful. They are also biased toward vocal users, conflate many reasons for dissatisfaction, and can contain personal data. Use them to find failure clusters, then write proper training examples for those clusters, and check consent and privacy terms before training on any user content (Chapter 11).

### Summary

- Post-training data is small and decisive; correctness, diversity and consistent style beat volume.
- Preference data carries length, sycophancy and fluency biases; audit and rebalance before training.
- For verifiable-reward RL, the problems and verifiers are the dataset: check keys, calibrate difficulty, guard against reward hacking.

### Exercises

1. Write a one-page style guide for an assistant’s SFT data. Include five rules about when to ask a clarifying question.
2. Design a preference-collection task for code review comments. What tools must raters have?

### Reading list

- Ouyang et al. (2022), *Training language models to follow instructions with human feedback*.
- Zhou et al. (2023), *LIMA: Less Is More for Alignment*.
- Rafailov et al. (2023), *Direct Preference Optimization*.
- Lightman et al. (2023), *Let’s Verify Step by Step*.
- Singhal et al. (2023), *A Long Way to Go: Investigating Length Correlations in RLHF*.
- Sharma et al. (2023), *Towards Understanding Sycophancy in Language Models*.

## Chapter 8. Data Quality, Bias and Coverage Audits

An audit answers three questions before a dataset is trusted: is each record correct, does the dataset cover the cases the model will meet, and does it treat the groups it touches fairly. Aggregate metrics hide all three failures, so audits work on slices.

### 8.1 Dimensions of data quality

| Dimension | Question | Typical check |
| --- | --- | --- |
| Validity | Does each record fit the schema and allowed ranges? | Schema and constraint tests in the pipeline |
| Accuracy | Are labels and values correct? | Expert re-labeling of a random sample; label-error detection |
| Completeness | Are required fields and cases present? | Missing-value rates by field and by slice |
| Consistency | Do duplicates and related fields agree? | Cross-field rules; conflicting labels on near-duplicates |
| Timeliness | Is the data current enough for the task? | Distribution of collection dates |
| Uniqueness | Are records repeated? | Exact and near-duplicate rates (Chapter 3) |
| Representativeness | Does the sample match the target population? | Coverage against reference distributions |

Automate validity and completeness as tests that fail the pipeline, using tools such as Great Expectations or pandera, the same way unit tests fail a build.

### 8.2 Finding label errors

*Confident learning* ([Northcutt, Jiang and Chuang, 2021](https://arxiv.org/abs/1911.00068)) finds likely label errors from a model’s out-of-fold predicted probabilities: an example is suspect when the model is confidently sure it belongs to a different class than its label, using per-class thresholds so that hard classes are not over-flagged. The open-source cleanlab library implements the full method.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.svm import SVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import cross_val_predict

X, y_true = load_digits(return_X_y=True)
rng = np.random.default_rng(1)
y = y_true.copy()
flip = rng.choice(len(y), size=90, replace=False)  # corrupt 5% of labels
y[flip] = (y[flip] + rng.integers(1, 10, len(flip))) % 10

# Out-of-fold probabilities: each example is scored by a model that never saw it
proba = cross_val_predict(CalibratedClassifierCV(SVC(), ensemble=False), X, y, cv=5, method="predict_proba")
t = np.array([proba[y == k, k].mean() for k in range(10)])  # per-class thresholds
above = proba >= t
above[np.arange(len(y)), y] = False  # ignore the given label
cand = np.where(above, proba, 0)
suspect = above.any(1) & (cand.max(1) > proba[np.arange(len(y)), y])
caught = np.isin(np.where(suspect)[0], flip)
print(suspect.sum(), caught.sum(), caught.mean(), caught.sum() / len(flip))
```

With scikit-learn 1.10 this flagged 116 examples, 70 of them truly corrupted: precision 0.60 and recall 0.78 for the 90 injected errors. The other flags are mostly genuinely ambiguous digits, which are worth reviewing too. Use the method to *rank* records for human review, never to delete labels automatically.

Other tools for finding harmful or valuable examples include influence functions ([Koh and Liang, 2017](https://arxiv.org/abs/1703.04730)), which estimate how much one training example affects a prediction, and Data Shapley ([Ghorbani and Zou, 2019](https://arxiv.org/abs/1904.02868)), which assigns each example a share of model performance.

### 8.3 Coverage and representation

Coverage failures are documented across modalities:

- [Shankar et al. (2017)](https://arxiv.org/abs/1711.08536) found that about 45% of ImageNet images came from the United States, while China and India, with over a third of the world’s population, contributed a few percent between them.
- [DeVries et al. (2019)](https://arxiv.org/abs/1906.02659) found commercial object-recognition systems markedly less accurate on household objects photographed in lower-income homes and countries.
- [Buolamwini and Gebru (2018)](https://proceedings.mlr.press/v81/buolamwini18a.html), *Gender Shades*, found commercial gender classifiers with error rates up to 34.7% for darker-skinned women against 0.8% for lighter-skinned men, tracing the gap partly to unrepresentative benchmarks.

A coverage audit compares the dataset with the target population along dimensions you choose in advance: language and dialect, geography, device, age band, skin tone, accent, document type, time period. Where demographic attributes are sensitive or unavailable, use proxies carefully, sample and annotate a subset under clear consent, or audit on a purpose-built evaluation set.

### 8.4 Spurious correlations and shortcuts

Models learn whatever signal predicts the label, including signals you did not intend ([Geirhos et al., 2020](https://arxiv.org/abs/2004.07780)). Classic examples:

- Pneumonia classifiers that partly learned which hospital an X-ray came from, and performed worse at other hospitals ([Zech et al., 2018](https://doi.org/10.1371/journal.pmed.1002683)).
- The *Waterbirds* benchmark, where bird type correlates with background and models classify the background ([Sagawa et al., 2020](https://arxiv.org/abs/1911.08731)).

To find shortcuts: train a model on metadata alone (hospital, device, source domain) and see how well it predicts the label; inspect errors on counterfactual or deliberately mismatched slices; and break correlations by collecting examples where the shortcut and the label disagree.

### 8.5 Slice-based evaluation

Always report results per slice, with counts, alongside the aggregate:

```python
import pandas as pd

df = pd.DataFrame({"correct": (proba.argmax(1) == y_true),
                   "group": np.where(X[:, 20] > 8, "thick strokes", "thin strokes")})
print(df.groupby("group")["correct"].agg(n="size", accuracy="mean").round(3))
```

Continuing the example above, this printed accuracy 0.949 on 763 thick-stroke digits and 0.962 on 1,034 thin-stroke digits. In real audits, slices come from metadata (region, device, language) or are discovered automatically by clustering errors in embedding space, as in Domino ([Eyuboglu et al., 2022](https://arxiv.org/abs/2203.14960)). Add confidence intervals: a slice of 40 examples cannot support a two-point difference.

### 8.6 Running an audit

1. **Scope:** name the intended use, population and the harms that matter most.
2. **Profile:** schema, missingness, duplicates, distributions, collection dates.
3. **Sample and read:** have people read a stratified random sample of a few hundred records. Nothing replaces this.
4. **Label errors:** rank with confident learning, review the top of the list.
5. **Coverage:** compare slices to the target population.
6. **Shortcuts:** metadata-only baselines and counterfactual slices.
7. **Report:** findings, fixes, residual risks and the slices that still lack data, recorded in the dataset’s documentation (Chapter 10).

### Summary

- Check validity, accuracy, completeness, consistency, timeliness, uniqueness and representativeness, and automate what you can as pipeline tests.
- Use out-of-fold confidence to rank likely label errors for human review.
- Coverage gaps and shortcuts cause the most damaging failures; audit and report by slice, with counts and intervals.

### Exercises

1. Rerun the label-error example with logistic regression instead of the calibrated SVM. Why does precision fall?
2. For a speech-recognition dataset, list the coverage dimensions you would audit and the reference data for each.

### Reading list

- Northcutt, Jiang and Chuang (2021), *Confident Learning: Estimating Uncertainty in Dataset Labels*, JAIR.
- Buolamwini and Gebru (2018), *Gender Shades*, FAccT.
- Geirhos et al. (2020), *Shortcut Learning in Deep Neural Networks*.
- Shankar et al. (2017), *No Classification without Representation*.
- Koh and Liang (2017), *Understanding Black-box Predictions via Influence Functions*.

## Chapter 9. Contamination and Leakage

An evaluation is only as honest as the wall between training and test data. *Leakage* is any path by which information about the test answers reaches the model during training; *contamination* is the large-model version, where benchmark items end up in a web-scale training corpus. Both produce scores that do not hold up in deployment.

### 9.1 How common the problem is

- [Kapoor and Narayanan (2023)](https://doi.org/10.1016/j.patter.2023.100804) found data leakage affecting at least 294 published papers across 17 scientific fields that used machine learning, often inflating results enough to reverse conclusions.
- [Zhang et al. (2024)](https://arxiv.org/abs/2405.00332) wrote GSM1k, a fresh set of grade-school math problems matched to GSM8K in style and difficulty. Several model families scored up to about 13 points lower on the new set, consistent with overfitting to the public benchmark; the strongest frontier models showed little or no gap.
- [Sainz et al. (2023)](https://arxiv.org/abs/2310.18018) showed that some models could reproduce test examples of popular NLP benchmarks verbatim.

### 9.2 Types of leakage in classic machine learning

| Type | What happens | Example | Fix |
| --- | --- | --- | --- |
| Target leakage | A feature encodes the label or is recorded after the outcome | “Antibiotics prescribed” used to predict infection | Check when each feature becomes available |
| Preprocessing leakage | Scaling, imputation or feature selection fit on all data | Normalizing with test-set means | Fit transforms inside each training fold only |
| Duplicate leakage | The same or near-same item in train and test | Reposted images, templated documents | Deduplicate across splits (Chapter 3) |
| Group leakage | Records from one person, device or document split across train and test | Ten scans per patient | Split by group |
| Temporal leakage | Training on data from after the prediction time | Random split of a time series | Split by time; train on past, test on future |

Group leakage is the easiest to miss. In this simulation, labels are random per patient, so no honest model can beat 50%:

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import KFold, GroupKFold, cross_val_score

rng = np.random.default_rng(0)
patients, per = 100, 10
groups = np.repeat(np.arange(patients), per)
signature = rng.normal(size=(patients, 5))[groups]   # features identify the patient
X = signature + 0.1 * rng.normal(size=(patients * per, 5))
y = rng.integers(0, 2, patients)[groups]             # random label per patient
model = RandomForestClassifier(n_estimators=100, random_state=0)
print(cross_val_score(model, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean())
print(cross_val_score(model, X, y, cv=GroupKFold(5), groups=groups).mean())
```

The random split reports 0.98 accuracy; the patient-grouped split reports 0.51. The model learned to recognize patients, not disease.

### 9.3 Contamination in large models

Web-scale corpora contain benchmark questions posted on forums, in GitHub repositories, in papers and in study guides, often with answers. Models trained on them can score well by recall rather than ability.

**Prevention during data preparation:**

- **N-gram overlap filtering.** GPT-3 removed training documents sharing 13-gram overlaps with evaluation sets ([Brown et al., 2020](https://arxiv.org/abs/2005.14165)). Shorter n catches more and removes more false positives; normalize case and punctuation first.
- **Canary strings.** Benchmarks such as BIG-bench embed a unique identifier in their files so that crawlers can filter them and auditors can test whether a model has seen them ([Srivastava et al., 2022](https://arxiv.org/abs/2206.04615)).
- **Decontaminate synthetic and fine-tuning data too.** Generators reproduce benchmark items they memorized.

```python
import re

def ngrams(text, n=8):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

benchmark = ["Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May."]
bench_grams = set().union(*(ngrams(q) for q in benchmark))
train_docs = ["Forum post: Natalia sold clips to 48 of her friends in April, and then she sold half as many... answer 72",
              "A short note about selling clips at a school fair."]
for d in train_docs:
    hits = ngrams(d) & bench_grams
    print("CONTAMINATED" if hits else "clean", len(hits))
```

The forum post, a partial copy of the first GSM8K training question, shares ten 8-grams with the benchmark and is flagged; the unrelated note is clean. At corpus scale, store benchmark n-grams in a hash set or Bloom filter and stream documents past it.

**Detection after training,** when you cannot inspect the data:

- **Fresh, matched test sets** in the style of GSM1k: the most convincing evidence.
- **Time-split benchmarks** that only use problems published after a model’s training cutoff, such as LiveCodeBench ([Jain et al., 2024](https://arxiv.org/abs/2403.07974)).
- **Membership signals** such as Min-K% Prob ([Shi et al., 2023](https://arxiv.org/abs/2310.16789)), which flags text whose least likely tokens are unusually likely under the model.
- **Order tests:** [Oren et al. (2023)](https://arxiv.org/abs/2310.17623) show that a model that has memorized a benchmark assigns higher likelihood to its canonical example order than to shuffled orders, a statistical test that needs no training data access.
- **Completion probes:** prompt with the first half of a test item and check for verbatim completion ([Golchin and Surdeanu, 2023](https://arxiv.org/abs/2308.08493)).

No detector is conclusive alone; report several, and report results on fresh data whenever you can.

### 9.4 Protecting your own evaluation sets

1. Keep a private, never-published held-out set, and refresh it on a schedule.
2. Add canary strings to anything you do publish, and ask that it not be used for training.
3. Version evaluation sets and log every model evaluated on them, so that repeated tuning against the test set is visible.
4. Split by group and by time wherever records are related.
5. Re-run decontamination whenever the training corpus changes.

### Summary

- Leakage inflates results across science and industry; check target, preprocessing, duplicate, group and temporal leakage.
- Decontaminate pretraining, fine-tuning and synthetic data against every benchmark you report.
- Detect contamination with fresh matched sets, time splits, membership and order tests, and report several signals.

### Exercises

1. Change the n-gram length in the decontamination example from 8 to 13 and to 5. What are the trade-offs?
2. A sales-forecasting model scores well in cross-validation and poorly in production. List five leakage hypotheses and how to test each.

### Reading list

- Kapoor and Narayanan (2023), *Leakage and the reproducibility crisis in machine-learning-based science*, Patterns.
- Zhang et al. (2024), *A Careful Examination of Large Language Model Performance on Grade School Arithmetic*.
- Oren et al. (2023), *Proving Test Set Contamination in Black Box Language Models*.
- Shi et al. (2023), *Detecting Pretraining Data from Large Language Models*.

## Chapter 10. Data Versioning, Pipelines and Documentation

If you cannot say exactly which data trained a model, you cannot reproduce it, debug it, delete someone’s data from it, or defend it to a regulator. Versioning, lineage and documentation turn a pile of files into an accountable asset.

### 10.1 Versioning

A dataset version must be **immutable** (a version never changes after release), **addressable** (a short identifier you can record in a training run) and **reconstructable** (you can rebuild it from raw sources and pipeline code).

Content addressing gives all three cheaply: hash every file, then hash the sorted list of file hashes to get a dataset identifier.

```python
import hashlib, json, pathlib

def build_manifest(root):
    root_path = pathlib.Path(root)
    files = {}
    for p in sorted(root_path.rglob("*")):
        if p.is_file() and p.name != "MANIFEST.json":
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            files[str(p.relative_to(root_path))] = {"sha256": h.hexdigest(), "bytes": p.stat().st_size}
    # Any change to any file yields a new dataset ID
    dataset_id = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16]
    return {"dataset_id": dataset_id, "files": files}
```

On a two-file test dataset this returned `b27ee573af5fbb9f`; appending one line to one file changed it to `d34d6689b56898f7`. Write the manifest next to the data and record the dataset ID in every training run’s metadata.

Tooling, by need:

| Need | Common tools |
| --- | --- |
| Version files alongside code | DVC, Git LFS |
| Branch and commit on object storage | lakeFS |
| Versioned tables with time travel | Delta Lake, Apache Iceberg, Apache Hudi |
| Versioned shared datasets | Hugging Face Hub dataset revisions |
| Experiment tracking that records dataset IDs | MLflow, Weights & Biases |

### 10.2 Pipelines and lineage

Build datasets with code, never by hand. A good data pipeline is:

- **Declarative and versioned:** every step, parameter and filter threshold in version control.
- **Deterministic:** fixed seeds and stable sharding, so a rerun produces the same output.
- **Incremental and restartable:** each stage writes outputs and a removal log, so one changed filter does not force a full rerun.
- **Tested:** schema and quality checks (Chapter 8) fail the run on violation.
- **Lineage-tracked:** each record can be traced to its raw source and the pipeline version that processed it. The OpenLineage standard and orchestrators such as Airflow, Dagster and Prefect support this.

Lineage is what makes deletion possible. When a person exercises a right to erasure, or a license ends, you must find every derived dataset, and ideally every model, that used the affected records. Keep a per-record source identifier through every stage.

### 10.3 Documentation

Documentation records what a dataset is for, how it was made and where it fails, for people who were not in the room.

- **Datasheets for Datasets** ([Gebru et al., 2021](https://arxiv.org/abs/1803.09010)) pose questions in seven sections: motivation, composition, collection process, preprocessing and labeling, uses, distribution, and maintenance.
- **Data Statements** ([Bender and Friedman, 2018](https://aclanthology.org/Q18-1041/)) focus on language data: speaker demographics, dialects, speech situation and annotator background.
- **Data Cards** ([Pushkarna, Zaldivar and Kjartansson, 2022](https://arxiv.org/abs/2204.01075)) are structured summaries designed for many audiences, developed at Google.
- **Croissant** is a machine-readable metadata format for ML datasets from MLCommons, with a Responsible AI extension for provenance and use limits ([MLCommons](https://mlcommons.org/working-groups/data/croissant/)).

Documentation gaps have real costs. The Data Provenance Initiative ([Longpre et al., 2023](https://arxiv.org/abs/2310.16787)) audited more than 1,800 text datasets and found licenses omitted on widely used hosting sites for over 70% of them, with error rates over 50% where licenses were listed. Practitioners using those labels at face value could be breaking the actual terms.

### 10.4 A minimum dataset card

Every dataset you release, internally or publicly, should answer at least these questions:

| Section | Questions |
| --- | --- |
| Identity | Name, dataset ID, version, owners, contact, date |
| Purpose | What it was built for; uses it is *not* suitable for |
| Composition | Record types, counts per split, languages, label set, known gaps |
| Sources | Where each part came from, collection dates, license or consent basis per source |
| Processing | Pipeline version, filters applied and what share each removed |
| Labeling | Guidelines version, workforce, agreement statistics |
| Audits | Quality, coverage, bias and contamination results (Chapters 8 and 9) |
| Personal data | What personal data is present, protections applied, retention and deletion process |
| Maintenance | Update schedule, how to report problems, deprecation policy |

### 10.5 Documentation and regulation

Regulators increasingly require dataset documentation. The EU AI Act requires providers of general-purpose AI models to publish a summary of their training content using the European Commission’s template, and requires data governance and documentation for high-risk systems (Article 10). Chapter 12 gives the dates as amended in 2026. A good dataset card plus lineage records is most of the evidence such rules ask for.

### Summary

- Make dataset versions immutable, addressable and reconstructable; content hashing does this cheaply.
- Build datasets with tested, deterministic, lineage-tracked pipelines; lineage is what makes deletion possible.
- Document every dataset with a card covering purpose, sources, processing, labeling, audits, personal data and maintenance.

### Exercises

1. Extend `build_manifest` to record the pipeline’s Git commit and the time of build.
2. Write a dataset card for a dataset you use, following the table in 10.4. Which questions could you not answer?

### Reading list

- Gebru et al. (2021), *Datasheets for Datasets*, Communications of the ACM.
- Bender and Friedman (2018), *Data Statements for Natural Language Processing*, TACL.
- Pushkarna, Zaldivar and Kjartansson (2022), *Data Cards: Purposeful and Transparent Dataset Documentation for Responsible AI*, FAccT.
- Longpre et al. (2023), *The Data Provenance Initiative: A Large Scale Audit of Dataset Licensing and Attribution in AI*.

## Chapter 11. Privacy

Personal data in a training set can leak through the model, so privacy has to be designed into collection, processing and training, not added at the end. Removing names is not anonymization, and a trained model can itself contain personal data.

### 11.1 Why “anonymized” data is often not anonymous

- [Sweeney (2000)](https://dataprivacylab.org/projects/identifiability/paper1.pdf) estimated that 87% of the US population was likely unique on ZIP code, sex and date of birth alone.
- [Narayanan and Shmatikov (2008)](https://doi.org/10.1109/SP.2008.33) re-identified users in the “anonymized” Netflix Prize ratings by matching them to public IMDb reviews.
- [Rocher, Hendrickx and de Montjoye (2019)](https://doi.org/10.1038/s41467-019-10933-3) estimated that 99.98% of Americans could be correctly re-identified in any dataset using 15 demographic attributes.

The lesson: any combination of ordinary attributes (quasi-identifiers) can single someone out, and unstructured text, images and audio are full of them.

### 11.2 Models leak training data

- **Extraction.** [Carlini et al. (2021)](https://arxiv.org/abs/2012.07805) extracted hundreds of verbatim training sequences from GPT-2, including names, phone numbers and email addresses. [Carlini et al. (2023)](https://arxiv.org/abs/2202.07646) found memorization grows with model size, with how often an example is duplicated, and with prompt length. [Nasr et al. (2023)](https://arxiv.org/abs/2311.17035) extracted training data from a production chat model with a simple divergence attack.
- **Membership inference.** An attacker can often tell whether a specific record was in the training set ([Shokri et al., 2017](https://arxiv.org/abs/1610.05820)), which itself reveals information, for example that someone’s record was in a hospital’s dataset.

Deduplication (Chapter 3) is one of the cheapest privacy defenses, because repeated sequences are memorized most.

### 11.3 De-identification techniques

| Technique | What it does | Limits |
| --- | --- | --- |
| Removal or masking | Deletes or replaces direct identifiers (names, emails, IDs) | Misses indirect identifiers; detectors miss some cases |
| Pseudonymization | Replaces identifiers with consistent tokens | Still personal data under the GDPR if the key exists anywhere |
| Generalization | Coarsens values (age to age band, ZIP to 3 digits) | Reduces utility; needs a target such as k-anonymity |
| k-anonymity | Every record shares its quasi-identifiers with at least k−1 others ([Sweeney, 2002](https://doi.org/10.1142/S0218488502001648)) | Vulnerable when a group shares a sensitive value; extensions such as l-diversity and t-closeness address this |
| Differential privacy | Adds calibrated noise so no single record changes outputs much | Accuracy cost; choosing epsilon is a policy decision |
| Synthetic data | Releases generated records | Not private by default (Chapter 6) |

A first-pass masker and a k-anonymity check:

```python
import re
import pandas as pd

PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "PHONE": r"(?:\+?\d{1,2}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
}
def mask_pii(text):
    for tag, pat in PATTERNS.items():
        text = re.sub(pat, f"[{tag}]", text)
    return text

print(mask_pii("Contact Ana at ana.lopez@example.com or (555) 201-7788. SSN 123-45-6789."))

df = pd.DataFrame({"zip3": ["021", "021", "021", "946", "946", "100"],
                   "age_band": ["30-39", "30-39", "30-39", "40-49", "40-49", "20-29"],
                   "sex": ["F", "F", "F", "M", "M", "F"],
                   "diagnosis": ["flu", "asthma", "flu", "flu", "diabetes", "asthma"]})
print("k =", df.groupby(["zip3", "age_band", "sex"]).size().min())
```

This prints `Contact Ana at [EMAIL] or [PHONE]. SSN [SSN].` and `k = 1`: the single record in ZIP prefix 100 is unique, and the name “Ana” was not masked at all. Regular expressions catch structured identifiers; names, addresses and indirect identifiers need named-entity models (for example, Microsoft’s open-source Presidio), human review of samples, and acceptance that recall will never be perfect.

### 11.4 Differential privacy

A randomized algorithm M is epsilon-differentially private if, for any two datasets D and D′ differing in one person’s data and any set of outputs S ([Dwork et al., 2006](https://doi.org/10.1007/11681878_14)):

```latex
\Pr[M(D) \in S] \le e^{\varepsilon} \Pr[M(D') \in S]
```

Smaller epsilon means stronger privacy. For a count, whose value changes by at most 1 when one person is added or removed, adding Laplace noise with scale 1/epsilon achieves epsilon-DP:

```python
import numpy as np

def dp_count(true_count, epsilon, rng):
    return true_count + rng.laplace(scale=1.0 / epsilon)

rng = np.random.default_rng(0)
for eps in (0.1, 1.0, 10.0):
    noisy = [dp_count(1000, eps, rng) for _ in range(10_000)]
    print(eps, round(np.mean(noisy), 1), round(np.std(noisy), 1))
```

The standard deviation of the released count was 14.2 at epsilon 0.1, 1.4 at epsilon 1 and 0.1 at epsilon 10: privacy is bought with accuracy. For model training, **DP-SGD** ([Abadi et al., 2016](https://arxiv.org/abs/1607.00133)) clips each example’s gradient and adds noise, giving a guarantee for the trained model as a whole. It costs accuracy, especially for small datasets and rare classes, and is most practical for fine-tuning a publicly pretrained model on private data. Large deployments include the US Census Bureau’s 2020 disclosure avoidance system.

### 11.5 Federated learning

Federated learning trains on data that never leaves users’ devices or institutions: each client computes an update locally and only updates are aggregated ([McMahan et al., 2017](https://arxiv.org/abs/1602.05629)). It reduces central collection but is not private on its own, because updates can leak data; [Zhu, Liu and Han (2019)](https://arxiv.org/abs/1906.08935) reconstructed training images from shared gradients. Combine it with **secure aggregation** ([Bonawitz et al., 2017](https://eprint.iacr.org/2017/281)), so the server sees only the sum of updates, and with differential privacy on that sum. Expect non-identically distributed client data, unreliable clients and harder debugging, because you cannot look at the data.

### 11.6 The legal frame for engineers

- **GDPR (EU and UK).** Personal data needs a legal basis for each purpose; pseudonymized data remains personal data; truly anonymous data is outside the law (Recital 26). In December 2024 the European Data Protection Board said that a model trained on personal data cannot be assumed anonymous and that legitimate interest can be a legal basis only after a documented three-step test ([EDPB Opinion 28/2024](https://www.edpb.europa.eu/our-work-tools/our-documents/opinion-board-art-64/opinion-282024-certain-data-protection-aspects_en)).
- **Pending EU changes.** The Commission’s November 2025 Digital Omnibus proposed GDPR amendments, including an express legitimate-interest basis for AI development. The Council agreed its negotiating position on [21 October 2026](https://www.consilium.europa.eu/en/press/press-releases/2026/10/21/digital-rulebook-council-agrees-position-to-simplify-data-protection-privacy-and-cyber-reporting-rules/); as of December 2026 the European Parliament had not adopted its position, so these GDPR changes are **not law**. The separate AI Omnibus, which amended the AI Act, is in force and explicitly allows processing special-category data to detect and correct bias ([European Commission](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force)).
- **United States.** No general federal privacy law; state laws such as California’s CCPA as amended by the CPRA, sector laws such as HIPAA and COPPA, and Federal Trade Commission enforcement. The FTC has required companies to delete models built on improperly obtained data, for example in its 2021 order against Everalbum ([FTC](https://www.ftc.gov/legal-library/browse/cases-proceedings/192-3172-everalbum-inc-matter)).

In practice: record the legal basis and consent scope per record, minimize what you collect, honor deletion requests through lineage (Chapter 10), and treat trained models as potentially containing personal data.

### Summary

- Quasi-identifiers make naive anonymization fail; models can memorize and leak training records.
- Combine deduplication, masking, generalization and, where accuracy allows, differential privacy.
- Federated learning reduces collection but needs secure aggregation and differential privacy to be private.
- Record legal basis per record; as of December 2026 the GDPR applies unchanged and the Omnibus amendments remain proposals.

### Exercises

1. Generalize the example table until k is at least 2. What information did you lose?
2. For epsilon = 1, how many independent counting queries can you answer before total privacy loss reaches epsilon = 10 under basic composition?

### Reading list

- Dwork and Roth (2014), *The Algorithmic Foundations of Differential Privacy*.
- Carlini et al. (2021), *Extracting Training Data from Large Language Models*, USENIX Security.
- Rocher, Hendrickx and de Montjoye (2019), *Estimating the success of re-identifications in incomplete datasets using generative models*, Nature Communications.
- Abadi et al. (2016), *Deep Learning with Differential Privacy*.
- Kairouz et al. (2021), *Advances and Open Problems in Federated Learning*.

## Chapter 12. Licensing, Copyright and Consent (as of December 2026)

By late 2026 the law on training data had become clearer in some places and was still open in others: courts have treated *how* data was acquired, and whether the use competes with the original, as decisive, and the EU now requires training-data transparency from model providers. This chapter is an orientation for engineers, not legal advice; confirm specifics with counsel, because rulings in this area arrive monthly.

### 12.1 Four separate questions

Every dataset decision raises four distinct legal questions. Keep them apart.

1. **Copyright:** does copying the works to train, or does the trained model or its output, infringe? Is an exception such as fair use or a text-and-data-mining (TDM) exception available?
2. **Contract and license:** do the website terms, API terms or dataset license allow the use? Contract can forbid what copyright would permit.
3. **Personal data:** is there a lawful basis for processing personal data (Chapter 11)?
4. **Access and acquisition:** was the data obtained lawfully, without circumventing technical measures or using pirated copies?

### 12.2 United States

The US has no statute on AI training; courts apply the four-factor fair use test case by case.

| Case | Court and date | Holding relevant to data teams | Status, December 2026 |
| --- | --- | --- | --- |
| *Thomson Reuters v. ROSS Intelligence* | D. Del., Feb 2025; [3rd Cir., Sept 30, 2026](http://ca3.uscourts.gov/opinarch/252153p.pdf) | Copying 2,243 Westlaw headnotes to train a competing, non-generative legal-research tool was not fair use. The appeals court stressed the decision did not decide generative AI training. | Affirmed; rehearing denied **\[news report\]** |
| *Bartz v. Anthropic* | N.D. Cal., June 2025 ruling; [final approval July 20, 2026](https://law.justia.com/cases/federal/district-courts/california/candce/4:2024cv05417/434709/680/) | Training on lawfully purchased and scanned books was fair use; building a library from pirated copies was not. The case then settled for $1.5 billion. | Settlement approved; appeals concern attorney fees only **\[news report\]** |
| *Kadrey v. Meta* | N.D. Cal., June 2025 | Meta won summary judgment against the named authors because they did not show market harm, but the judge wrote that “market dilution” from AI outputs could defeat fair use in a better-argued case. | Limited to its record |
| *The New York Times v. Microsoft and OpenAI* | S.D.N.Y. | Claims about training and about outputs reproducing articles survived dismissal. | Fair-use summary judgment briefed and awaiting decision **\[news report\]** |

The US Copyright Office’s May 2025 pre-publication report on generative AI training concluded that some training uses will be fair and others will not, with market effects and the source of the data central.

The practical reading for data teams:

- **Acquisition matters.** Pirated or unlawfully accessed sources are the clearest liability. Do not use shadow libraries or circumvent paywalls.
- **Competition matters.** Training a system that substitutes for the source in its own market (ROSS) is the weakest fair use position.
- **Outputs matter.** Memorization and regurgitation create separate exposure; deduplicate (Chapter 3) and test for verbatim reproduction.

### 12.3 European Union

**Copyright.** The 2019 Digital Single Market Directive provides two TDM exceptions: Article 3 for research organizations, and Article 4 for anyone, unless the rightsholder has reserved rights “in an appropriate manner, such as machine-readable means” for online content. Respect robots.txt and other machine-readable opt-outs, and log what you observed at crawl time (Chapter 2). German courts have tested both sides: a Hamburg court applied the research exception to the LAION image-text dataset in 2024, while a Munich court ruled in November 2025 in *GEMA v. OpenAI* that a model which memorized song lyrics reproduced them unlawfully (first-instance decisions).

**AI Act.** [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) obliges providers of general-purpose AI models, since 2 August 2025, to keep a copyright-compliance policy, honor Article 4 opt-outs, and publish a “sufficiently detailed summary” of training content using the Commission’s template. The [AI Omnibus](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force), in force since 27 July 2026, moved the high-risk rules to 2 December 2027 (Annex III systems) and 2 August 2028 (AI in regulated products, Annex I). Those high-risk rules include data-governance duties (Article 10): relevant, representative and as far as possible error-free training data, with documented bias examination.

### 12.4 United Kingdom and other jurisdictions

| Jurisdiction | Position, December 2026 |
| --- | --- |
| United Kingdom | TDM exception only for non-commercial research. The government’s [March 18, 2026 report](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence) under the Data (Use and Access) Act 2025 dropped its earlier preferred option of a commercial TDM exception with opt-out, in favor of further work. In *Getty Images v. Stability AI*, the High Court (Nov 2025) and the Court of Appeal (Dec 10, 2026) rejected the claim that model weights trained abroad were an infringing copy, on facts where no memorization was alleged **\[secondary source\]**. |
| Japan | Article 30-4 of the Copyright Act permits use of works for analysis, including AI training, unless the use is for enjoying the work’s expression or unreasonably harms the rightsholder. |
| Singapore | Section 244 of the Copyright Act 2021 permits computational data analysis of lawfully accessed works. |
| India | The Delhi High Court case *ANI v. OpenAI* is pending, with music labels seeking to intervene in December 2026 **\[news report\]**. |

### 12.5 Licenses on datasets and models

- **Open content licenses.** CC0 and CC BY allow training with attribution obligations for CC BY. CC BY-NC forbids commercial use, CC BY-ND forbids adaptations, and CC BY-SA requires share-alike for adaptations; whether a model is an “adaptation” is unsettled, so treat these as restrictive.
- **Code licenses.** Permissive licenses (MIT, Apache 2.0, BSD) are low risk; copyleft licenses (GPL family) raise questions when models reproduce code. Many code corpora filter to permissive licenses and honor opt-outs, as The Stack did ([Kocetkov et al., 2022](https://arxiv.org/abs/2211.15533)).
- **Dataset licenses are often wrong.** The Data Provenance Initiative found licenses omitted for over 70% of datasets on popular hosting sites (Chapter 10). Trace each dataset to its original sources.
- **Model output terms.** Many AI providers’ terms restrict using outputs to train competing models. Synthetic data inherits these contractual limits (Chapter 6).
- **Licensed data deals.** Publishers, stock-media libraries and platforms now license content for AI training; record the contract ID per record so you can honor scope and termination.

### 12.6 Consent

Consent here means more than legal permission:

- **Machine-readable opt-outs:** robots.txt, AI-specific user agents, TDM reservation protocols and site terms. Honor them even where the law may not require it, and record them.
- **People in the data:** contributors to forums, photographs of people, voice recordings. Biometric data (faces, voices) carries extra legal rules in many places, such as Illinois’s BIPA in the US.
- **Creators:** opt-in licensing programs and revenue sharing are increasingly common for high-value sources.

### 12.7 A provenance checklist per source

| Field | Example |
| --- | --- |
| Source and URL pattern | news-site.example/articles/\* |
| Acquisition method | Crawl on 2026-10-04; robots.txt and terms archived |
| Legal basis | Fair use assessment ref FU-112; EU Article 4 with no opt-out found |
| License or contract | CC BY 4.0, attribution file attached / Contract C-2291, expires 2028-06-30 |
| Personal data | Names of public figures; emails masked |
| Restrictions | No use in products sold in jurisdiction X; delete on termination |
| Opt-out handling | Re-check robots.txt monthly; remove newly opted-out domains from next version |

### Summary

- Separate copyright, contract, personal data and acquisition questions.
- US courts have focused on lawful acquisition and market substitution; generative-AI fair use remains undecided at appellate level.
- The EU requires honoring TDM opt-outs and publishing training-content summaries for general-purpose models; high-risk data-governance rules apply from December 2027.
- Record provenance, license and opt-out status per source, and expect the law to keep moving.

### Exercises

1. For a dataset you use, fill in the provenance checklist in 12.7. Which fields could you not complete?
2. Explain why the *ROSS* holding may not settle whether training a general-purpose generative model is fair use.

### Reading list

- U.S. Copyright Office (2025), *Copyright and Artificial Intelligence, Part 3: Generative AI Training* (pre-publication version).
- Directive (EU) 2019/790 on copyright in the Digital Single Market, Articles 3 and 4.
- Regulation (EU) 2024/1689 (AI Act), Articles 10 and 53, as amended by Regulation (EU) 2026/1744.
- UK Government (2026), *Report on Copyright and Artificial Intelligence*.
- Longpre et al. (2024), *Consent in Crisis: The Rapid Decline of the AI Data Commons*.

## Chapter 13. Data for Specific Modalities

The lifecycle in Chapter 1 holds for every modality, but each modality changes what “duplicate”, “quality”, “leakage” and “personal data” mean. This chapter gives the specific checks for each, with the landmark datasets that taught the field.

### 13.1 Text across languages

- **Language identification** fails on short texts, code-switching and closely related languages; audit per language with native speakers.
- **Tokenizer fairness:** the same content can cost very different numbers of tokens across languages. [Petrov et al. (2023)](https://arxiv.org/abs/2305.15425) found differences of up to 15 times, which raises cost and shortens effective context for some languages. Check token counts per language when building a tokenizer’s training mix.
- **Filters tuned on English** (stop words, perplexity, quality classifiers) misfire elsewhere; build per-language filters or validate with native speakers.

### 13.2 Code

- **Licensing and opt-out:** [The Stack (Kocetkov et al., 2022)](https://arxiv.org/abs/2211.15533) kept permissively licensed repositories and offered developers an opt-out; [The Stack v2 (Lozhkov et al., 2024)](https://arxiv.org/abs/2402.19173) built on the Software Heritage archive across more than 600 languages.
- **Secrets:** remove API keys, passwords and private keys with secret scanners before training; models reproduce them.
- **Near-duplicates and forks:** repositories are forked and vendored heavily; deduplicate at file level.
- **Generated and minified files:** drop lock files, build outputs and minified bundles.
- **Verification:** execution and tests turn code into verifiable training signal (Chapters 6 and 7).
- **Contamination:** coding benchmarks leak through GitHub; prefer time-split evaluations such as LiveCodeBench (Chapter 9).

### 13.3 Images and image-text pairs

- **Scale and filtering:** [LAION-5B (Schuhmann et al., 2022)](https://arxiv.org/abs/2210.08402) released 5.85 billion image-text pairs filtered by CLIP similarity. [DataComp (Gadre et al., 2023)](https://arxiv.org/abs/2304.14108) held the model fixed and compared filtering methods; its best 1.4B-pair subset trained a better CLIP model than LAION-2B at equal compute.
- **Illegal content:** a 2023 Stanford Internet Observatory investigation identified known child sexual abuse material in LAION-5B, and LAION withdrew the dataset and later re-released a cleaned version, Re-LAION-5B. Screen every image corpus with hash-matching services and classifiers, and keep URLs and hashes so content can be removed later.
- **Perceptual deduplication:** use perceptual hashes or embedding similarity, because resized or recompressed copies have different bytes.
- **People:** faces are biometric data in many jurisdictions; blur or exclude where you lack a basis, and audit skin-tone and geographic coverage (Chapter 8).
- **Captions:** alt text is noisy; many pipelines re-caption images with a vision-language model, which improves alignment but imports that model’s errors.

### 13.4 Audio and speech

- **Weak supervision at scale:** [Whisper (Radford et al., 2022)](https://arxiv.org/abs/2212.04356) trained on 680,000 hours of audio paired with transcripts from the internet, and had to filter out transcripts that were themselves produced by speech recognition systems.
- **Crowdsourced, consented speech:** Mozilla Common Voice ([Ardila et al., 2020](https://arxiv.org/abs/1912.06670)) collects donated, validated recordings under a public-domain dedication.
- **Coverage:** accents, ages, recording devices, noise conditions and speech impairments; report error rates per group.
- **Voice is biometric:** voices identify people and can be cloned. Record consent scope explicitly, especially for voice synthesis.
- **Alignment:** check transcript-audio alignment and timestamp drift; misaligned segments act as label noise.

### 13.5 Video

- **Volume:** video is expensive to store and process; sample frames or clips and record the sampling policy.
- **Scene-level deduplication:** the same footage is re-uploaded, cropped and re-edited; deduplicate with frame embeddings over time windows.
- **Captioning:** large video datasets are captioned automatically, for example Panda-70M ([Chen et al., 2024](https://arxiv.org/abs/2402.19479)) with 70 million captioned clips; audit caption accuracy on a sample.
- **Rights and people:** video carries multiple layers of rights (footage, music, performers) and many identifiable people.

### 13.6 Tabular data

- **Schema and units:** validate types, ranges and units at ingestion; unit mix-ups are silent killers.
- **Missingness:** distinguish missing at random from missing for a reason (a test not ordered because the patient looked healthy); the pattern of missingness often leaks the label.
- **Target and temporal leakage:** check when each column becomes known (Chapter 9).
- **Imbalance:** for rare outcomes, report precision-recall metrics and calibrate thresholds; resampling changes predicted probabilities.
- **Privacy:** tabular records are the classic re-identification target (Chapter 11).

### 13.7 Time series and sensor streams

- **Always split by time,** with a gap between training and test windows when features use lagged values.
- **Clock and sampling issues:** resampling, time zones, daylight saving shifts and sensor gaps; record how each was handled.
- **Drift:** distributions shift with seasons, firmware updates and fleet changes; monitor input statistics in production and keep a rolling evaluation set.
- **Labels from events:** define event windows precisely; off-by-one windows create leakage.

### 13.8 Robotics and embodied data

- **Cross-embodiment pooling:** [Open X-Embodiment (2023)](https://arxiv.org/abs/2310.08864) pooled over one million robot trajectories from 22 robot types and showed that training on pooled data improved performance on many individual robots.
- **Diverse real-world collection:** [DROID (Khazatsky et al., 2024)](https://arxiv.org/abs/2403.12945) collected 76,000 teleoperated trajectories across many buildings and scenes, emphasizing environment diversity.
- **Simulation:** domain randomization (Chapter 6) supplies cheap data, but always validate on real hardware.
- **Synchronization and calibration:** camera, joint and force streams must share a clock; store calibration per episode.
- **Success labels and failures:** record failed attempts and their causes; they are as informative as successes.
- **Safety:** filter demonstrations that include unsafe actions, and record operator identity and skill.

### 13.9 Medical and other regulated data

- **De-identification standards:** US HIPAA allows de-identification by removing 18 listed identifiers (Safe Harbor) or by expert determination. Medical images carry identifiers in DICOM headers and sometimes burned into pixels.
- **Label quality:** expert disagreement is common; use adjudication panels and report agreement (Chapter 4).
- **Site effects:** hospital, scanner and protocol differences create shortcuts (Chapter 8); validate on external sites.
- **Governance:** data-use agreements, ethics approval and audit trails are prerequisites, not paperwork.

### Summary

| Modality | Main duplicate type | Main leakage risk | Main personal-data risk |
| --- | --- | --- | --- |
| Text | Reposts, boilerplate | Benchmarks on the web | Names, contact details |
| Code | Forks, vendored files | Benchmarks on GitHub | Secrets, author identities |
| Images | Resized copies | Test images re-uploaded | Faces, illegal content |
| Audio | Re-uploads | Same speaker in train and test | Voice biometrics |
| Video | Re-edited footage | Same scene across splits | Faces, voices |
| Tabular | Repeated records | Target and temporal leakage | Quasi-identifiers |
| Time series | Overlapping windows | Random splits | Location traces |
| Robotics | Repeated episodes | Same scene across splits | Bystanders in camera views |

### Exercises

1. Design a deduplication and split strategy for a dataset of video clips from 500 cooking channels.
2. List the checks you would run before training a speech model on call-center recordings.

### Reading list

- Gadre et al. (2023), *DataComp: In search of the next generation of multimodal datasets*.
- Radford et al. (2022), *Robust Speech Recognition via Large-Scale Weak Supervision*.
- Lozhkov et al. (2024), *StarCoder 2 and The Stack v2: The Next Generation*.
- Open X-Embodiment Collaboration (2023), *Open X-Embodiment: Robotic Learning Datasets and RT-X Models*.
- Petrov et al. (2023), *Language Model Tokenizers Introduce Unfairness Between Languages*.

## Appendix A. Checklists

### A.1 Before collecting

- [ ] Task, unit of data, and target population written down
- [ ] Provenance fields defined (source, time, license or consent basis, collector version)
- [ ] Legal basis checked for copyright, contract, personal data and acquisition
- [ ] Exclusions defined (opted-out sources, minors’ data, illegal content)
- [ ] Budget and volume targets set, with a coverage plan for key slices

### A.2 Before training

- [ ] Extraction, normalization and exact plus near-duplicate removal done, with removal logs
- [ ] Quality and content filters applied, and a sample of removed data read by a person
- [ ] Personal data masked or removed where there is no basis to keep it
- [ ] Labels audited: agreement reported, likely errors reviewed
- [ ] Coverage and bias audit done by slice
- [ ] Decontaminated against every evaluation set to be reported
- [ ] Dataset version ID recorded; dataset card written

### A.3 Before release

- [ ] Licenses and terms of every source permit the release
- [ ] Memorization and verbatim-reproduction tests run on the trained model
- [ ] Deletion and opt-out process documented and tested through lineage
- [ ] Training-content summary prepared where regulation requires one

## Appendix B. Glossary

| Term | Meaning |
| --- | --- |
| Active learning | Choosing which unlabeled examples to label next, usually by model uncertainty |
| Annealing | A final training phase that up-weights high-quality data while the learning rate decays |
| Canary string | A unique marker placed in a dataset so its presence in training can be filtered or detected |
| Confident learning | Finding likely label errors from out-of-fold predicted probabilities and per-class thresholds |
| Contamination | Evaluation data present in training data |
| Data card / datasheet | Structured documentation of a dataset’s purpose, sources, processing and limits |
| Differential privacy | A guarantee that outputs change little when any one person’s data is added or removed |
| Jaccard similarity | Size of the intersection of two sets divided by the size of their union |
| k-anonymity | Every record shares its quasi-identifiers with at least k−1 others |
| Leakage | Any path by which information about test answers reaches training |
| Lineage | The record of which sources and pipeline steps produced each data item |
| MinHash LSH | Hashing that estimates Jaccard similarity and groups likely near-duplicates without comparing all pairs |
| Model collapse | Loss of distribution tails when models are trained recursively on model-generated data |
| Quasi-identifier | An attribute that is not identifying alone but can single someone out in combination |
| TDM exception | A legal exception permitting text and data mining, such as Articles 3 and 4 of the EU DSM Directive |
| Weak supervision | Producing probabilistic labels from many noisy labeling functions instead of hand labels |

## Appendix C. References

All works below were cited in the text. Legal sources are dated; items marked **\[news report\]** or **\[secondary source\]** in Chapter 12 rest on reporting or commentary rather than a court document I opened.

- Abadi et al. (2016). [Deep Learning with Differential Privacy](https://arxiv.org/abs/1607.00133). CCS.
- Abbas et al. (2023). [SemDeDup](https://arxiv.org/abs/2303.09540).
- Alemohammad et al. (2023). [Self-Consuming Generative Models Go MAD](https://arxiv.org/abs/2307.01850).
- Ardila et al. (2020). [Common Voice: A Massively-Multilingual Speech Corpus](https://arxiv.org/abs/1912.06670). LREC.
- Aroyo and Welty (2015). [Truth Is a Lie: Crowd Truth and the Seven Myths of Human Annotation](https://doi.org/10.1609/aimag.v36i1.2564). AI Magazine.
- Bai et al. (2022). [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073).
- Bender and Friedman (2018). [Data Statements for NLP](https://aclanthology.org/Q18-1041/). TACL.
- Bonawitz et al. (2017). [Practical Secure Aggregation for Privacy-Preserving Machine Learning](https://eprint.iacr.org/2017/281). CCS.
- Broder (1997). [On the Resemblance and Containment of Documents](https://doi.org/10.1109/SEQUEN.1997.666900).
- Brown et al. (2020). [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165).
- Buolamwini and Gebru (2018). [Gender Shades](https://proceedings.mlr.press/v81/buolamwini18a.html). FAccT.
- Carlini et al. (2021). [Extracting Training Data from Large Language Models](https://arxiv.org/abs/2012.07805). USENIX Security.
- Carlini et al. (2023). [Quantifying Memorization Across Neural Language Models](https://arxiv.org/abs/2202.07646). ICLR.
- Chen et al. (2024). [Panda-70M](https://arxiv.org/abs/2402.19479). CVPR.
- Cohen (1960). [A Coefficient of Agreement for Nominal Scales](https://doi.org/10.1177/001316446002000104).
- Conneau et al. (2020). [Unsupervised Cross-lingual Representation Learning at Scale](https://arxiv.org/abs/1911.02116). ACL.
- Cui et al. (2023). [UltraFeedback](https://arxiv.org/abs/2310.01377).
- Dawid and Skene (1979). [Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm](https://doi.org/10.2307/2346806).
- DeVries et al. (2019). [Does Object Recognition Work for Everyone?](https://arxiv.org/abs/1906.02659)
- Dodge et al. (2021). [Documenting Large Webtext Corpora: C4](https://arxiv.org/abs/2104.08758). EMNLP.
- Dwork et al. (2006). [Calibrating Noise to Sensitivity in Private Data Analysis](https://doi.org/10.1007/11681878_14). TCC.
- Ethayarajh et al. (2024). [KTO: Model Alignment as Prospect Theoretic Optimization](https://arxiv.org/abs/2402.01306).
- European Data Protection Board (2024). [Opinion 28/2024 on AI models](https://www.edpb.europa.eu/our-work-tools/our-documents/opinion-board-art-64/opinion-282024-certain-data-protection-aspects_en).
- European Commission (2026). [AI Omnibus enters into force](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force).
- Eyuboglu et al. (2022). [Domino: Discovering Systematic Errors with Cross-Modal Embeddings](https://arxiv.org/abs/2203.14960). ICLR.
- Gadre et al. (2023). [DataComp](https://arxiv.org/abs/2304.14108). NeurIPS.
- Gao et al. (2020). [The Pile](https://arxiv.org/abs/2101.00027).
- Gebru et al. (2021). [Datasheets for Datasets](https://arxiv.org/abs/1803.09010). CACM.
- Geirhos et al. (2020). [Shortcut Learning in Deep Neural Networks](https://arxiv.org/abs/2004.07780).
- Gerstgrasser et al. (2024). [Is Model Collapse Inevitable?](https://arxiv.org/abs/2404.01413)
- Ghorbani and Zou (2019). [Data Shapley](https://arxiv.org/abs/1904.02868). ICML.
- Gilardi, Alizadeh and Kubli (2023). [ChatGPT Outperforms Crowd Workers for Text-Annotation Tasks](https://doi.org/10.1073/pnas.2305016120). PNAS.
- Golchin and Surdeanu (2023). [Time Travel in LLMs: Tracing Data Contamination](https://arxiv.org/abs/2308.08493).
- Grattafiori et al. (2024). [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783).
- Gunasekar et al. (2023). [Textbooks Are All You Need](https://arxiv.org/abs/2306.11644).
- Guo et al. (2025). [DeepSeek-R1](https://arxiv.org/abs/2501.12948).
- Hoffmann et al. (2022). [Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556).
- Jain et al. (2024). [LiveCodeBench](https://arxiv.org/abs/2403.07974).
- Joulin et al. (2016). [Bag of Tricks for Efficient Text Classification](https://arxiv.org/abs/1607.01759).
- Kaplan et al. (2020). [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361).
- Kapoor and Narayanan (2023). [Leakage and the Reproducibility Crisis in ML-based Science](https://doi.org/10.1016/j.patter.2023.100804). Patterns.
- Khazatsky et al. (2024). [DROID](https://arxiv.org/abs/2403.12945).
- Kocetkov et al. (2022). [The Stack](https://arxiv.org/abs/2211.15533).
- Koh and Liang (2017). [Understanding Black-box Predictions via Influence Functions](https://arxiv.org/abs/1703.04730). ICML.
- Landis and Koch (1977). [The Measurement of Observer Agreement for Categorical Data](https://doi.org/10.2307/2529310).
- Lee et al. (2022). [Deduplicating Training Data Makes Language Models Better](https://arxiv.org/abs/2107.06499). ACL.
- Li et al. (2024). [DataComp-LM](https://arxiv.org/abs/2406.11794).
- Lightman et al. (2023). [Let’s Verify Step by Step](https://arxiv.org/abs/2305.20050).
- Liu et al. (2024). [RegMix](https://arxiv.org/abs/2407.01492).
- Longpre et al. (2023). [The Flan Collection](https://arxiv.org/abs/2301.13688).
- Longpre et al. (2023). [The Data Provenance Initiative](https://arxiv.org/abs/2310.16787).
- Longpre et al. (2024). [Consent in Crisis](https://arxiv.org/abs/2407.14933).
- Lozhkov et al. (2024). [StarCoder 2 and The Stack v2](https://arxiv.org/abs/2402.19173).
- McMahan et al. (2017). [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://arxiv.org/abs/1602.05629). AISTATS.
- Muennighoff et al. (2023). [Scaling Data-Constrained Language Models](https://arxiv.org/abs/2305.16264). NeurIPS.
- Narayanan and Shmatikov (2008). [Robust De-anonymization of Large Sparse Datasets](https://doi.org/10.1109/SP.2008.33). IEEE S&P.
- Nasr et al. (2023). [Scalable Extraction of Training Data from (Production) Language Models](https://arxiv.org/abs/2311.17035).
- Northcutt, Athalye and Mueller (2021). [Pervasive Label Errors in Test Sets](https://arxiv.org/abs/2103.14749). NeurIPS Datasets and Benchmarks.
- Northcutt, Jiang and Chuang (2021). [Confident Learning](https://arxiv.org/abs/1911.00068). JAIR.
- Open X-Embodiment Collaboration (2023). [Open X-Embodiment](https://arxiv.org/abs/2310.08864).
- Oren et al. (2023). [Proving Test Set Contamination in Black Box Language Models](https://arxiv.org/abs/2310.17623).
- Ouyang et al. (2022). [Training Language Models to Follow Instructions with Human Feedback](https://arxiv.org/abs/2203.02155).
- Penedo et al. (2023). [The RefinedWeb Dataset](https://arxiv.org/abs/2306.01116).
- Penedo et al. (2024). [The FineWeb Datasets](https://arxiv.org/abs/2406.17557).
- Petrov et al. (2023). [Language Model Tokenizers Introduce Unfairness Between Languages](https://arxiv.org/abs/2305.15425).
- Pushkarna, Zaldivar and Kjartansson (2022). [Data Cards](https://arxiv.org/abs/2204.01075). FAccT.
- Radford et al. (2022). [Robust Speech Recognition via Large-Scale Weak Supervision](https://arxiv.org/abs/2212.04356).
- Rae et al. (2021). [Scaling Language Models: Gopher](https://arxiv.org/abs/2112.11446).
- Rafailov et al. (2023). [Direct Preference Optimization](https://arxiv.org/abs/2305.18290).
- Raffel et al. (2020). [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer (C4)](https://arxiv.org/abs/1910.10683). JMLR.
- Ratner et al. (2017). [Snorkel](https://arxiv.org/abs/1711.10160). VLDB.
- Rocher, Hendrickx and de Montjoye (2019). [Estimating the Success of Re-identifications](https://doi.org/10.1038/s41467-019-10933-3). Nature Communications.
- Sagawa et al. (2020). [Distributionally Robust Neural Networks (Waterbirds)](https://arxiv.org/abs/1911.08731). ICLR.
- Sainz et al. (2023). [NLP Evaluation in Trouble](https://arxiv.org/abs/2310.18018).
- Sambasivan et al. (2021). [Data Cascades in High-Stakes AI](https://dl.acm.org/doi/10.1145/3411764.3445518). CHI.
- Schuhmann et al. (2022). [LAION-5B](https://arxiv.org/abs/2210.08402). NeurIPS.
- Settles (2009). [Active Learning Literature Survey](https://burrsettles.com/pub/settles.activelearning.pdf).
- Shankar et al. (2017). [No Classification without Representation](https://arxiv.org/abs/1711.08536).
- Sharma et al. (2023). [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548).
- Shi et al. (2023). [Detecting Pretraining Data from Large Language Models](https://arxiv.org/abs/2310.16789).
- Shokri et al. (2017). [Membership Inference Attacks against Machine Learning Models](https://arxiv.org/abs/1610.05820). IEEE S&P.
- Shumailov et al. (2024). [AI Models Collapse When Trained on Recursively Generated Data](https://doi.org/10.1038/s41586-024-07566-y). Nature.
- Singhal et al. (2023). [A Long Way to Go: Length Correlations in RLHF](https://arxiv.org/abs/2310.03716).
- Snow et al. (2008). [Cheap and Fast, But is it Good?](https://aclanthology.org/D08-1027/) EMNLP.
- Soldaini et al. (2024). [Dolma](https://arxiv.org/abs/2402.00159). ACL.
- Sorscher et al. (2022). [Beyond Neural Scaling Laws: Beating Power Law Scaling via Data Pruning](https://arxiv.org/abs/2206.14486). NeurIPS.
- Srivastava et al. (2022). [Beyond the Imitation Game (BIG-bench)](https://arxiv.org/abs/2206.04615).
- Stadler, Oprisanu and Troncoso (2022). [Synthetic Data: Anonymisation Groundhog Day](https://arxiv.org/abs/2011.07018). USENIX Security.
- Sweeney (2000). [Simple Demographics Often Identify People Uniquely](https://dataprivacylab.org/projects/identifiability/paper1.pdf).
- Sweeney (2002). [k-Anonymity: A Model for Protecting Privacy](https://doi.org/10.1142/S0218488502001648).
- Thomson Reuters v. ROSS Intelligence (3rd Cir., Sept 30, 2026). [Opinion](http://ca3.uscourts.gov/opinarch/252153p.pdf).
- Bartz v. Anthropic (N.D. Cal., July 20, 2026). [Order granting final approval](https://law.justia.com/cases/federal/district-courts/california/candce/4:2024cv05417/434709/680/).
- Tobin et al. (2017). [Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World](https://arxiv.org/abs/1703.06907). IROS.
- UK Government (2026). [Report on Copyright and Artificial Intelligence](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence).
- Veselovsky, Ribeiro and West (2023). [Artificial Artificial Artificial Intelligence](https://arxiv.org/abs/2306.07899).
- Villalobos et al. (2024). [Will We Run Out of Data?](https://arxiv.org/abs/2211.04325)
- Wang et al. (2023). [Self-Instruct](https://arxiv.org/abs/2212.10560). ACL.
- Xie et al. (2023). [DoReMi](https://arxiv.org/abs/2305.10429). NeurIPS.
- Zech et al. (2018). [Variable Generalization Performance of a Deep Learning Model to Detect Pneumonia](https://doi.org/10.1371/journal.pmed.1002683). PLOS Medicine.
- Zelikman et al. (2022). [STaR: Bootstrapping Reasoning with Reasoning](https://arxiv.org/abs/2203.14465). NeurIPS.
- Zha et al. (2023). [Data-centric Artificial Intelligence: A Survey](https://arxiv.org/abs/2303.10158).
- Zhang et al. (2024). [A Careful Examination of LLM Performance on Grade School Arithmetic (GSM1k)](https://arxiv.org/abs/2405.00332).
- Zhou et al. (2023). [LIMA: Less Is More for Alignment](https://arxiv.org/abs/2305.11206).
- Zhu, Liu and Han (2019). [Deep Leakage from Gradients](https://arxiv.org/abs/1906.08935). NeurIPS.
