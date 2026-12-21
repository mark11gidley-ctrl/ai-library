# Chapter 5: Fine-tuning


Fine-tune to change how a model behaves, not what it knows. Fine-tuning is the right tool for a consistent format, tone or narrow skill, and for distilling a large model’s behaviour into a smaller, cheaper one. For facts that change, use retrieval (Chapter 3). Exhaust prompting and retrieval first, and only fine-tune when an evaluation shows a gap they cannot close.

## 5.1 When fine-tuning pays off

| Goal | Fine-tune? | Why |
| --- | --- | --- |
| Follow a strict house style or output format | Yes | Behaviour is learned more reliably than instructed |
| Cut cost and latency by moving to a smaller model | Yes (distillation) | A small tuned model can match a large one on a narrow task |
| Teach domain vocabulary and phrasing | Often | Especially combined with retrieval |
| Add up-to-date facts | No | Facts go stale and are hard to remove; use RAG |
| Fix a few failure cases | Usually not | Better prompts or examples are faster to try |

## 5.2 Data is the work

- **Quality over quantity.** A few hundred to a few thousand clean, consistent examples often beat a large noisy set. Every example teaches; a wrong one teaches the wrong thing.
- **Match production.** Use the same prompt template, system message and input distribution the model will see live.
- **Cover the edges.** Include refusals, ambiguous inputs and “not enough information” cases, or the tuned model will lose those behaviours.
- **Hold out a test set** before training, and never tune on it. Deduplicate train against test (Chapter 7).
- **Record provenance and licences** for every source, and remove personal data you are not entitled to use.

## 5.3 Parameter-efficient fine-tuning with LoRA

Full fine-tuning updates every weight and needs memory for gradients and optimiser state for all of them. Low-rank adaptation (LoRA) freezes the base weights W and learns a low-rank update ([Hu et al., 2021](https://arxiv.org/abs/2106.09685)):

$$
W' = W + \frac{\alpha}{r} B A, \quad B \in \mathbb{R}^{d \times r},\; A \in \mathbb{R}^{r \times k},\; r \ll \min(d, k)
$$


B starts at zero, so training begins exactly at the base model. The adapter is small enough to store per customer or per task, and it can be merged into W for serving with no added latency. QLoRA goes further, training LoRA adapters on top of a base model quantized to 4 bits, which brought fine-tuning of large models within reach of a single GPU ([Dettmers et al., 2023](https://arxiv.org/abs/2305.14314)).

This NumPy example shows the arithmetic: zero-initialised B leaves outputs unchanged, the merged weight gives the same outputs as the separate adapter, and a rank-16 adapter on a 4096 × 4096 layer trains under 1 percent of its parameters. **Tested**:

```python
"""The LoRA update in numpy: W' = W + (alpha/r) * B @ A (Hu et al., 2021)."""
import numpy as np
rng = np.random.default_rng(0)
d_out, d_in, r, alpha = 4096, 4096, 16, 32
W = rng.standard_normal((d_out, d_in)).astype(np.float32) * 0.02   # frozen
A = rng.standard_normal((r, d_in)).astype(np.float32) * 0.01        # trainable, random init
B = np.zeros((d_out, r), dtype=np.float32)                          # trainable, zero init
x = rng.standard_normal((8, d_in)).astype(np.float32)
assert np.allclose(x @ W.T, x @ W.T + (alpha / r) * (x @ A.T) @ B.T)  # zero B: no change at start
B = rng.standard_normal((d_out, r)).astype(np.float32) * 0.01         # pretend training happened
y_adapter = x @ W.T + (alpha / r) * (x @ A.T) @ B.T                  # adapter kept separate
W_merged = W + (alpha / r) * B @ A                                    # merged for serving
assert np.allclose(y_adapter, x @ W_merged.T, atol=1e-4)
full, lora = W.size, A.size + B.size
print(f"trainable params: {lora:,} vs {full:,} ({100 * lora / full:.2f}%)")
# prints: trainable params: 131,072 vs 16,777,216 (0.78%)
```

## 5.4 A real training run

Hugging Face’s PEFT and TRL libraries are the standard open-source stack (PEFT 0.22 and TRL 1.20 at the time of writing, per PyPI). Unsloth offers faster, lower-memory training kernels for popular architectures. The script below is a minimal supervised fine-tune with a LoRA adapter. **Not run** here: it needs PyTorch and a GPU.

```python
from datasets import load_dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

dataset = load_dataset("trl-lib/Capybara", split="train")   # chat-format example data

peft_config = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules="all-linear",        # adapt every linear layer
    task_type="CAUSAL_LM",
)
trainer = SFTTrainer(
    model="Qwen/Qwen3-0.6B",            # small base model; swap in your own
    train_dataset=dataset,
    peft_config=peft_config,
    args=SFTConfig(output_dir="out/qwen-lora", num_train_epochs=1,
                   learning_rate=2e-4, per_device_train_batch_size=4,
                   gradient_accumulation_steps=4, logging_steps=10),
)
trainer.train()
trainer.save_model("out/qwen-lora")      # saves only the adapter weights
```

Common starting points are rank 8 to 32, alpha equal to twice the rank, a learning rate around 1e-4 to 2e-4 for LoRA, and one to three epochs. Treat these as a first guess; tune them against your held-out evaluation, and watch validation loss for overfitting.

## 5.5 Preference tuning

Supervised fine-tuning teaches by example. Preference tuning teaches by comparison: for each prompt you supply a preferred and a rejected response. Direct Preference Optimization (DPO) trains on these pairs directly, without a separate reward model or reinforcement-learning loop ([Rafailov et al., 2023](https://arxiv.org/abs/2305.18290)). TRL provides a `DPOTrainer`. Use preference tuning to sharpen tone, helpfulness or refusal behaviour after a supervised stage.

## 5.6 Distillation

To cut cost, generate high-quality outputs from a large model on your real inputs, filter them with your evaluation graders, and fine-tune a small model on the survivors. Check the large model’s terms of service first: some providers restrict using outputs to train competing models.

## 5.7 After training

1. Evaluate on the held-out set and on your general regression suite. Fine-tuning can erode capabilities you did not train on, so test those too.
2. Compare against the best prompted baseline. Ship only if the tuned model wins on quality, cost or latency by a margin that matters.
3. Version the adapter, the base model, the data snapshot and the training config together.
4. Serve: merge the adapter for a single task, or use an inference server that loads many LoRA adapters over one shared base model (vLLM supports this) when you serve many customers or tasks.
