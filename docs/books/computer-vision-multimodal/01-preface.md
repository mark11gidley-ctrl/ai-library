# Preface


This book teaches how machines see: from the physics of a single pixel to vision-language models that read documents, ground phrases in images and act in the physical world. It is written for engineers and researchers who will specialize in computer vision or multimodal AI and need both the durable foundations and a working map of the 2026 state of the art.

## Who it is for

- Machine learning engineers moving into perception, robotics, medical imaging, AR or autonomous systems.
- Graduate students and researchers who want one coherent reference before reading the primary literature.
- Technical leads who must choose architectures, datasets, metrics and deployment targets.

## Prerequisites

You should be comfortable with linear algebra, probability, gradient-based optimization and PyTorch-style deep learning. The companion volumes cover these in depth: *Mathematics for AI* (the workbook), *The AI Specialist’s Handbook* (the broad field map), *Building AI Systems* (production engineering), *Large Language Models in Depth* (transformers and language modelling), *AI Research Methods* (experiment design and statistics) and *AI Safety and Governance*. This book assumes the transformer is familiar and does not re-derive attention from scratch.

## How the book is organised

1. **Foundations (Chapters 1 to 4):** image formation, convolutional networks, vision transformers and self-supervised representation learning.
2. **Core perception tasks (Chapters 5 to 8):** detection, segmentation, video and 3D vision.
3. **Generation and language (Chapters 9 to 11):** generative models in brief, contrastive vision-language pretraining and modern vision-language models.
4. **Practice (Chapters 12 to 14):** evaluation, edge deployment and three application domains.
5. **Frontier (Chapter 15):** where the field stands at the end of 2026 and the open problems worth working on.

Each chapter ends with a summary and a short reading list of primary sources. Equations are given where they carry the idea; worked examples show the numbers.

## A note on sources

Every paper cited is a real, published work, identified by authors, year and venue or arXiv number. Claims about systems released in 2025 and 2026 were checked against public sources at the time of writing and are flagged where details could not be independently confirmed. Benchmarks saturate and leaderboards move quickly, so treat any specific score as a snapshot and check the current figure before relying on it.

## Three ideas to carry through the book

- **Inductive bias trades against data.** Convolutions encode locality and translation equivariance; transformers encode little and learn more from scale. Most design choices in vision are a point on this curve.
- **Representation first, task second.** The strongest systems learn general visual features from large unlabeled or weakly labelled data, then adapt cheaply to each task.
- **Evaluation is part of the model.** A metric that does not match the deployment condition will select the wrong model. Chapter 12 treats this as engineering, not bookkeeping.
