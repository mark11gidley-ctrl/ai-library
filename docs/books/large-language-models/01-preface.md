# Preface


This book explains how a large language model works, from the bytes it reads to the tokens it writes, at the depth an AI specialist needs to build, train, evaluate or reason about one. It is the technical companion to *The AI Specialist’s Handbook*: the Handbook gives the map of the field, and this book walks one region of it in detail.

**Who it is for.** Readers who know linear algebra, probability and basic deep learning (backpropagation, softmax, cross-entropy). The companion *Mathematics for AI* workbook covers those foundations. Building applications on top of models, and the policy questions models raise, are covered by the other companion books, so this one stays on the model itself.

**How to read it.** Chapters 1 to 5 describe what a model *is*: history, tokens, embeddings, attention and the architectures built from it. Chapters 6 to 9 describe how a model is *made*: data, training at scale, scaling laws and post-training. Chapters 10 to 13 describe how a model is *used and measured*: reasoning, multimodality, inference and evaluation. Chapters 14 to 16 describe what we *understand and do not*: interpretability, limitations and the current frontier. Papers are linked where they are cited; the appendices gather the key equations, a glossary and a core reading list.

**Sources.** Every paper cited is a real, published work, linked to its arXiv or publisher page. Where a claim rests on a company announcement rather than a paper, the text says so. Where a figure could not be checked, it is labelled approximate. The field moves monthly; the frontier chapter is dated and should be read as a snapshot.

## Notation

| Symbol | Meaning |
| --- | --- |
| V | vocabulary size |
| T | sequence length in tokens |
| d (or d\_model) | width of the residual stream |
| h | number of attention heads; d\_h = d / h is the head width |
| L | number of transformer layers |
| N | number of non-embedding parameters |
| D | number of training tokens |
| C | training compute in FLOPs, roughly C ≈ 6ND |
| x\_t | the token at position t; x\_\<t is everything before it |
| p\_θ | the model’s distribution with parameters θ |

Vectors are rows; a matrix product XW maps each row of X through W. “log” is the natural logarithm unless a base is stated.
