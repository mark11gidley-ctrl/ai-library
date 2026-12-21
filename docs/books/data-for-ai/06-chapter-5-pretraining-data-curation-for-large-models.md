# Chapter 5. Pretraining Data Curation for Large Models


At equal compute, a carefully filtered and mixed corpus beats a larger unfiltered one, and the open-data work of 2023 to 2024 showed exactly how large that gap is. Pretraining curation means choosing sources, extracting text, filtering for quality, deduplicating, and setting the mixture and schedule.

## 5.1 Landmark open corpora

| Corpus | Year | Size (as released) | What it taught the field |
| --- | --- | --- | --- |
| [C4](https://arxiv.org/abs/1910.10683) | 2019 | About 750 GB of English text | Simple heuristic cleaning of Common Crawl works; later audits showed what it removed |
| [The Pile](https://arxiv.org/abs/2101.00027) | 2020 | 825 GiB from 22 sources | Diverse, domain-specific sources (papers, code, law) improve breadth |
| [RefinedWeb](https://arxiv.org/abs/2306.01116) | 2023 | 600B tokens released of 5T extracted | Well-filtered, deduplicated web data alone can match curated mixtures |
| [Dolma](https://arxiv.org/abs/2402.00159) | 2024 | 3T tokens | A fully documented, open pipeline and toolkit |
| [FineWeb](https://arxiv.org/abs/2406.17557) | 2024 | 15T tokens from 96 Common Crawl snapshots | Each filtering choice validated by training ablation models |
| [DCLM](https://arxiv.org/abs/2406.11794) | 2024 | 240T-token pool; DCLM-Baseline subset | A controlled benchmark for comparing data recipes at fixed compute |

## 5.2 Text extraction is a quality decision

FineWeb’s ablations found that extracting text from raw WARC files with a dedicated extractor (trafilatura) produced better models than using Common Crawl’s own WET text, because WET keeps navigation menus and boilerplate. The lesson generalizes: for PDFs, code repositories and scientific papers, the parser often matters more than any later filter. Evaluate extractors by training small models, not by eyeballing output.

## 5.3 Model-based quality filtering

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

## 5.4 Mixtures and schedules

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

## 5.5 Running data ablations

Treat every curation decision as an experiment:

1. Fix a small model (for example, 1B parameters) and a token budget (for example, 20 to 50B tokens).
2. Change one data decision at a time.
3. Evaluate on a broad suite of benchmarks that give signal at small scale (FineWeb used tasks such as HellaSwag, ARC and PIQA), with several seeds.
4. Confirm the winning recipes at a larger scale before committing.

Small-scale rankings mostly, but not always, hold at larger scale; DCLM studied this transfer explicitly and found strong but imperfect agreement across scales.

## 5.6 Safety and legal curation

Pretraining is where most personal data, copyrighted text and harmful content enters a model. At this stage:

- honor opt-outs and record provenance per document (Chapters 2 and 12);
- remove or mask personal data (Chapter 11);
- filter content that is illegal everywhere, such as child sexual abuse material, using hash-matching services and classifiers, and report it as the law requires;
- decide deliberately how much toxic text to keep: some is needed for a model to recognize and refuse harmful content.

## Summary

- Extraction, filtering, deduplication and mixture each change model quality measurably; validate each with ablations.
- Model-based filters drive the largest gains and carry homogenization and benchmark-targeting risks.
- Up-weighting small domains costs repetition; cap epochs per source.

## Exercises

1. Using the temperature formula, find the alpha at which Swahili reaches 4 epochs in a 1T-token run.
2. Design a three-run ablation to decide whether to include a new 100B-token forum dataset.

## Reading list

- Penedo et al. (2024), *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*.
- Li et al. (2024), *DataComp-LM: In Search of the Next Generation of Training Sets for Language Models*.
- Soldaini et al. (2024), *Dolma: An Open Corpus of Three Trillion Tokens for Language Model Pretraining Research*.
- Xie et al. (2023), *DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining*.
- Longpre et al. (2024), *A Pretrainer’s Guide to Training Data: Measuring the Effects of Data Age, Domain Coverage, Quality, and Toxicity*.
