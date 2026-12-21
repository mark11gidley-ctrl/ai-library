# Part II: Programming and tooling


Python plus a deep learning framework is the working language of AI, and the specialist’s edge comes from fluent, reproducible engineering around it. Ideas are cheap; running, debugging and comparing hundreds of experiments reliably is the real skill.

## 1. Python for AI

- **Language fluency.** Data structures, comprehensions, generators, decorators, context managers, classes and dataclasses, type hints, and packaging with `pyproject.toml`.
- **Environments.** Isolate dependencies per project with `venv`, `uv` or conda, and pin versions in a lock file. Most “it worked yesterday” bugs are environment drift.
- **Code quality.** Use a formatter and linter (for example Ruff), type checking (mypy or Pyright) and unit tests with pytest. Research code that others must run deserves the same care as product code.

## 2. The numerical stack

| Library | Use it for |
| --- | --- |
| NumPy | N-dimensional arrays, vectorized maths, broadcasting |
| pandas or Polars | Tabular data loading, cleaning, joins, group-bys |
| SciPy | Optimization, sparse matrices, statistics, signal processing |
| scikit-learn | Classical ML models, preprocessing, model selection, metrics |
| Matplotlib, seaborn, Plotly | Plots for analysis and papers |
| Jupyter | Exploration and teaching; move stable code into modules |

The most important habit is **vectorization**: replace Python loops over examples with array operations. A vectorized NumPy operation is often 10 to 100 times faster than the equivalent loop, and the same thinking carries over to GPU tensors.

## 3. Deep learning frameworks

- **PyTorch** is the dominant framework in research and much of industry. Learn tensors, autograd, `nn.Module`, `Dataset` and `DataLoader`, optimizers, mixed precision with `torch.autocast`, and `torch.compile`. Paszke et al., *PyTorch* (arXiv:1912.01703).
- **JAX** offers composable function transformations (`grad`, `jit`, `vmap`, `pmap`) over a NumPy-like API, compiled with XLA. It is widely used for large-scale training on TPUs.
- **Hugging Face ecosystem.** `transformers`, `datasets`, `tokenizers`, `accelerate` and `peft` are the practical toolkit for working with pretrained models.
- **Inference engines.** vLLM (Kwon et al., *Efficient Memory Management for Large Language Model Serving with PagedAttention*, arXiv:2309.06180), SGLang, TensorRT-LLM, llama.cpp and ONNX Runtime serve models efficiently.

**Worked example: the canonical PyTorch training loop.**

```python
model.train()
for step, (x, y) in enumerate(loader):
    x, y = x.to(device), y.to(device)
    with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
        logits = model(x)
        loss = F.cross_entropy(logits, y)
    optimizer.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
    optimizer.step()
    scheduler.step()
```

Every large training system is an elaboration of these eight lines: data loading, forward pass, loss, backward pass, gradient clipping, optimizer step and learning-rate schedule.

## 4. Data handling

- **Formats.** CSV and JSON Lines for small data; Parquet and Arrow for large columnar data; WebDataset or similar sharded formats for streaming images and text at scale.
- **Pipelines.** Load lazily, shuffle with a buffer, prefetch to keep the GPU busy, and make preprocessing deterministic and versioned.
- **Quality.** Deduplicate, filter, check label noise and look at samples by hand. Data quality usually matters more than model choice.
- **Splits.** Keep train, validation and test sets strictly separate, split by user, document or time when examples are correlated, and never tune on the test set.

## 5. Hardware and performance

- **GPUs and accelerators.** Understand memory bandwidth versus compute, tensor cores, and why low-precision formats (bfloat16, FP8 and lower) speed up training and inference. Accelerators from NVIDIA, AMD and Google (TPUs) dominate; each generation shifts the cost curve, so check current specifications rather than memorizing them.
- **Memory budgeting.** In mixed-precision training with Adam, weights, gradients and optimizer states take roughly 16 bytes per parameter before activations, which is why a 7-billion-parameter model needs sharding or memory-saving tricks to fine-tune fully (Rajbhandari et al., *ZeRO*, arXiv:1910.02054).
- **Parallelism.** Data parallelism (DDP), fully sharded data parallelism (FSDP), tensor parallelism (Shoeybi et al., *Megatron-LM*, arXiv:1909.08053), pipeline parallelism, and sequence or context parallelism for long inputs.
- **Kernels.** FlashAttention computes exact attention with far less memory traffic (Dao et al., arXiv:2205.14135). Triton lets you write custom GPU kernels in Python; CUDA is worth learning for performance-focused roles.
- **Profiling.** Use the PyTorch profiler and NVIDIA Nsight to find whether you are bound by compute, memory or data loading before optimizing.

## 6. Version control and reproducibility

- **Git** for all code, with small commits and pull requests. Use Git LFS, DVC or a data registry for large files rather than committing them.
- **Seeds and determinism.** Fix random seeds, log library versions and hardware, and record the exact commit for every run.
- **Containers.** Docker images capture the full environment for training and serving.
- **Configuration.** Keep hyperparameters in config files (for example with Hydra) rather than hard-coded values.

## 7. Experiment tracking

Track every run’s config, code version, metrics, and artifacts with a tool such as Weights & Biases, MLflow or TensorBoard. A good tracker lets you answer, months later, exactly which data, code and settings produced a number in your paper or product.

## Summary

- Master Python, NumPy and one framework deeply (PyTorch is the safest default), and learn enough JAX to read it.
- Treat data pipelines, environments, configs and experiment logs as first-class engineering.
- Understand the memory and compute arithmetic of GPUs; it decides what you can train.

## Further reading

- Stevens, Antiga and Viehmann, *Deep Learning with PyTorch* (Manning, 2020).
- The official PyTorch tutorials and the JAX documentation.
- Andrej Karpathy, *Neural Networks: Zero to Hero* video series (free online).
- Hugging Face course (free online).
- *The Ultra-Scale Playbook* by Hugging Face, on training at scale (free online, 2025).
