# The AI Specialist’s Handbook

*Everything you need to build a career in artificial intelligence*

Dec 19, 2026 · @Mark Gidley

## Preface: how to use this book

This handbook is a single map of the knowledge a professional AI specialist needs in late 2026, from the mathematics underneath every model to the engineering, research, safety and career skills that turn knowledge into work. It is written for three readers: a strong student heading into AI, a software engineer moving into machine learning, and a working practitioner who wants a structured reference to fill gaps.

No single book can replace the textbooks, papers and courses it points to. Its job is different: to tell you what matters, why it matters, how the pieces connect, and where to go deeper. Every part ends with a summary and a short further-reading list, and Appendix A collects the foundational papers, textbooks and courses in one place. Citations point to real, published primary sources; arXiv identifiers are given so you can find each paper in seconds.

### What a specialist actually needs

AI work rests on four layers, and weakness in any one of them caps your growth.

1. **Foundations.** Linear algebra, calculus, probability, statistics, optimization and information theory. These are the language of every paper you will read.
2. **Craft.** Python, numerical computing, a deep learning framework, data handling, GPUs, version control and experiment tracking. This is how ideas become running systems.
3. **Methods.** Classical machine learning, deep learning, transformers and large language models, vision and speech, reinforcement learning and generative models. This is the body of technique.
4. **Judgment.** Evaluation, engineering for production, safety and alignment, ethics and law, and research method. This is what separates a person who can train a model from one who can be trusted to ship it.

### Suggested learning paths

| Starting point | Read first | Then | Typical time to working competence |
| --- | --- | --- | --- |
| Student with calculus, little programming | Parts I and II | Parts III, IV, V, IX | 12 to 18 months of steady study |
| Software engineer | Part I (refresh), Part III | Parts IV, V, X, IX | 6 to 12 months alongside work |
| Data scientist or statistician | Parts II and IV | Parts V, X, VII or VIII | 4 to 9 months |
| Researcher from another science | Parts II, III, IV | Part V, Part XIII, your domain chapter | 6 to 12 months |

The time ranges are rough planning figures, not measured outcomes; your pace depends on hours per week and on how much you build.

### How to study for retention

- **Build as you read.** Implement each core algorithm once from scratch (linear regression, logistic regression, a multilayer perceptron with backpropagation, a small transformer, a policy-gradient agent). You will understand it in a way reading cannot give you.
- **Read papers early.** Start with the classics in Appendix A, then move to recent work. Part XIII explains how to read a paper efficiently.
- **Reproduce one result.** Pick a well-documented paper and reproduce its main table at small scale. Nothing teaches experimental discipline faster.
- **Write.** Explain what you learn in short notes or blog posts. Writing exposes gaps in understanding.
- **Ship something.** A deployed project, even a small one, teaches evaluation, data quality and failure modes better than any course.

### Notation

Vectors are lower-case bold in most textbooks; in this book they are written in plain lower case (x, w) and matrices in upper case (X, W). A dataset of n examples is written as pairs (x\_i, y\_i). Expectations are written E\[·\], probabilities p(·), and the loss function L. Where a formula helps, it is shown as a display equation.

### A note on currency

AI moves quickly. Methods in Parts I to IV change slowly; the frontier topics in Parts V, VII, VIII and XII change monthly. This edition is current as of December 2026. Where a fact is likely to age, the text says so, and you should check the primary source before relying on it.

## Part I: Mathematical foundations

Six areas of mathematics carry almost all of modern AI: linear algebra describes data and models, calculus tells models how to improve, probability and statistics describe uncertainty, optimization finds good parameters, and information theory measures what a model has learned. You do not need to be a mathematician, but you must read equations fluently and derive the standard results yourself.

### 1. Linear algebra

A dataset is a matrix X with one row per example; a layer of a neural network is a matrix multiplication followed by a nonlinearity. Almost every computation on a GPU is linear algebra.

**Core ideas to master**

- **Vectors, matrices and tensors.** Shapes, broadcasting, the dot product as a measure of alignment, and the matrix product as composition of linear maps.
- **Norms.** The L1 norm (sum of absolute values) and L2 norm (Euclidean length); the Frobenius norm of a matrix. Norms appear in regularization and in gradient clipping.
- **Rank, span and null space.** Rank tells you how many independent directions a matrix really uses. Low-rank structure is why LoRA fine-tuning works (Part V).
- **Eigendecomposition.** For a symmetric matrix A, A = QΛQ^T with orthonormal eigenvectors Q. Covariance matrices are symmetric, so this underlies PCA.
- **Singular value decomposition (SVD).** Every matrix factorizes as below. Truncating to the top k singular values gives the best rank-k approximation (the Eckart–Young theorem).

```latex
A = U \Sigma V^{\top}, \quad U^{\top}U = I,\; V^{\top}V = I,\; \Sigma = \mathrm{diag}(\sigma_1 \ge \sigma_2 \ge \dots \ge 0)
```

- **Positive definiteness.** A matrix is positive definite if x^T A x > 0 for all nonzero x. The Hessian of a convex function is positive semidefinite.
- **Projections and least squares.** The least-squares solution to Xw ≈ y projects y onto the column space of X.

**Worked example: least squares in closed form.** Minimizing the squared error over w gives the normal equations:

```latex
\hat{w} = \arg\min_w \lVert Xw - y \rVert_2^2 = (X^{\top}X)^{-1}X^{\top}y
```

In practice you never invert X^T X directly; you solve with a QR decomposition or `numpy.linalg.lstsq`, which is more numerically stable.

### 2. Calculus and automatic differentiation

Training a model means following the gradient of a loss downhill. You need multivariable calculus and, above all, the chain rule.

- **Partial derivatives and the gradient.** The gradient ∇L(w) points in the direction of steepest increase.
- **The Jacobian and Hessian.** The Jacobian collects first derivatives of a vector function; the Hessian collects second derivatives of a scalar function and describes curvature.
- **The chain rule.** For a composition of functions, derivatives multiply. Backpropagation is the chain rule applied efficiently from the output backwards.
- **Matrix calculus.** Know a handful of identities by heart, for example the gradient of w^T A w is (A + A^T)w, and the gradient of the squared norm above is 2X^T(Xw − y).
- **Automatic differentiation.** Frameworks build a computation graph and apply reverse-mode differentiation, which computes the gradient of a scalar loss with respect to millions of parameters at roughly the cost of a few forward passes. See Baydin et al., *Automatic Differentiation in Machine Learning: a Survey* (arXiv:1502.05767).

### 3. Probability

Models make predictions under uncertainty, and modern generative models are probability distributions you can sample from.

- **Random variables and distributions.** Bernoulli, categorical, binomial, Poisson, uniform, Gaussian (normal), multivariate Gaussian, exponential, Beta and Dirichlet.
- **Expectation, variance and covariance.** Linearity of expectation is used constantly.
- **Joint, marginal and conditional distributions**, independence and conditional independence.
- **Bayes’ rule,** the basis of Bayesian inference and of many classifiers:

```latex
p(\theta \mid \mathcal{D}) = \frac{p(\mathcal{D} \mid \theta)\, p(\theta)}{p(\mathcal{D})}
```

- **Limit theorems.** The law of large numbers (sample averages converge) and the central limit theorem (sums become approximately Gaussian) justify most evaluation statistics.
- **Sampling.** Monte Carlo estimation, importance sampling and the basics of Markov chain Monte Carlo.

### 4. Statistics

Statistics is how you know whether a result is real.

- **Estimation.** Maximum likelihood estimation (MLE) chooses parameters that make the data most probable. Maximum a posteriori (MAP) adds a prior; an L2 penalty is equivalent to a Gaussian prior on weights.
- **Bias and variance** of estimators, and the bias–variance trade-off in prediction error.
- **Confidence intervals and the bootstrap.** Report uncertainty on every metric. The bootstrap resamples your test set to estimate it when no formula is handy.
- **Hypothesis testing.** p-values, statistical power, and the multiple-comparisons problem. When you compare many models or prompts, some will look better by chance.
- **Experimental design.** Randomization, controls, A/B testing and avoiding leakage between training and test data.

### 5. Optimization

- **Convexity.** For convex problems any local minimum is global. Linear and logistic regression and support vector machines are convex; neural networks are not.
- **Gradient descent** updates parameters by w ← w − η∇L(w), where η is the learning rate.
- **Stochastic gradient descent (SGD)** uses a mini-batch estimate of the gradient. The noise is cheap and often helps generalization.
- **Momentum and adaptive methods.** Adam keeps running averages of the gradient and its square (Kingma and Ba, arXiv:1412.6980). AdamW decouples weight decay from the adaptive update and is the default for transformers (Loshchilov and Hutter, arXiv:1711.05101).
- **Constrained optimization.** Lagrange multipliers and the KKT conditions, needed for SVMs and for many alignment formulations.
- **Learning-rate schedules.** Warmup followed by cosine or linear decay is standard for large models.

### 6. Information theory

Information theory gives the loss functions of modern AI.

- **Entropy** measures uncertainty: H(p) = −Σ p(x) log p(x).
- **Cross-entropy** H(p, q) = −Σ p(x) log q(x) is the standard classification and language-modelling loss. Minimizing it is equivalent to maximum likelihood.
- **Kullback–Leibler (KL) divergence** measures how one distribution differs from another, and appears in VAEs, RLHF and knowledge distillation:

```latex
D_{\mathrm{KL}}(p \,\Vert\, q) = \sum_x p(x) \log \frac{p(x)}{q(x)} = H(p, q) - H(p) \ge 0
```

- **Mutual information** measures how much knowing one variable tells you about another.
- **Perplexity** is the exponential of the average cross-entropy per token, the classic language-model metric.

### Summary

- Linear algebra is the representation; calculus and autodiff are the learning signal; probability and statistics are the language of uncertainty and evidence; optimization finds parameters; information theory supplies the losses.
- Derive by hand once: the least-squares solution, the gradient of logistic regression, backpropagation through a two-layer network, and the KL divergence between two Gaussians.

### Further reading

- Deisenroth, Faisal and Ong, *Mathematics for Machine Learning* (Cambridge University Press, 2020; free online).
- Strang, *Linear Algebra and Learning from Data* (Wellesley-Cambridge Press, 2019) and MIT 18.06.
- Boyd and Vandenberghe, *Convex Optimization* (Cambridge University Press, 2004; free online).
- Cover and Thomas, *Elements of Information Theory*, 2nd ed. (Wiley, 2006).
- Wasserman, *All of Statistics* (Springer, 2004).

## Part II: Programming and tooling

Python plus a deep learning framework is the working language of AI, and the specialist’s edge comes from fluent, reproducible engineering around it. Ideas are cheap; running, debugging and comparing hundreds of experiments reliably is the real skill.

### 1. Python for AI

- **Language fluency.** Data structures, comprehensions, generators, decorators, context managers, classes and dataclasses, type hints, and packaging with `pyproject.toml`.
- **Environments.** Isolate dependencies per project with `venv`, `uv` or conda, and pin versions in a lock file. Most “it worked yesterday” bugs are environment drift.
- **Code quality.** Use a formatter and linter (for example Ruff), type checking (mypy or Pyright) and unit tests with pytest. Research code that others must run deserves the same care as product code.

### 2. The numerical stack

| Library | Use it for |
| --- | --- |
| NumPy | N-dimensional arrays, vectorized maths, broadcasting |
| pandas or Polars | Tabular data loading, cleaning, joins, group-bys |
| SciPy | Optimization, sparse matrices, statistics, signal processing |
| scikit-learn | Classical ML models, preprocessing, model selection, metrics |
| Matplotlib, seaborn, Plotly | Plots for analysis and papers |
| Jupyter | Exploration and teaching; move stable code into modules |

The most important habit is **vectorization**: replace Python loops over examples with array operations. A vectorized NumPy operation is often 10 to 100 times faster than the equivalent loop, and the same thinking carries over to GPU tensors.

### 3. Deep learning frameworks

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

### 4. Data handling

- **Formats.** CSV and JSON Lines for small data; Parquet and Arrow for large columnar data; WebDataset or similar sharded formats for streaming images and text at scale.
- **Pipelines.** Load lazily, shuffle with a buffer, prefetch to keep the GPU busy, and make preprocessing deterministic and versioned.
- **Quality.** Deduplicate, filter, check label noise and look at samples by hand. Data quality usually matters more than model choice.
- **Splits.** Keep train, validation and test sets strictly separate, split by user, document or time when examples are correlated, and never tune on the test set.

### 5. Hardware and performance

- **GPUs and accelerators.** Understand memory bandwidth versus compute, tensor cores, and why low-precision formats (bfloat16, FP8 and lower) speed up training and inference. Accelerators from NVIDIA, AMD and Google (TPUs) dominate; each generation shifts the cost curve, so check current specifications rather than memorizing them.
- **Memory budgeting.** In mixed-precision training with Adam, weights, gradients and optimizer states take roughly 16 bytes per parameter before activations, which is why a 7-billion-parameter model needs sharding or memory-saving tricks to fine-tune fully (Rajbhandari et al., *ZeRO*, arXiv:1910.02054).
- **Parallelism.** Data parallelism (DDP), fully sharded data parallelism (FSDP), tensor parallelism (Shoeybi et al., *Megatron-LM*, arXiv:1909.08053), pipeline parallelism, and sequence or context parallelism for long inputs.
- **Kernels.** FlashAttention computes exact attention with far less memory traffic (Dao et al., arXiv:2205.14135). Triton lets you write custom GPU kernels in Python; CUDA is worth learning for performance-focused roles.
- **Profiling.** Use the PyTorch profiler and NVIDIA Nsight to find whether you are bound by compute, memory or data loading before optimizing.

### 6. Version control and reproducibility

- **Git** for all code, with small commits and pull requests. Use Git LFS, DVC or a data registry for large files rather than committing them.
- **Seeds and determinism.** Fix random seeds, log library versions and hardware, and record the exact commit for every run.
- **Containers.** Docker images capture the full environment for training and serving.
- **Configuration.** Keep hyperparameters in config files (for example with Hydra) rather than hard-coded values.

### 7. Experiment tracking

Track every run’s config, code version, metrics, and artifacts with a tool such as Weights & Biases, MLflow or TensorBoard. A good tracker lets you answer, months later, exactly which data, code and settings produced a number in your paper or product.

### Summary

- Master Python, NumPy and one framework deeply (PyTorch is the safest default), and learn enough JAX to read it.
- Treat data pipelines, environments, configs and experiment logs as first-class engineering.
- Understand the memory and compute arithmetic of GPUs; it decides what you can train.

### Further reading

- Stevens, Antiga and Viehmann, *Deep Learning with PyTorch* (Manning, 2020).
- The official PyTorch tutorials and the JAX documentation.
- Andrej Karpathy, *Neural Networks: Zero to Hero* video series (free online).
- Hugging Face course (free online).
- *The Ultra-Scale Playbook* by Hugging Face, on training at scale (free online, 2025).

## Part III: Classical machine learning

Classical machine learning teaches the ideas every later method depends on: generalization, the bias–variance trade-off, regularization and honest evaluation. It is also still the best tool for most tabular business data, where gradient-boosted trees routinely beat deep networks (Grinsztajn et al., *Why do tree-based models still outperform deep learning on tabular data?*, arXiv:2207.08815).

### 1. The learning problem

Given examples (x\_i, y\_i) drawn from an unknown distribution, we want a function f that predicts y well on **new** data. We minimize the empirical risk on training data while controlling model complexity so the result generalizes:

```latex
\hat{f} = \arg\min_{f \in \mathcal{F}} \; \frac{1}{n}\sum_{i=1}^{n} L\big(f(x_i), y_i\big) + \lambda\, \Omega(f)
```

- **Supervised learning** has labels (regression for numbers, classification for categories).
- **Unsupervised learning** finds structure without labels (clustering, dimensionality reduction, density estimation).
- **Self-supervised learning** creates labels from the data itself, such as predicting the next word. It powers modern foundation models.
- **Semi-supervised and weakly supervised learning** combine a few labels with much unlabelled or noisily labelled data.

### 2. Generalization, bias and variance

- **Underfitting** (high bias): the model is too simple to capture the pattern. **Overfitting** (high variance): the model memorizes noise.
- **Regularization** limits complexity: L2 (ridge) shrinks weights, L1 (lasso) drives some to exactly zero, early stopping halts training before overfitting.
- **Cross-validation** (k-fold) estimates performance when data is scarce. Use nested cross-validation when you also tune hyperparameters.
- **Learning curves** (score against training-set size) tell you whether more data or a bigger model will help.
- **Double descent.** Very large models can generalize better after passing the point where they fit training data exactly (Belkin et al., arXiv:1812.11118; Nakkiran et al., arXiv:1912.02292). Classical intuition about capacity needs this update.

### 3. The core algorithms

| Algorithm | Type | Key idea | Strengths | Watch out for |
| --- | --- | --- | --- | --- |
| Linear regression | Regression | Least squares fit of a weighted sum | Fast, interpretable | Assumes linearity; outliers |
| Logistic regression | Classification | Sigmoid of a linear score, cross-entropy loss | Calibrated probabilities, strong baseline | Needs feature engineering for nonlinearity |
| k-nearest neighbours | Both | Vote of the closest training points | No training | Slow at scale; curse of dimensionality |
| Naive Bayes | Classification | Bayes’ rule with independent features | Very fast, good for text | Independence assumption |
| Decision trees | Both | Recursive splits that reduce impurity | Interpretable, handles mixed data | Overfit alone |
| Random forests | Both | Average of many decorrelated trees (bagging) | Robust default | Larger models, less interpretable |
| Gradient boosting (XGBoost, LightGBM, CatBoost) | Both | Trees added one at a time to fix residual errors | Best accuracy on tabular data | Needs tuning; can overfit |
| Support vector machines | Both | Maximum-margin boundary, kernel trick | Strong on small, high-dimensional data | Scales poorly past \~100k examples |
| k-means | Clustering | Assign to nearest centroid, update centroids | Simple, fast | Must choose k; assumes round clusters |
| Gaussian mixture models | Clustering, density | Mixture of Gaussians fit by EM | Soft assignments | Local optima |
| PCA | Dimensionality reduction | Project onto top variance directions via SVD | Fast, linear | Misses nonlinear structure |
| t-SNE, UMAP | Visualization | Preserve local neighbourhoods in 2-D | Good pictures of clusters | Distances between clusters are not meaningful |

**Worked example: logistic regression.** The model predicts p(y = 1 | x) = σ(w^T x + b), where σ(z) = 1 / (1 + e^{−z}). Its gradient has the elegant form below, which is the same “prediction minus target” structure you will see in neural network output layers:

```latex
\nabla_w L = \frac{1}{n}\sum_{i=1}^{n} \big(\sigma(w^{\top}x_i + b) - y_i\big)\, x_i
```

### 4. Feature engineering

- Scale numeric features (standardization) for distance-based and gradient-based models.
- Encode categories with one-hot, target or ordinal encoding; handle high cardinality carefully to avoid leakage.
- Create domain features (ratios, time since an event, rolling averages). On tabular problems this is often where most of the gain lies.
- Handle missing values explicitly; “missing” is often informative.

### 5. Evaluation for classical models

- **Regression:** mean absolute error, root mean squared error, R².
- **Classification:** accuracy, precision, recall, F1, ROC-AUC and PR-AUC (prefer PR-AUC when positives are rare), log loss, and calibration (reliability diagrams, expected calibration error).
- **Imbalanced data:** stratified splits, class weights, threshold tuning and the right metric matter more than resampling tricks.
- **Leakage** is the most common source of results that are too good to be true: features that encode the label, future information, or duplicates across splits.

### 6. Probabilistic and Bayesian methods

Bayesian linear regression, Gaussian processes (Rasmussen and Williams, *Gaussian Processes for Machine Learning*, MIT Press, 2006), hidden Markov models and probabilistic graphical models remain important wherever calibrated uncertainty, small data or structured reasoning matter. Bayesian optimization, built on Gaussian processes, is a standard way to tune expensive hyperparameters.

### Summary

- The central goal is generalization; every technique either fits the data better or controls overfitting.
- For tabular data, start with gradient-boosted trees and a logistic or linear baseline.
- Most failures come from leakage, the wrong metric or a test set that does not match deployment.

### Further reading

- James, Witten, Hastie, Tibshirani and Taylor, *An Introduction to Statistical Learning*, with Python edition (Springer, 2023; free online).
- Hastie, Tibshirani and Friedman, *The Elements of Statistical Learning*, 2nd ed. (Springer, 2009; free online).
- Bishop, *Pattern Recognition and Machine Learning* (Springer, 2006).
- Murphy, *Probabilistic Machine Learning: An Introduction* (MIT Press, 2022) and *Advanced Topics* (2023), both free online.
- Chen and Guestrin, *XGBoost: A Scalable Tree Boosting System* (arXiv:1603.02754).
- The scikit-learn user guide.

## Part IV: Deep learning fundamentals

Deep learning stacks simple differentiable layers into networks that learn their own features from raw data, and a handful of ideas (backpropagation, good initialization, normalization, residual connections and adaptive optimizers) make training them reliable. The 2012 AlexNet result (Krizhevsky, Sutskever and Hinton, *ImageNet Classification with Deep Convolutional Neural Networks*, NeurIPS 2012) marks the start of the modern era.

### 1. Neural networks and backpropagation

A multilayer perceptron computes h\_1 = φ(W\_1 x + b\_1), h\_2 = φ(W\_2 h\_1 + b\_2) and so on, where φ is a nonlinear activation. Without the nonlinearity, any stack of layers collapses to a single linear map.

**Backpropagation** (Rumelhart, Hinton and Williams, *Learning representations by back-propagating errors*, Nature, 1986) applies the chain rule layer by layer from the loss backwards. For a layer z = Wh + b with activation a = φ(z), the error signal flows as:

```latex
\delta^{(l)} = \big( (W^{(l+1)})^{\top} \delta^{(l+1)} \big) \odot \phi'(z^{(l)}), \qquad \frac{\partial L}{\partial W^{(l)}} = \delta^{(l)} \, (h^{(l-1)})^{\top}
```

Implement this once by hand for a two-layer network and check it against numerical gradients. After that, trust autodiff.

### 2. Activation functions

| Activation | Formula (informal) | Where it is used |
| --- | --- | --- |
| ReLU | max(0, z) | Default for CNNs and MLPs |
| GELU | z · Φ(z), Φ the Gaussian CDF | BERT, GPT-family transformers |
| SiLU / Swish | z · σ(z) | Vision and language models |
| SwiGLU | Gated linear unit with Swish gate | Feed-forward blocks of most modern LLMs (Shazeer, arXiv:2002.05202) |
| Sigmoid | 1 / (1 + e^{−z}) | Binary outputs, gates |
| Softmax | e^{z\_k} / Σ\_j e^{z\_j} | Multi-class outputs, attention weights |
| Tanh | (e^z − e^{−z}) / (e^z + e^{−z}) | Older RNNs |

### 3. Making deep networks trainable

- **Initialization.** Xavier/Glorot (Glorot and Bengio, AISTATS 2010) and He initialization (He et al., arXiv:1502.01852) keep activation variance stable across layers so signals neither vanish nor explode.
- **Normalization.** Batch normalization (Ioffe and Szegedy, arXiv:1502.03167) for CNNs; layer normalization (Ba et al., arXiv:1607.06450) and RMSNorm (Zhang and Sennrich, arXiv:1910.07467) for transformers.
- **Residual connections.** Adding the input to a block’s output, y = x + F(x), lets gradients flow through hundreds of layers (He et al., *Deep Residual Learning for Image Recognition*, arXiv:1512.03385). Every modern deep architecture uses them.
- **Gradient clipping** caps the gradient norm and prevents rare huge updates from destroying training.

### 4. Regularization

- **Weight decay** (L2-style penalty, decoupled in AdamW).
- **Dropout** randomly zeroes activations during training (Srivastava et al., JMLR, 2014).
- **Data augmentation:** crops, flips, colour jitter, Mixup (arXiv:1710.09412), CutMix, and for text, back-translation or paraphrasing.
- **Label smoothing**, **early stopping** and **stochastic depth**.

### 5. Core architectures

- **Convolutional neural networks (CNNs)** share weights across spatial positions, building in translation equivariance. Milestones: LeNet, AlexNet, VGG, ResNet, EfficientNet (arXiv:1905.11946), ConvNeXt (arXiv:2201.03545).
- **Recurrent networks (RNNs, LSTMs, GRUs)** process sequences step by step. The LSTM (Hochreiter and Schmidhuber, Neural Computation, 1997) solved the vanishing-gradient problem for long sequences. Transformers have largely replaced them, but their ideas return in state-space models.
- **Attention and transformers** (Vaswani et al., *Attention Is All You Need*, arXiv:1706.03762) replaced recurrence with self-attention and now dominate language, vision, audio and multimodal work. Part V covers them in depth.
- **Graph neural networks** pass messages between connected nodes, used for molecules, social networks and recommendation (Kipf and Welling, arXiv:1609.02907; Gilmer et al., arXiv:1704.01212).
- **State-space models** such as S4 (arXiv:2111.00396) and Mamba (Gu and Dao, arXiv:2312.00752) process long sequences in linear time and appear in hybrid architectures alongside attention.
- **Autoencoders** compress and reconstruct inputs; they lead into the generative models of Part VIII.

### 6. Training practice: a debugging checklist

Most deep learning work is debugging. Andrej Karpathy’s widely cited advice, *A Recipe for Training Neural Networks* (2019 blog post), remains a good guide. In order:

1. **Look at the data.** Inspect dozens of examples and their labels before writing a model.
2. **Get a baseline.** A trivial model and a simple known-good architecture.
3. **Overfit one batch.** If the model cannot drive loss near zero on 10 examples, there is a bug.
4. **Check the loss at initialization.** For k balanced classes it should be close to ln k.
5. **Tune the learning rate first.** It is the most important hyperparameter; sweep on a log scale.
6. **Watch training and validation curves together.** A gap means overfitting; flat curves mean underfitting or a bug.
7. **Change one thing at a time** and log every run.

### 7. Transfer learning and representation learning

Pretraining on a large dataset and fine-tuning on a small one is the default way to build models. Self-supervised methods learn representations without labels: contrastive learning (SimCLR, arXiv:2002.05709; CLIP, arXiv:2103.00020), masked modelling (BERT, arXiv:1810.04805; MAE, arXiv:2111.06377) and self-distillation (DINO, arXiv:2104.14294; DINOv2, arXiv:2304.07193).

### 8. Why deep learning works: open theory

Theory lags practice. Useful lenses include the universal approximation theorem (wide enough networks can approximate any continuous function), the neural tangent kernel for very wide networks (Jacot et al., arXiv:1806.07572), implicit regularization of SGD, the lottery ticket hypothesis (Frankle and Carbin, arXiv:1803.03635) and empirical scaling laws (Part V). A healthy specialist knows which claims are proven and which are folklore.

### Summary

- Backpropagation plus good initialization, normalization, residual connections and AdamW make deep networks trainable.
- CNNs encode spatial structure, RNNs and SSMs encode sequence order, transformers learn relations through attention, and GNNs handle graphs.
- Debug systematically: data first, overfit a batch, tune the learning rate, change one thing at a time.

### Further reading

- Goodfellow, Bengio and Courville, *Deep Learning* (MIT Press, 2016; free online).
- Prince, *Understanding Deep Learning* (MIT Press, 2023; free online). Excellent modern treatment.
- Bishop and Bishop, *Deep Learning: Foundations and Concepts* (Springer, 2024).
- Zhang, Lipton, Li and Smola, *Dive into Deep Learning* (Cambridge University Press, 2023; free online, runnable code).
- Stanford CS231n and fast.ai *Practical Deep Learning for Coders* (free online).

## Part V: Transformers and large language models

A large language model (LLM) is a transformer trained to predict the next token on trillions of tokens of text, then adapted with instruction tuning, preference optimization and reinforcement learning into an assistant that can reason, write code and use tools. This is the fastest-moving area in the field and the one most AI roles now touch.

### 1. The transformer

The transformer (Vaswani et al., arXiv:1706.03762) processes all tokens in parallel. Each layer has two sub-blocks, each wrapped in a residual connection and normalization: multi-head self-attention, which lets every token gather information from others, and a position-wise feed-forward network.

**Scaled dot-product attention.** Queries Q, keys K and values V are linear projections of the token representations. With key dimension d\_k:

```latex
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left( \frac{QK^{\top}}{\sqrt{d_k}} + M \right) V
```

The mask M sets future positions to negative infinity in a decoder, so each token sees only the past. Multi-head attention runs several attention operations in parallel on smaller projections and concatenates them, letting different heads track different relations.

**Three families.**

| Family | Attention | Training objective | Examples | Typical use |
| --- | --- | --- | --- | --- |
| Encoder-only | Bidirectional | Masked language modelling | BERT (arXiv:1810.04805), RoBERTa | Classification, embeddings, search |
| Decoder-only | Causal | Next-token prediction | GPT series (GPT-3, arXiv:2005.14165), Llama (arXiv:2302.13971) | Generation, chat, reasoning, code |
| Encoder–decoder | Both, plus cross-attention | Span corruption, translation | T5 (arXiv:1910.10683), BART | Translation, summarization |

Almost all frontier assistants are decoder-only.

**Modern refinements** you will see in current model cards:

- **Positional encoding:** rotary embeddings, RoPE (Su et al., arXiv:2104.09864), with scaling methods to extend context.
- **Pre-normalization with RMSNorm** and **SwiGLU** feed-forward layers.
- **Efficient attention:** multi-query and grouped-query attention share keys and values across heads to shrink the inference cache (Shazeer, arXiv:1911.02150; Ainslie et al., arXiv:2305.13245); multi-head latent attention compresses it further (DeepSeek-V2, arXiv:2405.04434).
- **Mixture of experts (MoE):** each token is routed to a few expert feed-forward networks, so total parameters grow without proportional compute (Shazeer et al., arXiv:1701.06538; Switch Transformer, arXiv:2101.03961; Mixtral, arXiv:2401.04088; DeepSeek-V3, arXiv:2412.19437).
- **Long context:** windows of hundreds of thousands to millions of tokens, enabled by better position handling, FlashAttention and sequence parallelism. Long-context recall still degrades in the middle of very long inputs (Liu et al., *Lost in the Middle*, arXiv:2307.03172).

### 2. Tokenization

Models read integer token IDs, not characters. Byte-pair encoding (Sennrich et al., arXiv:1508.07909) and SentencePiece (arXiv:1808.06226) learn sub-word vocabularies, typically 32,000 to over 200,000 entries. Tokenization explains many odd model behaviours: weak character counting, uneven cost across languages, and arithmetic errors on long numbers.

### 3. Pretraining

- **Objective.** Minimize next-token cross-entropy over a huge corpus:

```latex
\mathcal{L}(\theta) = -\sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})
```

- **Data.** Web crawls filtered for quality and deduplicated, plus code, books, papers, mathematics and synthetic data. Data curation is now a core research area; FineWeb documents a modern open pipeline (Penedo et al., arXiv:2406.17557).
- **Scaling laws.** Loss falls predictably as a power law in parameters, data and compute (Kaplan et al., arXiv:2001.08361). The Chinchilla study found compute-optimal training uses roughly 20 tokens per parameter (Hoffmann et al., arXiv:2203.15556). Practitioners now train well past that ratio because smaller, longer-trained models are cheaper to serve.
- **Stability.** Large runs need careful learning-rate schedules, loss-spike handling, checkpointing and monitoring across thousands of accelerators.

### 4. Post-training: from base model to assistant

A base model continues text; post-training makes it follow instructions, be helpful and honest, and refuse harmful requests.

1. **Supervised fine-tuning (SFT)** on curated instruction–response pairs.
2. **Reinforcement learning from human feedback (RLHF).** Train a reward model on human preference comparisons, then optimize the policy against it with PPO while a KL penalty keeps it close to the SFT model (Christiano et al., arXiv:1706.03741; Ouyang et al., *InstructGPT*, arXiv:2203.02155; Schulman et al., *PPO*, arXiv:1707.06347). The objective is:

```latex
\max_{\pi_\theta} \; \mathbb{E}_{x, y \sim \pi_\theta}\big[ r_\phi(x, y) \big] - \beta\, D_{\mathrm{KL}}\big( \pi_\theta(\cdot \mid x) \,\Vert\, \pi_{\mathrm{ref}}(\cdot \mid x) \big)
```

3. **Direct preference optimization (DPO)** solves the same KL-regularized problem in closed form and trains directly on preference pairs, with no separate reward model or RL loop (Rafailov et al., arXiv:2305.18290). Variants include IPO, KTO (arXiv:2402.01306) and ORPO.
4. **AI feedback.** Constitutional AI uses a written set of principles and model-generated critiques to supply much of the feedback signal (Bai et al., arXiv:2212.08073).
5. **Reinforcement learning with verifiable rewards (RLVR).** For mathematics, code and other checkable tasks, the reward is whether the answer is correct or the tests pass. Group Relative Policy Optimization (GRPO) removes PPO’s value network by normalizing rewards within a group of samples for the same prompt (Shao et al., *DeepSeekMath*, arXiv:2402.03300). This recipe drove the 2024–2025 wave of reasoning models (DeepSeek-AI, *DeepSeek-R1*, arXiv:2501.12948).

### 5. Reasoning and test-time compute

Models reason better when they generate intermediate steps. Chain-of-thought prompting showed this first (Wei et al., arXiv:2201.11903), and self-consistency samples several chains and takes a majority vote (Wang et al., arXiv:2203.11171). Reasoning models are now trained with RL to produce long internal chains before answering, and accuracy rises with the amount of computation spent at inference (Snell et al., arXiv:2408.03314). Process reward models score individual reasoning steps (Lightman et al., *Let’s Verify Step by Step*, arXiv:2305.20050). Open questions include how faithfully a written chain of thought reflects the model’s actual computation (Part XI).

### 6. Adapting models efficiently

- **Prompting** (zero-shot, few-shot, structured instructions, examples) is the cheapest adaptation and should be tried first.
- **Parameter-efficient fine-tuning.** LoRA trains small low-rank updates W + BA instead of the full matrix (Hu et al., arXiv:2106.09685). QLoRA fine-tunes on a 4-bit quantized base, making large models trainable on one GPU (Dettmers et al., arXiv:2305.14314).
- **Distillation** trains a small model to match a larger model’s outputs (Hinton et al., arXiv:1503.02531).
- **When to fine-tune versus prompt or retrieve.** Fine-tune for format, style, domain vocabulary or narrow skills; use retrieval for facts that change; use prompting for everything else first.

### 7. Inference and serving

- **Decoding:** greedy, temperature sampling, top-k, nucleus (top-p) sampling (Holtzman et al., arXiv:1904.09751), and constrained decoding for structured output such as JSON.
- **KV cache.** Storing past keys and values makes generation linear per token but dominates memory at long context. PagedAttention manages it like virtual memory (arXiv:2309.06180).
- **Speculative decoding.** A small draft model proposes tokens that the large model verifies in one pass, cutting latency without changing outputs (Leviathan et al., arXiv:2211.17192).
- **Quantization** to 8, 4 or fewer bits: GPTQ (arXiv:2210.17323), AWQ (arXiv:2306.00978) and FP8 or FP4 hardware formats.
- **Batching:** continuous batching keeps GPUs saturated across requests with different lengths.
- **Metrics:** time to first token, tokens per second, throughput per GPU and cost per million tokens.

### 8. Retrieval-augmented generation (RAG)

RAG grounds a model in external documents (Lewis et al., arXiv:2005.11401). A typical pipeline:

1. Chunk documents and embed them with an embedding model.
2. Store vectors in an index (FAISS, a vector database, or a hybrid with BM25 keyword search).
3. At query time, retrieve candidates, rerank them with a cross-encoder, and place the best in the prompt.
4. Generate an answer that cites its sources, and evaluate both retrieval quality (recall@k) and answer faithfulness.

Most RAG failures are retrieval failures: poor chunking, missing metadata filters or queries that do not match document wording.

### 9. Agents and tool use

An agent is an LLM in a loop: it plans, calls tools (search, code execution, APIs, a browser or a computer interface), observes results and continues until the task is done. Foundations include ReAct, which interleaves reasoning and actions (Yao et al., arXiv:2210.03629), and Toolformer (Schick et al., arXiv:2302.04761).

- **Function calling.** Models emit structured calls against a JSON schema; your code executes them and returns results.
- **Protocols.** The Model Context Protocol (MCP), introduced by Anthropic in November 2024, standardizes how applications expose tools and data to models. In December 2025 it was donated to the Linux Foundation’s new Agentic AI Foundation alongside Block’s goose and OpenAI’s AGENTS.md ([SD Times](https://sdtimes.com/ai/linux-foundation-forms-agentic-ai-foundation-to-be-new-home-for-mcp-goose-and-agents-md/)).
- **Design principles.** Keep tools few and well described, give the agent clear stopping criteria, log every step, sandbox code execution, and require human approval for irreversible actions.
- **Evaluation.** Agent benchmarks measure end-to-end task success, for example SWE-bench for real GitHub issues (Jimenez et al., arXiv:2310.06770). Reliability over many steps, not single-step skill, is the usual bottleneck.
- **Risks.** Prompt injection, where text in a web page or document hijacks the agent, is the central security problem for agents (Greshake et al., arXiv:2302.12173).

### 10. The model landscape

The field has closed frontier models from labs such as Anthropic, Google DeepMind and OpenAI, and strong open-weight families such as Llama, Mistral, Qwen, DeepSeek and Gemma. Releases arrive monthly and rankings change quickly, so this book does not list current leaders. Check model cards, independent evaluations and the leaderboards discussed in Part IX before choosing a model.

### Summary

- Transformers use attention to relate tokens; decoder-only models trained on next-token prediction dominate.
- Capability comes from scale, data quality and post-training (SFT, RLHF or DPO, and RL with verifiable rewards).
- Practical LLM work is mostly prompting, retrieval, efficient fine-tuning, serving and evaluation.
- Agents add tools and loops; reliability and prompt-injection defence are the open engineering problems.

### Further reading

- Jurafsky and Martin, *Speech and Language Processing*, 3rd ed. draft (free online).
- Raschka, *Build a Large Language Model (From Scratch)* (Manning, 2024).
- Tunstall, von Werra and Wolf, *Natural Language Processing with Transformers* (O’Reilly, revised 2022).
- Stanford CS224N (NLP with deep learning) and CS336 (language modelling from scratch), both with free materials online.
- Zhao et al., *A Survey of Large Language Models* (arXiv:2303.18223), regularly updated.
- Lambert, *Reinforcement Learning from Human Feedback* (free online book, rlhfbook.com).

## Part VI: Computer vision, speech and multimodal models

Vision, speech and language have converged on the same recipe: encode each modality into tokens or embeddings, then process them with transformers trained at scale. A specialist should know the classic tasks of each field and how modern multimodal models join them.

### 1. Computer vision

**Core tasks**

| Task | Output | Typical metric | Landmark methods |
| --- | --- | --- | --- |
| Image classification | One label per image | Top-1 / top-5 accuracy | ResNet, EfficientNet, ViT |
| Object detection | Boxes plus labels | Mean average precision (mAP) | Faster R-CNN (arXiv:1506.01497), YOLO (arXiv:1506.02640), DETR (arXiv:2005.12872) |
| Semantic and instance segmentation | Label per pixel or per object | Mean IoU, mask mAP | U-Net (arXiv:1505.04597), Mask R-CNN (arXiv:1703.06870) |
| Promptable segmentation | Mask for any prompted object | IoU | Segment Anything, SAM (arXiv:2304.02643), and SAM 2 for video (arXiv:2408.00714) |
| Depth, pose and 3-D | Depth maps, keypoints, 3-D scenes | Task-specific error | NeRF (arXiv:2003.08934), 3D Gaussian Splatting (arXiv:2308.04079) |
| Video understanding | Actions, tracks, captions | Accuracy, tracking metrics | Video transformers, SAM 2 |

**Architectures.** CNNs dominated until the Vision Transformer (ViT) showed that splitting an image into 16 × 16 patches and treating them as tokens works at scale (Dosovitskiy et al., arXiv:2010.11929). Swin Transformer added hierarchical windows (arXiv:2103.14030), and ConvNeXt showed modernized CNNs remain competitive. Self-supervised backbones such as DINOv2 provide strong general-purpose features without labels.

**Practice.** Augmentation, transfer learning from pretrained backbones, careful handling of class imbalance and label noise, and evaluation on images that look like deployment conditions (lighting, cameras, demographics) matter more than architecture choice for most applied projects.

### 2. Speech and audio

- **Representations.** Audio is usually converted to a log-mel spectrogram, or learned directly from waveforms with self-supervised encoders such as wav2vec 2.0 (Baevski et al., arXiv:2006.11477) and HuBERT (arXiv:2106.07447).
- **Automatic speech recognition (ASR).** CTC loss (Graves et al., ICML 2006) and encoder–decoder models; Whisper showed that weakly supervised training on 680,000 hours of web audio gives robust multilingual recognition (Radford et al., arXiv:2212.04356). The metric is word error rate (WER).
- **Text to speech (TTS).** Neural vocoders (WaveNet, arXiv:1609.03499) and modern token-based systems that model audio as discrete codec tokens (for example EnCodec, arXiv:2210.13438, and VALL-E, arXiv:2301.02111) produce near-human speech from seconds of reference audio. This capability makes voice cloning a real misuse risk.
- **Speech-native assistants** process and produce audio directly, reducing latency and preserving tone, rather than chaining ASR, an LLM and TTS.

### 3. Multimodal models

- **Contrastive image–text models.** CLIP trains an image encoder and a text encoder so matching pairs have similar embeddings (Radford et al., arXiv:2103.00020). It enables zero-shot classification and powers retrieval and image generation. SigLIP replaces the softmax contrastive loss with a sigmoid loss (arXiv:2303.15343).
- **Vision–language models (VLMs).** A vision encoder’s outputs are projected into a language model’s token space. Flamingo (arXiv:2204.14198), BLIP-2 (arXiv:2301.12597) and LLaVA (Liu et al., *Visual Instruction Tuning*, arXiv:2304.08485) established the pattern. Frontier assistants are now natively multimodal: they read images, documents, charts and screenshots, and many handle audio and video.
- **Document and screen understanding.** Reading PDFs, tables, forms and user interfaces is one of the most commercially important multimodal skills, and it underpins computer-use agents.
- **Embodied and robotics models.** Vision–language–action models map camera input and instructions to robot actions (RT-2, arXiv:2307.15818; OpenVLA, arXiv:2406.09246). Robotics remains data-limited compared with text and images.

### Summary

- Vision moved from CNNs to transformers and self-supervised backbones; detection and segmentation are now often promptable.
- Speech models learn from raw audio at scale; Whisper-style ASR and codec-token TTS are the current standard.
- Multimodal models align encoders with language models; document, screen and video understanding are the practical frontier.

### Further reading

- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed. (Springer, 2022; free online).
- Stanford CS231n (vision) and CS224S (spoken language processing) course materials.
- Prince, *Understanding Deep Learning*, chapters on CNNs and transformers for vision.
- Li et al., *Multimodal Foundation Models: From Specialists to General-Purpose Assistants* (arXiv:2309.10020).

## Part VII: Reinforcement learning

Reinforcement learning (RL) trains an agent to choose actions that maximize long-term reward through trial and error. Once a specialist niche for games and robotics, it is now central to LLM post-training, so every AI specialist needs its basics.

### 1. The framework

An RL problem is a Markov decision process (MDP): states s, actions a, transition probabilities p(s’ | s, a), rewards r and a discount factor γ between 0 and 1. A policy π(a | s) chooses actions. The goal is to maximize the expected discounted return G\_t = r\_{t+1} + γ r\_{t+2} + γ² r\_{t+3} + …

Value functions measure how good states and actions are under a policy, and they satisfy the Bellman equation:

```latex
Q^{\pi}(s, a) = \mathbb{E}\big[ r + \gamma \, Q^{\pi}(s', a') \big], \qquad Q^{*}(s, a) = \mathbb{E}\big[ r + \gamma \max_{a'} Q^{*}(s', a') \big]
```

**Key tensions**

- **Exploration versus exploitation:** try new actions to learn, or use what you know works.
- **Credit assignment:** which earlier action caused a reward that arrived much later?
- **Sample efficiency:** RL often needs far more interaction than supervised learning needs labelled examples.

### 2. Families of methods

| Family | Idea | Examples | Good for |
| --- | --- | --- | --- |
| Dynamic programming | Solve the Bellman equation with a known model | Value iteration, policy iteration | Small known MDPs; teaching |
| Value-based | Learn Q and act greedily | Q-learning, DQN (Mnih et al., Nature 2015; arXiv:1312.5602) | Discrete actions |
| Policy gradient | Directly adjust the policy toward higher return | REINFORCE (Williams, 1992), PPO (arXiv:1707.06347) | Continuous actions, LLM fine-tuning |
| Actor–critic | A policy plus a learned value baseline to cut variance | A2C/A3C (arXiv:1602.01783), SAC (arXiv:1801.01290) | Robotics and control |
| Model-based | Learn a model of the environment and plan with it | AlphaZero (arXiv:1712.01815), MuZero (arXiv:1911.08265), DreamerV3 (arXiv:2301.04104) | Games, sample efficiency |
| Offline RL | Learn from a fixed dataset without new interaction | CQL (arXiv:2006.04779), Decision Transformer (arXiv:2106.01345) | Healthcare, logged data |
| Imitation learning | Learn from demonstrations | Behaviour cloning, inverse RL | Robotics, driving |

**The policy gradient theorem** underlies PPO, GRPO and RLHF. With advantage estimate A\_t (how much better an action was than expected):

```latex
\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta}\Big[ \sum_t \nabla_\theta \log \pi_\theta(a_t \mid s_t) \, A_t \Big]
```

PPO keeps each update small by clipping the probability ratio between new and old policies, which made policy gradients stable enough for wide use. Generalized advantage estimation (Schulman et al., arXiv:1506.02438) gives low-variance advantage estimates.

### 3. Landmark results

- **Atari from pixels** with DQN (2015).
- **Go:** AlphaGo (Silver et al., Nature 2016) and AlphaGo Zero, which learned without human games (Nature 2017).
- **StarCraft II** with AlphaStar (Nature 2019) and **Dota 2** with OpenAI Five (arXiv:1912.06680).
- **Science:** RL-designed matrix multiplication algorithms (AlphaTensor, Nature 2022) and faster sorting routines (AlphaDev, Nature 2023).
- **Language models:** RLHF made assistants helpful (2022); RL with verifiable rewards made reasoning models (2024–2025).

### 4. RL for language models

In LLM training the state is the prompt plus tokens so far, an action is the next token, and the reward usually arrives once at the end from a reward model, a verifier or a test suite. Practical issues include:

- **Reward hacking:** the policy exploits flaws in the reward, such as writing long answers a reward model likes or special-casing unit tests (Gao et al., *Scaling Laws for Reward Model Overoptimization*, arXiv:2210.10760).
- **KL regularization** to a reference model to prevent drift.
- **Group-based baselines** (GRPO) and leave-one-out estimators that avoid training a value network.
- **Environment design** for agents: realistic tasks, robust graders and sandboxes are now a significant engineering discipline.

### 5. Practical advice

- RL is fragile. Use established implementations (Stable-Baselines3, CleanRL, TRL for language models) before writing your own.
- Run several random seeds; single-seed RL results are often misleading (Henderson et al., *Deep Reinforcement Learning that Matters*, arXiv:1709.06560).
- Plot episode returns, policy entropy, KL to the reference and value loss; most bugs show up there.
- Start with simple environments (Gymnasium’s CartPole, MuJoCo tasks) before your real problem.

### Summary

- RL optimizes long-term reward through interaction, formalized as an MDP with value functions and the Bellman equation.
- Policy gradient methods, especially PPO and its group-based variants, connect classic RL to modern LLM training.
- Reward design and reward hacking are the main practical and safety concerns.

### Further reading

- Sutton and Barto, *Reinforcement Learning: An Introduction*, 2nd ed. (MIT Press, 2018; free online). The standard text.
- OpenAI *Spinning Up in Deep RL* (free online).
- David Silver’s UCL RL lectures and the Hugging Face Deep RL course (free online).
- Lambert, *Reinforcement Learning from Human Feedback* (rlhfbook.com).

## Part VIII: Generative models

Generative models learn the distribution of their training data so they can produce new samples: images, audio, video, molecules and text. Five families matter, and diffusion and flow-matching models now lead for images, video and audio, while autoregressive transformers lead for text.

### 1. The families at a glance

| Family | Core idea | Strengths | Weaknesses | Key paper |
| --- | --- | --- | --- | --- |
| Autoregressive | Factor p(x) into a product of conditionals, generate one token at a time | Exact likelihood, scales superbly | Sequential, slow sampling | PixelCNN (arXiv:1601.06759); GPT series |
| Variational autoencoder (VAE) | Encoder to a latent distribution, decoder back, trained on a lower bound | Fast sampling, useful latent space | Blurrier samples | Kingma and Welling (arXiv:1312.6114) |
| Generative adversarial network (GAN) | Generator and discriminator in a minimax game | Sharp images, fast sampling | Unstable training, mode collapse | Goodfellow et al. (arXiv:1406.2661) |
| Normalizing flow | Invertible transforms with tractable Jacobians | Exact likelihood | Architectural constraints | RealNVP (arXiv:1605.08803), Glow (arXiv:1807.03039) |
| Diffusion and flow matching | Learn to reverse a gradual noising process, or a velocity field from noise to data | Highest sample quality, stable training, flexible conditioning | Many sampling steps (being reduced) | Ho et al. (arXiv:2006.11239); Lipman et al. (arXiv:2210.02747) |

### 2. Variational autoencoders

A VAE maximizes the evidence lower bound (ELBO): reconstruct the input well while keeping the latent distribution close to a simple prior.

```latex
\log p_\theta(x) \ge \mathbb{E}_{q_\phi(z \mid x)}\big[ \log p_\theta(x \mid z) \big] - D_{\mathrm{KL}}\big( q_\phi(z \mid x) \,\Vert\, p(z) \big)
```

The reparameterization trick, z = μ + σ ⊙ ε with ε drawn from a standard Gaussian, lets gradients flow through sampling. VAEs, and their discrete cousin VQ-VAE (arXiv:1711.00937), now serve mainly as compressors that map images or audio into a compact latent space where other generative models work.

### 3. GANs

The generator G maps noise to samples; the discriminator D tries to tell real from fake. StyleGAN produced the first photorealistic faces (arXiv:1812.04948). GANs are harder to train than diffusion models but remain useful where single-step generation and sharpness matter, and adversarial losses are often added to other models to sharpen outputs.

### 4. Diffusion models

A forward process adds Gaussian noise to data over many steps until only noise remains. A neural network (a U-Net or, increasingly, a diffusion transformer) learns to predict the noise at each step, and sampling runs the process in reverse. The standard training loss is simple:

```latex
\mathcal{L} = \mathbb{E}_{x_0, \epsilon, t}\big[ \lVert \epsilon - \epsilon_\theta(x_t, t) \rVert^2 \big], \qquad x_t = \sqrt{\bar{\alpha}_t}\, x_0 + \sqrt{1 - \bar{\alpha}_t}\, \epsilon
```

**Key developments**

- **Denoising diffusion probabilistic models** (Ho et al., arXiv:2006.11239) and the score-based SDE view (Song et al., arXiv:2011.13456).
- **Faster sampling:** DDIM (arXiv:2010.02502), better ODE solvers, consistency models (arXiv:2303.01469) and distillation to a few steps.
- **Guidance:** classifier-free guidance trades diversity for prompt adherence (Ho and Salimans, arXiv:2207.12598).
- **Latent diffusion:** run diffusion in a VAE’s latent space for efficiency, the basis of Stable Diffusion (Rombach et al., arXiv:2112.10752).
- **Diffusion transformers (DiT)** replace the U-Net with a transformer and scale well (Peebles and Xie, arXiv:2212.09748).
- **Flow matching and rectified flow** learn straight paths from noise to data, simplifying training and sampling (Lipman et al., arXiv:2210.02747; Liu et al., arXiv:2209.03003). Many current image and video models use this formulation.
- **Control:** ControlNet adds spatial conditioning such as edges or poses (arXiv:2302.05543).

### 5. Applications beyond images

- **Video generation** extends diffusion transformers over space and time.
- **Audio and music** use diffusion or autoregressive models over codec tokens.
- **Science:** protein structure prediction and design (AlphaFold 2, Nature 2021; RFdiffusion, Nature 2023; AlphaFold 3, Nature 2024), materials and molecule generation.
- **Discrete diffusion for text** is an active research direction that may allow parallel text generation.

### 6. Evaluating generative models

- **Image quality and diversity:** Fréchet Inception Distance (FID, arXiv:1706.08500), precision and recall for distributions, and CLIP score for prompt alignment. These metrics are imperfect; human preference studies remain the gold standard.
- **Likelihood** (bits per dimension) for models that provide it.
- **Memorization checks:** diffusion models can reproduce training images (Carlini et al., arXiv:2301.13188), which matters for privacy and copyright.

### 7. Responsible use

Generative models enable deepfakes, non-consensual imagery and disinformation. Provenance and watermarking tools, such as C2PA content credentials and SynthID-style watermarks, help but can be removed or forged. Treat dataset licensing, consent and misuse safeguards as part of the engineering work (Part XII).

### Summary

- Autoregressive transformers lead for text; diffusion and flow matching lead for images, video and audio.
- VAEs now mostly provide latent spaces; GANs survive where single-step sharpness matters.
- Evaluate with several metrics plus human judgment, and check for memorization.

### Further reading

- Prince, *Understanding Deep Learning*, chapters 14 to 18 on generative models.
- Bishop and Bishop, *Deep Learning: Foundations and Concepts*, chapters on VAEs, GANs, flows and diffusion.
- Lilian Weng, *What are Diffusion Models?* (2021 blog post, updated).
- Karras et al., *Elucidating the Design Space of Diffusion-Based Generative Models* (arXiv:2206.00364).

## Part IX: Evaluation and benchmarks

Evaluation decides what you believe about a model, so it is the most important and most underrated skill in AI. A model is only as good as the evidence that it works on the task and data you actually care about, measured with honest uncertainty.

### 1. Principles

- **Measure the real task.** Define success the way a user or business would, then find metrics that track it. Public benchmarks are proxies.
- **Hold out properly.** Keep a test set you never tune on. When you iterate heavily on a validation set, refresh it or keep a final untouched set.
- **Report uncertainty.** Give confidence intervals (bootstrap or binomial) and run multiple seeds. A 1-point gain on a 500-item test set is usually noise; at 80% accuracy the 95% interval is roughly ±3.5 points.
- **Compare like with like.** Same data, prompts, decoding settings and compute budget across systems.
- **Look at errors.** Read failure cases by hand and group them. Error analysis tells you what to fix; aggregate scores do not.
- **Beware Goodhart’s law.** When a measure becomes a target, it stops being a good measure.

### 2. Metrics by task type

| Task | Metrics |
| --- | --- |
| Classification | Accuracy, precision, recall, F1, ROC-AUC, PR-AUC, calibration error |
| Regression and forecasting | MAE, RMSE, MAPE, quantile loss, interval coverage |
| Ranking and retrieval | Recall@k, precision@k, MRR, nDCG |
| Language modelling | Perplexity, bits per byte |
| Generation (text) | Exact match, pass@k for code (Chen et al., arXiv:2107.03374), human ratings, LLM-as-judge |
| Translation and summarization | BLEU, chrF, COMET; human evaluation remains essential |
| Speech | Word error rate, mean opinion score |
| Image generation | FID, CLIP score, human preference |
| Agents | Task success rate, cost and steps per success, reliability across repeated runs |

### 3. LLM benchmarks you should know

Benchmarks saturate quickly: tests that once separated models are now near ceiling, so the field keeps building harder ones. Know what each measures and its weaknesses.

| Benchmark | What it measures | Reference |
| --- | --- | --- |
| MMLU, MMLU-Pro | Broad multiple-choice knowledge across 57+ subjects | arXiv:2009.03300; arXiv:2406.01574 |
| GPQA | Graduate-level science questions written to resist web search | arXiv:2311.12022 |
| Humanity’s Last Exam | Very hard expert-written questions across fields | arXiv:2501.14249 |
| GSM8K, MATH | Grade-school and competition mathematics | arXiv:2110.14168; arXiv:2103.03874 |
| HumanEval, MBPP | Short code generation from docstrings | arXiv:2107.03374; arXiv:2108.07732 |
| SWE-bench (and Verified) | Resolving real GitHub issues in Python repositories | arXiv:2310.06770 |
| ARC-AGI | Abstract reasoning puzzles that are easy for people | Chollet, *On the Measure of Intelligence* (arXiv:1911.01547) |
| HELM | Holistic evaluation across many scenarios and metrics | arXiv:2211.09110 |
| Chatbot Arena (LMArena) | Crowd-sourced pairwise human preference, Elo-style ratings | arXiv:2403.04132 |
| METR task-length measure | Length of software tasks (in human time) that agents complete reliably | arXiv:2503.14499 |

### 4. Pitfalls specific to LLMs

- **Contamination.** Test items leak into pretraining data, inflating scores. Use recent, private or dynamically generated test sets and check for verbatim overlap.
- **Prompt sensitivity.** Small changes in format, few-shot examples or answer extraction can move scores by several points. Fix and publish your evaluation harness (for example EleutherAI’s lm-evaluation-harness or Inspect).
- **LLM-as-judge bias.** Model judges favour longer answers, their own outputs and the first option shown (Zheng et al., arXiv:2306.05685). Calibrate judges against human labels, randomize order and use clear rubrics.
- **Sampling variance.** With temperature above zero, run several samples and report mean and spread, or pass@k.
- **Benchmark-to-product gap.** High benchmark scores do not guarantee good behaviour on your users’ messy inputs.

### 5. Building your own evaluation set

1. Collect 100 to 500 real examples that represent your use case, including hard and edge cases.
2. Write clear grading criteria; get two people to label a sample and measure agreement.
3. Automate grading where possible (exact match, unit tests, schema checks), and use calibrated model judges where not.
4. Track results per slice (language, user type, difficulty) to catch regressions hidden by averages.
5. Version the set and rerun it on every model or prompt change, like a test suite.

### 6. Beyond accuracy

A production evaluation also measures latency, cost, robustness to perturbations and adversarial inputs, fairness across groups, calibration, and safety behaviour (refusals of harmful requests, absence of over-refusal). Safety evaluations and red teaming are covered in Part XI.

### Summary

- Evaluate the real task with held-out data, uncertainty estimates and error analysis.
- Public benchmarks saturate and leak; treat them as rough signals and build private evaluations for decisions.
- For LLMs, control prompts, sampling, contamination and judge bias.

### Further reading

- Liang et al., *Holistic Evaluation of Language Models* (arXiv:2211.09110).
- Raschka, *Model Evaluation, Model Selection, and Algorithm Selection in Machine Learning* (arXiv:1811.12808).
- Hamel Husain’s writing on LLM evaluation and error analysis (blog, 2024–2025).
- The UK AI Security Institute’s open-source Inspect evaluation framework documentation.

## Part X: ML engineering and MLOps

Most of the work in a real AI system is not the model: it is data pipelines, serving, monitoring and the processes that keep everything reproducible and safe to change. Sculley et al. made this point in *Hidden Technical Debt in Machine Learning Systems* (NeurIPS 2015), and it is truer for LLM systems today.

### 1. The ML lifecycle

1. **Problem framing.** Define the decision the model supports, the success metric, the cost of errors and a non-ML baseline. Many problems are better solved by rules or a simple model.
2. **Data.** Collection, labelling, validation, versioning and documentation (datasheets: Gebru et al., arXiv:1803.09010).
3. **Training and experimentation.** Reproducible pipelines, tracked experiments, hyperparameter search.
4. **Evaluation.** Offline metrics, slice analysis, safety and fairness checks (Part IX).
5. **Deployment.** Packaging, serving, gradual rollout.
6. **Monitoring.** Data drift, prediction drift, quality, latency and cost.
7. **Iteration.** Retraining, feedback loops and retirement of old models.

### 2. Data engineering for ML

- **Pipelines and orchestration:** Airflow, Dagster, Prefect or cloud-native equivalents; distributed processing with Spark, Ray or Beam.
- **Feature stores** keep training and serving features identical, preventing training–serving skew.
- **Data validation:** schema checks, range checks and distribution checks before training and at serving time (for example Great Expectations or TensorFlow Data Validation).
- **Labelling operations:** clear guidelines, inter-annotator agreement, gold-standard checks and fair treatment and pay for annotators.

### 3. Deployment patterns

| Pattern | When to use |
| --- | --- |
| Batch prediction | Scores needed daily or hourly, such as recommendations or risk scores |
| Online API (REST or gRPC) | Real-time predictions with latency budgets |
| Streaming | Event-driven predictions on Kafka-style streams |
| Edge and on-device | Privacy, offline use or very low latency; needs quantization and compression |
| LLM gateway | Routing, caching, rate limiting, logging and fallback across several model providers |

**Safe rollout.** Shadow deployment (run the new model silently alongside the old), canary releases to a small share of traffic, A/B tests with pre-registered metrics, and instant rollback.

### 4. Serving infrastructure

- **Containers and orchestration:** Docker and Kubernetes, with GPU scheduling.
- **Model servers:** Triton Inference Server, TorchServe, BentoML, Ray Serve, and vLLM, SGLang or TensorRT-LLM for language models.
- **Optimization:** quantization, batching, compilation (`torch.compile`, TensorRT, ONNX), distillation to smaller models and caching of repeated requests or prompt prefixes.
- **Cost control:** autoscaling, right-sizing hardware, spot instances for training, and routing easy queries to cheaper models.

### 5. Monitoring and observability

- **Data drift:** input distributions change (new users, seasons, products). Track statistics such as population stability index or KL divergence per feature.
- **Concept drift:** the relationship between input and label changes; detect it with delayed labels or proxy metrics.
- **Quality:** sampled human review, user feedback, automated graders for LLM outputs.
- **Operations:** latency percentiles (p50, p95, p99), error rates, throughput, GPU utilization and cost per request.
- **LLM-specific:** trace every prompt, retrieved context, tool call and output; monitor hallucination rates, refusal rates, jailbreak attempts and token usage.

### 6. Building LLM applications in production

- Treat prompts as code: version them, review changes and run your evaluation suite on every edit.
- Use structured outputs (JSON schemas) and validate them; retry or repair on failure.
- Add guardrails: input and output filters, PII redaction, permission checks on tools, and human approval for high-impact actions.
- Defend against prompt injection: separate trusted instructions from untrusted content, restrict what tools can do, and never give an agent more access than its task needs.
- Plan for model changes: providers update and retire models, so pin versions and keep regression tests.

### 7. Security and privacy

- **Threats:** data poisoning, model extraction, membership inference, adversarial examples, prompt injection and supply-chain attacks on model files and packages. See NIST AI 100-2, *Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations*, and the OWASP Top 10 for LLM Applications.
- **Privacy techniques:** data minimization, access controls, differential privacy (Abadi et al., *Deep Learning with Differential Privacy*, arXiv:1607.00133), federated learning (McMahan et al., arXiv:1602.05629) and secure enclaves.
- **Model files:** prefer safe serialization formats such as safetensors over Python pickle, which can execute code when loaded.

### 8. Responsible engineering artifacts

Ship documentation with every model: model cards (Mitchell et al., arXiv:1810.03993), datasheets for datasets, evaluation reports, known limitations and an incident response plan. These are increasingly expected by customers and required by regulation (Part XII).

### Summary

- The model is a small part of an ML system; data, serving and monitoring dominate effort and risk.
- Deploy gradually, monitor drift and quality, and keep everything versioned and reproducible.
- LLM systems add prompts, retrieval, tools and injection risk to the engineering surface.

### Further reading

- Huyen, *Designing Machine Learning Systems* (O’Reilly, 2022) and *AI Engineering* (O’Reilly, 2025).
- Zinkevich, *Rules of Machine Learning: Best Practices for ML Engineering* (Google, free online).
- Google Cloud, *MLOps: Continuous delivery and automation pipelines in machine learning* (free online).
- Full Stack Deep Learning course materials (free online).

## Part XI: AI safety, alignment and interpretability

As AI systems become more capable and autonomous, making sure they do what we intend, and being able to check that they do, becomes a core engineering and research problem rather than a side concern. Safety now spans everyday reliability, misuse prevention and the longer-term challenge of aligning systems that may exceed human ability in some domains.

### 1. The problem space

Amodei et al., *Concrete Problems in AI Safety* (arXiv:1606.06565), framed the field around practical failure modes that remain relevant:

- **Specification gaming and reward hacking:** the system optimizes the stated objective in an unintended way.
- **Goal misgeneralization:** a system learns a goal that matches training but diverges in new situations, even with a correct reward (Langosco et al., arXiv:2105.14111; Shah et al., arXiv:2210.01790).
- **Sycophancy:** models trained on human approval tell people what they want to hear (Sharma et al., arXiv:2310.13548).
- **Robustness:** adversarial inputs and jailbreaks; automatically discovered attack suffixes can transfer across models (Zou et al., arXiv:2307.15043).
- **Deceptive or hidden behaviour:** research shows backdoored behaviour can survive standard safety training (Hubinger et al., *Sleeper Agents*, arXiv:2401.05566), and models can strategically comply with training they disagree with (Greenblatt et al., *Alignment Faking in Large Language Models*, arXiv:2412.14093). These are controlled experiments, not evidence of what deployed models do by default, but they show what evaluations must be able to detect.
- **Misuse:** help with cyberattacks, biological or chemical weapons, fraud and disinformation.

### 2. Alignment techniques

- **Learning from human feedback** (RLHF, DPO) and **AI feedback** with explicit principles (Constitutional AI). See Part V.
- **Scalable oversight:** methods that help humans supervise systems on tasks they cannot easily judge, such as debate (Irving et al., arXiv:1805.00899), recursive task decomposition and model-assisted critique.
- **Weak-to-strong generalization:** can a weaker supervisor elicit the full capability of a stronger model? (Burns et al., arXiv:2312.09390).
- **AI control:** design deployment protocols that stay safe even if a model is misaligned, for example by monitoring a powerful model with a trusted weaker one (Greenblatt et al., arXiv:2312.06942).
- **Chain-of-thought monitoring:** reading a reasoning model’s intermediate steps can reveal intent to misbehave, but this opportunity is fragile if training pressure teaches models to hide it (Korbak et al., arXiv:2507.11473).

### 3. Interpretability

Interpretability asks how a model computes its outputs.

| Approach | Question it answers | Key work |
| --- | --- | --- |
| Feature attribution | Which inputs mattered for this output? | Integrated Gradients (arXiv:1703.01365), SHAP (arXiv:1705.07874), LIME (arXiv:1602.04938) |
| Probing | Is a concept linearly decodable from activations? | Alain and Bengio (arXiv:1610.01644) |
| Mechanistic circuits | Which components implement an algorithm? | Olah et al., *Zoom In* (Distill, 2020); induction heads (Olsson et al., arXiv:2209.11895) |
| Superposition and dictionary learning | How are many features packed into fewer neurons, and how do we separate them? | Elhage et al., *Toy Models of Superposition* (arXiv:2209.10652); sparse autoencoders (Cunningham et al., arXiv:2309.08600; Anthropic, *Towards Monosemanticity*, 2023, and *Scaling Monosemanticity*, 2024) |
| Circuit tracing | How do features combine across layers for a specific behaviour? | Anthropic attribution-graph work (transformer-circuits.pub, 2025) |
| Model editing and steering | Can we locate and change a fact or behaviour? | ROME (Meng et al., arXiv:2202.05262); representation engineering (Zou et al., arXiv:2310.01405) |

Feature-attribution methods help explain individual decisions to users and regulators; mechanistic methods aim at understanding the model itself. Both have known failure modes, so validate interpretations with interventions, not just visualizations.

### 4. Evaluating safety

- **Red teaming:** humans and models search for harmful behaviour (Ganguli et al., arXiv:2209.07858; Perez et al., arXiv:2202.03286).
- **Dangerous-capability evaluations** test for meaningful uplift in areas such as cyber offence, biology and autonomous replication, often run with government AI safety and security institutes.
- **Frontier safety frameworks:** leading labs publish policies that tie capability thresholds to required safeguards, such as Anthropic’s Responsible Scaling Policy, OpenAI’s Preparedness Framework and Google DeepMind’s Frontier Safety Framework. Read the current versions on each company’s site; they are revised regularly.
- **System cards** published with major models describe evaluations, mitigations and residual risks; reading them is good practice.

### 5. Broader risk landscape

The *International AI Safety Report*, chaired by Yoshua Bengio with contributions from about 100 experts and published in January 2025 (arXiv:2501.17805), was the first comprehensive consensus survey of general-purpose AI risks, and its second edition followed in February 2026 (arXiv:2602.21012). Both cover: malfunctions, misuse and systemic risks such as labour market disruption and concentration of power. Experts disagree substantially about the likelihood and timing of severe risks; a professional should understand the main arguments on each side rather than adopt either complacency or alarm uncritically.

### 6. Safety as everyday engineering practice

- Write down intended behaviour, including what the system must refuse and what it must not over-refuse.
- Evaluate harmful-output rates, jailbreak resistance and over-refusal on every release.
- Restrict tool permissions and require human confirmation for irreversible agent actions.
- Log and monitor deployed behaviour; have an incident process.
- Report vulnerabilities responsibly.

### Summary

- Core failure modes: reward hacking, goal misgeneralization, sycophancy, jailbreaks, hidden behaviour and misuse.
- Alignment methods include human and AI feedback, scalable oversight, control protocols and monitoring of reasoning.
- Interpretability ranges from attributions to mechanistic circuits and sparse autoencoders; validate with interventions.

### Further reading

- Center for AI Safety, *Introduction to AI Safety, Ethics, and Society* by Dan Hendrycks (Taylor & Francis, 2024; free online).
- BlueDot Impact AI safety course materials (free online).
- Anthropic’s transformer-circuits.pub thread and Neel Nanda’s mechanistic interpretability guides.
- Ji et al., *AI Alignment: A Comprehensive Survey* (arXiv:2310.19852).

## Part XII: Ethics, law and policy

AI systems make or shape decisions about people, so an AI specialist must understand fairness, privacy, accountability and the fast-changing legal rules that govern them. This part is a practitioner’s orientation, not legal advice; laws differ by jurisdiction and change often, so confirm current requirements with counsel and the primary text.

### 1. Fairness and bias

- **Sources of bias:** unrepresentative data, historical discrimination encoded in labels, measurement differences across groups, and deployment in contexts the model was not built for. Buolamwini and Gebru’s *Gender Shades* (FAT\* 2018) showed commercial face analysis performed far worse on darker-skinned women.
- **Formal definitions:** demographic parity (equal positive rates), equalized odds (equal true- and false-positive rates; Hardt et al., arXiv:1610.02413) and calibration within groups. Except in special cases these cannot all hold at once (Kleinberg et al., arXiv:1609.05807; Chouldechova, arXiv:1703.00056), so choosing a criterion is a value judgment that should be made explicitly with stakeholders.
- **Mitigation:** better data collection, reweighting, constrained training, threshold adjustment per group where lawful, and ongoing slice monitoring. Tools include Fairlearn and AIF360.
- **Language models** can reproduce stereotypes and uneven quality across languages and dialects; evaluate on representative inputs (Bender et al., *On the Dangers of Stochastic Parrots*, FAccT 2021).

### 2. Privacy, transparency and accountability

- **Privacy:** training data may contain personal information that models can memorize and reveal (Carlini et al., *Extracting Training Data from Large Language Models*, arXiv:2012.07805). Apply data minimization, consent, retention limits and privacy-preserving techniques.
- **Transparency:** tell people when they are interacting with AI or seeing AI-generated content, and explain significant automated decisions in terms they can act on.
- **Accountability:** keep documentation, human oversight for high-stakes decisions, audit trails and clear ownership of each system.
- **Environmental cost:** training and serving large models consume significant energy and water (Strubell et al., arXiv:1906.02243; Patterson et al., arXiv:2104.10350). Measure and report it, and prefer efficient models where they suffice.
- **Labour and social effects:** consider effects on workers whose jobs change, on data annotators, and on the creators whose work trains models.

### 3. The legal landscape (as of December 2026)

| Jurisdiction | Instrument | What a practitioner needs to know |
| --- | --- | --- |
| European Union | AI Act, Regulation (EU) 2024/1689 | Risk-based rules. Prohibited practices apply from 2 February 2025; general-purpose AI model obligations from 2 August 2025; transparency duties and enforcement from 2 August 2026. The 2026 Digital Omnibus amendment, agreed in May and passed by Parliament on 16 June 2026, moved high-risk (Annex III) obligations to 2 December 2027 and AI in regulated products to 2 August 2028, and bans AI tools that generate non-consensual intimate imagery from 2 December 2026 ([National Law Review](https://natlawreview.com/article/eu-ai-act-amended-parliament-votes-delay-key-deadlines)). |
| European Union | GDPR | Lawful basis for processing personal data, data subject rights, and Article 22 limits on solely automated decisions with significant effects. |
| United States (federal) | Executive orders and agency guidance | No comprehensive federal AI statute. Executive Order 14365 of 11 December 2025, *Ensuring a National Policy Framework for Artificial Intelligence*, directs a Justice Department task force to challenge state AI laws that conflict with federal policy and asks for preemptive federal legislation ([White House](https://www.whitehouse.gov/presidential-actions/2025/12/eliminating-state-law-obstruction-of-national-artificial-intelligence-policy/)). Existing laws on consumer protection, civil rights, credit and employment still apply to AI. |
| United States (states) | California SB 53 (frontier model transparency, 2025), Colorado AI Act (SB 24-205), others | A growing patchwork on frontier model safety disclosures, algorithmic discrimination, deepfakes and chatbots. Effective dates and enforceability are in flux given federal preemption efforts and litigation; check current status. |
| China | Generative AI Interim Measures (2023), deep synthesis rules, AI content labelling measures (effective 1 September 2025) | Registration and security assessments for public-facing generative AI, plus mandatory labelling of synthetic content. |
| United Kingdom | Sector-regulator approach; AI Security Institute | No AI-specific statute; existing regulators apply principles. The AI Security Institute evaluates frontier models. |
| International | OECD AI Principles (2019, updated 2024); Council of Europe Framework Convention on AI (opened for signature September 2024) | Shared principles and the first binding international AI treaty. |

### 4. Intellectual property

Whether training on copyrighted material is lawful is being decided in courts around the world. In the United States, 2025 rulings in *Bartz v. Anthropic* and *Kadrey v. Meta* held that the model training at issue was fair use on the records before those courts, but the Anthropic court ruled that keeping a library of pirated books was not; that case later settled. Other suits, including *The New York Times v. Microsoft and OpenAI*, continue. Outputs raise separate questions: purely AI-generated works generally cannot be copyrighted in the United States without human authorship (U.S. Copyright Office, *Copyright and Artificial Intelligence, Part 2*, January 2025). Practically: record data provenance and licences, respect opt-outs, filter memorized outputs and follow your organization’s policy.

### 5. Standards and governance frameworks

- **NIST AI Risk Management Framework 1.0** (January 2023) with its *Generative AI Profile*, NIST AI 600-1 (July 2024): Govern, Map, Measure, Manage.
- **ISO/IEC 42001:2023**, a certifiable AI management system standard, and ISO/IEC 23894 on AI risk management.
- **Internal governance:** an AI inventory, risk tiers, review boards for high-risk uses, model documentation and incident reporting.

### 6. A practical ethics checklist for any project

1. Who is affected, and could they be harmed by errors, bias or misuse?
2. Is the data lawfully and ethically sourced, with consent where needed?
3. Have you measured performance across relevant groups and contexts?
4. Is there meaningful human oversight and a way for people to contest decisions?
5. Are users told they are dealing with AI?
6. What is the plan if the system fails or is misused?

### Summary

- Fairness criteria conflict; choose one deliberately and monitor it.
- The EU AI Act is the most comprehensive law, with staged deadlines through 2028; the US relies on existing law, executive action and a contested state patchwork.
- Copyright for training data and outputs is unsettled; document provenance.

### Further reading

- Barocas, Hardt and Narayanan, *Fairness and Machine Learning* (MIT Press, 2023; free online at fairmlbook.org).
- The EU AI Act text on EUR-Lex and the European Commission’s AI Act guidance pages.
- NIST AI RMF and AI 600-1 (free at nist.gov).
- Crawford, *Atlas of AI* (Yale University Press, 2021).

## Part XIII: Research skills

Good AI research is a disciplined loop: find an important, tractable question, run the simplest experiment that could answer it, and report the result honestly enough that others can build on it. These skills matter in industry as much as academia, because every serious AI team runs experiments.

### 1. Reading papers efficiently

Use a three-pass method (Keshav, *How to Read a Paper*, ACM SIGCOMM CCR, 2007):

1. **Five minutes:** title, abstract, introduction, section headings, figures and conclusion. Decide whether to continue.
2. **One hour:** read the body, study figures and tables, note the key claims and the evidence for each. Skip proofs.
3. **Several hours, for papers that matter:** re-derive the method, check assumptions, and ideally reimplement the core result.

While reading, ask: What exactly is claimed? Compared with which baselines, at what compute? How large are the gains relative to variance? What would falsify the claim? Track papers with a reference manager (Zotero) and keep short notes on each.

**Staying current without drowning.** Follow arXiv categories cs.LG, cs.CL, cs.CV and cs.AI through curated feeds, read the proceedings highlights of NeurIPS, ICML, ICLR, ACL, EMNLP, CVPR and ICCV, and follow a small set of researchers whose judgment you trust. Depth on a few papers beats skimming hundreds.

### 2. Choosing problems

- Prefer problems that are **important** (someone cares about the answer), **tractable** (you can make progress with your resources) and **neglected** (not 50 groups racing on it).
- Work where you have an edge: unusual data, domain knowledge, tooling or a fresh perspective.
- Richard Hamming’s talk *You and Your Research* (1986) and John Schulman’s *An Opinionated Guide to ML Research* (2020 blog post) are worth reading early.

### 3. Experiment design

- **Start small.** Get a signal on a small model or subset in hours, not weeks. Scale only what works.
- **Strong baselines.** Tune baselines as carefully as your method; many claimed gains vanish against a well-tuned baseline (Melis et al., *On the State of the Art of Evaluation in Neural Language Models*, arXiv:1707.05589).
- **Ablations.** Remove each component to show it matters.
- **Seeds and uncertainty.** Run multiple seeds and report spread; use appropriate statistical tests.
- **Controls for compute.** Compare at equal training compute or report compute alongside results.
- **Pre-register what success means** before you run the decisive experiment to avoid motivated reasoning.
- **Keep a lab notebook:** what you ran, why, what happened and what you concluded.

### 4. Reproducibility

Release code, configs, data or data-generation scripts, model checkpoints where possible, and exact evaluation scripts. NeurIPS and other venues ask authors to complete a reproducibility or paper checklist (Pineau et al., *Improving Reproducibility in Machine Learning Research*, arXiv:2003.12206). Before claiming a result, try to reproduce it yourself from a clean checkout.

### 5. Writing papers

**Standard structure**

1. **Abstract:** problem, approach, key result with a number, why it matters.
2. **Introduction:** motivation, the gap, your contributions as a bulleted list.
3. **Related work:** position your work honestly against prior art.
4. **Method:** enough detail to reimplement.
5. **Experiments:** setup, baselines, main results, ablations, analysis.
6. **Limitations and broader impact.**
7. **Conclusion.**

**Writing advice.** Lead with the main claim; one idea per paragraph; every figure should make a point stated in its caption; define notation once and keep it consistent; and cut any sentence that does not help the reader. Simon Peyton Jones’s talk *How to Write a Great Research Paper* is a classic guide.

### 6. Peer review, publishing and ethics

- Major venues: NeurIPS, ICML, ICLR (general ML); ACL, EMNLP, NAACL (language); CVPR, ICCV, ECCV (vision); AAAI, IJCAI (broad AI); FAccT (fairness and accountability); TMLR and JMLR (journals). Preprints on arXiv are standard.
- Write reviews you would want to receive: summarize the paper, assess claims against evidence, and give specific, actionable feedback.
- Research ethics: cite fairly, never fabricate or selectively report results, disclose conflicts and AI-tool use according to venue policy, consider dual-use risks, and follow responsible disclosure for security findings.

### 7. Using AI tools in research

LLMs are useful for literature search, code, drafting and checking derivations, but they can invent citations and subtly wrong reasoning. Verify every reference against the source, test every generated code path and remain the author responsible for every claim.

### Summary

- Read in passes, choose important and tractable problems, iterate fast at small scale.
- Use strong baselines, ablations, multiple seeds and compute-matched comparisons.
- Release code and data, write clearly and report honestly, including limitations.

### Further reading

- Keshav, *How to Read a Paper* (2007).
- Schulman, *An Opinionated Guide to ML Research* (2020).
- Lipton and Steinhardt, *Troubling Trends in Machine Learning Scholarship* (arXiv:1807.03341).
- Hamming, *The Art of Doing Science and Engineering* (Stripe Press reprint, 2020).

## Part XIV: Careers and specialization paths

AI careers reward a T-shaped profile: broad literacy across the field in Parts I to XIII, plus real depth in one area that you can prove with public work. Titles vary between companies, so judge roles by the work they involve rather than the name.

### 1. The main roles

| Role | Core work | Key skills | Typical evidence employers look for |
| --- | --- | --- | --- |
| Machine learning engineer | Build, train and deploy models in products | Python, PyTorch, data pipelines, MLOps, software engineering | Shipped systems, strong code, system design |
| AI or LLM application engineer | Build products on foundation models: RAG, agents, evaluation | APIs, prompting, retrieval, evaluation, backend engineering | Working apps, evaluation suites, writing about results |
| Research scientist | Invent and publish new methods | Mathematics, experiment design, deep expertise, writing | Publications at top venues, PhD or equivalent research record |
| Research engineer | Make research run at scale: training infrastructure, experiments | Distributed training, performance, research fluency | Open-source contributions, reproductions, scaling work |
| Data scientist | Answer business questions with data and models | Statistics, SQL, classical ML, communication | Analyses that changed decisions |
| ML infrastructure or performance engineer | GPUs, kernels, compilers, clusters, inference efficiency | CUDA or Triton, systems, distributed computing | Measured speedups, systems projects |
| Data engineer for AI | Data collection, quality and pipelines for training | Spark, SQL, orchestration, data quality | Reliable large-scale pipelines |
| AI safety or alignment researcher | Evaluations, interpretability, alignment methods | Research skills plus Part XI depth | Safety research outputs, evaluations, fellowships |
| AI policy and governance specialist | Regulation, standards, risk management | Law or policy background plus technical literacy | Policy writing, governance frameworks implemented |
| AI product manager | Decide what to build and how to measure it | Product sense, evaluation, technical fluency | Products launched, metrics moved |
| Applied scientist in a domain | AI for health, science, finance, climate, robotics | Domain expertise plus ML | Domain results and publications |

### 2. Choosing a specialization

Pick depth by asking three questions: what problems energize you, where you already have an advantage, and where demand is growing. Common deep specializations in late 2026:

- **LLM post-training and reasoning:** RLHF, RL with verifiable rewards, evaluation.
- **Agents and tool use:** reliability, environments, security.
- **Inference and efficiency:** quantization, serving, kernels; strong demand because serving costs dominate.
- **Multimodal and video models.**
- **Robotics and embodied AI.**
- **AI for science:** biology, chemistry, materials, weather.
- **Safety, interpretability and evaluations.**
- **Data-centric AI:** curation, synthetic data, data quality.

### 3. Building a portfolio

1. **Two or three substantial projects,** each with a clear problem, a baseline, an evaluation and an honest write-up. Depth beats a long list of tutorial clones.
2. **A reproduction** of a published result, with notes on what was hard.
3. **Open-source contributions** to widely used libraries; maintainers’ trust is strong evidence.
4. **Writing:** blog posts or technical reports that explain your work clearly.
5. **Public code** that is clean, tested and documented.
6. **Competitions** (Kaggle and research challenges) for applied skills, especially early on.

### 4. Education routes

- **Degrees:** a bachelor’s in computer science, mathematics, statistics, physics or electrical engineering is the usual base. A master’s helps for applied roles; a PhD remains the common route to research scientist roles, though strong research engineers increasingly move into research without one.
- **Self-study:** the free courses in Appendix A cover most of the material in this book. Self-taught candidates must make their evidence (projects, contributions, writing) unusually strong.
- **Residencies and fellowships:** many labs and organizations run programs that bring in people from adjacent fields; competition is intense, so apply with concrete work samples.

### 5. Interviews

Expect some mix of: coding (data structures and algorithms, plus practical ML coding such as implementing attention or a training loop), ML fundamentals (bias–variance, regularization, metrics, backpropagation), ML system design (design a recommendation, search or LLM application end to end, including data, evaluation, serving and monitoring), research discussion (present a paper or your own work), and behavioural questions. Chip Huyen’s *Introduction to Machine Learning Interviews* (free online) is a useful guide.

### 6. Growing over a career

- Keep fundamentals sharp; they outlast any framework.
- Reserve weekly time for reading and small experiments.
- Build a network through open source, conferences, reading groups and writing.
- Learn to communicate with non-specialists; the people who can explain AI clearly to decision-makers have outsized influence.
- Hold a high ethical bar; reputations in a small field travel fast.

### Summary

- Be T-shaped: broad literacy plus deep, demonstrable expertise in one area.
- Evidence beats credentials alone: shipped projects, reproductions, open source and clear writing.
- Match your specialization to your interests, advantages and where demand is growing.

### Further reading

- Huyen, *Introduction to Machine Learning Interviews* (free online).
- Huyen, *AI Engineering* (O’Reilly, 2025).
- 80,000 Hours career guides on AI safety and policy paths (free online).

## Appendix A: Foundational papers, textbooks and courses

These are the sources most worth your time, chosen for lasting influence and teaching value. Read the papers roughly in the order of the parts you are studying; the table runs newest first.

### A.1 Papers every AI specialist should read

| Year | Paper | Why it matters |
| --- | --- | --- |
| 2025 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948), DeepSeek-AI | Open demonstration that RL with verifiable rewards produces strong reasoning |
| 2024 | [DeepSeekMath](https://arxiv.org/abs/2402.03300), Shao et al. | Introduced GRPO, now widely used for RL on language models |
| 2023 | [Direct Preference Optimization](https://arxiv.org/abs/2305.18290), Rafailov et al. | Preference tuning without a reward model or RL loop |
| 2023 | [Mamba](https://arxiv.org/abs/2312.00752), Gu and Dao | Selective state-space models for long sequences |
| 2023 | [LLaMA](https://arxiv.org/abs/2302.13971), Touvron et al. | Strong open-weight models; catalysed open research |
| 2022 | [Training language models to follow instructions (InstructGPT)](https://arxiv.org/abs/2203.02155), Ouyang et al. | The RLHF recipe behind modern assistants |
| 2022 | [Training Compute-Optimal LLMs (Chinchilla)](https://arxiv.org/abs/2203.15556), Hoffmann et al. | Revised scaling laws for data and parameters |
| 2022 | [Constitutional AI](https://arxiv.org/abs/2212.08073), Bai et al. | Alignment with AI feedback guided by principles |
| 2022 | [Chain-of-Thought Prompting](https://arxiv.org/abs/2201.11903), Wei et al. | Intermediate reasoning steps improve performance |
| 2022 | [FlashAttention](https://arxiv.org/abs/2205.14135), Dao et al. | IO-aware exact attention; a model for systems research |
| 2021 | [High-Resolution Image Synthesis with Latent Diffusion](https://arxiv.org/abs/2112.10752), Rombach et al. | The basis of Stable Diffusion |
| 2021 | [CLIP](https://arxiv.org/abs/2103.00020), Radford et al. | Contrastive image–text learning and zero-shot transfer |
| 2021 | [LoRA](https://arxiv.org/abs/2106.09685), Hu et al. | Parameter-efficient fine-tuning |
| 2020 | [Language Models are Few-Shot Learners (GPT-3)](https://arxiv.org/abs/2005.14165), Brown et al. | In-context learning at scale |
| 2020 | [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361), Kaplan et al. | Predictable power-law scaling |
| 2020 | [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239), Ho et al. | Made diffusion models practical |
| 2020 | [An Image is Worth 16x16 Words (ViT)](https://arxiv.org/abs/2010.11929), Dosovitskiy et al. | Transformers for vision |
| 2020 | [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401), Lewis et al. | Grounding generation in retrieved documents |
| 2018 | [BERT](https://arxiv.org/abs/1810.04805), Devlin et al. | Bidirectional pretraining for language understanding |
| 2017 | [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al. | The transformer |
| 2017 | [Proximal Policy Optimization](https://arxiv.org/abs/1707.06347), Schulman et al. | The workhorse policy-gradient algorithm |
| 2017 | [Deep RL from Human Preferences](https://arxiv.org/abs/1706.03741), Christiano et al. | Origin of learning rewards from human comparisons |
| 2016 | [Concrete Problems in AI Safety](https://arxiv.org/abs/1606.06565), Amodei et al. | Practical framing of safety problems |
| 2015 | [Deep Residual Learning (ResNet)](https://arxiv.org/abs/1512.03385), He et al. | Residual connections enable very deep networks |
| 2015 | [Human-level control through deep RL (DQN)](https://arxiv.org/abs/1312.5602), Mnih et al. | Deep RL from pixels (arXiv preprint 2013; Nature 2015) |
| 2015 | [Batch Normalization](https://arxiv.org/abs/1502.03167), Ioffe and Szegedy | Stabilized and accelerated training |
| 2014 | [Adam](https://arxiv.org/abs/1412.6980), Kingma and Ba | The default adaptive optimizer |
| 2014 | [Generative Adversarial Nets](https://arxiv.org/abs/1406.2661), Goodfellow et al. | Adversarial generative modelling |
| 2014 | [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/abs/1409.0473), Bahdanau et al. | The attention mechanism |
| 2013 | [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114), Kingma and Welling | The VAE |
| 2013 | [Word2vec](https://arxiv.org/abs/1301.3781), Mikolov et al. | Learned word embeddings |
| 2012 | ImageNet Classification with Deep CNNs (AlexNet), Krizhevsky, Sutskever and Hinton, NeurIPS | Launched the deep learning era |
| 1997 | Long Short-Term Memory, Hochreiter and Schmidhuber, Neural Computation | Gated recurrent memory |
| 1986 | Learning representations by back-propagating errors, Rumelhart, Hinton and Williams, Nature | Backpropagation |

### A.2 Textbooks

**Foundations**

- Deisenroth, Faisal and Ong, *Mathematics for Machine Learning* (2020, free online).
- Boyd and Vandenberghe, *Convex Optimization* (2004, free online).
- Wasserman, *All of Statistics* (2004).

**Machine learning**

- James et al., *An Introduction to Statistical Learning* (2nd ed., Python edition 2023, free online).
- Hastie, Tibshirani and Friedman, *The Elements of Statistical Learning* (2009, free online).
- Bishop, *Pattern Recognition and Machine Learning* (2006).
- Murphy, *Probabilistic Machine Learning*, two volumes (2022, 2023, free online).

**Deep learning**

- Prince, *Understanding Deep Learning* (2023, free online).
- Bishop and Bishop, *Deep Learning: Foundations and Concepts* (2024).
- Goodfellow, Bengio and Courville, *Deep Learning* (2016, free online).
- Zhang et al., *Dive into Deep Learning* (2023, free online).

**Specialist areas**

- Sutton and Barto, *Reinforcement Learning: An Introduction* (2nd ed., 2018, free online).
- Jurafsky and Martin, *Speech and Language Processing* (3rd ed. draft, free online).
- Szeliski, *Computer Vision: Algorithms and Applications* (2nd ed., 2022, free online).
- Barocas, Hardt and Narayanan, *Fairness and Machine Learning* (2023, free online).
- Russell and Norvig, *Artificial Intelligence: A Modern Approach* (4th ed., 2020): the broad survey of AI beyond machine learning, including search, planning, logic and knowledge representation.

**Engineering**

- Huyen, *Designing Machine Learning Systems* (2022) and *AI Engineering* (2025).

### A.3 Courses (all with free materials online)

| Course | Provider | Covers |
| --- | --- | --- |
| MIT 18.06 Linear Algebra | MIT OpenCourseWare | Linear algebra (Gilbert Strang) |
| CS229 Machine Learning | Stanford | Classical ML with mathematical depth |
| Machine Learning Specialization | DeepLearning.AI / Stanford Online | Beginner-friendly ML |
| Practical Deep Learning for Coders | fast.ai | Top-down, code-first deep learning |
| Neural Networks: Zero to Hero | Andrej Karpathy | Building networks and a GPT from scratch |
| CS231n | Stanford | Deep learning for computer vision |
| CS224N | Stanford | Natural language processing with deep learning |
| CS336 Language Modeling from Scratch | Stanford | Building and training LLMs end to end |
| CS285 Deep Reinforcement Learning | UC Berkeley | Deep RL (Sergey Levine) |
| Deep RL Course | Hugging Face | Hands-on RL |
| Full Stack Deep Learning | FSDL | Shipping ML products |
| AI Safety Fundamentals | BlueDot Impact | Alignment and governance |

### A.4 Staying current

- **Preprints:** arXiv (cs.LG, cs.CL, cs.CV, cs.AI), with Semantic Scholar or Connected Papers for citation graphs.
- **Conferences:** NeurIPS, ICML, ICLR, ACL, EMNLP, CVPR, ICCV.
- **Reports:** the Stanford AI Index (annual), the *International AI Safety Report* (second edition, February 2026, [internationalaisafetyreport.org](https://internationalaisafetyreport.org/)) and Epoch AI’s data on compute and model trends.
- **Model documentation:** model cards and system cards from labs, which often contain the best available evaluation detail.

## Appendix B: Glossary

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

## Sources and verification

The time-sensitive facts in this edition were checked against these pages in December 2026:

- [EU AI Act amended: Parliament votes to delay key deadlines](https://natlawreview.com/article/eu-ai-act-amended-parliament-votes-delay-key-deadlines), National Law Review, 23 June 2026.
- [Executive Order 14365, Ensuring a National Policy Framework for Artificial Intelligence](https://www.whitehouse.gov/presidential-actions/2025/12/eliminating-state-law-obstruction-of-national-artificial-intelligence-policy/), The White House, 11 December 2025.
- [Linux Foundation forms Agentic AI Foundation to be new home for MCP, goose, and AGENTS.md](https://sdtimes.com/ai/linux-foundation-forms-agentic-ai-foundation-to-be-new-home-for-mcp-goose-and-agents-md/), SD Times, 9 December 2025.
- [International AI Safety Report](https://internationalaisafetyreport.org/), 2026 edition.

ArXiv identifiers for the less widely known papers were checked against arXiv’s metadata service; the rest are standard references in the field. Court cases, state laws and the EU Council’s final adoption step are summarized from secondary reporting and should be confirmed against primary documents before you rely on them.
