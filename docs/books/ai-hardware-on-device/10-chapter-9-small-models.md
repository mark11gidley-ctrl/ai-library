# Chapter 9. Small models


A model that is used billions of times should be trained well past the compute-optimal point, because inference cost scales with model size while training is paid once. This is why small models of roughly 1 to 10 billion parameters, trained on very large datasets and distilled from larger teachers, now power most on-device and high-volume AI.

## 9.1 Scaling for inference, not just training

The Chinchilla study found that, for a fixed training budget, parameters and tokens should grow together, at roughly 20 tokens per parameter (Hoffmann et al., 2022). That rule minimizes training cost alone. Once lifetime inference is included, the optimum shifts toward smaller models trained on far more data (Sardana and Frankle, 2024):

$$
C_{\text{lifetime}} \approx 6\,N\,D_{\text{train}} + 2\,N\,D_{\text{infer}}
$$


Worked example: serving 10^13 tokens (ten trillion) over a model’s life costs 2N × 10^13 FLOP. For an 8-billion-parameter model that is 1.6 × 10^23 FLOP, already more than training it on 3 trillion tokens (6 × 8 × 10^9 × 3 × 10^12 = 1.44 × 10^23). Halving parameters halves every future inference, so spending extra training tokens to keep quality at a smaller size pays back quickly. Open model families followed this logic: Llama 3’s 8-billion-parameter model was trained on about 15 trillion tokens, nearly 100 times the Chinchilla ratio (Dubey et al., 2024).

## 9.2 Where small-model quality comes from

1. Data quality: heavily filtered and synthetic “textbook-quality” data let small models punch above their size (Gunasekar et al., 2023; Abdin et al., 2024).
2. Distillation: training on a larger teacher’s outputs or logits (Chapter 8). Gemma 2’s smaller models were trained with distillation from a larger model (Gemma Team, 2024).
3. Over-training: many more tokens per parameter, as above.
4. Pruning plus distillation: carving a smaller model out of a larger trained one (Muralidharan et al., 2024).
5. Post-training: instruction tuning and preference optimization, which matter as much at small scale as at large.

## 9.3 Architecture choices for efficiency

At small scale, architecture details have outsized effects on speed and memory:

- Depth versus width: for sub-billion models, deeper and thinner networks with shared embeddings performed better at equal size (Liu et al., 2024, MobileLLM).
- Grouped-query or multi-query attention to shrink the KV cache (Chapter 8).
- Embedding and output-layer sharing: with large vocabularies, embeddings can be a large share of a small model’s parameters.
- Sliding-window or local attention, and hybrid designs mixing attention with linear-time recurrent or state-space layers, to bound memory on long inputs.
- Mixture-of-experts for servers, where memory is plentiful but compute per token matters. On phones, total parameters must fit in RAM, so dense models usually win.

Vision models went through the same journey earlier: MobileNets replaced standard convolutions with depthwise-separable ones, cutting multiply-adds by about 8 to 9 times for a 3×3 kernel (Howard et al., 2017; Sandler et al., 2018), and EfficientNet scaled depth, width and resolution together (Tan and Le, 2019).

## 9.4 When small beats large

| Situation | Why a small model wins |
| --- | --- |
| High volume, narrow task (classification, extraction, routing) | A fine-tuned small model often matches a general large one at a small fraction of the cost |
| Latency-critical interaction (voice, AR overlays, autocomplete) | Fewer bytes per token means faster responses |
| Private or offline use | Fits on the device |
| Draft model for speculative decoding | Speed matters more than standalone quality |
| Agent sub-steps (tool selection, formatting) | Simple decisions do not need frontier reasoning |

Large models still win on open-ended reasoning, broad knowledge, long multi-step tasks and rare languages. A common production pattern is a router: a small model answers what it can and escalates the rest.

## 9.5 Sizing a small model for a device

Worked example: a phone app can spare 2.5 GB of RAM for the model and its cache.

1. Budget 0.5 GB for KV cache, activations and runtime.
2. That leaves 2.0 GB for weights. At 4 bits per weight (0.5 bytes), the model can have about 4 billion parameters; at 2 to 3 bits, about 5 to 8 billion, with QAT required.
3. Check decode speed with the bandwidth formula from Chapter 5, and prefill latency with the TOPS formula.
4. Evaluate on the actual tasks; then decide whether the remaining gap justifies cloud fallback.

## Summary

- Include inference in the scaling calculation; it favours smaller, longer-trained models.
- Data quality, distillation and over-training drive small-model quality.
- On devices, total parameters must fit RAM, which favours dense models at 2 to 4 bits.
- Route easy work to small models and hard work to large ones.

## Reading list

- Hoffmann et al. (2022). Training Compute-Optimal Large Language Models. NeurIPS 2022.
- Sardana and Frankle (2024). Beyond Chinchilla-Optimal: Accounting for Inference in Language Model Scaling Laws. ICML 2024.
- Gunasekar et al. (2023). Textbooks Are All You Need. arXiv:2306.11644.
- Abdin et al. (2024). Phi-3 Technical Report. arXiv:2404.14219.
- Gemma Team (2024). Gemma 2: Improving Open Language Models at a Practical Size. arXiv:2408.00118.
- Liu et al. (2024). MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases. ICML 2024.
- Howard et al. (2017). MobileNets. arXiv:1704.04861.
- Sandler et al. (2018). MobileNetV2. CVPR 2018.
- Tan and Le (2019). EfficientNet. ICML 2019.
