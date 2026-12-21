# Chapter 7. Training at scale


Pretraining a frontier model means running one optimization across tens of thousands of accelerators for weeks to months without diverging. Three engineering problems dominate: fitting the model and its optimizer state into memory, keeping every chip busy despite communication, and keeping the loss curve stable.

## 7.1 The optimizer

AdamW ([Kingma and Ba, 2014](https://arxiv.org/abs/1412.6980); [Loshchilov and Hutter, 2017](https://arxiv.org/abs/1711.05101)) has been the default for a decade. For gradient g\_t it keeps running averages of the gradient and its square, and applies weight decay separately from the gradient step:

$$
m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t, \quad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2, \quad \theta_t = \theta_{t-1} - \eta_t \left( \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon} + \lambda\, \theta_{t-1} \right)
$$


Typical settings are β₁ = 0.9, β₂ = 0.95, weight decay λ = 0.1, and gradient-norm clipping at 1.0.

**Learning-rate schedules.** A short linear warm-up is followed by decay. Cosine decay to about 10% of the peak was standard. The warmup–stable–decay (WSD) schedule, popularized by [MiniCPM (Hu et al., 2024)](https://arxiv.org/abs/2404.06395), holds the rate constant and then decays sharply at the end; it lets a team branch a decay from any checkpoint, which makes continued training and data experiments cheaper.

**Matrix-aware optimizers.** Muon (introduced by Keller Jordan in a [2024 write-up](https://kellerjordan.github.io/posts/muon/)) treats each weight matrix as a matrix: it takes the momentum update and approximately orthogonalizes it with a few Newton–Schulz iterations, so every direction in the update gets similar magnitude. [Liu et al. (2025)](https://arxiv.org/abs/2502.16982) showed it scales to large LLMs, and Moonshot used a Muon variant to train its Kimi K2 models. A careful benchmark by [Wen et al. (2025)](https://arxiv.org/abs/2509.02046) found the real speedup over a well-tuned AdamW is modest: about 1.3× below 0.5 billion parameters, shrinking to about 1.1× at 1.2 billion, with many published gains attributable to under-tuned baselines. The lesson generalizes: compare optimizers only against carefully tuned baselines and at final checkpoints.

**Hyperparameter transfer.** The maximal update parametrization (μP) of [Yang et al. (2022)](https://arxiv.org/abs/2203.03466) rescales initializations and per-layer learning rates so the optimal hyperparameters found on a small model remain near-optimal as width grows, replacing expensive sweeps at full scale.

## 7.2 Memory accounting

With mixed-precision AdamW, each parameter costs about 16 bytes: 2 for BF16 weights, 2 for BF16 gradients, 4 for an FP32 master copy, and 4 each for the two Adam moments. A 70-billion-parameter model therefore needs about 1.1 TB for weights and optimizer state alone, more than ten 80 GB accelerators, before counting activations. Activations grow with batch size, sequence length and depth; **activation checkpointing** stores only some of them and recomputes the rest during the backward pass, trading roughly a third more compute for much less memory.

## 7.3 Parallelism

No single device holds a frontier model, so training splits work along several axes at once (often called 3D, 4D or 5D parallelism):

| Axis | What is split | Main cost |
| --- | --- | --- |
| Data parallel | The batch; each replica holds the full model | All-reduce of gradients every step |
| Sharded data parallel ([ZeRO, Rajbhandari et al., 2019](https://arxiv.org/abs/1910.02054); PyTorch FSDP) | Optimizer state, gradients and weights across data-parallel ranks | Gathering weights layer by layer before use |
| Tensor parallel ([Megatron-LM, Shoeybi et al., 2019](https://arxiv.org/abs/1909.08053)) | Individual matrix multiplications, by rows or columns | Two all-reduces per layer; needs very fast links, so stays within a server |
| Pipeline parallel ([GPipe, Huang et al., 2018](https://arxiv.org/abs/1811.06965)) | Groups of layers across devices | Idle “bubbles” while the pipeline fills and drains, reduced by micro-batching and interleaved schedules |
| Sequence or context parallel | One long sequence across devices | Exchanging keys and values (Ring Attention) |
| Expert parallel | MoE experts across devices | All-to-all token exchange at every MoE layer |

The usual layout puts tensor parallelism inside a server (where links are fastest), pipeline and expert parallelism across a few servers, and data parallelism across everything else. Efficiency is reported as **model FLOPs utilization** (MFU): useful model FLOPs divided by the hardware’s peak. Well-tuned dense training reaches roughly 35% to 50% MFU; MoE and very long contexts are harder.

## 7.4 Numerical precision

FP32 is too slow and memory-hungry for most of the work. BF16 keeps FP32’s exponent range with fewer mantissa bits, so it rarely overflows and became the standard training format, with master weights and some reductions kept in FP32 ([Micikevicius et al., 2017](https://arxiv.org/abs/1710.03740) introduced the mixed-precision recipe). FP8 formats ([Micikevicius et al., 2022](https://arxiv.org/abs/2209.05433)) roughly double matrix-multiply throughput again on recent hardware but need careful scaling. [DeepSeek-V3](https://arxiv.org/abs/2412.19437) trained at frontier scale largely in FP8, using fine-grained per-block scaling factors to contain outliers. In 2026, FP4 appeared in production: DeepSeek-V4’s released instruct models store expert weights in FP4 (Chapter 12 covers low precision at inference).

## 7.5 Stability

Large runs suffer **loss spikes**: the loss jumps suddenly and either recovers or diverges. Common causes and remedies:

- **Growing attention logits.** Unbounded query–key dot products saturate the softmax. QK-normalization ([Dehghani et al., 2023](https://arxiv.org/abs/2302.05442)) or logit soft-capping (used in Gemma 2) bounds them.
- **Output-logit drift.** An auxiliary z-loss that penalizes the log of the softmax normalizer, used in PaLM ([Chowdhery et al., 2022](https://arxiv.org/abs/2204.02311)), keeps output logits near zero.
- **Bad data batches.** Spikes often line up with unusual data; skipping the offending batches after rewinding to a checkpoint is a standard response.
- **Learning rate and ε.** Too high a peak learning rate, or too small an Adam ε with tiny second moments, amplifies updates.

[OLMo 2 (2024)](https://arxiv.org/abs/2501.00656) documents in detail how QK-norm, reordered normalization and initialization changes removed spikes from a fully open training run.

## 7.6 Reliability

At tens of thousands of GPUs, hardware fails every few hours. Meta reported hundreds of unplanned interruptions over a 54-day window of Llama 3 405B training, mostly from GPU and memory faults ([Llama 3 report](https://arxiv.org/abs/2407.21783)). Production stacks checkpoint frequently and asynchronously, detect slow or faulty nodes automatically, and restart within minutes; the fraction of wall-clock time spent on useful training (“goodput”) is tracked as closely as MFU.

## Key takeaways

AdamW with warm-up and decay remains the baseline, with matrix optimizers such as Muon offering real but modest gains. Memory and communication are managed by combining data, tensor, pipeline, sequence and expert parallelism; precision has fallen from FP32 to BF16 to FP8 and, at inference, FP4; and stability depends on bounding logits, watching data and checkpointing constantly.
