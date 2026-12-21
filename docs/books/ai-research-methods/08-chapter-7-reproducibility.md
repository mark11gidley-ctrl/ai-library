# Chapter 7. Reproducibility


A result that others cannot reproduce cannot be built on, and increasingly it cannot be published. Reproducibility is cheapest when designed in from the first experiment: version everything, drive every run from a saved configuration, log every result automatically, and document models and data in standard cards. Retrofitting it the week before a deadline is painful and rarely complete.

## 7.1 Why it matters and how often it fails

Edward Raff tried to reproduce 255 ML papers without using the authors’ code and succeeded for about 63.5% of them ([Raff, 2019](https://arxiv.org/abs/1909.06674)). Papers that were more readable, gave hyperparameters and answered author emails were more likely to reproduce. The NeurIPS 2019 reproducibility program, reported by [Pineau et al. (2021)](https://arxiv.org/abs/2003.12206), introduced a code submission policy, a community reproducibility challenge and the checklist that became today’s NeurIPS paper checklist.

Three terms are worth keeping apart.

- **Repeatable:** you get the same result when you rerun your own code.
- **Reproducible:** someone else gets the same result with your code and data.
- **Replicable:** someone else reaches the same conclusion with their own implementation or new data.

The last is what science ultimately needs. The first two are what you control directly.

## 7.2 Code

Venues now expect code. The [NeurIPS 2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook) asks that supplementary code include training and evaluation code and dependency specifications, be self-contained and executable or explain why not, and be anonymized at submission. Accepted papers should provide public links.

A layout that works for most projects:

```text
project/
  README.md            # what, how to install, how to reproduce each table
  pyproject.toml       # pinned dependencies (or environment.yml / uv.lock)
  configs/             # one file per experiment; nothing hard-coded
  src/                 # library code: data, models, training, evaluation
  scripts/             # entry points: train.py, evaluate.py, make_tables.py
  analysis/            # notebooks and scripts that build figures from logs
  results/             # raw per-seed outputs (or a link to where they live)
  docs/                # model card, datasheet, pre-analysis plan
  LICENSE
```

The README should map every table and figure in the paper to the exact command that produces it. The ML Code Completeness Checklist, published by Papers with Code in its [releasing-research-code](https://github.com/paperswithcode/releasing-research-code) repository, lists five items worth meeting: dependency specification, training code, evaluation code, pretrained models, and a README with a results table and the commands that produce it.

## 7.3 Configurations and experiment tracking

Every run should be fully described by a configuration file plus a code version. If you cannot rerun a number from last month exactly, it is not yet a result.

- **Drive runs from configs,** never from edited code. Tools such as Hydra or plain YAML files work well.
- **Record the git commit** with every run, and refuse to launch from a dirty working tree for final runs.
- **Log automatically:** configuration, commit, seed, hardware, wall time, all metrics and the path to every checkpoint. Weights & Biases, MLflow, or a simple JSON-lines file all work.
- **Version data:** store a hash or version of each dataset with the run. DVC or dataset versions on Hugging Face help.
- **Pin environments:** lock files for Python packages, plus CUDA and driver versions; a container image for anything complex.

A minimal configuration for one run of the running example:

```yaml
experiment: filter_comparison_v1
model: base-1b              # exact checkpoint name and revision
data:
  pool: instruct-pool-50k@v3   # dataset version
  filter: perplexity
  n_examples: 10000
  dedup: true
train:
  epochs: 3
  lr: 2.0e-5
  batch_size: 64
  seed: 3
eval:
  suite: core6-v2
  checkpoint: final
```

## 7.4 Determinism and its limits

Bit-identical reruns on GPUs are often impossible. Some GPU kernels are non-deterministic, and results can change with hardware, library versions and batch layout. Do what is reasonable and report the rest.

- Set seeds for Python, NumPy and your framework, and record them.
- In PyTorch, deterministic algorithms can be requested with `torch.use_deterministic_algorithms(True)`, at some cost in speed.
- Keep data order fixed per seed.
- Accept that small run-to-run differences remain, and handle them statistically with multiple seeds (Chapter 5).

For language-model evaluation, small choices change scores: prompt format, few-shot examples, answer extraction, tokenization and generation settings. [Biderman et al. (2024)](https://arxiv.org/abs/2405.14782), drawing on experience maintaining the open-source lm-evaluation-harness, recommend sharing exact prompts and evaluation code, reporting all settings, and comparing models only under identical evaluation setups.

## 7.5 Model cards and datasheets

Model cards and datasheets are short, standard documents that tell others what an artifact is for, how it was made and where it fails.

- **Model cards**, proposed by [Mitchell et al. (2019)](https://arxiv.org/abs/1810.03993), describe a trained model: intended use, training data, evaluation results broken down by relevant groups, limitations and ethical considerations. Hugging Face uses this format for model repositories.
- **Datasheets for datasets**, proposed by [Gebru et al. (2021)](https://arxiv.org/abs/1803.09010), answer questions about a dataset’s motivation, composition, collection process, preprocessing, uses, distribution and maintenance.

A condensed model card for a research release:

```markdown
# Model card: <name> (<version>)
Developed by / contact:
Base model and license:
Intended use: research on <topic>; not intended for <out-of-scope uses>
Training data: <datasets with versions and licenses>; filtering: <method>
Training procedure: <config link>, <compute: GPU type x hours>
Evaluation: <suite, metrics, seeds, CIs>; per-subgroup results if relevant
Known limitations and failure modes:
Risks and mitigations:
Citation:
```

## 7.6 Reporting compute

Report the compute behind your results: GPU or accelerator type, number, hours per run, and total hours including failed and preliminary runs where you can. The NeurIPS checklist asks for this explicitly. Compute reporting lets readers judge whether they can reproduce the work and puts efficiency claims in context. Emma Strubell and colleagues’ [Energy and Policy Considerations for Deep Learning in NLP](https://arxiv.org/abs/1906.02243) (2019) helped make energy and cost a standard part of reporting.

## 7.7 Worked example: a reproducibility pass

Two weeks before submission, the running-example team spent two days on a reproducibility pass.

1. **A clean-machine test.** A team member who had not written the training code cloned the repository onto a fresh cloud machine and reproduced one row of the main table from the README alone. It failed twice: a missing dependency and a hard-coded path. Both were fixed.
2. **Table scripts.** Every table was regenerated from raw logs by `make_tables.py`. One number in the draft did not match; it had been copied by hand from an older run.
3. **Cards.** They wrote a model card for the released checkpoints and a datasheet for the filtered dataset.
4. **Anonymization.** They removed names from code comments, git history and file paths, and uploaded an anonymized copy as supplementary material.

The mismatched number would have been an embarrassing erratum after publication. The pass found it for the cost of two days.

## Checklist for Chapter 7

- [ ] Every result can be regenerated from a config file, a commit and a seed.
- [ ] The README maps each table and figure to a command.
- [ ] Dependencies are pinned and a clean-machine test has passed.
- [ ] Evaluation prompts, settings and code are released exactly as used.
- [ ] Released models and datasets have model cards and datasheets, and compute is reported.
