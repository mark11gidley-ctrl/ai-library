# Preface: how to use this book


This handbook is a single map of the knowledge a professional AI specialist needs in late 2026, from the mathematics underneath every model to the engineering, research, safety and career skills that turn knowledge into work. It is written for three readers: a strong student heading into AI, a software engineer moving into machine learning, and a working practitioner who wants a structured reference to fill gaps.

No single book can replace the textbooks, papers and courses it points to. Its job is different: to tell you what matters, why it matters, how the pieces connect, and where to go deeper. Every part ends with a summary and a short further-reading list, and Appendix A collects the foundational papers, textbooks and courses in one place. Citations point to real, published primary sources; arXiv identifiers are given so you can find each paper in seconds.

## What a specialist actually needs

AI work rests on four layers, and weakness in any one of them caps your growth.

1. **Foundations.** Linear algebra, calculus, probability, statistics, optimization and information theory. These are the language of every paper you will read.
2. **Craft.** Python, numerical computing, a deep learning framework, data handling, GPUs, version control and experiment tracking. This is how ideas become running systems.
3. **Methods.** Classical machine learning, deep learning, transformers and large language models, vision and speech, reinforcement learning and generative models. This is the body of technique.
4. **Judgment.** Evaluation, engineering for production, safety and alignment, ethics and law, and research method. This is what separates a person who can train a model from one who can be trusted to ship it.

## Suggested learning paths

| Starting point | Read first | Then | Typical time to working competence |
| --- | --- | --- | --- |
| Student with calculus, little programming | Parts I and II | Parts III, IV, V, IX | 12 to 18 months of steady study |
| Software engineer | Part I (refresh), Part III | Parts IV, V, X, IX | 6 to 12 months alongside work |
| Data scientist or statistician | Parts II and IV | Parts V, X, VII or VIII | 4 to 9 months |
| Researcher from another science | Parts II, III, IV | Part V, Part XIII, your domain chapter | 6 to 12 months |

The time ranges are rough planning figures, not measured outcomes; your pace depends on hours per week and on how much you build.

## How to study for retention

- **Build as you read.** Implement each core algorithm once from scratch (linear regression, logistic regression, a multilayer perceptron with backpropagation, a small transformer, a policy-gradient agent). You will understand it in a way reading cannot give you.
- **Read papers early.** Start with the classics in Appendix A, then move to recent work. Part XIII explains how to read a paper efficiently.
- **Reproduce one result.** Pick a well-documented paper and reproduce its main table at small scale. Nothing teaches experimental discipline faster.
- **Write.** Explain what you learn in short notes or blog posts. Writing exposes gaps in understanding.
- **Ship something.** A deployed project, even a small one, teaches evaluation, data quality and failure modes better than any course.

## Notation

Vectors are lower-case bold in most textbooks; in this book they are written in plain lower case (x, w) and matrices in upper case (X, W). A dataset of n examples is written as pairs (x\_i, y\_i). Expectations are written E\[·\], probabilities p(·), and the loss function L. Where a formula helps, it is shown as a display equation.

## A note on currency

AI moves quickly. Methods in Parts I to IV change slowly; the frontier topics in Parts V, VII, VIII and XII change monthly. This edition is current as of December 2026. Where a fact is likely to age, the text says so, and you should check the primary source before relying on it.
