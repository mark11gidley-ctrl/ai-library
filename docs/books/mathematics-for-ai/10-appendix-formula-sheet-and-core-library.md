# Appendix: Formula sheet and core library


This appendix collects the results you will reach for most often, a short script for checking your own derivations, and the eight books worth owning.

## Formula sheet

| Topic | Result | Where |
| --- | --- | --- |
| Projection onto a | (aᵀb / aᵀa) a | 1.2 |
| Spectral theorem | S = QΛQᵀ for symmetric S, Q orthogonal | 1.4 |
| SVD | A = UΣVᵀ; σᵢ² are eigenvalues of AᵀA | 1.5 |
| Eckart–Young | Best rank-k error: ‖A − Aₖ‖₂ = σₖ₊₁ | 1.5 |
| PCA | Directions = eigenvectors of C = X\_cᵀX\_c/(n − 1) = columns of V | 1.6 |
| Quadratic form gradient | ∇(xᵀAx) = (A + Aᵀ)x | 2.5 |
| Least-squares gradient | ∇‖Ax − b‖² = 2Aᵀ(Ax − b) | 2.5 |
| Linear layer y = Wx | ∂L/∂W = g xᵀ, ∂L/∂x = Wᵀg | 2.5 |
| Backprop recursion | δ⁽ˡ⁾ = (W⁽ˡ⁺¹⁾ᵀδ⁽ˡ⁺¹⁾) ⊙ φ′(z⁽ˡ⁾) | 2.7 |
| Softmax cross-entropy | ∂L/∂z = p − y | 2.8 |
| Sigmoid and tanh | σ′ = σ(1 − σ); tanh′ = 1 − tanh² | Problem 2.4 |
| Bayes’ rule | P(θ \| D) ∝ P(D \| θ) P(θ) | 3.2 |
| Variance of a sum | Var(X + Y) = Var X + Var Y + 2Cov(X, Y) | 3.3 |
| Standard error | σ/√n | 3.5 |
| Bias–variance | MSE = bias² + variance | 3.6 |
| Beta–Bernoulli MAP | (k + α − 1)/(n + α + β − 2) | 3.6 |
| Accuracy interval | p̂ ± 1.96√(p̂(1 − p̂)/n) | 3.7 |
| McNemar’s test | χ² = (\|b − c\| − 1)²/(b + c), 1 degree of freedom | 3.7 |
| GD stability | η < 2/λ\_max | 4.4 |
| Best fixed GD rate | (κ − 1)/(κ + 1) with η = 2/(L + μ) | 4.4 |
| Adam | θ ← θ − η m̂/(√v̂ + ε), with m̂ = m/(1 − β₁ᵗ) and v̂ = v/(1 − β₂ᵗ) | 4.7 |
| KKT | Stationarity, feasibility, μ ≥ 0, μᵢgᵢ = 0 | 4.8 |
| Entropy | H(p) = −Σ p log p ≤ log K | 5.2 |
| Cross-entropy identity | H(p, q) = H(p) + D\_KL(p ‖ q) | 5.4 |
| Perplexity | exp(mean negative log-likelihood per token) | 5.5 |
| VAE KL term | ½Σ(σⱼ² + μⱼ² − 1 − log σⱼ²) | 5.6 |
| ELBO | log p(x) ≥ E\_q\[log p(x \| z)\] − D\_KL(q(z \| x) ‖ p(z)) | 5.6 |
| Normal equations | w\* = (XᵀX)⁻¹Xᵀy; ridge adds λI | 6.2 |
| Logistic gradient | (1/n)Xᵀ(p − y) | 6.3 |
| He initialization | Var(w) = 2/n\_in for ReLU | 6.4 |
| Attention | softmax(QKᵀ/√d\_k)V | 6.5 |
| Diffusion marginal | x\_t = √ᾱ\_t x₀ + √(1 − ᾱ\_t) ε | 6.6 |

## Checking your work in code

This script reproduces Worked example 2.2 and checks the hand-derived gradient against a central difference. Adapt it to check any derivation in this book: write the loss as a function, write your gradient, and compare.

```python
import numpy as np

x = np.array([1.0, 2.0])
W1 = np.array([[0.5, -0.5], [0.2, 0.3]])
w2, b2, y = np.array([1.0, -2.0]), 0.5, 1.0

def loss(W1):
    h = np.maximum(W1 @ x, 0.0)          # ReLU hidden layer
    return 0.5 * (w2 @ h + b2 - y) ** 2   # squared loss

# Hand-derived gradient (Section 2.7)
z = W1 @ x
h = np.maximum(z, 0.0)
d_yhat = w2 @ h + b2 - y
delta = (d_yhat * w2) * (z > 0)
grad = np.outer(delta, x)

# Central-difference check
eps, num = 1e-6, np.zeros_like(W1)
for i in range(2):
    for j in range(2):
        E = np.zeros_like(W1)
        E[i, j] = eps
        num[i, j] = (loss(W1 + E) - loss(W1 - E)) / (2 * eps)

print(grad)                       # first row zeros, second row [4.2 8.4]
print(np.max(np.abs(grad - num))) # about 1e-10
```

## The core library

If you buy or download only a few books, make them these, roughly in reading order.

| Book | Use it for |
| --- | --- |
| Strang, *Introduction to Linear Algebra*, 6th ed., 2023 | Chapter 1, and the geometric habits of mind behind everything else |
| Deisenroth, Faisal and Ong, *Mathematics for Machine Learning*, 2020 | A second pass over Chapters 1 to 4 aimed at machine learning; free online |
| Blitzstein and Hwang, *Introduction to Probability*, 2nd ed., 2019 | Chapter 3 probability, with hundreds of problems |
| Wasserman, *All of Statistics*, 2004 | Chapter 3 statistics: estimation, testing, the bootstrap |
| Boyd and Vandenberghe, *Convex Optimization*, 2004 | Chapter 4, including duality; free online |
| MacKay, *Information Theory, Inference, and Learning Algorithms*, 2003 | Chapter 5 and the Bayesian view of learning; free online |
| Bishop, *Pattern Recognition and Machine Learning*, 2006 | Probabilistic models: regression, classification, mixtures, variational inference |
| Goodfellow, Bengio and Courville, *Deep Learning*, 2016 | Chapters 2 and 6: backpropagation, optimization and regularization for deep networks; free online |

After these, read the original papers cited at the end of each chapter. Once the mathematics here is second nature, papers stop being walls of symbols and become arguments you can check line by line, which is the point of this workbook.
