# Appendix B: Glossary


Short definitions of terms used throughout the book, in alphabetical order. The part where each is explained in depth is given in brackets.

| Term | Definition |
| --- | --- |
| Ablation | An experiment that removes one component to measure its contribution \[XIII\] |
| Activation function | The nonlinearity applied after a layer’s linear step, such as ReLU or GELU \[IV\] |
| Adam / AdamW | Adaptive optimizers using running averages of gradients and squared gradients; AdamW decouples weight decay \[I\] |
| Agent | An AI system that plans, takes actions with tools and observes results in a loop toward a goal \[V\] |
| Alignment | Making an AI system’s goals and behaviour match human intentions and values \[XI\] |
| Attention | A mechanism that computes a weighted mix of values, weighted by query–key similarity \[V\] |
| Autoregressive model | A model that generates one element at a time, each conditioned on the previous ones \[V, VIII\] |
| Backpropagation | Efficient computation of gradients via the chain rule, from output to input \[IV\] |
| Batch size | Number of examples used to estimate the gradient in one update \[I\] |
| Benchmark | A standard dataset and metric for comparing models \[IX\] |
| Bias (statistical) | Systematic error of an estimator or model; also unfair performance differences across groups \[III, XII\] |
| BPE (byte-pair encoding) | A tokenization method that merges frequent character sequences into sub-word tokens \[V\] |
| Calibration | Agreement between predicted probabilities and observed frequencies \[III, IX\] |
| Chain of thought | Intermediate reasoning steps a model writes before its answer \[V\] |
| Classifier-free guidance | A diffusion sampling technique that strengthens adherence to the conditioning prompt \[VIII\] |
| Contamination | Test data leaking into training data, inflating scores \[IX\] |
| Context window | The maximum number of tokens a model can attend to at once \[V\] |
| Convolution | A sliding, weight-shared filter operation used in CNNs \[IV\] |
| Cross-entropy | A loss measuring the difference between true and predicted distributions \[I\] |
| Cross-validation | Repeatedly splitting data into training and validation folds to estimate performance \[III\] |
| Data drift | Change in the input distribution after deployment \[X\] |
| Diffusion model | A generative model that learns to reverse a gradual noising process \[VIII\] |
| Distillation | Training a smaller model to imitate a larger one \[V\] |
| DPO | Direct preference optimization: preference tuning without a separate reward model \[V\] |
| Dropout | Randomly zeroing activations during training to reduce overfitting \[IV\] |
| Embedding | A dense vector representation of an item such as a word, image or document \[V\] |
| Epoch | One full pass through the training data \[II\] |
| Evaluation harness | Code that runs a model on a benchmark in a fixed, reproducible way \[IX\] |
| Fine-tuning | Further training a pretrained model on task-specific data \[IV, V\] |
| Flow matching | Training a model to follow a velocity field that carries noise to data \[VIII\] |
| Foundation model | A large model pretrained on broad data and adapted to many tasks \[V\] |
| GAN | Generative adversarial network: a generator trained against a discriminator \[VIII\] |
| Generalization | Performing well on new data drawn from the same or a related distribution \[III\] |
| Gradient descent | Iteratively moving parameters against the gradient of the loss \[I\] |
| GRPO | Group Relative Policy Optimization: RL that uses group-normalized rewards instead of a value network \[V, VII\] |
| Hallucination | A fluent but false or unsupported model output \[V, IX\] |
| Hyperparameter | A setting chosen before training, such as learning rate or depth \[II, III\] |
| In-context learning | Learning a task from examples given in the prompt, without weight updates \[V\] |
| Inference | Running a trained model to produce outputs \[V, X\] |
| Interpretability | Understanding how a model computes its outputs \[XI\] |
| KL divergence | An asymmetric measure of how one probability distribution differs from another \[I\] |
| KV cache | Stored attention keys and values that speed up autoregressive generation \[V\] |
| Learning rate | Step size of each parameter update; usually the most important hyperparameter \[I, IV\] |
| LoRA | Low-rank adaptation: fine-tuning small low-rank matrices added to frozen weights \[V\] |
| Loss function | The quantity training minimizes, measuring error \[I\] |
| MCP | Model Context Protocol: an open standard for connecting models to tools and data \[V\] |
| Mixture of experts (MoE) | An architecture that routes each token to a few of many expert sub-networks \[V\] |
| Model card | Documentation of a model’s intended use, performance and limitations \[X\] |
| Overfitting | Fitting training noise, which hurts performance on new data \[III\] |
| Perplexity | Exponential of average per-token cross-entropy; lower is better \[I, IX\] |
| Policy | In RL, the mapping from states to action probabilities \[VII\] |
| PPO | Proximal Policy Optimization: a stable policy-gradient algorithm with clipped updates \[VII\] |
| Pretraining | Initial large-scale training, usually self-supervised \[V\] |
| Prompt injection | Malicious instructions hidden in content that hijack an LLM or agent \[V, X\] |
| Quantization | Representing weights or activations with fewer bits to save memory and compute \[V, X\] |
| RAG | Retrieval-augmented generation: adding retrieved documents to the prompt \[V\] |
| Red teaming | Adversarial testing to find harmful or failing behaviour \[XI\] |
| Regularization | Techniques that reduce overfitting, such as weight decay and dropout \[III, IV\] |
| Residual connection | Adding a block’s input to its output, easing training of deep networks \[IV\] |
| Reward hacking | A policy exploiting flaws in its reward signal \[VII, XI\] |
| Reward model | A model trained to score outputs by human or AI preference \[V\] |
| RLHF | Reinforcement learning from human feedback \[V\] |
| RLVR | Reinforcement learning with verifiable rewards, such as correct answers or passing tests \[V\] |
| Scaling laws | Empirical power laws relating loss to model size, data and compute \[V\] |
| Self-supervised learning | Learning from labels derived from the data itself \[III, IV\] |
| SFT | Supervised fine-tuning on curated input–output examples \[V\] |
| Softmax | A function that turns a vector of scores into probabilities \[IV\] |
| Sparse autoencoder | A model that decomposes activations into many sparsely active, interpretable features \[XI\] |
| Speculative decoding | Speeding up generation by letting a small model draft tokens a large model verifies \[V\] |
| Test-time compute | Extra computation spent at inference, such as longer reasoning or more samples, to improve answers \[V\] |
| Token | The unit of text a language model reads and writes, often a sub-word \[V\] |
| Transfer learning | Reusing knowledge from one task or dataset on another \[IV\] |
| Transformer | A neural architecture built on self-attention and feed-forward layers \[V\] |
| Underfitting | A model too simple to capture the pattern in the data \[III\] |
| VAE | Variational autoencoder: a latent-variable generative model trained on the ELBO \[VIII\] |
| Vision transformer (ViT) | A transformer applied to sequences of image patches \[VI\] |
