# Notation


| Symbol | Meaning |
| --- | --- |
| a, b, λ | Scalars (real numbers) |
| x, w (bold in formulas) | Column vectors in ℝⁿ |
| A, W, X | Matrices; X is usually the data matrix with one example per row |
| xᵢ, Aᵢⱼ | The i-th entry of x; the entry in row i, column j of A |
| Aᵀ, A⁻¹ | Transpose; inverse |
| ‖x‖ | Euclidean (L2) norm, √(xᵀx), unless a subscript says otherwise |
| I | Identity matrix |
| ∇f(x) | Gradient of a scalar function f, written as a column vector |
| ∂f/∂x | Partial derivative; for vector functions, the Jacobian |
| p(x), P(A) | Probability density or mass; probability of an event |
| E\[X\], Var(X) | Expectation and variance |
| N(μ, σ²) | Gaussian with mean μ and variance σ² |
| log | Natural logarithm unless written log₂ |
| σ(z) | The logistic sigmoid 1 / (1 + e⁻ᶻ) |
| ⊙ | Element-wise (Hadamard) product |

Vectors are columns. A gradient of a scalar with respect to a vector has the same shape as that vector, and the gradient with respect to a matrix has the same shape as that matrix. This is the convention used by PyTorch and JAX, so the formulas here match what your code computes.
