# Part I: Mathematical foundations


Six areas of mathematics carry almost all of modern AI: linear algebra describes data and models, calculus tells models how to improve, probability and statistics describe uncertainty, optimization finds good parameters, and information theory measures what a model has learned. You do not need to be a mathematician, but you must read equations fluently and derive the standard results yourself.

## 1. Linear algebra

A dataset is a matrix X with one row per example; a layer of a neural network is a matrix multiplication followed by a nonlinearity. Almost every computation on a GPU is linear algebra.

**Core ideas to master**

- **Vectors, matrices and tensors.** Shapes, broadcasting, the dot product as a measure of alignment, and the matrix product as composition of linear maps.
- **Norms.** The L1 norm (sum of absolute values) and L2 norm (Euclidean length); the Frobenius norm of a matrix. Norms appear in regularization and in gradient clipping.
- **Rank, span and null space.** Rank tells you how many independent directions a matrix really uses. Low-rank structure is why LoRA fine-tuning works (Part V).
- **Eigendecomposition.** For a symmetric matrix A, A = QΛQ^T with orthonormal eigenvectors Q. Covariance matrices are symmetric, so this underlies PCA.
- **Singular value decomposition (SVD).** Every matrix factorizes as below. Truncating to the top k singular values gives the best rank-k approximation (the Eckart–Young theorem).

$$
A = U \Sigma V^{\top}, \quad U^{\top}U = I,\; V^{\top}V = I,\; \Sigma = \mathrm{diag}(\sigma_1 \ge \sigma_2 \ge \dots \ge 0)
$$


- **Positive definiteness.** A matrix is positive definite if x^T A x > 0 for all nonzero x. The Hessian of a convex function is positive semidefinite.
- **Projections and least squares.** The least-squares solution to Xw ≈ y projects y onto the column space of X.

**Worked example: least squares in closed form.** Minimizing the squared error over w gives the normal equations:

$$
\hat{w} = \arg\min_w \lVert Xw - y \rVert_2^2 = (X^{\top}X)^{-1}X^{\top}y
$$


In practice you never invert X^T X directly; you solve with a QR decomposition or `numpy.linalg.lstsq`, which is more numerically stable.

## 2. Calculus and automatic differentiation

Training a model means following the gradient of a loss downhill. You need multivariable calculus and, above all, the chain rule.

- **Partial derivatives and the gradient.** The gradient ∇L(w) points in the direction of steepest increase.
- **The Jacobian and Hessian.** The Jacobian collects first derivatives of a vector function; the Hessian collects second derivatives of a scalar function and describes curvature.
- **The chain rule.** For a composition of functions, derivatives multiply. Backpropagation is the chain rule applied efficiently from the output backwards.
- **Matrix calculus.** Know a handful of identities by heart, for example the gradient of w^T A w is (A + A^T)w, and the gradient of the squared norm above is 2X^T(Xw − y).
- **Automatic differentiation.** Frameworks build a computation graph and apply reverse-mode differentiation, which computes the gradient of a scalar loss with respect to millions of parameters at roughly the cost of a few forward passes. See Baydin et al., *Automatic Differentiation in Machine Learning: a Survey* (arXiv:1502.05767).

## 3. Probability

Models make predictions under uncertainty, and modern generative models are probability distributions you can sample from.

- **Random variables and distributions.** Bernoulli, categorical, binomial, Poisson, uniform, Gaussian (normal), multivariate Gaussian, exponential, Beta and Dirichlet.
- **Expectation, variance and covariance.** Linearity of expectation is used constantly.
- **Joint, marginal and conditional distributions**, independence and conditional independence.
- **Bayes’ rule,** the basis of Bayesian inference and of many classifiers:

$$
p(\theta \mid \mathcal{D}) = \frac{p(\mathcal{D} \mid \theta)\, p(\theta)}{p(\mathcal{D})}
$$


- **Limit theorems.** The law of large numbers (sample averages converge) and the central limit theorem (sums become approximately Gaussian) justify most evaluation statistics.
- **Sampling.** Monte Carlo estimation, importance sampling and the basics of Markov chain Monte Carlo.

## 4. Statistics

Statistics is how you know whether a result is real.

- **Estimation.** Maximum likelihood estimation (MLE) chooses parameters that make the data most probable. Maximum a posteriori (MAP) adds a prior; an L2 penalty is equivalent to a Gaussian prior on weights.
- **Bias and variance** of estimators, and the bias–variance trade-off in prediction error.
- **Confidence intervals and the bootstrap.** Report uncertainty on every metric. The bootstrap resamples your test set to estimate it when no formula is handy.
- **Hypothesis testing.** p-values, statistical power, and the multiple-comparisons problem. When you compare many models or prompts, some will look better by chance.
- **Experimental design.** Randomization, controls, A/B testing and avoiding leakage between training and test data.

## 5. Optimization

- **Convexity.** For convex problems any local minimum is global. Linear and logistic regression and support vector machines are convex; neural networks are not.
- **Gradient descent** updates parameters by w ← w − η∇L(w), where η is the learning rate.
- **Stochastic gradient descent (SGD)** uses a mini-batch estimate of the gradient. The noise is cheap and often helps generalization.
- **Momentum and adaptive methods.** Adam keeps running averages of the gradient and its square (Kingma and Ba, arXiv:1412.6980). AdamW decouples weight decay from the adaptive update and is the default for transformers (Loshchilov and Hutter, arXiv:1711.05101).
- **Constrained optimization.** Lagrange multipliers and the KKT conditions, needed for SVMs and for many alignment formulations.
- **Learning-rate schedules.** Warmup followed by cosine or linear decay is standard for large models.

## 6. Information theory

Information theory gives the loss functions of modern AI.

- **Entropy** measures uncertainty: H(p) = −Σ p(x) log p(x).
- **Cross-entropy** H(p, q) = −Σ p(x) log q(x) is the standard classification and language-modelling loss. Minimizing it is equivalent to maximum likelihood.
- **Kullback–Leibler (KL) divergence** measures how one distribution differs from another, and appears in VAEs, RLHF and knowledge distillation:

$$
D_{\mathrm{KL}}(p \,\Vert\, q) = \sum_x p(x) \log \frac{p(x)}{q(x)} = H(p, q) - H(p) \ge 0
$$


- **Mutual information** measures how much knowing one variable tells you about another.
- **Perplexity** is the exponential of the average cross-entropy per token, the classic language-model metric.

## Summary

- Linear algebra is the representation; calculus and autodiff are the learning signal; probability and statistics are the language of uncertainty and evidence; optimization finds parameters; information theory supplies the losses.
- Derive by hand once: the least-squares solution, the gradient of logistic regression, backpropagation through a two-layer network, and the KL divergence between two Gaussians.

## Further reading

- Deisenroth, Faisal and Ong, *Mathematics for Machine Learning* (Cambridge University Press, 2020; free online).
- Strang, *Linear Algebra and Learning from Data* (Wellesley-Cambridge Press, 2019) and MIT 18.06.
- Boyd and Vandenberghe, *Convex Optimization* (Cambridge University Press, 2004; free online).
- Cover and Thomas, *Elements of Information Theory*, 2nd ed. (Wiley, 2006).
- Wasserman, *All of Statistics* (Springer, 2004).
