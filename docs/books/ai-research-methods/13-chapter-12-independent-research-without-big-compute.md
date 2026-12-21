# Chapter 12. Independent Research Without Big Compute


You do not need a large cluster to publish at a top venue. You need a question that small-scale evidence can answer convincingly. Analysis, evaluation, interpretability, data and theory papers routinely run on one or a few GPUs, and some of the most cited methodology papers in this book, such as the reality checks in Chapter 5, are about measuring others’ claims more carefully.

## 12.1 Choose questions that fit your scale

The question “does my method beat the frontier?” needs frontier compute. Many other questions do not.

| Kind of question | Why small compute works | Example resources |
| --- | --- | --- |
| How do models learn or change during training? | Small, fully open model suites with saved checkpoints | [Pythia](https://arxiv.org/abs/2304.01373): 16 models from 70M to 12B parameters, 154 checkpoints each, trained on public data in a known order |
| What mechanism produces a behavior? | Interpretability often works on small models first | Open small models; toy settings such as [TinyStories](https://arxiv.org/abs/2305.07759), where models under 10M parameters write fluent stories |
| Is a published claim robust? | Re-evaluation needs inference, not training | Released checkpoints, open evaluation harnesses |
| How should we measure capability X? | Benchmarks need careful data, not big training runs | Model APIs and open models as test subjects |
| Does a fine-tuning method help? | Parameter-efficient methods fit on one GPU | [LoRA](https://arxiv.org/abs/2106.09685); [QLoRA](https://arxiv.org/abs/2305.14314), which fine-tuned a 65B model on a single 48 GB GPU |
| Why does an algorithm work? | Theory and controlled synthetic experiments | Toy tasks, small MLPs and transformers |

When your claim is about large models, state clearly what scale you tested and design for trends. Showing that an effect holds, grows or shrinks across three or four sizes is far more convincing than one point at the smallest size.

## 12.2 Getting compute

- **Free and low-cost notebooks.** Google Colab and Kaggle notebooks offer limited free GPU time, enough for small experiments and pilots.
- **Rented GPUs.** Cloud and GPU-rental marketplaces charge by the hour. With the budgeting method of Chapter 5, a well-designed small study often costs less than a conference registration.
- **Research programs.** Google’s TPU Research Cloud gives free TPU access to accepted researchers. In the United States, the National AI Research Resource (NAIRR), started by NSF as a pilot in 2024, provides compute, models and data to researchers, educators and students and was moving to a sustained national program in 2026 ([NSF](https://www.nsf.gov/cise/updates/nairr-2-years-advancing-american-artificial-intelligence)). Check [nairrpilot.org](https://nairrpilot.org) for current calls.
- **Cloud credits.** Cloud providers and some AI labs run credit programs for academics and startups. Terms change often; check each program’s current page.
- **Collaboration.** Open research communities such as EleutherAI coordinate volunteer projects and sometimes share compute. A collaborator in a lab can run the one large experiment a strong paper needs.

## 12.3 Make every run count

Limited compute rewards careful design more than abundant compute does.

1. **Start tiny.** Debug the full pipeline on a model and dataset small enough to run in minutes. Andrej Karpathy’s [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/) (2019) recommends beginning by overfitting a single batch to verify that the code can learn at all.
2. **Use minimal, readable training code.** Small reference implementations such as Karpathy’s [nanoGPT](https://github.com/karpathy/nanoGPT) are easier to modify and verify than large frameworks.
3. **Pilot before you scale.** Estimate variance and cost on a fraction of the budget (Chapter 5) before committing to the main runs.
4. **Cache everything expensive:** tokenized data, model outputs, embeddings and evaluation results.
5. **Use mixed precision, gradient checkpointing and parameter-efficient fine-tuning** where they fit the question.
6. **Kill bad runs early.** [Dodge et al. (2020)](https://arxiv.org/abs/2002.06305) found that many fine-tuning runs on small datasets diverge partway and showed that stopping unpromising runs early saves substantial compute.

## 12.4 Publishing as an independent researcher

- **Workshops first.** Non-archival workshop papers give feedback and visibility, and the work can still go to a main conference later.
- **TMLR** judges whether claims are supported, not whether results are state of the art, which suits careful small-scale studies.
- **Reproducibility work** is a recognized contribution. Venues and community challenges publish reproduction reports.
- **arXiv endorsement.** First-time submitters may need an endorsement from an established author in their category; collaborators and community members can help.
- **Affiliation.** You can list yourself as an independent researcher. Double-blind review means reviewers do not see affiliations during review.
- **Open everything.** Released code, data and model cards are how independent researchers build a reputation quickly.

## 12.5 Worked example: a one-GPU research plan

A researcher with one rented 24 GB GPU and a budget of about 200 GPU-hours wants to study how instruction-tuning data quality affects small models. Their plan:

1. **Question:** Does deduplication explain most of the benefit of data filtering at small scale, and does the share change with model size?
2. **Models:** four Pythia sizes from 160M to 1.4B parameters, so the trend can be measured, fine-tuned with LoRA.
3. **Design:** four data conditions × four sizes × five seeds = 80 runs, each costing between 10 minutes and 2 hours, for about 120 GPU-hours with evaluation.
4. **Margin:** the remaining budget covers the 50% failure margin from Chapter 5.
5. **Venue:** a workshop at the next major conference, then an extended version for TMLR.

The plan cannot say what happens at 70B, and the paper will say so. It can give a clean, well-powered answer about a trend across a tenfold range of sizes, which is a genuine contribution.

## Checklist for Chapter 12

- [ ] My question can be answered convincingly at the scale I can afford.
- [ ] I test at several sizes to show a trend, not one point.
- [ ] I have checked free, research and community compute options.
- [ ] My pipeline is debugged on a tiny setup before any expensive run.
- [ ] My target venue values careful evidence over state-of-the-art numbers.
