# Chapter 6. Datasets and Benchmarks


A benchmark result is only as trustworthy as the data behind it. Three problems undermine more ML papers than any modeling error: leakage between training and test data, contamination of test sets in the pretraining data of large models, and label errors in the benchmarks themselves. Check for all three before you believe a number, including your own.

## 6.1 What a benchmark measures

A benchmark is a proxy for a capability, not the capability itself. Inioluwa Deborah Raji and colleagues, in [AI and the Everything in the Whole Wide World Benchmark](https://arxiv.org/abs/2111.15366) (2021), argued that the field often treats narrow benchmarks as measures of general ability they were never designed to capture. Before using a benchmark, ask three questions.

- **Construct validity:** Does a higher score really mean more of the ability you care about, or could a model score well another way?
- **Headroom:** Is the benchmark saturated? When top systems are near human or ceiling performance, small gains are mostly noise and label error.
- **Fit:** Was it built for the population, language and task you study?

Benchmarks also age. [Recht et al. (2019)](https://arxiv.org/abs/1902.10811) built new test sets for CIFAR-10 and ImageNet following the original procedures and found accuracy drops of 3 to 15 points on CIFAR-10 and 11 to 14 points on ImageNet across many models, although models that did better on the original test sets still did better on the new ones. Years of reuse had tuned the field to the original test sets.

## 6.2 Leakage

Leakage happens when information that would not be available at prediction time reaches the model during training or model selection. Sayash Kapoor and Arvind Narayanan’s review [Leakage and the Reproducibility Crisis in Machine-Learning-Based Science](https://doi.org/10.1016/j.patter.2023.100804) (2023) found leakage affecting 294 papers across 17 fields and proposed a taxonomy. The common forms in ML research are listed below.

| Leakage type | Example | Prevention |
| --- | --- | --- |
| Train–test overlap | Duplicate or near-duplicate items in both splits | Deduplicate across splits before training |
| Group leakage | Images of the same patient, or code from the same repository, in both splits | Split by group, not by item |
| Temporal leakage | Training on data from after the test period | Split by time for any forecasting or “future” claim |
| Preprocessing leakage | Normalizing or selecting features using statistics from the full dataset | Fit preprocessing on training data only |
| Selection on test | Choosing checkpoints, prompts or hyperparameters by test score | Use a validation set; touch the test set once |
| Target leakage | A feature that encodes the label, such as a hospital code that reveals diagnosis | Audit features for what they reveal |

Deduplication is the cheapest defense. [Lee et al. (2022)](https://arxiv.org/abs/2107.06499) found that common language-modeling datasets contain many near-duplicates, that train–test overlap affected over 4% of the validation sets of standard datasets, and that deduplication cut verbatim memorization about tenfold while giving more honest evaluation.

## 6.3 Contamination in the era of large models

When a model is pretrained on much of the public web, its pretraining data may include your benchmark’s test set, its answers, or close paraphrases. This is contamination. It is a special case of leakage that you often cannot see, because pretraining data for many models is not public. [Sainz et al. (2023)](https://arxiv.org/abs/2310.18018) argued that contamination should be measured and reported for each benchmark and model, not assumed away.

Several detection methods exist. None is conclusive alone, so use more than one.

- **Direct search.** If training data is available, search it for exact and near-exact matches using n-gram overlap.
- **Completion probes.** Give the model the start of a test item and see whether it reproduces the rest verbatim. [Golchin and Surdeanu (2023)](https://arxiv.org/abs/2308.08493) used guided prompts that name the dataset and split.
- **Statistical tests for black-box models.** [Oren et al. (2023)](https://arxiv.org/abs/2310.17623) showed that a model which has memorized a benchmark assigns higher likelihood to its items in their canonical order than in shuffled orders, which gives a test with provable false-positive rates.
- **Membership scores.** The Min-K% Prob method of [Shi et al. (2023)](https://arxiv.org/abs/2310.16789) flags text on which a model’s least likely tokens are unusually likely, a sign it was seen in training.
- **Fresh parallel sets.** Build a new test set that mirrors the original. [Zhang et al. (2024)](https://arxiv.org/abs/2405.00332) built GSM1k to mirror the GSM8K math benchmark and found accuracy drops of up to 8 points, with several model families showing signs of overfitting to the original, while most frontier models showed little.
- **Time-based holdouts.** Use only test items created after a model’s training cutoff. [LiveCodeBench](https://arxiv.org/abs/2403.07974) (Jain et al., 2024) collects new programming problems continuously for this reason.

If you release a benchmark, help future researchers avoid contaminating it. Do not post test answers in plain text where crawlers can read them, consider keeping a private test split, and include a unique canary string in your files, as the [BIG-bench](https://arxiv.org/abs/2206.04615) authors did, so that training-data filters can find and exclude them.

## 6.4 Label errors and annotation quality

Test sets contain mistakes. [Northcutt, Athalye and Mueller (2021)](https://arxiv.org/abs/2103.14749) estimated an average of at least 3.3% label errors across ten widely used test sets, including about 6% in the ImageNet validation set, enough to change which model ranks first in some cases. Before trusting small gains:

- **Read examples.** Look at 50 to 100 random test items and the ones your model gets wrong. Many “errors” turn out to be ambiguous or mislabeled.
- **Measure annotator agreement** for any labels you create, with Cohen’s or Fleiss’ kappa or Krippendorff’s alpha, and report it.
- **Report how labels were made:** who annotated, with what instructions, at what pay, and how disagreements were resolved.

## 6.5 Building a new dataset or benchmark

New benchmarks are a valuable contribution, and NeurIPS runs a dedicated Evaluations and Datasets track for them ([2026 call for papers](https://neurips.cc/Conferences/2026/CallForPapers)). Strong dataset papers share several features.

1. **A clear purpose:** which capability it measures and why existing benchmarks fail to.
2. **Documented collection:** sources, licenses, consent, filtering and annotation, following [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) (Gebru et al., 2021).
3. **Validation of the construct:** evidence that scores track the capability, such as correlation with human judgments or expert review.
4. **Strong baselines,** including current frontier models where possible, and human performance.
5. **A plan against decay:** private test sets, periodic refreshes, or dynamic collection. [Dynabench](https://arxiv.org/abs/2104.14337) (Kiela et al., 2021) collects new adversarial examples with humans in the loop for this reason.
6. **Maintenance:** a named maintainer, a versioning scheme and a way to report errors.

For broad evaluation of language models, holistic frameworks such as [HELM](https://arxiv.org/abs/2211.09110) (Liang et al., 2022) report many metrics, including calibration, robustness and efficiency, across many scenarios rather than a single accuracy number. Borrow the idea even for small studies: one number rarely tells the whole story.

## 6.6 Worked example: auditing an evaluation suite

Before the main runs, the running-example team audited the six benchmarks in their evaluation suite.

1. **Overlap with training data.** They ran 13-gram overlap between every instruction-tuning example and every test item. Overlap was found for 41 items from one benchmark; those items were removed from training and the removal was reported.
2. **Contamination of the base model.** Its pretraining data was not public, so they ran completion probes on 200 items per benchmark and compared each original benchmark against a small set of freshly written items in the same style. One benchmark showed verbatim completions for 9% of items, so they reported it separately and did not use it for the main claim.
3. **Saturation.** One task already had base-model accuracy above 95%, so they dropped it from the suite mean.
4. **Label check.** They read 100 items per remaining benchmark and found ambiguous answers in 2 to 4% of items, which set a floor on what differences they would call meaningful.
5. **Reporting.** All four steps went into an appendix, with the scripts in the code release.

The audit took four days and removed the two weakest parts of their evaluation before a reviewer could find them.

## Checklist for Chapter 6

- [ ] I have deduplicated across splits and split by group or time where needed.
- [ ] No model, prompt or checkpoint was selected using the test set.
- [ ] I have checked my benchmarks for contamination with at least two methods and reported the results.
- [ ] I have read examples from every test set and know its approximate label-error rate.
- [ ] Any dataset I release has a datasheet, a license, a maintainer and a plan against contamination.
