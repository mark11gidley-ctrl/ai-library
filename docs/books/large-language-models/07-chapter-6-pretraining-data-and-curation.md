# Chapter 6. Pretraining data and curation


Data quality is the largest lever on model quality that a team fully controls. Two models with the same architecture and compute can differ by the equivalent of several times more compute depending only on how their training text was filtered, deduplicated and mixed. Open frontier models now train on 15 to 40 trillion tokens; [Llama 3 (Meta, 2024)](https://arxiv.org/abs/2407.21783) used over 15 trillion and [Qwen3 (Alibaba, 2025)](https://arxiv.org/abs/2505.09388) about 36 trillion.

## 6.1 Where the text comes from

| Source | Role | Main issues |
| --- | --- | --- |
| Web crawl (Common Crawl and private crawls) | The bulk of tokens; breadth of topics and styles | Boilerplate, spam, duplicates, low quality, personal data, copyrighted material |
| Code (public repositories) | Programming skill; also improves structured reasoning | Licenses, generated and duplicated files, secrets in code |
| Books, academic papers, reference works | Long-form coherence, depth, factual density | Licensing and legal risk; limited quantity |
| Mathematics (papers, forums, problem sets) | Quantitative reasoning | Formula extraction from PDFs and HTML is error-prone |
| Multilingual text | Coverage of other languages | Far less high-quality text per language; tokenizer cost |
| Synthetic data | Targeted skills, reasoning traces, rephrased web text | Model collapse if overused; errors and stylistic narrowing |

## 6.2 The curation pipeline

1. **Extraction.** Convert raw HTML or PDF into clean text, dropping navigation, ads and markup. Extractor choice alone measurably changes downstream quality.
2. **Language identification.** Classify each document’s language (fastText classifiers are standard) and route it accordingly.
3. **Heuristic filtering.** Drop documents with too few words, too many symbols, repeated lines, missing punctuation or known boilerplate. The Gopher and C4 rule sets are common starting points.
4. **Deduplication.** Remove exact duplicates by hashing, then near-duplicates with MinHash locality-sensitive hashing over word n-grams. [Lee et al. (2021)](https://arxiv.org/abs/2107.06499) showed deduplication reduces memorized output and improves efficiency.
5. **Model-based quality filtering.** Train a small classifier to score documents by how much they resemble a high-quality reference set, then keep the top fraction. FineWeb-Edu used an LLM to rate educational value and trained a classifier on those ratings.
6. **Safety and privacy filtering.** Remove or mask personal information, malware, and illegal or extremely toxic content.
7. **Decontamination.** Remove documents that overlap with evaluation benchmarks (Chapter 13), usually by matching long n-grams.

## 6.3 Open datasets as reference points

- [The Pile (Gao et al., 2020)](https://arxiv.org/abs/2101.00027): an 825 GB mixture of 22 curated sources that established mixing diverse domains.
- [RefinedWeb (Penedo et al., 2023)](https://arxiv.org/abs/2306.01116): showed that carefully filtered and deduplicated web data alone can match curated mixtures.
- [Dolma (Soldaini et al., 2024)](https://arxiv.org/abs/2402.00159): a fully documented 3-trillion-token open corpus behind the OLMo models.
- [FineWeb and FineWeb-Edu (Penedo et al., 2024)](https://arxiv.org/abs/2406.17557): 15 trillion tokens of processed Common Crawl, with ablations for every pipeline step; the educational subset gave large gains on knowledge and reasoning benchmarks.
- [DataComp-LM (Li et al., 2024)](https://arxiv.org/abs/2406.11794): a benchmark that holds model and training fixed and varies only the data; its best filter was a simple fastText classifier trained to recognise instruction-like, high-quality text.

## 6.4 Mixtures, curricula and annealing

The proportion of each domain matters as much as its quality. Mixtures are usually tuned with small proxy models and then scaled. Most modern recipes also change the mixture over time:

- **Main phase.** Broad web-heavy data for most of the token budget.
- **Mid-training or annealing.** In the final portion of training, while the learning rate decays, the mix shifts toward high-quality sources: math, code, reasoning, curated instructions and long documents. Gains from data seen during this phase are disproportionately large, which also makes annealing a cheap way to test the value of a new dataset.
- **Long-context extension.** A short phase on long documents with an adjusted RoPE base (Chapter 3).

## 6.5 Synthetic data

Model-generated text is now a substantial share of many training sets. [Gunasekar et al. (2023), “Textbooks Are All You Need”](https://arxiv.org/abs/2306.11644) trained small but capable code models largely on LLM-written textbook-style data. Common uses are rephrasing web pages into cleaner forms, generating exercises with worked solutions, translating, and producing reasoning traces verified by checkers. The risk is a feedback loop: training repeatedly on a model’s own outputs narrows the distribution and loses rare information ([Shumailov et al., 2024, *Nature*](https://www.nature.com/articles/s41586-024-07566-y)). Mixing with fresh human data and verifying synthetic content against ground truth limits this.

## 6.6 Running out of data

High-quality human text is finite. [Muennighoff et al. (2023)](https://arxiv.org/abs/2305.16264) found that repeating data for up to about 4 epochs costs little compared with fresh data, but returns fall quickly beyond that. Responses include squeezing more from existing text with better filtering and rephrasing, using more code, math and multilingual data, multimodal data (Chapter 11), synthetic data, and shifting compute toward post-training and reinforcement learning, where the model generates its own training signal (Chapters 9 and 10).

## 6.7 Legal and ethical constraints

Training on scraped text raises unresolved copyright questions, which are being litigated in several jurisdictions, as well as privacy obligations under laws such as the EU’s GDPR. Practical consequences for a data team: honour robots.txt and opt-out signals, keep records of provenance, filter personal data, and expect data documentation to be requested under regulation. The companion book on safety and governance covers the policy side.

## Key takeaways

A model is largely what it reads. Extraction, deduplication, model-based quality filtering and careful mixing (especially high-quality data during learning-rate decay) are where much of the advantage between labs comes from, and synthetic data is now a standard, carefully controlled ingredient.
