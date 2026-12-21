# Appendix B. Glossary


| Term | Meaning |
| --- | --- |
| Active parameters | Parameters used for one token in a mixture-of-experts model |
| Attention sink | Early tokens that absorb large attention weight regardless of content |
| BPE | Byte-pair encoding: a tokenizer built by merging frequent symbol pairs |
| Chain of thought | Intermediate reasoning written out before the final answer |
| Context window | Maximum number of tokens a model can attend to at once |
| Decode | Generating output tokens one at a time; bandwidth-bound |
| Distillation | Training a model on another model’s outputs |
| DPO | Direct preference optimization: preference learning without a reward model |
| GQA / MLA | Grouped-query and multi-head latent attention: ways to shrink the KV cache |
| GRPO | Group relative policy optimization: RL using group-normalized rewards |
| Hallucination | Fluent but false or unsupported output |
| Hybrid model | A model mixing full-attention layers with linear-time sequence layers |
| In-context learning | Performing a task from examples in the prompt, without weight updates |
| KV cache | Stored keys and values of past tokens used during generation |
| Mid-training (annealing) | Late pretraining phase with a high-quality data mix and decaying learning rate |
| Mixture of experts | Layers in which a router sends each token to a few of many expert networks |
| MFU | Model FLOPs utilization: useful FLOPs as a share of hardware peak |
| Perplexity | exp of the average per-token loss |
| Prefill | Processing the prompt in one parallel pass; compute-bound |
| Prompt injection | Instructions hidden in data that hijack a model’s behaviour |
| Quantization | Storing weights or activations in fewer bits |
| Residual stream | The per-token vector that every layer reads from and adds to |
| RLHF / RLVR | Reinforcement learning from human feedback / with verifiable rewards |
| RoPE | Rotary position embedding |
| Sparse autoencoder | A model that decomposes activations into sparse, interpretable features |
| Speculative decoding | Drafting several tokens cheaply and verifying them in one target pass |
| Superposition | Representing more features than dimensions using near-orthogonal directions |
| Test-time compute | Computation spent at inference, such as longer reasoning or more samples |
