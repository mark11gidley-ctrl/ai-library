# Mathematics for AI: A Workbook

Dec 19, 2026 · @Mark Gidley

This workbook teaches the mathematics that modern AI actually runs on, and makes you do it by hand until it is second nature. It is a companion to The AI Specialist’s Handbook: the handbook tells you what matters, and this book makes you able to derive, check and debug it.

## How to use this workbook

Each chapter follows the same pattern, so you always know where you are.

1. **Intuition:** what the idea is for and the picture to hold in your head.
2. **Formal statements:** definitions and results stated precisely.
3. **Derivations:** every step shown, so you can reproduce them on paper.
4. **Worked examples:** small numerical cases you can verify with a calculator or a few lines of NumPy.
5. **Practice problems:** graded by difficulty, with full solutions at the end of each chapter.
6. **Reading list:** the standard textbooks and original papers for going further.

Problems carry a difficulty mark.

- **Level 1:** direct application of a definition or formula. Should take minutes.
- **Level 2:** several steps, or a short proof. Typical exam or interview level.
- **Level 3:** a real derivation that connects ideas. Expect to spend real time on it.

Attempt every problem before reading its solution. Then verify numerical answers in code, because checking your own work numerically is one of the most valuable habits in AI engineering. Every numerical result in this book was checked with NumPy.

## Prerequisites

You need high-school algebra, comfort with functions and graphs, and single-variable derivatives and integrals. Basic Python helps for checking answers. Everything else is built from scratch, though a first course in linear algebra or calculus will make the early chapters move faster.

A suggested path: Chapters 1 and 2 first, since everything depends on them. Chapters 3 to 5 can be read in any order. Chapter 6 uses all of the earlier material and is the payoff.

## Notation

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

## Chapter 1: Linear algebra

Every object a model touches, from an image to a sentence to a weight layer, is stored as a vector or a matrix, and every layer is a linear map followed by something simple. This chapter builds the tools to reason about those maps: inner products, rank, eigendecomposition, the singular value decomposition (SVD), and principal component analysis (PCA).

### 1.1 Intuition

Think of a vector as an arrow or a point in space, and a matrix as a machine that moves every point at once. A matrix can stretch, rotate, reflect, shear or flatten space, but it always keeps straight lines straight and the origin fixed. Eigenvectors are the directions a matrix only stretches. The SVD says that every matrix, however messy, is just a rotation, then a stretch along the axes, then another rotation. PCA uses that fact to find the few directions in which your data varies the most.

### 1.2 Vectors, inner products and norms

A vector x in ℝⁿ is an ordered list of n real numbers, written as a column. The inner (dot) product of x and y is:

```latex
\mathbf{x}^\top \mathbf{y} = \sum_{i=1}^{n} x_i y_i = \|\mathbf{x}\|\,\|\mathbf{y}\|\cos\theta
```

The second form gives the geometry: the dot product measures how much two vectors point the same way. Two vectors are orthogonal when their dot product is 0. Cosine similarity, used everywhere for embeddings, is just cos θ = xᵀy / (‖x‖ ‖y‖).

**Cauchy–Schwarz inequality.** For all x and y, |xᵀy| ≤ ‖x‖ ‖y‖, with equality exactly when one is a multiple of the other. This is why cosine similarity always lies in \[−1, 1\].

**Norms.** A norm measures size. The three you will meet most:

```latex
\|\mathbf{x}\|_1 = \sum_i |x_i|, \qquad \|\mathbf{x}\|_2 = \sqrt{\sum_i x_i^2}, \qquad \|\mathbf{x}\|_\infty = \max_i |x_i|
```

L2 regularization penalizes ‖w‖₂² and shrinks all weights smoothly. L1 regularization penalizes ‖w‖₁ and drives many weights exactly to zero, which is why it produces sparse models. For matrices, the Frobenius norm ‖A‖\_F = √(Σᵢⱼ Aᵢⱼ²) treats the matrix as one long vector.

**Projection.** The projection of b onto the line through a is the point on that line closest to b:

```latex
\operatorname{proj}_{\mathbf{a}}(\mathbf{b}) = \frac{\mathbf{a}^\top \mathbf{b}}{\mathbf{a}^\top \mathbf{a}}\,\mathbf{a}
```

*Derivation.* We want the scalar t that minimizes ‖b − ta‖². Expanding gives bᵀb − 2t aᵀb + t² aᵀa. Setting the derivative in t to zero gives −2aᵀb + 2t aᵀa = 0, so t = aᵀb / aᵀa. The leftover b − ta is orthogonal to a, which you can check by taking its dot product with a.

**Worked example 1.1.** Project b = (2, 3) onto a = (1, 1).

1. aᵀb = 2 + 3 = 5 and aᵀa = 2, so t = 2.5.
2. The projection is 2.5 × (1, 1) = (2.5, 2.5).
3. The residual is b − (2.5, 2.5) = (−0.5, 0.5), and (−0.5)(1) + (0.5)(1) = 0, so it is orthogonal to a, as expected.

### 1.3 Matrices as linear maps

An m × n matrix A maps ℝⁿ to ℝᵐ. The most useful way to read Ax is as a weighted sum of the columns of A:

```latex
A\mathbf{x} = x_1 \mathbf{a}_1 + x_2 \mathbf{a}_2 + \cdots + x_n \mathbf{a}_n
```

A dense layer y = Wx + b does exactly this: each input feature scales one column of W, and the results add up. Matrix multiplication AB is composition: first apply B, then A. That is why (AB)ᵀ = BᵀAᵀ and (AB)⁻¹ = B⁻¹A⁻¹ reverse the order.

Four subspaces describe what a matrix can and cannot do.

- **Column space:** all outputs Ax. Its dimension is the rank r.
- **Null space:** all x with Ax = 0. These inputs are destroyed.
- **Row space and left null space:** the same two ideas for Aᵀ.
- **Rank–nullity theorem:** for an m × n matrix, rank + dim(null space) = n.

A square matrix is invertible exactly when its rank is n, which is equivalent to its determinant being nonzero, its null space being {0}, and 0 not being an eigenvalue. The determinant has a geometric meaning: |det A| is the factor by which A scales volume, and det A = 0 means A flattens space into a lower dimension.

A square matrix Q is orthogonal when QᵀQ = I. Orthogonal matrices are rotations and reflections: they preserve lengths and angles, and their inverse is just their transpose.

### 1.4 Eigendecomposition

A nonzero vector v is an eigenvector of a square matrix A, with eigenvalue λ, when:

```latex
A\mathbf{v} = \lambda \mathbf{v}
```

The matrix only stretches v, by the factor λ. To find eigenvalues, note that (A − λI)v = 0 has a nonzero solution only when A − λI is singular, which gives the characteristic equation det(A − λI) = 0. Each root λ is an eigenvalue; solving (A − λI)v = 0 then gives its eigenvectors.

If A has n linearly independent eigenvectors, stack them as the columns of V and put the eigenvalues on the diagonal of Λ. Then A = VΛV⁻¹. This makes powers cheap, since Aᵏ = VΛᵏV⁻¹, which is why eigenvalues govern whether repeated application of a matrix (as in a recurrent network or an iterative optimizer) explodes or decays.

**Spectral theorem.** Every real symmetric matrix S has real eigenvalues and an orthonormal set of eigenvectors, so:

```latex
S = Q \Lambda Q^\top = \sum_{i=1}^{n} \lambda_i \mathbf{q}_i \mathbf{q}_i^\top, \qquad Q^\top Q = I
```

Covariance matrices, Hessians and kernel matrices are all symmetric, so this theorem is used constantly.

**Positive semidefinite (PSD) matrices.** A symmetric S is PSD if xᵀSx ≥ 0 for every x, and positive definite (PD) if xᵀSx > 0 for every nonzero x. Equivalently, all eigenvalues are ≥ 0 (or > 0). Every covariance matrix is PSD, and a function whose Hessian is PSD everywhere is convex (Chapter 4).

**Worked example 1.2.** Diagonalize A = \[\[2, 1\], \[1, 2\]\].

1. det(A − λI) = (2 − λ)² − 1 = λ² − 4λ + 3 = (λ − 3)(λ − 1), so λ₁ = 3 and λ₂ = 1.
2. For λ = 3: A − 3I = \[\[−1, 1\], \[1, −1\]\], so v₁ is proportional to (1, 1). Normalized, q₁ = (1, 1)/√2.
3. For λ = 1: A − I = \[\[1, 1\], \[1, 1\]\], so q₂ = (1, −1)/√2.
4. The eigenvectors are orthogonal, as the spectral theorem promises. Both eigenvalues are positive, so A is positive definite.
5. Check: trace = 2 + 2 = 4 = 3 + 1, and det = 4 − 1 = 3 = 3 × 1.

Geometrically, A stretches space by 3 along the diagonal (1, 1) and leaves the anti-diagonal (1, −1) unchanged.

### 1.5 The singular value decomposition

Eigendecomposition needs a square matrix and may fail even then. The SVD works for every matrix.

**Theorem (SVD).** Every real m × n matrix A of rank r can be written as:

```latex
A = U \Sigma V^\top = \sum_{i=1}^{r} \sigma_i \mathbf{u}_i \mathbf{v}_i^\top
```

Here U (m × m) and V (n × n) are orthogonal, and Σ (m × n) is zero except for the singular values σ₁ ≥ σ₂ ≥ … ≥ σᵣ > 0 on its diagonal. Read right to left, A rotates (Vᵀ), stretches along the axes (Σ), and rotates again (U).

**Connection to eigenvalues.** Substituting the SVD gives:

```latex
A^\top A = V \Sigma^\top \Sigma V^\top, \qquad A A^\top = U \Sigma \Sigma^\top U^\top
```

So the columns of V are eigenvectors of AᵀA, the columns of U are eigenvectors of AAᵀ, and the squared singular values are their shared nonzero eigenvalues. This also gives a practical recipe: find V from AᵀA, then uᵢ = Avᵢ / σᵢ.

**Eckart–Young theorem.** Keeping only the k largest singular values gives the best rank-k approximation of A in both the spectral and Frobenius norms:

```latex
A_k = \sum_{i=1}^{k} \sigma_i \mathbf{u}_i \mathbf{v}_i^\top, \qquad \|A - A_k\|_2 = \sigma_{k+1}, \qquad \|A - A_k\|_F = \sqrt{\sum_{i>k} \sigma_i^2}
```

This single result underlies PCA, low-rank compression of weight matrices, LoRA-style low-rank adapters, latent semantic analysis and recommender-system matrix factorization.

**Pseudo-inverse.** A⁺ = VΣ⁺Uᵀ, where Σ⁺ inverts each nonzero σᵢ and transposes the shape. The vector x = A⁺b is the minimum-norm least-squares solution of Ax ≈ b, even when A is not square or not full rank.

**Worked example 1.3.** Find the SVD of A = \[\[3, 0\], \[4, 5\]\] and its best rank-1 approximation.

1. AᵀA = \[\[3, 4\], \[0, 5\]\] \[\[3, 0\], \[4, 5\]\] = \[\[25, 20\], \[20, 25\]\].
2. Its eigenvalues are 25 ± 20, so 45 and 5. The singular values are σ₁ = √45 = 3√5 ≈ 6.708 and σ₂ = √5 ≈ 2.236.
3. The matching eigenvectors are v₁ = (1, 1)/√2 and v₂ = (1, −1)/√2 (the same structure as Worked example 1.2).
4. u₁ = Av₁ / σ₁ = (3, 9)/√2 ÷ 3√5 = (1, 3)/√10, and u₂ = Av₂ / σ₂ = (3, −1)/√2 ÷ √5 = (3, −1)/√10.
5. Best rank-1 approximation: A₁ = σ₁u₁v₁ᵀ = 3√5 × (1, 3)/√10 × (1, 1)/√2 = (3/2)(1, 3)(1, 1)ᵀ = \[\[1.5, 1.5\], \[4.5, 4.5\]\].
6. The error A − A₁ = \[\[1.5, −1.5\], \[−0.5, 0.5\]\] has Frobenius norm √(2.25 + 2.25 + 0.25 + 0.25) = √5 = σ₂, exactly as Eckart–Young predicts.

NumPy check: `np.linalg.svd(np.array([[3,0],[4,5]]))` returns singular values \[6.7082, 2.2361\]. NumPy may flip the signs of matching u and v pairs; that is the same decomposition.

### 1.6 Principal component analysis

PCA finds the orthogonal directions along which data varies most, so you can describe high-dimensional data with a few coordinates.

Let X be an n × d data matrix with one example per row. First center it by subtracting the column means to get X\_c. The sample covariance matrix is:

```latex
C = \frac{1}{n-1} X_c^\top X_c
```

**Derivation.** Project each centered point onto a unit direction w. The projections are X\_c w, and their sample variance is wᵀCw. We want to maximize this subject to wᵀw = 1. Form the Lagrangian (Chapter 4 covers this method in full):

```latex
\mathcal{L}(\mathbf{w}, \lambda) = \mathbf{w}^\top C \mathbf{w} - \lambda(\mathbf{w}^\top \mathbf{w} - 1)
```

Setting the gradient in w to zero gives 2Cw − 2λw = 0, so Cw = λw. Every stationary point is an eigenvector of C, and at such a point the variance is wᵀCw = λwᵀw = λ. The variance is largest for the eigenvector with the largest eigenvalue. That is the first principal component. Repeating with the added constraint of orthogonality to earlier components gives the next eigenvectors in order.

**PCA through the SVD.** In practice you never form C. Compute the SVD X\_c = UΣVᵀ instead. Then C = V(ΣᵀΣ/(n − 1))Vᵀ, so the principal directions are the columns of V, the variance along direction i is σᵢ²/(n − 1), and the coordinates of the data in the new basis (the scores) are X\_cV = UΣ. This route is more accurate numerically, because forming X\_cᵀX\_c squares the condition number.

**Choosing k.** The fraction of variance explained by the first k components is (λ₁ + … + λₖ) / (λ₁ + … + λ\_d). A common practice is to keep enough components to explain 90 to 99 percent, or to look for an elbow in the plot of eigenvalues.

**Worked example 1.4.** Run PCA on the four points (2, 0), (0, 2), (3, 1), (1, 3).

1. The mean is (1.5, 1.5). Centered points: (0.5, −1.5), (−1.5, 0.5), (1.5, −0.5), (−0.5, 1.5).
2. Sum of squares of the first coordinate: 0.25 + 2.25 + 2.25 + 0.25 = 5. The second coordinate gives the same 5. The cross-products sum to −0.75 − 0.75 − 0.75 − 0.75 = −3.
3. Dividing by n − 1 = 3: C = \[\[5/3, −1\], \[−1, 5/3\]\].
4. This has the same structure as Worked example 1.2: eigenvalues 5/3 + 1 = 8/3 and 5/3 − 1 = 2/3, with eigenvectors (1, −1)/√2 and (1, 1)/√2.
5. The first principal component is (1, −1)/√2, and it explains (8/3) / (10/3) = 80 percent of the variance.
6. The scores on PC1 are z = (x₁ − x₂)/√2 for each centered point: √2, −√2, √2, −√2. Their sample variance is 4 × 2 / 3 = 8/3, which matches λ₁.

PCA assumes the interesting structure is linear and that large variance means large importance. It is sensitive to feature scale, so standardize features with different units before running it.

### 1.7 Where this shows up in AI

- **Embeddings:** similarity search is dot products and cosine similarity in high-dimensional spaces.
- **Layers:** a dense or attention projection is a matrix multiply; its rank limits what information can pass through.
- **Training dynamics:** the eigenvalues of the Hessian set the largest stable learning rate (Chapter 4).
- **Compression:** the SVD justifies low-rank adapters and the pruning of weight matrices.
- **Data analysis:** PCA is the first tool for visualizing activations and embeddings.

### Chapter 1 practice problems

**1.1 (Level 1).** Let u = (1, 2, 2) and v = (3, 0, 4). Compute ‖u‖, ‖v‖, uᵀv and the angle between them.

**1.2 (Level 1).** Find the rank and a basis for the null space of M = \[\[1, 2, 3\], \[2, 4, 6\], \[1, 0, 1\]\].

**1.3 (Level 1).** Find the eigenvalues and eigenvectors of B = \[\[4, 1\], \[2, 3\]\].

**1.4 (Level 2).** Prove that eigenvectors of a real symmetric matrix that belong to different eigenvalues are orthogonal.

**1.5 (Level 2).** Show that for a diagonalizable matrix A, the trace equals the sum of the eigenvalues and the determinant equals their product.

**1.6 (Level 2).** Show that for any matrix A, the matrix AᵀA is positive semidefinite, and that A and AᵀA have the same null space.

**1.7 (Level 2).** Let Q be orthogonal. Show that ‖Qx‖ = ‖x‖ for every x, and that every real eigenvalue of Q is +1 or −1.

**1.8 (Level 3).** Let A be m × n with linearly independent columns. Derive the least-squares solution of Ax ≈ b, show that the matrix P = A(AᵀA)⁻¹Aᵀ projects onto the column space of A, and prove that P² = P and Pᵀ = P.

**1.9 (Level 3).** Let X\_c be centered data with SVD UΣVᵀ, and let X̂ be the reconstruction from the first k principal components. Show that the total squared reconstruction error ‖X\_c − X̂‖\_F² equals (n − 1) times the sum of the discarded eigenvalues of C.

### Chapter 1 solutions

**1.1.** ‖u‖ = √(1 + 4 + 4) = 3 and ‖v‖ = √(9 + 0 + 16) = 5. uᵀv = 3 + 0 + 8 = 11. So cos θ = 11/15 ≈ 0.733, and θ ≈ 42.8 degrees.

**1.2.** Row 2 is twice row 1, while row 3 is not a multiple of row 1, so the rank is 2. By rank–nullity the null space has dimension 3 − 2 = 1. Solve x + 2y + 3z = 0 and x + z = 0. The second gives x = −z; substituting gives 2y + 2z = 0, so y = −z. Taking z = −1 gives the basis vector (1, 1, −1). Check: M(1, 1, −1) = (1 + 2 − 3, 2 + 4 − 6, 1 + 0 − 1) = (0, 0, 0).

**1.3.** det(B − λI) = (4 − λ)(3 − λ) − 2 = λ² − 7λ + 10 = (λ − 5)(λ − 2). For λ = 5, B − 5I = \[\[−1, 1\], \[2, −2\]\], so v = (1, 1). For λ = 2, B − 2I = \[\[2, 1\], \[2, 1\]\], so v = (1, −2). These are not orthogonal, which is allowed because B is not symmetric.

**1.4.** Let Sv₁ = λ₁v₁ and Sv₂ = λ₂v₂ with λ₁ ≠ λ₂. Compute v₁ᵀSv₂ two ways. Directly, it equals λ₂v₁ᵀv₂. Using S = Sᵀ, it equals (Sv₁)ᵀv₂ = λ₁v₁ᵀv₂. Subtracting gives (λ₁ − λ₂)v₁ᵀv₂ = 0, and since λ₁ ≠ λ₂, v₁ᵀv₂ = 0.

**1.5.** Write A = VΛV⁻¹. The trace is cyclic, tr(XY) = tr(YX), so tr(A) = tr(VΛV⁻¹) = tr(ΛV⁻¹V) = tr(Λ) = Σλᵢ. The determinant is multiplicative, so det(A) = det(V) det(Λ) det(V)⁻¹ = det(Λ) = Πλᵢ. (Both results also hold for non-diagonalizable matrices, by comparing coefficients of the characteristic polynomial.)

**1.6.** For any x, xᵀAᵀAx = (Ax)ᵀ(Ax) = ‖Ax‖² ≥ 0, so AᵀA is PSD. If Ax = 0 then AᵀAx = 0. Conversely, if AᵀAx = 0 then xᵀAᵀAx = ‖Ax‖² = 0, so Ax = 0. The null spaces are equal, and by rank–nullity so are the ranks.

**1.7.** ‖Qx‖² = xᵀQᵀQx = xᵀx = ‖x‖². If Qv = λv with v ≠ 0 and λ real, then ‖v‖ = ‖Qv‖ = |λ| ‖v‖, so |λ| = 1 and λ is +1 or −1. (Complex eigenvalues also have modulus 1, which is why rotations by angles other than 0 or 180 degrees have no real eigenvectors.)

**1.8.** Minimize f(x) = ‖Ax − b‖² = xᵀAᵀAx − 2bᵀAx + bᵀb. Its gradient is 2AᵀAx − 2Aᵀb (Chapter 2 derives these identities). Setting it to zero gives the normal equations AᵀAx = Aᵀb. AᵀA is invertible because A has independent columns (Problem 1.6), so x\* = (AᵀA)⁻¹Aᵀb. The fitted vector is Ax\* = A(AᵀA)⁻¹Aᵀb = Pb, which lies in the column space of A, and the residual b − Pb is orthogonal to every column of A because Aᵀ(b − Ax\*) = 0 by the normal equations. So P is the orthogonal projection onto the column space. Finally, P² = A(AᵀA)⁻¹AᵀA(AᵀA)⁻¹Aᵀ = A(AᵀA)⁻¹Aᵀ = P, and Pᵀ = A((AᵀA)⁻¹)ᵀAᵀ = P because AᵀA is symmetric.

**1.9.** The reconstruction from k components is X̂ = X\_cVₖVₖᵀ, where Vₖ holds the first k columns of V. Since X\_cV = UΣ, we get X\_cVₖ = UₖΣₖ, so X̂ = UₖΣₖVₖᵀ = Σᵢ≤ₖ σᵢuᵢvᵢᵀ. The error is X\_c − X̂ = Σᵢ>ₖ σᵢuᵢvᵢᵀ. The rank-one terms uᵢvᵢᵀ are orthonormal under the Frobenius inner product, so ‖X\_c − X̂‖\_F² = Σᵢ>ₖ σᵢ². Each eigenvalue of C is λᵢ = σᵢ²/(n − 1), so the error is (n − 1) Σᵢ>ₖ λᵢ. This shows that PCA is also the linear method with the smallest reconstruction error, the same answer reached from the variance view.

### Chapter 1 reading list

- Gilbert Strang, *Introduction to Linear Algebra*, 6th ed., Wellesley-Cambridge Press, 2023. The clearest first course, built around the four subspaces.
- Sheldon Axler, *Linear Algebra Done Right*, 4th ed., Springer, 2024. The proof-based view; read after Strang.
- Marc Peter Deisenroth, A. Aldo Faisal and Cheng Soon Ong, *Mathematics for Machine Learning*, Cambridge University Press, 2020, Chapters 2 to 4 and 10. Linear algebra and PCA with machine learning in mind.
- Lloyd N. Trefethen and David Bau III, *Numerical Linear Algebra*, SIAM, 1997. How the SVD and eigensolvers are actually computed, and why stability matters.
- Carl Eckart and Gale Young, “The approximation of one matrix by another of lower rank,” *Psychometrika* 1(3), 1936. The original low-rank approximation result.

## Chapter 2: Calculus and matrix calculus

Training a model means repeatedly asking one question: if I nudge each parameter a little, how does the loss change? The answer is the gradient, and backpropagation is simply the chain rule applied efficiently to compute it for millions or billions of parameters at once. This chapter takes you from single-variable derivatives to computing a full network’s gradients by hand.

### 2.1 Intuition

A derivative is a local linear approximation: zoom in far enough on a smooth function and it looks like a straight line, and the derivative is that line’s slope. In many dimensions the same idea gives a tangent plane, and the gradient is the vector that describes its tilt. It points uphill in the steepest direction, so stepping against it reduces the loss. The chain rule says that the local linear approximation of a composition is the composition of the local linear approximations, which in matrix form means multiplying Jacobians.

### 2.2 Partial derivatives and the gradient

For f: ℝⁿ → ℝ, the partial derivative ∂f/∂xᵢ is the ordinary derivative in xᵢ with every other variable held fixed. The gradient collects them into a column vector:

```latex
\nabla f(\mathbf{x}) = \left( \frac{\partial f}{\partial x_1}, \ldots, \frac{\partial f}{\partial x_n} \right)^\top
```

**Directional derivative.** The rate of change of f in the direction of a unit vector u is:

```latex
D_{\mathbf{u}} f(\mathbf{x}) = \lim_{h \to 0} \frac{f(\mathbf{x} + h\mathbf{u}) - f(\mathbf{x})}{h} = \nabla f(\mathbf{x})^\top \mathbf{u}
```

**Why the gradient is the steepest direction.** By Cauchy–Schwarz, ∇f(x)ᵀu ≤ ‖∇f(x)‖ ‖u‖ = ‖∇f(x)‖, with equality exactly when u points along ∇f(x). So the gradient is the direction of steepest increase, its length is the rate of that increase, and −∇f(x) is the direction of steepest decrease. Directions orthogonal to the gradient leave f unchanged to first order, which is why gradients are perpendicular to level sets.

**Worked example 2.1.** Let f(x, y) = x²y + 3y. Then ∂f/∂x = 2xy and ∂f/∂y = x² + 3. At (1, 2), ∇f = (4, 4). The steepest ascent direction is (1, 1)/√2, and the rate of increase in that direction is ‖∇f‖ = 4√2 ≈ 5.66.

### 2.3 Jacobians, Hessians and Taylor expansion

For a vector function g: ℝⁿ → ℝᵐ, the Jacobian is the m × n matrix of all first partial derivatives. Row i is the gradient of output gᵢ, transposed:

```latex
J_{\mathbf{g}}(\mathbf{x}) = \frac{\partial \mathbf{g}}{\partial \mathbf{x}} = \begin{pmatrix} \frac{\partial g_1}{\partial x_1} & \cdots & \frac{\partial g_1}{\partial x_n} \\ \vdots & \ddots & \vdots \\ \frac{\partial g_m}{\partial x_1} & \cdots & \frac{\partial g_m}{\partial x_n} \end{pmatrix}
```

The Jacobian is the best linear approximation of g near x: g(x + δ) ≈ g(x) + J δ.

For a scalar f, the Hessian H is the n × n matrix of second partial derivatives, Hᵢⱼ = ∂²f/∂xᵢ∂xⱼ. When the second derivatives are continuous it is symmetric. The second-order Taylor expansion is the workhorse of optimization theory:

```latex
f(\mathbf{x} + \boldsymbol{\delta}) \approx f(\mathbf{x}) + \nabla f(\mathbf{x})^\top \boldsymbol{\delta} + \tfrac{1}{2} \boldsymbol{\delta}^\top H(\mathbf{x})\, \boldsymbol{\delta}
```

At a point where the gradient is zero, the Hessian decides what kind of point it is: all eigenvalues positive means a local minimum, all negative a local maximum, and mixed signs a saddle point. In high-dimensional neural network losses, saddle points are far more common than poor local minima.

### 2.4 The multivariate chain rule

If y = f(u) and u = g(x), then the Jacobian of the composition is the product of the Jacobians, in the same order as the functions:

```latex
\frac{\partial \mathbf{y}}{\partial \mathbf{x}} = \frac{\partial \mathbf{y}}{\partial \mathbf{u}} \, \frac{\partial \mathbf{u}}{\partial \mathbf{x}}
```

Written out for a single entry, this is a sum over every path from x to y:

```latex
\frac{\partial y_i}{\partial x_j} = \sum_{k} \frac{\partial y_i}{\partial u_k} \frac{\partial u_k}{\partial x_j}
```

The sum is the key fact for backpropagation. When one variable feeds several later computations, its gradient is the sum of the gradients flowing back along each branch. This is why frameworks accumulate gradients with += rather than overwrite them.

### 2.5 Matrix calculus

Matrix calculus is the chain rule organized so that you never have to write out individual entries. This book uses the convention from the Notation table: the gradient of a scalar has the same shape as the variable. Then a gradient step w ← w − η∇L always type-checks.

The reliable way to derive any identity is with differentials. Write the change df to first order, rearrange it into the form df = ⟨G, dX⟩ = tr(Gᵀ dX), and read off G as the gradient.

**Derivation of ∇ₓ(xᵀAx).** Let f = xᵀAx. Then df = (dx)ᵀAx + xᵀA(dx). The first term is a scalar, so it equals its own transpose, xᵀAᵀdx. So df = xᵀ(A + Aᵀ)dx, which gives ∇f = (A + Aᵀ)x. For symmetric A this is 2Ax, the matrix version of d(ax²)/dx = 2ax.

**Derivation of ∇ₓ‖Ax − b‖².** Let r = Ax − b, so f = rᵀr. Then df = 2rᵀdr = 2rᵀA dx, so ∇f = 2Aᵀ(Ax − b).

**Derivation of the gradient for a linear layer.** Let y = Wx with W of shape m × n, and let g = ∂L/∂y be the gradient flowing back from later layers. Then dL = gᵀdy = gᵀ(dW)x = tr(x gᵀ dW). Reading off the gradient gives ∂L/∂W = g xᵀ, an outer product of shape m × n. In the same way, dL = gᵀW dx gives ∂L/∂x = Wᵀg. Memorize this pair: the weight gradient is the outer product of the upstream gradient and the input, and the input gradient multiplies by the transposed weights.

The identities you will use most:

| Function f | Gradient | Notes |
| --- | --- | --- |
| aᵀx | a | Linear |
| xᵀAx | (A + Aᵀ)x | 2Ax if A is symmetric |
| ‖x‖² | 2x | Special case with A = I |
| ‖Ax − b‖² | 2Aᵀ(Ax − b) | Least squares |
| aᵀWb (in W) | abᵀ | Outer product |
| L(Wx), upstream g | gxᵀ in W; Wᵀg in x | Linear layer |
| tr(AW) (in W) | Aᵀ | Trace trick |
| log det W (in W) | W⁻ᵀ | Gaussian likelihoods |
| log Σᵢ exp(zᵢ) | softmax(z) | Problem 2.3 |

An element-wise function h = φ(z) has a diagonal Jacobian, so its backward pass is element-wise too: ∂L/∂z = (∂L/∂h) ⊙ φ′(z). Never build that diagonal matrix in code.

Always check shapes. If W is 128 × 64, its gradient must be 128 × 64. A shape mismatch is the fastest way to catch a wrong derivation.

### 2.6 Computational graphs and automatic differentiation

Any program that computes a loss can be drawn as a graph of simple operations. Automatic differentiation (autodiff) applies the chain rule to that graph, operation by operation. There are two orders in which to multiply the chain of Jacobians J\_L ⋯ J₂ J₁.

- **Forward mode** multiplies from the right, pushing a tangent vector from inputs to outputs. One pass gives the derivative of every output with respect to one input direction. Getting a full gradient for n inputs takes n passes.
- **Reverse mode** multiplies from the left, pulling an adjoint vector from the output back to the inputs. One backward pass gives the derivative of one scalar output with respect to every input.

A loss is a single scalar and a network has millions of inputs (its parameters), so reverse mode wins by a factor of roughly n. Backpropagation is reverse-mode autodiff. Its cost is a small constant multiple (typically 2 to 3 times) of the forward pass, but it must store the forward activations, which is why training uses far more memory than inference. Activation checkpointing trades that memory for recomputation.

### 2.7 Backpropagation by hand

For a multilayer perceptron with layers z⁽ˡ⁾ = W⁽ˡ⁾h⁽ˡ⁻¹⁾ + b⁽ˡ⁾ and h⁽ˡ⁾ = φ(z⁽ˡ⁾), define the error signal δ⁽ˡ⁾ = ∂L/∂z⁽ˡ⁾. The four backpropagation equations follow directly from the rules above:

```latex
\begin{aligned}
\boldsymbol{\delta}^{(L)} &= \frac{\partial L}{\partial \mathbf{h}^{(L)}} \odot \varphi'(\mathbf{z}^{(L)}) \\
\boldsymbol{\delta}^{(l)} &= \left( W^{(l+1)\top} \boldsymbol{\delta}^{(l+1)} \right) \odot \varphi'(\mathbf{z}^{(l)}) \\
\frac{\partial L}{\partial W^{(l)}} &= \boldsymbol{\delta}^{(l)} \, \mathbf{h}^{(l-1)\top} \\
\frac{\partial L}{\partial \mathbf{b}^{(l)}} &= \boldsymbol{\delta}^{(l)}
\end{aligned}
```

The second equation shows why deep networks suffered from vanishing and exploding gradients: the error signal is multiplied by a weight matrix and an activation derivative at every layer. Sigmoid derivatives are at most 0.25, so they shrink the signal quickly. ReLU, careful initialization (Chapter 6), normalization layers and residual connections all exist to keep this product well behaved.

**Worked example 2.2.** A network with two inputs, two hidden ReLU units and one linear output, trained with squared loss.

Setup: x = (1, 2), W₁ = \[\[0.5, −0.5\], \[0.2, 0.3\]\], b₁ = (0, 0), w₂ = (1, −2), b₂ = 0.5, target y = 1, and loss L = ½(ŷ − y)².

*Forward pass.*

1. z = W₁x + b₁ = (0.5 − 1.0, 0.2 + 0.6) = (−0.5, 0.8).
2. h = ReLU(z) = (0, 0.8). The first unit is inactive.
3. ŷ = w₂ᵀh + b₂ = 0 − 1.6 + 0.5 = −1.1.
4. L = ½(−1.1 − 1)² = ½(4.41) = 2.205.

*Backward pass.*

1. ∂L/∂ŷ = ŷ − y = −2.1.
2. Output layer: ∂L/∂w₂ = −2.1 × h = (0, −1.68), and ∂L/∂b₂ = −2.1.
3. Into the hidden layer: ∂L/∂h = −2.1 × w₂ = (−2.1, 4.2).
4. Through ReLU, whose derivative is 1 where z > 0 and 0 elsewhere: δ = ∂L/∂z = (−2.1 × 0, 4.2 × 1) = (0, 4.2).
5. First layer: ∂L/∂W₁ = δxᵀ = \[\[0, 0\], \[4.2, 8.4\]\], and ∂L/∂b₁ = (0, 4.2).
6. Input gradient (used for saliency maps and adversarial examples): ∂L/∂x = W₁ᵀδ = (0.2 × 4.2, 0.3 × 4.2) = (0.84, 1.26).

Notice that the inactive ReLU blocks all gradient to the first row of W₁. If a unit is inactive for every training example, it never recovers, which is the dead ReLU problem. A central-difference check, (L(W + εE) − L(W − εE)) / 2ε with ε = 10⁻⁶, reproduces every entry of ∂L/∂W₁ to six decimal places.

### 2.8 Softmax with cross-entropy

For K classes with logits z, the softmax gives probabilities pᵢ = exp(zᵢ) / Σⱼ exp(zⱼ). For a one-hot label y, the cross-entropy loss is L = −Σᵢ yᵢ log pᵢ.

**Derivation of the gradient.** First write log pᵢ = zᵢ − log Σⱼ exp(zⱼ). For the true class c, L = −z\_c + log Σⱼ exp(zⱼ). The derivative of the log-sum-exp term in zₖ is exp(zₖ) / Σⱼ exp(zⱼ) = pₖ. The derivative of −z\_c in zₖ is −1 if k = c and 0 otherwise, which is −yₖ. Together:

```latex
\frac{\partial L}{\partial \mathbf{z}} = \mathbf{p} - \mathbf{y}
```

This is one of the most important results in the book. The gradient is the prediction minus the target, it is bounded, and it never saturates the way a sigmoid with squared loss does. The same p − y form appears for logistic regression and, with a different link function, for every generalized linear model.

**Worked example 2.3.** With logits z = (2, 1, 0) and true class 1: p = (0.665, 0.245, 0.090), L = −log 0.665 ≈ 0.408, and ∂L/∂z = (−0.335, 0.245, 0.090). The gradient raises the true logit and lowers the others, in proportion to how much probability they took.

**Numerical stability.** exp(1000) overflows. Since softmax(z) = softmax(z − c) for any constant c, subtract c = max(z) before exponentiating. Compute log-softmax directly as z − max(z) − log Σ exp(z − max(z)), never as log(softmax(z)). This is why frameworks offer a single fused cross-entropy-with-logits function.

### 2.9 Gradient checking

When you write a gradient by hand, check it against the central difference:

```latex
\frac{\partial f}{\partial \theta_i} \approx \frac{f(\boldsymbol{\theta} + \varepsilon \mathbf{e}_i) - f(\boldsymbol{\theta} - \varepsilon \mathbf{e}_i)}{2\varepsilon}
```

The error of the central difference shrinks like ε², compared with ε for the one-sided version. Use double precision and ε around 10⁻⁵ to 10⁻⁶. Compare with the relative error |a − b| / max(|a|, |b|); values below about 10⁻⁷ indicate a correct gradient. Points where a ReLU’s input is near zero can give false alarms because the function has a kink there.

### Chapter 2 practice problems

**2.1 (Level 1).** Find the gradient of f(x, y) = x²y + sin(xy) at the point (1, π).

**2.2 (Level 1).** Find the Jacobian of g(x, y) = (xy, x + y², eˣ).

**2.3 (Level 2).** Let f(z) = log Σᵢ exp(zᵢ). Show that ∇f = softmax(z) and that the Hessian is diag(p) − ppᵀ, where p = softmax(z). Then show this Hessian is positive semidefinite, so f is convex.

**2.4 (Level 2).** Show that the sigmoid satisfies σ′(z) = σ(z)(1 − σ(z)) and that tanh′(z) = 1 − tanh²(z). What is the largest possible value of each derivative?

**2.5 (Level 2).** A single neuron computes h = tanh(wx + b) with loss L = (h − t)². With x = 1, w = 0.5, b = 0 and t = 1, compute L, ∂L/∂w and ∂L/∂b.

**2.6 (Level 2).** Find the gradient of the ridge regression objective J(w) = ‖Xw − y‖² + λ‖w‖² and solve for the minimizer.

**2.7 (Level 3).** A batched linear layer computes Y = XW, where X is n × d (one example per row) and W is d × k. Given the upstream gradient G = ∂L/∂Y, derive ∂L/∂W and ∂L/∂X, and confirm the shapes.

**2.8 (Level 3).** With label smoothing, the target becomes q = (1 − ε)y + ε/K for K classes. Show that the gradient of the cross-entropy −Σ qᵢ log pᵢ with respect to the logits is p − q, and explain why this stops logits from growing without bound.

**2.9 (Level 3).** Let f = f\_L ∘ ⋯ ∘ f₁ map ℝⁿ to ℝ, with each intermediate of size about n. Compare the number of operations needed to get the full gradient by forward mode and by reverse mode, using the order of the Jacobian products.

### Chapter 2 solutions

**2.1.** ∂f/∂x = 2xy + y cos(xy) and ∂f/∂y = x² + x cos(xy). At (1, π), cos(π) = −1, so ∂f/∂x = 2π − π = π and ∂f/∂y = 1 − 1 = 0. The gradient is (π, 0).

**2.2.** Each row is the gradient of one output:

```latex
J = \begin{pmatrix} y & x \\ 1 & 2y \\ e^{x} & 0 \end{pmatrix}
```

**2.3.** ∂f/∂zₖ = exp(zₖ) / Σⱼ exp(zⱼ) = pₖ, so ∇f = p. Next, ∂pₖ/∂zₗ = pₖ(1\[k = l\] − pₗ) by the quotient rule, so H = diag(p) − ppᵀ. For any v: vᵀHv = Σₖ pₖvₖ² − (Σₖ pₖvₖ)². This is the variance of a random variable that takes value vₖ with probability pₖ, so it is ≥ 0. Hence H is PSD and f is convex. This is the reason softmax regression has a convex loss.

**2.4.** σ(z) = (1 + e⁻ᶻ)⁻¹, so σ′(z) = e⁻ᶻ / (1 + e⁻ᶻ)². Note that 1 − σ(z) = e⁻ᶻ / (1 + e⁻ᶻ), so σ′ = σ(1 − σ). It peaks at z = 0 with value 0.25. For tanh = sinh/cosh, the quotient rule gives (cosh² − sinh²)/cosh² = 1 − tanh², which peaks at z = 0 with value 1. This is one reason tanh trained better than sigmoid in hidden layers before ReLU took over.

**2.5.** a = wx + b = 0.5 and h = tanh(0.5) ≈ 0.4621. L = (0.4621 − 1)² ≈ 0.2893. By the chain rule, ∂L/∂w = 2(h − t)(1 − h²)x = 2(−0.5379)(0.7865)(1) ≈ −0.846. Since x = 1, ∂L/∂b is the same, about −0.846. Both are negative, so gradient descent increases w and b, pushing h toward the target.

**2.6.** Using the table, ∇J = 2Xᵀ(Xw − y) + 2λw. Setting this to zero gives (XᵀX + λI)w = Xᵀy, so w\* = (XᵀX + λI)⁻¹Xᵀy. For λ > 0 the matrix XᵀX + λI is positive definite, so it is always invertible, even when features are collinear. This is a numerical reason to regularize, beyond preventing overfitting.

**2.7.** dL = tr(Gᵀ dY) and dY = X dW + dX W. The first term gives tr(GᵀX dW) = tr((XᵀG)ᵀ dW), so ∂L/∂W = XᵀG, of shape (d × n)(n × k) = d × k, matching W. The second term gives tr(GᵀdX W) = tr(WGᵀ dX) = tr((GWᵀ)ᵀ dX), so ∂L/∂X = GWᵀ, of shape (n × k)(k × d) = n × d, matching X. Note that XᵀG sums the per-example outer products, so the weight gradient automatically accumulates over the batch.

**2.8.** L = −Σᵢ qᵢ log pᵢ = −Σᵢ qᵢ zᵢ + (Σᵢ qᵢ) log Σⱼ exp(zⱼ). Since q sums to 1, ∂L/∂zₖ = −qₖ + pₖ, so the gradient is p − q. With hard labels, the gradient for the true class is p\_c − 1, which stays negative until p\_c reaches 1, so the logit gap keeps growing forever. With smoothing, the gradient vanishes when p = q, which happens at a finite logit gap, so the model stops becoming overconfident.

**2.9.** The gradient is the 1 × n product J\_L J\_{L−1} ⋯ J₁, where J\_L is 1 × n and the others are about n × n. Reverse mode multiplies from the left: (J\_L J\_{L−1}) is a vector–matrix product costing about n², and every later step is another vector–matrix product, for a total of about Ln². Forward mode multiplies from the right: J₂J₁ is a matrix–matrix product costing about n³, for a total of about Ln³. Equivalently, forward mode needs n separate passes of cost Ln² each. Reverse mode is about n times cheaper for a scalar loss, which is why every deep learning framework uses it.

### Chapter 2 reading list

- Kaare Brandt Petersen and Michael Syskind Pedersen, *The Matrix Cookbook*, Technical University of Denmark, 2012 version. The standard reference table of identities.
- Jan R. Magnus and Heinz Neudecker, *Matrix Differential Calculus with Applications in Statistics and Econometrics*, 3rd ed., Wiley, 2019. The rigorous treatment of the differential method used above.
- Atılım Güneş Baydin, Barak A. Pearlmutter, Alexey Andreyevich Radul and Jeffrey Mark Siskind, “Automatic differentiation in machine learning: a survey,” *Journal of Machine Learning Research* 18(153), 2018.
- David E. Rumelhart, Geoffrey E. Hinton and Ronald J. Williams, “Learning representations by back-propagating errors,” *Nature* 323, 1986. The paper that made backpropagation standard.
- Ian Goodfellow, Yoshua Bengio and Aaron Courville, *Deep Learning*, MIT Press, 2016, Chapters 4 and 6.5. Numerical computation and back-propagation in detail.

## Chapter 3: Probability and statistics

A model never knows the answer; it assigns probabilities. Training is statistical estimation, a loss function is usually a negative log-likelihood, and every claim that one model beats another is a statistical claim. This chapter covers the probability you need to read papers and the statistics you need to avoid fooling yourself.

### 3.1 Intuition

Probability reasons forward from a known process to the data it produces: given a fair coin, how likely are 7 heads in 10 flips? Statistics reasons backward from data to the process: given 7 heads in 10 flips, what is the coin’s bias, and how sure can we be? Machine learning lives in the backward direction. Bayes’ rule is the bridge between the two.

### 3.2 The rules of probability

Probability assigns a number between 0 and 1 to events, with P(everything) = 1 and P(A or B) = P(A) + P(B) when A and B cannot both happen. Three rules follow, and almost all of probabilistic machine learning is built from them.

- **Product rule:** P(A, B) = P(A | B) P(B).
- **Sum rule (marginalization):** P(A) = Σ\_b P(A, B = b), with an integral for continuous variables.
- **Independence:** A and B are independent when P(A, B) = P(A) P(B), equivalently P(A | B) = P(A).

Applying the product rule both ways and dividing gives **Bayes’ rule**:

```latex
P(\theta \mid D) = \frac{P(D \mid \theta)\, P(\theta)}{P(D)} = \frac{P(D \mid \theta)\, P(\theta)}{\sum_{\theta'} P(D \mid \theta')\, P(\theta')}
```

The names matter: P(θ) is the prior, P(D | θ) the likelihood, P(θ | D) the posterior, and P(D) the evidence or marginal likelihood. In words, the posterior is proportional to likelihood times prior.

**Worked example 3.1.** A disease affects 1 percent of people. A test detects it 99 percent of the time and gives a false positive 5 percent of the time. You test positive. How likely is it that you have the disease?

1. P(D) = 0.01, P(+ | D) = 0.99 and P(+ | not D) = 0.05.
2. P(+) = 0.99 × 0.01 + 0.05 × 0.99 = 0.0099 + 0.0495 = 0.0594.
3. P(D | +) = 0.0099 / 0.0594 ≈ 0.167.

Only about 1 in 6. When the base rate is low, false positives from the large healthy group swamp the true positives. Exactly the same arithmetic governs an anomaly detector or a content classifier deployed on rare events, which is why precision on rare classes is often much worse than accuracy suggests.

### 3.3 Random variables, expectation and variance

A random variable X maps outcomes to numbers. A discrete variable has a probability mass function p(x); a continuous one has a density p(x) with ∫ p(x) dx = 1. Note that a density can exceed 1; only its integral over a region is a probability.

```latex
\mathbb{E}[X] = \sum_x x\, p(x) \ \text{or} \ \int x\, p(x)\,dx, \qquad \operatorname{Var}(X) = \mathbb{E}\big[(X - \mathbb{E}[X])^2\big] = \mathbb{E}[X^2] - \mathbb{E}[X]^2
```

Four facts you will use constantly:

1. **Linearity of expectation:** E\[aX + bY\] = aE\[X\] + bE\[Y\], always, even when X and Y are dependent.
2. **Law of the unconscious statistician:** E\[g(X)\] = Σ g(x) p(x); you never need the distribution of g(X) itself.
3. **Variance of a sum:** Var(X + Y) = Var(X) + Var(Y) + 2Cov(X, Y), where Cov(X, Y) = E\[(X − E X)(Y − E Y)\].
4. **Scaling:** Var(aX + b) = a²Var(X).

For a random vector x, the covariance matrix Σ = E\[(x − μ)(x − μ)ᵀ\] is symmetric and positive semidefinite (Chapter 1), and for any fixed matrix A, Cov(Ax) = AΣAᵀ.

### 3.4 Distributions you must know

| Distribution | Mass or density | Mean | Variance | Where it appears |
| --- | --- | --- | --- | --- |
| Bernoulli(p) | pˣ(1 − p)¹⁻ˣ, x in {0, 1} | p | p(1 − p) | Binary labels, logistic regression |
| Binomial(n, p) | C(n, k) pᵏ(1 − p)ⁿ⁻ᵏ | np | np(1 − p) | Number correct on a test set |
| Categorical(p) | pₖ for class k | (one-hot) p | diag(p) − ppᵀ | Softmax outputs, next-token prediction |
| Poisson(λ) | λᵏe⁻λ / k! | λ | λ | Counts of events |
| Uniform(a, b) | 1 / (b − a) | (a + b)/2 | (b − a)²/12 | Initialization, random search |
| Gaussian N(μ, σ²) | see below | μ | σ² | Noise models, VAEs, diffusion |
| Exponential(λ) | λe⁻λˣ, x ≥ 0 | 1/λ | 1/λ² | Waiting times |
| Beta(α, β) | x^(α−1)(1 − x)^(β−1) / B(α, β) | α/(α + β) | αβ / ((α + β)²(α + β + 1)) | Prior on a probability |
| Dirichlet(α) | ∝ Π pₖ^(αₖ−1) on the simplex | αₖ / Σα | see Bishop 2.2 | Prior on a categorical, topic models |

The Gaussian deserves special attention. In one dimension and in d dimensions:

```latex
\mathcal{N}(x \mid \mu, \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right), \qquad \mathcal{N}(\mathbf{x} \mid \boldsymbol{\mu}, \Sigma) = \frac{1}{(2\pi)^{d/2} |\Sigma|^{1/2}} \exp\!\left(-\tfrac{1}{2} (\mathbf{x}-\boldsymbol{\mu})^\top \Sigma^{-1} (\mathbf{x}-\boldsymbol{\mu})\right)
```

Its key properties: affine transformations of Gaussians are Gaussian (Problem 3.8), marginals and conditionals of a joint Gaussian are Gaussian, and among all distributions with a given mean and variance it has the largest entropy (Chapter 5). The **reparameterization trick** writes a sample as x = μ + σε with ε \~ N(0, 1), which moves the randomness into ε so that gradients can flow through μ and σ. This is how variational autoencoders and diffusion models are trained.

### 3.5 The law of large numbers and the central limit theorem

Let X₁, …, Xₙ be independent draws with mean μ and finite variance σ², and let X̄ₙ be their average.

- **Law of large numbers:** X̄ₙ converges to μ as n grows. This is why a minibatch gradient estimates the full gradient, and why Monte Carlo estimates work.
- **Central limit theorem:** √n (X̄ₙ − μ) / σ converges in distribution to N(0, 1), whatever the original distribution.

The practical consequence is the **standard error**: the average of n samples has standard deviation σ/√n. To halve your uncertainty, you need four times as much data. For example, the mean of 100 Uniform(0, 1) draws has standard deviation √(1/12)/10 ≈ 0.029.

### 3.6 Estimation: MLE and MAP

An estimator θ̂ is any function of the data that is meant to approximate an unknown parameter θ. Its bias is E\[θ̂\] − θ, and its mean squared error splits into two parts:

```latex
\mathbb{E}\big[(\hat\theta - \theta)^2\big] = \underbrace{\big(\mathbb{E}[\hat\theta] - \theta\big)^2}_{\text{bias}^2} + \underbrace{\operatorname{Var}(\hat\theta)}_{\text{variance}}
```

*Derivation.* Add and subtract E\[θ̂\] inside the square. The cross term is 2(E\[θ̂\] − θ) E\[θ̂ − E\[θ̂\]\], and the second factor is zero. This is the bias–variance trade-off: regularization deliberately adds bias to cut variance.

**Maximum likelihood estimation (MLE).** Choose the parameters that make the observed data most probable. For independent data, the likelihood is a product, so we maximize its logarithm, which turns the product into a sum:

```latex
\hat\theta_{\text{MLE}} = \arg\max_\theta \sum_{i=1}^{n} \log p(x_i \mid \theta) = \arg\min_\theta \Big( -\sum_{i=1}^{n} \log p(x_i \mid \theta) \Big)
```

The second form is the negative log-likelihood (NLL). Minimizing cross-entropy loss on a classifier is exactly MLE for a categorical model, and minimizing squared error is MLE for a Gaussian noise model (Chapter 6).

**Worked example 3.2 (Bernoulli MLE).** Observe k successes in n trials. The log-likelihood is ℓ(p) = k log p + (n − k) log(1 − p). Setting ℓ′(p) = k/p − (n − k)/(1 − p) = 0 gives k(1 − p) = (n − k)p, so p̂ = k/n. The second derivative is negative, so this is a maximum. The MLE is just the observed frequency.

**Gaussian MLE.** For data x₁, …, xₙ from N(μ, σ²), the NLL is (n/2) log(2πσ²) + Σ(xᵢ − μ)²/(2σ²). Setting derivatives to zero gives μ̂ = x̄ and σ̂² = (1/n)Σ(xᵢ − x̄)². The variance estimate is slightly biased (Problem 3.5), which is why sample variance divides by n − 1.

**Maximum a posteriori (MAP) estimation.** Add a prior and maximize the posterior instead. The evidence P(D) does not depend on θ, so it drops out:

```latex
\hat\theta_{\text{MAP}} = \arg\max_\theta \Big( \sum_{i=1}^{n} \log p(x_i \mid \theta) + \log p(\theta) \Big)
```

The log-prior acts as a regularizer. A Gaussian prior on weights gives L2 regularization (Problem 3.6), and a Laplace prior gives L1.

**Worked example 3.3 (Beta–Bernoulli).** You flip a coin 10 times and see 7 heads. Use the prior Beta(2, 2), a gentle belief that the coin is roughly fair.

1. Posterior ∝ p⁷(1 − p)³ × p¹(1 − p)¹ = p⁸(1 − p)⁴, which is Beta(9, 5). The prior is conjugate: the posterior has the same form, with the counts added.
2. MLE: 7/10 = 0.70.
3. MAP (the mode of Beta(9, 5)): (9 − 1) / (9 + 5 − 2) = 8/12 ≈ 0.667.
4. Posterior mean: 9/14 ≈ 0.643.

The prior pulls the estimate toward 0.5, acting like 2 imaginary extra flips, one head and one tail. As n grows the data dominate and all three estimates converge. Laplace (add-one) smoothing in language models is the posterior mean under a uniform Dirichlet prior.

### 3.7 Confidence intervals and hypothesis tests

**Confidence interval for accuracy.** If a model gets a fraction p̂ correct on n independent test examples, the CLT gives an approximate 95 percent confidence interval:

```latex
\hat p \pm 1.96 \sqrt{\frac{\hat p (1 - \hat p)}{n}}
```

For 85 percent accuracy on 1,000 examples, the standard error is √(0.85 × 0.15 / 1000) ≈ 0.0113, so the interval is about \[0.828, 0.872\]. A 1-point difference between two models on a 1,000-example benchmark is usually noise. For small n or accuracies near 0 or 1, use the Wilson interval instead.

**Hypothesis testing.** State a null hypothesis H₀ (for example, the two models are equally accurate). The p-value is the probability, assuming H₀ is true, of a result at least as extreme as the one observed. Rejecting H₀ when p < α controls the false positive (Type I) rate at α. A p-value is not the probability that H₀ is true, and a small p-value says nothing about whether the effect is large enough to matter. Power is the probability of detecting a real effect, and it grows with n.

**Worked example 3.4 (paired comparison).** Models A and B are scored on the same 1,000 test examples. A gets 870 right and B gets 850. On 40 examples A is right and B is wrong; on 20, B is right and A is wrong; on the rest they agree.

1. *Wrong method:* treat the scores as independent samples. A two-proportion z-test gives z ≈ 1.29 and p ≈ 0.20. Not significant.
2. *Right method:* the examples are shared, so only the disagreements carry information. Under H₀, each of the 60 disagreements is equally likely to favor A or B. McNemar’s test with continuity correction gives χ² = (|40 − 20| − 1)² / 60 = 361/60 ≈ 6.02, with 1 degree of freedom, so p ≈ 0.014. The exact binomial version gives p ≈ 0.013.
3. Pairing removes the variance from examples that both models find easy or hard. The same data go from “no evidence” to “significant at the 5 percent level”.

The general lesson: when you compare models on the same benchmark, use a paired test, such as McNemar’s test, a paired t-test on per-example losses, or a paired bootstrap.

**The bootstrap.** When no formula exists for an estimator’s uncertainty, resample. Draw n examples with replacement from your test set, recompute the metric, repeat B times (1,000 to 10,000), and take the 2.5th and 97.5th percentiles of the results as a 95 percent interval. For a paired comparison, resample examples and recompute the difference between models each time. It works for F1, BLEU, AUC and other metrics that have no simple variance formula.

**Multiple comparisons.** Test 20 prompt variants against a baseline at α = 0.05 when none truly helps, and the chance of at least one false “win” is 1 − 0.95²⁰ ≈ 0.64. The Bonferroni correction tests each at α/m. The Benjamini–Hochberg procedure controls the false discovery rate and is less conservative. Reusing a test set to pick among many models is the same problem in disguise, which is why benchmarks lose their meaning as the field tunes on them.

### 3.8 Where this shows up in AI

- **Losses:** cross-entropy and squared error are negative log-likelihoods.
- **Regularization:** weight decay and dropout have Bayesian readings as priors and approximate posteriors.
- **Generative models:** VAEs, diffusion models and language models are all explicit probability models.
- **Evaluation:** confidence intervals, paired tests and the bootstrap separate real gains from noise.
- **Calibration:** a model’s predicted probabilities should match observed frequencies, which is testable.

### Chapter 3 practice problems

**3.1 (Level 1).** Roll two fair six-sided dice. What is the expected value of the larger of the two?

**3.2 (Level 1).** A content filter flags 95 percent of harmful posts and 3 percent of safe posts. 2 percent of posts are harmful. What fraction of flagged posts are actually harmful?

**3.3 (Level 1).** Derive the MLE for the rate λ of a Poisson distribution, and compute it for the counts 2, 0, 3, 1, 4.

**3.4 (Level 2).** Prove that Var(X + Y) = Var(X) + Var(Y) + 2Cov(X, Y). Use it to show that the mean of n independent variables with variance σ² has variance σ²/n.

**3.5 (Level 2).** Show that the MLE of a Gaussian variance satisfies E\[σ̂²\] = ((n − 1)/n)σ². Compute both the MLE and the unbiased estimate for the data 2, 4, 4, 4, 5, 5, 7, 9.

**3.6 (Level 2).** In linear regression, yᵢ = wᵀxᵢ + εᵢ with εᵢ \~ N(0, σ²). Put the prior w \~ N(0, τ²I) on the weights. Show that the MAP estimate is ridge regression, and find λ.

**3.7 (Level 2).** A model scores 85 percent on 1,000 test examples. Give an approximate 95 percent confidence interval. About how many examples would you need for a margin of ±1 percentage point?

**3.8 (Level 3).** Let x \~ N(μ, Σ) and y = Ax + b. Show that y has mean Aμ + b and covariance AΣAᵀ, and that it is Gaussian. Use this to explain how to sample from N(μ, Σ) given standard normal samples.

**3.9 (Level 3).** Prove that the Bonferroni correction controls the family-wise error rate: if each of m tests is run at level α/m, the probability of at least one false positive is at most α.

### Chapter 3 solutions

**3.1.** P(max ≤ k) = (k/6)², so P(max = k) = (k² − (k − 1)²)/36 = (2k − 1)/36. Then E = Σₖ k(2k − 1)/36 = (1 + 6 + 15 + 28 + 45 + 66)/36 = 161/36 ≈ 4.47.

**3.2.** P(flag) = 0.95 × 0.02 + 0.03 × 0.98 = 0.019 + 0.0294 = 0.0484. P(harmful | flag) = 0.019 / 0.0484 ≈ 0.39. Fewer than 4 in 10 flags are correct, despite a 95 percent detection rate and a 3 percent false positive rate.

**3.3.** The log-likelihood is ℓ(λ) = Σ(kᵢ log λ − λ − log kᵢ!). Setting ℓ′ = Σkᵢ/λ − n = 0 gives λ̂ = (1/n)Σkᵢ, the sample mean. For the data, λ̂ = 10/5 = 2.

**3.4.** Let X̃ = X − E X and Ỹ = Y − E Y. Then Var(X + Y) = E\[(X̃ + Ỹ)²\] = E\[X̃²\] + E\[Ỹ²\] + 2E\[X̃Ỹ\], which is the identity. For independent variables, the covariances are zero, so Var(ΣXᵢ) = nσ². Dividing the sum by n multiplies the variance by 1/n², giving σ²/n.

**3.5.** Write Σ(xᵢ − x̄)² = Σ(xᵢ − μ)² − n(x̄ − μ)². Taking expectations gives nσ² − n(σ²/n) = (n − 1)σ², using Problem 3.4 for Var(x̄). Dividing by n gives E\[σ̂²\] = ((n − 1)/n)σ², so dividing by n − 1 instead removes the bias. For the data, the mean is 40/8 = 5, the squared deviations sum to 9 + 1 + 1 + 1 + 0 + 0 + 4 + 16 = 32, so the MLE is 32/8 = 4 and the unbiased estimate is 32/7 ≈ 4.57.

**3.6.** The negative log-posterior, up to constants, is (1/(2σ²))Σ(yᵢ − wᵀxᵢ)² + (1/(2τ²))‖w‖². Multiplying by 2σ² does not change the minimizer and gives ‖y − Xw‖² + (σ²/τ²)‖w‖². This is ridge regression with λ = σ²/τ². A tighter prior (small τ) or noisier data (large σ) means stronger regularization.

**3.7.** The standard error is √(0.85 × 0.15/1000) ≈ 0.0113, so the interval is 0.85 ± 0.022, or about \[0.828, 0.872\]. For a margin of 0.01, solve 1.96√(0.1275/n) = 0.01, giving n = 1.96² × 0.1275 / 0.0001 ≈ 4,898, so a little under 4,900 examples.

**3.8.** By linearity, E\[y\] = AE\[x\] + b = Aμ + b. Then Cov(y) = E\[A(x − μ)(x − μ)ᵀAᵀ\] = AΣAᵀ. To see that y is Gaussian, use the characteristic function E\[exp(itᵀy)\] = exp(itᵀb) E\[exp(i(Aᵀt)ᵀx)\], which equals exp(itᵀ(Aμ + b) − ½ tᵀAΣAᵀt), the characteristic function of N(Aμ + b, AΣAᵀ). For sampling, factor Σ = LLᵀ (for example by Cholesky decomposition), draw ε \~ N(0, I) and set x = μ + Lε. Its covariance is LILᵀ = Σ. This is the multivariate reparameterization trick.

**3.9.** Let Eᵢ be the event that true null hypothesis i is falsely rejected, so P(Eᵢ) ≤ α/m. By the union bound, P(E₁ or … or Eₘ) ≤ ΣP(Eᵢ) ≤ m(α/m) = α. The bound needs no independence between tests, which is why Bonferroni is safe but often conservative.

### Chapter 3 reading list

- Joseph K. Blitzstein and Jessica Hwang, *Introduction to Probability*, 2nd ed., CRC Press, 2019. The best first course in probability, with many worked problems.
- Larry Wasserman, *All of Statistics: A Concise Course in Statistical Inference*, Springer, 2004. Statistics written for people heading into machine learning.
- Christopher M. Bishop, *Pattern Recognition and Machine Learning*, Springer, 2006, Chapters 1 and 2. Distributions, conjugate priors and the Bayesian view.
- Kevin P. Murphy, *Probabilistic Machine Learning: An Introduction*, MIT Press, 2022, Chapters 2 to 5.
- Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman & Hall, 1993.
- Thomas G. Dietterich, “Approximate statistical tests for comparing supervised classification learning algorithms,” *Neural Computation* 10(7), 1998. The standard reference for McNemar’s test and its alternatives in machine learning.

## Chapter 4: Optimization

Training is optimization: find parameters that make the loss small. Chapter 2 showed how to compute the gradient; this chapter covers what to do with it. You will learn why convex problems are easy, why learning rates have a hard ceiling set by curvature, how momentum and Adam work step by step, and how to handle constraints with Lagrange multipliers and the KKT conditions.

### 4.1 Intuition

Picture the loss as a landscape and the parameters as your position on it. Gradient descent walks downhill in small steps. Three things make this hard: valleys that are steep in one direction and nearly flat in another (ill-conditioning), noise from using a small batch instead of all the data (stochasticity), and landscapes with many valleys and saddles (non-convexity). Every popular optimizer is a fix for one or more of these.

### 4.2 Optimality conditions

For a smooth function f: ℝⁿ → ℝ, a point x\* is a local minimum if f(x\*) ≤ f(x) for all x near x\*, and a global minimum if this holds everywhere.

- **First-order necessary condition:** at an unconstrained local minimum, ∇f(x\*) = 0.
- **Second-order sufficient condition:** if ∇f(x\*) = 0 and the Hessian H(x\*) is positive definite, then x\* is a strict local minimum.

The second-order Taylor expansion from Chapter 2 explains both: near a stationary point, f(x\* + δ) ≈ f(x\*) + ½ δᵀHδ, which is larger than f(x\*) for every small δ exactly when H is positive definite.

### 4.3 Convexity

A set C is convex if the straight segment between any two of its points stays inside it. A function f is convex if its graph lies on or below every chord:

```latex
f(\theta \mathbf{x} + (1-\theta)\mathbf{y}) \le \theta f(\mathbf{x}) + (1-\theta) f(\mathbf{y}) \quad \text{for all } \mathbf{x}, \mathbf{y} \text{ and } \theta \in [0, 1]
```

For differentiable functions, two equivalent tests are easier to use:

```latex
f(\mathbf{y}) \ge f(\mathbf{x}) + \nabla f(\mathbf{x})^\top (\mathbf{y} - \mathbf{x}) \quad \text{(first order)}, \qquad H(\mathbf{x}) \succeq 0 \ \text{everywhere} \quad \text{(second order)}
```

The first-order test says that every tangent plane lies below the function. Its key consequence: if ∇f(x\*) = 0 then f(y) ≥ f(x\*) for every y, so **for a convex function, every local minimum is a global minimum.** That is why convex problems such as linear regression, logistic regression and support vector machines can be solved reliably, and why deep network training, which is non-convex, needs so many heuristics.

Two more definitions set the speed of convergence.

- **L-smooth:** the gradient changes at most at rate L, ‖∇f(x) − ∇f(y)‖ ≤ L‖x − y‖. For twice-differentiable f, this means every Hessian eigenvalue is at most L.
- **μ-strongly convex:** f curves upward at least as fast as (μ/2)‖x‖², so every Hessian eigenvalue is at least μ > 0.

The ratio κ = L/μ is the **condition number**. It measures how elongated the valleys are, and it controls how many steps gradient descent needs.

Useful rules for building convex functions: non-negative weighted sums of convex functions are convex; composing a convex function with an affine map, f(Ax + b), keeps convexity; and the pointwise maximum of convex functions is convex. These rules show at once that ReLU, hinge loss, ‖Ax − b‖², log-sum-exp and logistic loss are all convex.

### 4.4 Gradient descent

Gradient descent repeats one update with learning rate (step size) η:

```latex
\mathbf{x}_{k+1} = \mathbf{x}_k - \eta \nabla f(\mathbf{x}_k)
```

**Descent lemma.** If f is L-smooth and η = 1/L, every step decreases f by at least ‖∇f(xₖ)‖²/(2L) (Problem 4.6). The standard convergence results follow from it.

| Setting | Step size | Guarantee after k steps |
| --- | --- | --- |
| Convex, L-smooth | 1/L | f(xₖ) − f\* ≤ L‖x₀ − x\*‖² / (2k) |
| μ-strongly convex, L-smooth | 1/L | ‖xₖ − x\*‖² ≤ (1 − μ/L)ᵏ ‖x₀ − x\*‖² |
| Non-convex, L-smooth | 1/L | min over i ≤ k of ‖∇f(xᵢ)‖² ≤ 2L(f(x₀) − f\*) / (k + 1) |

In the non-convex case the guarantee is only about reaching a point with a small gradient, which could be a saddle. In practice, the noise in stochastic gradients helps escape saddles.

**The quadratic model.** Near a minimum every smooth loss looks like f(x) = ½ xᵀHx. Gradient descent then gives xₖ₊₁ = (I − ηH)xₖ. In the eigenbasis of H, each coordinate is multiplied by (1 − ηλᵢ) at every step. This one formula explains most learning-rate behavior.

- Each coordinate converges only if |1 − ηλᵢ| < 1, so **gradient descent is stable only if η < 2/λ\_max.** Above that, the loss diverges.
- Between 1/λ\_max and 2/λ\_max, the steepest direction overshoots and oscillates while still converging.
- The flattest direction shrinks by (1 − ηλ\_min) per step, so it sets the speed. The best fixed step, η = 2/(L + μ), gives a contraction of (κ − 1)/(κ + 1) per step (Problem 4.8).

**Worked example 4.1.** Minimize f(x, y) = ½(x² + 10y²) from (10, 1). The Hessian is diag(1, 10), so μ = 1, L = 10 and κ = 10.

1. Stability requires η < 2/10 = 0.2.
2. With η = 0.1 = 1/L: y is multiplied by 1 − 0.1 × 10 = 0 and vanishes in one step, but x is only multiplied by 0.9 per step. After 10 steps x has shrunk by 0.9¹⁰ ≈ 0.35.
3. With η = 2/11 ≈ 0.182: x is multiplied by 9/11 and y by −9/11, so both shrink at the same rate and y flips sign each step. After 10 steps both have shrunk by (9/11)¹⁰ ≈ 0.13.
4. With η = 0.21: y is multiplied by −1.1 and the iteration diverges.

The lesson for deep learning: the sharpest direction of the loss caps the learning rate, and the flattest directions set how long training takes. Preconditioning, normalization layers and adaptive optimizers all aim to reduce the effective condition number.

**Newton’s method** uses curvature directly: xₖ₊₁ = xₖ − H⁻¹∇f(xₖ). On a quadratic it reaches the minimum in one step, whatever κ is, and near a minimum it converges quadratically. Each step needs a linear solve with an n × n Hessian, which is impossible with billions of parameters, so deep learning uses cheap diagonal or block approximations of curvature instead.

### 4.5 Stochastic gradient descent

The training loss is an average over N examples, f(x) = (1/N)Σᵢ ℓᵢ(x). A minibatch B of size |B| gives the estimate g = (1/|B|)Σ\_{i∈B} ∇ℓᵢ(x). If the batch is sampled uniformly, E\[g\] = ∇f(x), so the estimate is unbiased, and its variance falls like 1/|B| (Problem 4.9).

The noise has two effects. It makes each step cheap, so SGD makes far more progress per unit of compute than full-batch descent on large datasets. It also means a constant learning rate cannot converge exactly; the iterates bounce around the minimum in a region whose size grows with η and the gradient variance. This is why learning rates are decayed during training. Linear warmup followed by cosine or linear decay is the standard schedule for large models.

### 4.6 Momentum

Momentum keeps a running velocity, so consistent gradient directions build speed while oscillating directions cancel out. The heavy-ball form, as written in PyTorch:

```latex
\mathbf{v}_{k+1} = \beta \mathbf{v}_k + \nabla f(\mathbf{x}_k), \qquad \mathbf{x}_{k+1} = \mathbf{x}_k - \eta \mathbf{v}_{k+1}
```

With β = 0.9, a constant gradient eventually produces a step 1/(1 − β) = 10 times larger than plain gradient descent would. On ill-conditioned quadratics with tuned η and β, momentum improves the dependence on condition number from κ to √κ. Nesterov momentum evaluates the gradient at the look-ahead point xₖ − ηβvₖ, which gives the optimal rate for smooth convex problems and is often slightly better in practice.

### 4.7 Adaptive methods and Adam

Adaptive methods give each parameter its own effective learning rate, scaled down where gradients have been large. AdaGrad divides by the root of the sum of all past squared gradients, which suits sparse features but makes the learning rate shrink forever. RMSProp replaces the sum with an exponential moving average. Adam combines RMSProp with momentum and corrects both averages for their initialization at zero:

```latex
\begin{aligned}
\mathbf{m}_t &= \beta_1 \mathbf{m}_{t-1} + (1-\beta_1)\, \mathbf{g}_t, & \mathbf{v}_t &= \beta_2 \mathbf{v}_{t-1} + (1-\beta_2)\, \mathbf{g}_t^2 \\
\hat{\mathbf{m}}_t &= \frac{\mathbf{m}_t}{1 - \beta_1^t}, & \hat{\mathbf{v}}_t &= \frac{\mathbf{v}_t}{1 - \beta_2^t} \\
\boldsymbol{\theta}_t &= \boldsymbol{\theta}_{t-1} - \eta \, \frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon}
\end{aligned}
```

Squares, roots and divisions are element-wise. The usual defaults are β₁ = 0.9, β₂ = 0.999 and ε = 10⁻⁸; large language model training often uses β₂ = 0.95 for stability.

**Why bias correction matters.** With m₀ = 0, the first moment after one step is m₁ = (1 − β₁)g₁ = 0.1g₁, ten times too small. More generally, if gradients had a constant mean, E\[mₜ\] = (1 − β₁ᵗ)E\[g\], so dividing by 1 − β₁ᵗ removes the bias exactly. The correction matters most early in training, when it is largest.

**Worked example 4.2.** One parameter θ₀ = 1.0, learning rate η = 0.1, default betas, gradients g₁ = 0.5 and g₂ = −0.1.

*Step 1.*

1. m₁ = 0.1 × 0.5 = 0.05 and v₁ = 0.001 × 0.25 = 0.00025.
2. m̂₁ = 0.05/0.1 = 0.5 and v̂₁ = 0.00025/0.001 = 0.25.
3. The step is 0.1 × 0.5/√0.25 = 0.1, so θ₁ = 0.9.

*Step 2.*

1. m₂ = 0.9 × 0.05 + 0.1 × (−0.1) = 0.035, and v₂ = 0.999 × 0.00025 + 0.001 × 0.01 = 0.00025975.
2. m̂₂ = 0.035/(1 − 0.81) ≈ 0.1842, and v̂₂ = 0.00025975/(1 − 0.998001) ≈ 0.1299.
3. The step is 0.1 × 0.1842/√0.1299 ≈ 0.0511, so θ₂ ≈ 0.8489.

Two things stand out. On the first step, Adam moves by exactly η in the direction of −sign(g), whatever the gradient’s size, so η directly bounds the step length. On the second step the gradient changed sign, yet the parameter kept moving the same way, because momentum still remembers the larger first gradient.

**AdamW.** Adding λ‖θ‖²/2 to the loss puts λθ into the gradient, which Adam then divides by √v̂, so parameters with large gradients get almost no regularization. AdamW decouples the decay and applies it directly: θₜ = θₜ₋₁ − η(m̂ₜ/(√v̂ₜ + ε) + λθₜ₋₁). This is the default optimizer for training transformers.

### 4.8 Constrained optimization

Many problems carry constraints: weights on a simplex, a budget, a norm bound, a trust region. The general form is to minimize f(x) subject to gᵢ(x) ≤ 0 and hⱼ(x) = 0.

**Lagrange multipliers (equality constraints).** At a constrained optimum, you cannot decrease f by moving along the constraint surface, so ∇f must be perpendicular to that surface, which means it is a combination of the constraint gradients. Equivalently, form the Lagrangian and set its gradient to zero:

```latex
\mathcal{L}(\mathbf{x}, \boldsymbol{\lambda}) = f(\mathbf{x}) + \sum_j \lambda_j h_j(\mathbf{x}), \qquad \nabla_{\mathbf{x}} \mathcal{L} = \mathbf{0}, \quad h_j(\mathbf{x}) = 0
```

**Worked example 4.3.** Minimize x² + y² subject to x + 2y = 5, that is, find the point on a line closest to the origin.

1. ℒ = x² + y² + λ(x + 2y − 5).
2. ∂ℒ/∂x = 2x + λ = 0 and ∂ℒ/∂y = 2y + 2λ = 0, so x = −λ/2 and y = −λ.
3. The constraint gives −λ/2 − 2λ = 5, so λ = −2, x = 1 and y = 2.
4. Check: 1 + 4 = 5, and the minimum value is 5. The answer (1, 2) is the projection of the origin onto the line, along the line’s normal (1, 2), as geometry predicts.

The multiplier has a meaning of its own: |λ| is the rate at which the optimal value changes as the constraint is relaxed. Here, if the right-hand side were 5 + δ, the minimum would be (5 + δ)²/5, whose derivative at δ = 0 is 2 = |λ|.

**KKT conditions (inequality constraints).** For inequality constraints gᵢ(x) ≤ 0, add multipliers μᵢ. At an optimum (under mild regularity conditions) all four Karush–Kuhn–Tucker conditions hold:

1. **Stationarity:** ∇f(x) + Σμᵢ∇gᵢ(x) + Σλⱼ∇hⱼ(x) = 0.
2. **Primal feasibility:** gᵢ(x) ≤ 0 and hⱼ(x) = 0.
3. **Dual feasibility:** μᵢ ≥ 0.
4. **Complementary slackness:** μᵢgᵢ(x) = 0, so a constraint that is not tight has a zero multiplier.

For convex problems, the KKT conditions are also sufficient. Complementary slackness is what makes support vector machines sparse: only the training points on the margin (the support vectors) have nonzero multipliers. Duality, the idea of optimizing over the multipliers instead, gives the SVM dual and its kernel trick; Boyd and Vandenberghe cover it fully.

In deep learning, constraints are usually handled more simply: by projection after each step (for example, clipping a norm), by reparameterization (a softmax keeps weights on the simplex, an exponential keeps them positive), or by adding a penalty to the loss.

### Chapter 4 practice problems

**4.1 (Level 1).** Which of these functions are convex on the stated domain: x², eˣ, log x (x > 0), |x|, x³, max(0, x)?

**4.2 (Level 1).** Run gradient descent on f(x) = 2x² from x₀ = 1 with η = 0.4 for three steps. For which learning rates does it converge?

**4.3 (Level 1).** Run heavy-ball momentum on f(x) = x² from x₀ = 1 with η = 0.1, β = 0.9 and v₀ = 0 for two steps, and compare with plain gradient descent.

**4.4 (Level 2).** Use the KKT conditions to minimize x² + y² subject to x + y ≥ 1.

**4.5 (Level 2).** Show that Adam’s first update is η × sign(g₁) when ε is negligible. What would the first update be without bias correction?

**4.6 (Level 2).** Prove the descent lemma: if f is L-smooth, then f(y) ≤ f(x) + ∇f(x)ᵀ(y − x) + (L/2)‖y − x‖², and with y = x − (1/L)∇f(x) this gives f(y) ≤ f(x) − ‖∇f(x)‖²/(2L).

**4.7 (Level 2).** Explain, with formulas, why L2 regularization and weight decay are the same for plain SGD but different for Adam.

**4.8 (Level 3).** For f(x) = ½ xᵀHx with eigenvalues between μ and L, show that gradient descent with fixed step η contracts the error by max(|1 − ημ|, |1 − ηL|) per step, that the best η is 2/(L + μ), and that the resulting rate is (κ − 1)/(κ + 1).

**4.9 (Level 3).** Let g be the average of B gradients sampled independently and uniformly from N per-example gradients with mean ∇f and per-example covariance Σ. Show that E\[g\] = ∇f and Cov(g) = Σ/B. Use this to explain the linear scaling heuristic of raising the learning rate in proportion to batch size.

### Chapter 4 solutions

**4.1.** Convex: x² (second derivative 2), eˣ (second derivative eˣ > 0), |x| and max(0, x) (each a maximum of linear functions). Not convex: log x is concave, since its second derivative −1/x² is negative; x³ has second derivative 6x, which is negative for x < 0.

**4.2.** f′(x) = 4x, so the update is x ← x − 1.6x = −0.6x. The iterates are 1, −0.6, 0.36, −0.216: converging, but oscillating. The curvature is λ = 4, so gradient descent converges exactly when 0 < η < 2/4 = 0.5. The fastest choice is η = 1/4, which reaches 0 in one step.

**4.3.** Step 1: v₁ = 0 + 2(1) = 2 and x₁ = 1 − 0.2 = 0.8. Step 2: v₂ = 0.9 × 2 + 2(0.8) = 3.4 and x₂ = 0.8 − 0.34 = 0.46. Plain gradient descent gives 0.8 and then 0.64. Momentum is already ahead after two steps because the velocity accumulates. (Keep going and it overshoots past zero on step 4 before settling, the typical underdamped behavior.)

**4.4.** Write the constraint as g(x, y) = 1 − x − y ≤ 0. Stationarity: 2x − μ = 0 and 2y − μ = 0, so x = y = μ/2. If μ = 0, then x = y = 0, which violates x + y ≥ 1. So μ > 0, complementary slackness forces x + y = 1, giving x = y = 0.5 and μ = 1 ≥ 0. All four conditions hold and the problem is convex, so (0.5, 0.5) is the global minimum, with value 0.5.

**4.5.** m₁ = (1 − β₁)g₁ and v₁ = (1 − β₂)g₁². After correction, m̂₁ = g₁ and v̂₁ = g₁², so the step is ηg₁/|g₁| = η sign(g₁). Without correction, the step would be η(1 − β₁)g₁ / (√(1 − β₂)|g₁|) = η × 0.1/√0.001 × sign(g₁) ≈ 3.16η sign(g₁). Early steps would be more than three times too large, which can destabilize training at the start.

**4.6.** By the fundamental theorem of calculus, f(y) − f(x) = ∫₀¹ ∇f(x + t(y − x))ᵀ(y − x) dt. Subtract ∇f(x)ᵀ(y − x) and use Cauchy–Schwarz with L-smoothness: the remainder is at most ∫₀¹ Lt‖y − x‖² dt = (L/2)‖y − x‖². Now set y − x = −∇f(x)/L: f(y) ≤ f(x) − ‖∇f(x)‖²/L + ‖∇f(x)‖²/(2L) = f(x) − ‖∇f(x)‖²/(2L).

**4.7.** With L2 regularization, the gradient is ∇f + λθ. For SGD the update is θ − η∇f − ηλθ = (1 − ηλ)θ − η∇f, which is exactly weight decay by the factor 1 − ηλ. For Adam, the λθ term enters m and v, and the update divides it by √v̂ element by element, so the decay a parameter receives depends on its gradient history: weights with large gradients are barely regularized. AdamW applies −ηλθ outside the adaptive scaling, restoring uniform decay. Loshchilov and Hutter showed this improves generalization and makes the best λ less dependent on η.

**4.8.** The error eₖ = xₖ − x\* satisfies eₖ₊₁ = (I − ηH)eₖ. The eigenvalues of I − ηH are 1 − ηλᵢ, and since it is symmetric, ‖eₖ₊₁‖ ≤ maxᵢ|1 − ηλᵢ| ‖eₖ‖. The function |1 − ηλ| is convex in λ, so its maximum over \[μ, L\] is at an endpoint: max(|1 − ημ|, |1 − ηL|). As η grows, the first term falls and the second eventually rises, so the maximum is smallest where they are equal: 1 − ημ = ηL − 1, giving η = 2/(L + μ). The rate is then 1 − 2μ/(L + μ) = (L − μ)/(L + μ) = (κ − 1)/(κ + 1). For κ = 10 this is 9/11, as in Worked example 4.1.

**4.9.** Each sampled gradient gᵢ has mean ∇f and covariance Σ. By linearity, E\[g\] = (1/B)ΣE\[gᵢ\] = ∇f. By independence, Cov(g) = (1/B²) × BΣ = Σ/B. An SGD step changes θ by −ηg, whose mean is −η∇f and whose covariance is η²Σ/B. Taking k small steps with batch B moves the mean by about −kη∇f with noise covariance kη²Σ/B. One step with batch kB and rate kη gives the same mean, −kη∇f, and covariance k²η²Σ/(kB) = kη²Σ/B, the same. That is the linear scaling rule of Goyal et al. (2017). It holds only while the gradient changes little over the k steps, so it breaks down at very large batch sizes and needs a warmup.

### Chapter 4 reading list

- Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, Cambridge University Press, 2004. The standard text, free from the authors’ site.
- Jorge Nocedal and Stephen J. Wright, *Numerical Optimization*, 2nd ed., Springer, 2006. Line searches, Newton and quasi-Newton methods, and constrained optimization.
- Yurii Nesterov, *Lectures on Convex Optimization*, 2nd ed., Springer, 2018. Convergence rates and accelerated methods.
- Léon Bottou, Frank E. Curtis and Jorge Nocedal, “Optimization methods for large-scale machine learning,” *SIAM Review* 60(2), 2018. The theory of SGD as it is actually used.
- Diederik P. Kingma and Jimmy Ba, “Adam: A method for stochastic optimization,” *ICLR*, 2015.
- Ilya Loshchilov and Frank Hutter, “Decoupled weight decay regularization,” *ICLR*, 2019. The AdamW paper.
- Priya Goyal and colleagues, “Accurate, large minibatch SGD: Training ImageNet in 1 hour,” arXiv:1706.02677, 2017. The linear scaling rule and warmup.

## Chapter 5: Information theory

Information theory gives AI its most common loss function and its most common way of comparing distributions. Cross-entropy trains nearly every classifier and language model, KL divergence appears in variational autoencoders, reinforcement learning from human feedback and knowledge distillation, and mutual information underpins contrastive representation learning. This chapter builds all three from one idea: surprise.

### 5.1 Intuition

An event that was certain tells you nothing when it happens; a rare event tells you a lot. Information theory turns this into a number. Entropy is the average surprise of a distribution, which equals the shortest average code length needed to describe its outcomes. Cross-entropy is the average code length if you use a code designed for the wrong distribution, and KL divergence is the extra cost of that mistake. Training a model by minimizing cross-entropy means teaching it to be as little surprised by real data as possible.

### 5.2 Information and entropy

The information content (surprisal) of an outcome with probability p is −log p. It is 0 for a certain event and grows as p shrinks, and the information of two independent events adds up, which is why the logarithm is the right choice. With log₂ the unit is bits; with the natural log it is nats (1 nat ≈ 1.443 bits).

The **entropy** of a discrete distribution is its expected surprisal:

```latex
H(X) = -\sum_x p(x) \log p(x) = \mathbb{E}_{x \sim p}\big[-\log p(x)\big]
```

Properties to remember: H ≥ 0; H = 0 only for a certain outcome; and for K outcomes H ≤ log K, with equality only for the uniform distribution (Problem 5.4). Shannon’s source coding theorem gives entropy its operational meaning: no lossless code can use fewer than H bits per symbol on average, and codes can get arbitrarily close.

**Worked example 5.1.**

1. A fair coin: H = −(0.5 log₂ 0.5 + 0.5 log₂ 0.5) = 1 bit.
2. A fair six-sided die: H = log₂ 6 ≈ 2.585 bits.
3. A coin with P(heads) = 0.9: H = −(0.9 log₂ 0.9 + 0.1 log₂ 0.1) ≈ 0.469 bits. It is predictable, so on average it carries less than half a bit per flip.

For continuous variables, the differential entropy is h(X) = −∫ p(x) log p(x) dx. Unlike discrete entropy it can be negative, but differences and KL divergences behave well. For a Gaussian, h = ½ log(2πeσ²): entropy grows with the log of the spread.

### 5.3 Joint entropy, conditional entropy and mutual information

For two variables, the joint entropy H(X, Y) is the entropy of the pair, and the conditional entropy H(Y | X) = −Σ p(x, y) log p(y | x) is the average uncertainty left in Y once X is known. They obey the chain rule H(X, Y) = H(X) + H(Y | X).

**Mutual information** is how much knowing one variable reduces uncertainty about the other:

```latex
I(X; Y) = H(X) - H(X \mid Y) = H(X) + H(Y) - H(X, Y) = \sum_{x, y} p(x, y) \log \frac{p(x, y)}{p(x)\, p(y)}
```

It is symmetric, always ≥ 0, and zero exactly when X and Y are independent (Problem 5.7). Unlike correlation, it detects any kind of dependence, not only linear dependence.

**Worked example 5.2.** The joint distribution of X and Y (rows are X = 0, 1; columns are Y = 0, 1) is \[\[0.3, 0.2\], \[0.1, 0.4\]\].

1. Marginals: p(X) = (0.5, 0.5) and p(Y) = (0.4, 0.6).
2. H(X) = 1 bit and H(Y) = −(0.4 log₂ 0.4 + 0.6 log₂ 0.6) ≈ 0.971 bits.
3. H(X, Y) = −(0.3 log₂ 0.3 + 0.2 log₂ 0.2 + 0.1 log₂ 0.1 + 0.4 log₂ 0.4) ≈ 1.846 bits.
4. I(X; Y) = 1 + 0.971 − 1.846 ≈ 0.125 bits. Knowing X removes about 0.125 of Y’s 0.971 bits of uncertainty.

**Data processing inequality.** If X → Y → Z form a Markov chain (Z depends on X only through Y), then I(X; Z) ≤ I(X; Y). No processing of Y, however clever, can create information about X that Y did not contain. Each layer of a network can only keep or lose information about its input.

### 5.4 Cross-entropy and KL divergence

For a true distribution p and a model q over the same outcomes:

```latex
H(p, q) = -\sum_x p(x) \log q(x), \qquad D_{\mathrm{KL}}(p \,\|\, q) = \sum_x p(x) \log \frac{p(x)}{q(x)}, \qquad H(p, q) = H(p) + D_{\mathrm{KL}}(p \,\|\, q)
```

The identity on the right is the key: cross-entropy equals the irreducible entropy of the data plus the KL penalty for using q instead of p. Since H(p) does not depend on the model, minimizing cross-entropy and minimizing KL divergence from the data are the same thing.

**Gibbs’ inequality: KL divergence is never negative.** The function −log is convex, so Jensen’s inequality, E\[φ(Z)\] ≥ φ(E\[Z\]) for convex φ, gives:

```latex
D_{\mathrm{KL}}(p \,\|\, q) = \mathbb{E}_{p}\left[ -\log \frac{q(x)}{p(x)} \right] \ge -\log \mathbb{E}_{p}\left[ \frac{q(x)}{p(x)} \right] = -\log \sum_x q(x) = -\log 1 = 0
```

Equality holds only when q = p. So KL behaves like a distance, but it is not one: it is not symmetric and does not satisfy the triangle inequality.

**Worked example 5.3.** Let P = (0.5, 0.5) and Q = (0.9, 0.1), in nats.

1. D\_KL(P ‖ Q) = 0.5 log(0.5/0.9) + 0.5 log(0.5/0.1) = 0.5(−0.588) + 0.5(1.609) ≈ 0.511.
2. D\_KL(Q ‖ P) = 0.9 log(0.9/0.5) + 0.1 log(0.1/0.5) = 0.9(0.588) + 0.1(−1.609) ≈ 0.368.
3. Check the identity: H(P, Q) = −(0.5 log 0.9 + 0.5 log 0.1) ≈ 1.204, and H(P) + D\_KL(P ‖ Q) = 0.693 + 0.511 = 1.204.

**Forward versus reverse KL.** The asymmetry matters when choosing an objective. Forward KL, D\_KL(p ‖ q), averages over p, so it punishes q heavily wherever p > 0 but q ≈ 0. A model trained this way spreads out to cover every mode of the data (mode-covering); maximum likelihood is forward KL. Reverse KL, D\_KL(q ‖ p), averages over q, so it punishes q for putting mass where p has little. A model trained this way locks onto one mode (mode-seeking); variational inference and the KL penalty in RLHF are reverse KL, which is one reason fine-tuned models become less diverse.

### 5.5 Cross-entropy as a training loss

Given training data drawn from p\_data, the average negative log-likelihood of a model qθ is the cross-entropy between the empirical data distribution and the model:

```latex
-\frac{1}{N} \sum_{i=1}^{N} \log q_\theta(y_i \mid \mathbf{x}_i) \approx H(p_{\text{data}}, q_\theta) = H(p_{\text{data}}) + D_{\mathrm{KL}}(p_{\text{data}} \,\|\, q_\theta)
```

So three views of training coincide: maximum likelihood, minimizing cross-entropy, and minimizing forward KL from the data. The loss can never go below H(p\_data), the inherent unpredictability of the data. A language model’s loss plateauing well above zero does not mean it is failing; text is genuinely uncertain.

**Perplexity.** Language models report perplexity, the exponential of the per-token cross-entropy in nats (or 2 to the power of the cross-entropy in bits):

```latex
\mathrm{PPL} = \exp\Big( -\frac{1}{T} \sum_{t=1}^{T} \log q_\theta(w_t \mid w_{<t}) \Big)
```

A perplexity of k means the model is, on average, as uncertain as if it were choosing uniformly among k tokens. Perplexities are comparable only between models that use the same tokenizer, because a different tokenizer changes how many tokens the same text becomes. Bits per byte or bits per character avoids that problem.

### 5.6 KL between Gaussians and the evidence lower bound

For univariate Gaussians, the KL divergence has a closed form (Problem 5.5):

```latex
D_{\mathrm{KL}}\big(\mathcal{N}(\mu_1, \sigma_1^2) \,\|\, \mathcal{N}(\mu_2, \sigma_2^2)\big) = \log \frac{\sigma_2}{\sigma_1} + \frac{\sigma_1^2 + (\mu_1 - \mu_2)^2}{2 \sigma_2^2} - \frac{1}{2}
```

The case used in every variational autoencoder (VAE) is a diagonal Gaussian q = N(μ, diag(σ²)) against the standard normal prior N(0, I):

```latex
D_{\mathrm{KL}}\big(q \,\|\, \mathcal{N}(\mathbf{0}, I)\big) = \frac{1}{2} \sum_{j=1}^{d} \left( \sigma_j^2 + \mu_j^2 - 1 - \log \sigma_j^2 \right)
```

**The evidence lower bound (ELBO).** A latent-variable model generates x from a hidden z, so p(x) = ∫ p(x | z) p(z) dz, which is usually intractable. Introduce any approximate posterior q(z | x). Then (Problem 5.8):

```latex
\log p(\mathbf{x}) = \underbrace{\mathbb{E}_{q(\mathbf{z} \mid \mathbf{x})}\big[\log p(\mathbf{x} \mid \mathbf{z})\big] - D_{\mathrm{KL}}\big(q(\mathbf{z} \mid \mathbf{x}) \,\|\, p(\mathbf{z})\big)}_{\text{ELBO}} + D_{\mathrm{KL}}\big(q(\mathbf{z} \mid \mathbf{x}) \,\|\, p(\mathbf{z} \mid \mathbf{x})\big)
```

The last term is ≥ 0, so the ELBO is a lower bound on the log-likelihood. Maximizing it both fits the data (the reconstruction term) and keeps the approximate posterior close to the prior (the KL term). The VAE maximizes the ELBO with gradient descent, using the reparameterization trick from Chapter 3 to differentiate through the sampling of z. Diffusion models (Chapter 6) are trained with an ELBO too.

### 5.7 Maximum entropy and mutual information in practice

**Maximum entropy principle.** Among all distributions consistent with what you know, choose the one with the largest entropy, because it assumes nothing more. With no constraints on K outcomes, this gives the uniform distribution. With a known mean and variance on the real line, it gives the Gaussian. With constraints on the expected values of features, it gives p(i) ∝ exp(λᵀf(i)), the softmax and exponential family form (Problem 5.9). This is a principled reason why softmax outputs and Gaussian noise assumptions appear everywhere.

**Mutual information in representation learning.** Contrastive methods such as CPC and CLIP train an encoder to tell a matching pair apart from N − 1 mismatched ones, with a softmax cross-entropy called the InfoNCE loss. Oord, Li and Vinyals showed that I(X; Y) ≥ log N − L\_InfoNCE, so minimizing the loss maximizes a lower bound on the mutual information between the paired views. The bound can never exceed log N, which is one reason contrastive learning benefits from large batches.

### Chapter 5 practice problems

**5.1 (Level 1).** Compute, in bits, the entropy of a fair six-sided die and of a coin with P(heads) = 0.9. Which has more uncertainty per outcome, and by how much?

**5.2 (Level 1).** For P = (0.5, 0.5) and Q = (0.9, 0.1), compute D\_KL(P ‖ Q) and D\_KL(Q ‖ P) in nats, and verify that H(P, Q) = H(P) + D\_KL(P ‖ Q).

**5.3 (Level 1).** A language model assigns probabilities 0.5, 0.25, 0.125 and 0.5 to the four tokens of a sentence. Compute its cross-entropy in bits per token and its perplexity.

**5.4 (Level 2).** Use a Lagrange multiplier to show that the maximum-entropy distribution on K outcomes is uniform, with entropy log K.

**5.5 (Level 2).** Derive the KL divergence between N(μ₁, σ₁²) and N(μ₂, σ₂²). Evaluate it for N(1, 4) against N(0, 1).

**5.6 (Level 2).** A VAE encoder outputs μ = (0.5, −1) and σ² = (1, 0.25) for one input. Compute the KL term against N(0, I).

**5.7 (Level 2).** Show that I(X; Y) = D\_KL(p(x, y) ‖ p(x)p(y)). Conclude that I(X; Y) ≥ 0 with equality exactly when X and Y are independent, and that conditioning cannot increase entropy on average: H(X | Y) ≤ H(X).

**5.8 (Level 3).** Derive the ELBO decomposition of log p(x) given in Section 5.6.

**5.9 (Level 3).** Find the distribution p on outcomes 1, …, K that maximizes entropy subject to Σpᵢ = 1 and Σpᵢfᵢ = c for given feature values fᵢ. Show it has the softmax form, and identify what plays the role of the logits.

### Chapter 5 solutions

**5.1.** The die has H = log₂ 6 ≈ 2.585 bits. The biased coin has H = −0.9 log₂ 0.9 − 0.1 log₂ 0.1 ≈ 0.137 + 0.332 = 0.469 bits. The die carries about 2.1 more bits of uncertainty per outcome, roughly 5.5 times as much.

**5.2.** As in Worked example 5.3: D\_KL(P ‖ Q) ≈ 0.511 nats and D\_KL(Q ‖ P) ≈ 0.368 nats, which differ. H(P) = log 2 ≈ 0.693 and H(P, Q) = −0.5(log 0.9 + log 0.1) ≈ 0.5(0.105 + 2.303) = 1.204 = 0.693 + 0.511.

**5.3.** The surprisals in bits are 1, 2, 3 and 1, so the cross-entropy is 7/4 = 1.75 bits per token. The perplexity is 2¹·⁷⁵ ≈ 3.36. The model is about as uncertain as a uniform choice among 3.36 tokens.

**5.4.** Maximize −Σpᵢ log pᵢ subject to Σpᵢ = 1. The Lagrangian is −Σpᵢ log pᵢ + λ(Σpᵢ − 1). Setting ∂/∂pᵢ = −log pᵢ − 1 + λ = 0 gives pᵢ = e^(λ−1), the same for every i, so pᵢ = 1/K. Entropy is concave, so this stationary point is the maximum, and H = −Σ(1/K) log(1/K) = log K.

**5.5.** D\_KL = E\_p\[log p(x) − log q(x)\]. With p = N(μ₁, σ₁²) and q = N(μ₂, σ₂²):

```latex
\log p(x) - \log q(x) = \log \frac{\sigma_2}{\sigma_1} - \frac{(x - \mu_1)^2}{2\sigma_1^2} + \frac{(x - \mu_2)^2}{2\sigma_2^2}
```

Under p, E\[(x − μ₁)²\] = σ₁² and E\[(x − μ₂)²\] = σ₁² + (μ₁ − μ₂)². Substituting gives log(σ₂/σ₁) − 1/2 + (σ₁² + (μ₁ − μ₂)²)/(2σ₂²), the formula in Section 5.6. For N(1, 4) against N(0, 1): log(1/2) + (4 + 1)/2 − 1/2 = −0.693 + 2 = 1.307 nats.

**5.6.** Dimension 1: 1 + 0.25 − 1 − log 1 = 0.25. Dimension 2: 0.25 + 1 − 1 − log 0.25 = 0.25 + 1.386 = 1.636. The KL term is ½(0.25 + 1.636) ≈ 0.943 nats. Most of it comes from the second dimension, whose variance of 0.25 is much narrower than the prior’s.

**5.7.** I(X; Y) = H(X) + H(Y) − H(X, Y) = Σ p(x, y)\[−log p(x) − log p(y) + log p(x, y)\] = Σ p(x, y) log(p(x, y)/(p(x)p(y))), which is the stated KL divergence. Gibbs’ inequality makes it ≥ 0, with equality exactly when p(x, y) = p(x)p(y), that is, independence. Since I(X; Y) = H(X) − H(X | Y) ≥ 0, we get H(X | Y) ≤ H(X). A specific observation can increase uncertainty, but on average information never hurts.

**5.8.** By Bayes’ rule, p(z | x) = p(x | z)p(z)/p(x), so log p(x) = log p(x | z) + log p(z) − log p(z | x) for every z. Add and subtract log q(z | x), then take the expectation under q(z | x); the left side does not depend on z:

```latex
\log p(\mathbf{x}) = \mathbb{E}_q\big[\log p(\mathbf{x} \mid \mathbf{z})\big] + \mathbb{E}_q\left[\log \frac{p(\mathbf{z})}{q(\mathbf{z} \mid \mathbf{x})}\right] + \mathbb{E}_q\left[\log \frac{q(\mathbf{z} \mid \mathbf{x})}{p(\mathbf{z} \mid \mathbf{x})}\right]
```

The middle term is −D\_KL(q(z | x) ‖ p(z)) and the last term is D\_KL(q(z | x) ‖ p(z | x)), giving the decomposition. Since the last KL is ≥ 0, log p(x) ≥ ELBO, with equality when q equals the true posterior.

**5.9.** The Lagrangian is −Σpᵢ log pᵢ + α(Σpᵢ − 1) + β(Σpᵢfᵢ − c). Setting the derivative in pᵢ to zero gives −log pᵢ − 1 + α + βfᵢ = 0, so pᵢ ∝ exp(βfᵢ). Normalizing gives pᵢ = exp(βfᵢ)/Σⱼ exp(βfⱼ), which is a softmax with logits βfᵢ. The multiplier β is chosen so that the mean constraint holds; in physics it is the inverse temperature, which is exactly the temperature parameter used when sampling from language models. With several constraints the logits become λᵀf(i), a linear function of features, which is the multinomial logistic regression model.

### Chapter 5 reading list

- Thomas M. Cover and Joy A. Thomas, *Elements of Information Theory*, 2nd ed., Wiley, 2006. The standard graduate text.
- David J. C. MacKay, *Information Theory, Inference, and Learning Algorithms*, Cambridge University Press, 2003. Connects information theory directly to machine learning; free online from the author.
- Claude E. Shannon, “A mathematical theory of communication,” *Bell System Technical Journal* 27, 1948. The founding paper, still readable.
- Diederik P. Kingma and Max Welling, “Auto-encoding variational Bayes,” *ICLR*, 2014. The VAE, the ELBO and the reparameterization trick.
- Aaron van den Oord, Yazhe Li and Oriol Vinyals, “Representation learning with contrastive predictive coding,” arXiv:1807.03748, 2018. The InfoNCE bound.
- E. T. Jaynes, “Information theory and statistical mechanics,” *Physical Review* 106(4), 1957. The maximum entropy principle.

## Chapter 6: The mathematics behind key models

This chapter puts the previous five to work. Each model below is derived from first principles using only tools you have already practiced: linear regression from projection and Gaussian likelihood, logistic regression from cross-entropy and convexity, neural networks from the chain rule and variance arguments, attention from dot products and softmax, and diffusion models from Gaussian algebra and the ELBO.

### 6.1 Intuition

Every model here is the same recipe with different ingredients. Choose a family of functions with parameters. Choose a probability model for the outputs, which fixes the loss as a negative log-likelihood. Minimize that loss with gradients. What changes from model to model is the function family: a line, a line followed by a sigmoid, a stack of layers, a weighted average whose weights are computed from the data, or a network that learns to remove noise.

### 6.2 Linear regression

**Model.** Predict ŷ = wᵀx, folding the intercept into w by giving every x a constant feature 1. For n examples stacked in an n × d matrix X, the predictions are Xw.

**Least squares is Gaussian maximum likelihood.** Assume yᵢ = wᵀxᵢ + εᵢ with independent noise εᵢ \~ N(0, σ²). The negative log-likelihood is:

```latex
-\log p(\mathbf{y} \mid X, \mathbf{w}) = \frac{n}{2} \log(2\pi\sigma^2) + \frac{1}{2\sigma^2} \|\mathbf{y} - X\mathbf{w}\|^2
```

Only the second term depends on w, so maximizing the likelihood is the same as minimizing the sum of squared errors. Squared error is not an arbitrary choice; it is what a Gaussian noise assumption implies, and it is sensitive to outliers for the same reason the Gaussian has thin tails.

**Normal equations.** From Chapter 2, the gradient of ‖Xw − y‖² is 2Xᵀ(Xw − y). Setting it to zero:

```latex
X^\top X \mathbf{w}^* = X^\top \mathbf{y} \quad \Longrightarrow \quad \mathbf{w}^* = (X^\top X)^{-1} X^\top \mathbf{y}
```

Geometrically (Problem 1.8), Xw\* is the projection of y onto the column space of X. In practice, solve with a QR decomposition or the SVD rather than inverting XᵀX. Ridge regression adds λ‖w‖² and gives w\* = (XᵀX + λI)⁻¹Xᵀy (Problem 2.6), the MAP estimate under a Gaussian prior (Problem 3.6).

**Worked example 6.1.** Fit y = w₀ + w₁x to the points (0, 1), (1, 2), (2, 2), (3, 4).

1. With a column of ones, XᵀX = \[\[4, 6\], \[6, 14\]\] (4 points; Σx = 6; Σx² = 14) and Xᵀy = (9, 18) (Σy = 9; Σxy = 0 + 2 + 4 + 12 = 18).
2. det(XᵀX) = 56 − 36 = 20. So w₀ = (14 × 9 − 6 × 18)/20 = 18/20 = 0.9 and w₁ = (4 × 18 − 6 × 9)/20 = 18/20 = 0.9.
3. The fitted line is ŷ = 0.9 + 0.9x. The residuals are 0.1, 0.2, −0.7 and 0.4. They sum to zero (Problem 6.3), and the sum of squared errors is 0.70.

### 6.3 Logistic regression

**Model.** For binary labels y in {0, 1}, predict p = P(y = 1 | x) = σ(wᵀx). The logit wᵀx is the log-odds, log(p/(1 − p)), so each weight is the change in log-odds per unit of its feature.

**Loss.** Under a Bernoulli model, the negative log-likelihood per example is the binary cross-entropy:

```latex
\ell(\mathbf{w}) = -\big[ y \log p + (1 - y) \log (1 - p) \big], \qquad p = \sigma(\mathbf{w}^\top \mathbf{x})
```

**Gradient.** Using σ′ = σ(1 − σ) from Problem 2.4, ∂ℓ/∂p = −y/p + (1 − y)/(1 − p), and ∂p/∂w = p(1 − p)x. Multiplying, the p(1 − p) factors cancel:

```latex
\nabla_{\mathbf{w}} \ell = (p - y)\, \mathbf{x}, \qquad \nabla_{\mathbf{w}} \frac{1}{n}\sum_i \ell_i = \frac{1}{n} X^\top (\mathbf{p} - \mathbf{y})
```

This is the same prediction-minus-target form as softmax cross-entropy in Chapter 2, and it is no coincidence: logistic regression is softmax regression with two classes. The Hessian is (1/n)XᵀSX with S = diag(pᵢ(1 − pᵢ)), which is positive semidefinite, so the loss is convex (Problem 6.4). On linearly separable data there is no finite minimizer: the weights grow forever to push p toward 0 and 1. L2 regularization fixes this.

**Worked example 6.2.** One example with x = (1, 2), label y = 1 and current weights w = (0.5, 0.5).

1. Logit z = 0.5 + 1.0 = 1.5, so p = σ(1.5) ≈ 0.818.
2. Loss = −log 0.818 ≈ 0.201.
3. Gradient = (p − y)x = −0.182 × (1, 2) ≈ (−0.182, −0.365).
4. A gradient step with η = 1 gives w ≈ (0.682, 0.865), raising the logit to about 2.41 and p to about 0.918.

### 6.4 Neural networks

A multilayer perceptron alternates affine maps and element-wise nonlinearities: h⁽ˡ⁾ = φ(W⁽ˡ⁾h⁽ˡ⁻¹⁾ + b⁽ˡ⁾). Without the nonlinearity, any stack of layers collapses into a single linear map, because a product of matrices is a matrix. The universal approximation theorem (Cybenko 1989; Hornik 1991) says that one hidden layer with enough units can approximate any continuous function on a compact set to any accuracy. It says nothing about how many units are needed or whether gradient descent will find the weights; depth makes many functions far more efficient to represent.

The gradients come from the four backpropagation equations in Chapter 2. Two further pieces of mathematics make deep networks trainable.

**Initialization by variance analysis.** Consider one layer z = Wh with n inputs, weights drawn independently with mean 0 and variance v, independent of the inputs. Each zᵢ is a sum of n independent terms, so:

```latex
\operatorname{Var}(z_i) = n \, v \, \mathbb{E}[h_j^2]
```

If the scale of z changes by a constant factor at each layer, it explodes or vanishes exponentially with depth. For tanh-like activations near zero, E\[hⱼ²\] ≈ Var(z) from the layer below, so keeping the variance constant needs v = 1/n. Glorot and Bengio balanced the forward and backward passes with v = 2/(n\_in + n\_out). For ReLU, half of a symmetric input is zeroed, so E\[h²\] = Var(z)/2, and keeping the variance constant needs v = 2/n\_in. That is He initialization (Problem 6.7). The same argument applied to the backward pass gives the same factor, with n\_out in place of n\_in.

**Residual connections and normalization.** A residual block computes h⁽ˡ⁺¹⁾ = h⁽ˡ⁾ + F(h⁽ˡ⁾). Its Jacobian is I + ∂F/∂h, so the gradient always has a direct identity path back through the network (Problem 6.9). Layer normalization rescales each vector to zero mean and unit variance across its features, then applies a learned scale γ and shift β: LN(h) = γ ⊙ (h − μ)/√(σ² + ε) + β. This keeps activations in a stable range regardless of depth. Together, these two ideas are what allow transformers to be trained with hundreds of layers.

### 6.5 Attention

Attention lets each position in a sequence build its output as a weighted average of information from every other position, with the weights computed from the data itself. For n queries, m keys and values, and key dimension d\_k, with queries Q (n × d\_k), keys K (m × d\_k) and values V (m × d\_v):

```latex
\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\!\left( \frac{Q K^\top}{\sqrt{d_k}} \right) V
```

The softmax is taken along each row. Reading it piece by piece: row i of QKᵀ holds the dot products of query i with every key, which measure similarity (Chapter 1). The softmax turns each row into weights that are positive and sum to 1. Multiplying by V takes the weighted average of the value vectors. In self-attention, Q, K and V are all linear projections of the same input sequence, Q = XW\_Q, K = XW\_K and V = XW\_V.

**Why divide by √d\_k.** Suppose the components of a query q and a key k are independent with mean 0 and variance 1. Then qᵀk = Σᵢ qᵢkᵢ is a sum of d\_k independent terms, each with mean 0 and variance E\[qᵢ²\]E\[kᵢ²\] = 1, so Var(qᵀk) = d\_k (Problem 6.6). With d\_k = 128, typical scores would have standard deviation about 11. A softmax over values that spread out is nearly one-hot, and its gradient, diag(p) − ppᵀ from Problem 2.3, is then nearly zero, so learning stalls. Dividing by √d\_k restores unit variance.

**Worked example 6.3.** Two queries attend over three keys, with d\_k = 2.

Q has rows (1, 0) and (0, 1). K has rows (1, 0), (1, 1) and (0, 1). V has rows (1, 0), (0, 2) and (3, 1).

1. Scores for query 1: (1, 1, 0)/√2 ≈ (0.707, 0.707, 0).
2. Softmax: e^0.707 ≈ 2.028, so the weights are (2.028, 2.028, 1)/5.056 ≈ (0.401, 0.401, 0.198).
3. Output 1 = 0.401(1, 0) + 0.401(0, 2) + 0.198(3, 1) ≈ (0.994, 1.000).
4. Query 2 has scores (0, 0.707, 0.707), so its weights are (0.198, 0.401, 0.401) and its output is ≈ (1.401, 1.203).

Each query pulls mostly from the keys that point in its own direction.

**Masking.** A decoder must not see future tokens. Adding −∞ to the scores of masked positions before the softmax makes their weights exactly zero, because e^(−∞) = 0, and the softmax’s invariance to adding a constant keeps the other weights correctly normalized (Problem 6.2).

**Multi-head attention.** Run h attention operations in parallel with separate projections of dimension d\_model/h, concatenate the outputs and project back with W\_O. Different heads can attend to different relationships at the same total cost.

**Cost.** Computing QKᵀ for a sequence of length n takes about n²d\_k operations and the score matrix has n² entries, so attention is quadratic in sequence length. That single fact drives most research on long-context models. Attention by itself is also blind to order (permuting the inputs permutes the outputs), so position information must be added, with sinusoidal or learned position embeddings or with rotary embeddings that rotate queries and keys by position-dependent angles.

### 6.6 Diffusion models

A diffusion model learns to generate data by learning to undo a gradual noising process. The mathematics is mostly the Gaussian algebra of Chapter 3.

**Forward process.** Starting from a data point x₀, add a little Gaussian noise at each of T steps, using a schedule β₁, …, β\_T of small variances:

```latex
q(\mathbf{x}_t \mid \mathbf{x}_{t-1}) = \mathcal{N}\big(\sqrt{1 - \beta_t}\, \mathbf{x}_{t-1}, \ \beta_t I\big)
```

The factor √(1 − β\_t) shrinks the signal so that the total variance stays bounded. Define α\_t = 1 − β\_t and ᾱ\_t = α₁α₂⋯α\_t. Because sums of independent Gaussians are Gaussian, the marginal at any step has a closed form (Problem 6.8):

```latex
q(\mathbf{x}_t \mid \mathbf{x}_0) = \mathcal{N}\big(\sqrt{\bar\alpha_t}\, \mathbf{x}_0, \ (1 - \bar\alpha_t) I\big), \qquad \text{so} \quad \mathbf{x}_t = \sqrt{\bar\alpha_t}\, \mathbf{x}_0 + \sqrt{1 - \bar\alpha_t}\, \boldsymbol{\epsilon}, \ \ \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0}, I)
```

This lets training jump straight to any noise level without simulating the steps in between. As ᾱ\_T approaches 0, x\_T becomes indistinguishable from pure noise N(0, I).

**Worked example 6.4.** Take β₁ = 0.1 and β₂ = 0.2, a data value x₀ = 2 and a noise draw ε = 0.5.

1. ᾱ₁ = 0.9 and ᾱ₂ = 0.9 × 0.8 = 0.72.
2. x₂ = √0.72 × 2 + √0.28 × 0.5 ≈ 0.849 × 2 + 0.529 × 0.5 ≈ 1.962.
3. After two steps, the signal is scaled by about 0.85 and the noise has standard deviation about 0.53.

**Reverse process and training objective.** Generation runs the chain backward from noise, using a learned Gaussian pθ(x\_{t−1} | x\_t). The model is trained by maximizing an ELBO, as in Chapter 5. Ho, Jain and Abbeel showed that with a particular parameterization, in which a network εθ predicts the noise that was added, the ELBO reduces (up to weighting of the terms) to a simple regression loss:

```latex
L_{\text{simple}} = \mathbb{E}_{t,\, \mathbf{x}_0,\, \boldsymbol{\epsilon}} \Big[ \big\| \boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta\big(\sqrt{\bar\alpha_t}\, \mathbf{x}_0 + \sqrt{1 - \bar\alpha_t}\, \boldsymbol{\epsilon}, \ t\big) \big\|^2 \Big]
```

Training is therefore: pick a data point, a random step t and a random noise vector; make the noisy version in one shot; and teach the network to predict the noise. Song and colleagues showed the deeper connection: the optimal noise predictor is proportional to the score, εθ(x\_t, t) ≈ −√(1 − ᾱ\_t) ∇log q(x\_t), the direction in which the noisy data density increases fastest. Sampling follows that direction step by step, back to the data.

### Chapter 6 practice problems

**6.1 (Level 1).** In Worked example 6.2, verify the updated logit and probability after the gradient step.

**6.2 (Level 1).** Show that softmax(z + c1) = softmax(z) for any constant c. Explain why setting masked scores to −∞ gives exactly zero attention weight to those positions while the remaining weights still sum to 1.

**6.3 (Level 2).** Show that when a linear regression model includes an intercept, the least-squares residuals sum to zero.

**6.4 (Level 2).** Derive the Hessian of the average logistic loss and show that it is positive semidefinite.

**6.5 (Level 2).** Refit the data from Worked example 6.1 with ridge regression, λ = 1, penalizing only the slope and not the intercept.

**6.6 (Level 2).** Let q and k have independent components with mean 0 and variance 1. Show that Var(qᵀk) = d\_k, and that Var(qᵀk/√d\_k) = 1.

**6.7 (Level 3).** Derive He initialization: for z⁽ˡ⁾ = W⁽ˡ⁾ReLU(z⁽ˡ⁻¹⁾), with zero-mean weights of variance v and z⁽ˡ⁻¹⁾ symmetric about zero, show that Var(z⁽ˡ⁾) = (n v / 2) Var(z⁽ˡ⁻¹⁾), and find the v that keeps the variance constant across layers.

**6.8 (Level 3).** Prove the closed-form diffusion marginal q(x\_t | x₀) = N(√ᾱ\_t x₀, (1 − ᾱ\_t)I) by induction on t.

**6.9 (Level 3).** For a residual network with h⁽ˡ⁺¹⁾ = h⁽ˡ⁾ + Fₗ(h⁽ˡ⁾), write ∂h⁽ᴸ⁾/∂h⁽ˡ⁾ as a product of Jacobians. Explain why the gradient reaching early layers does not vanish even when every ∂Fₗ/∂h is small, in contrast with a plain network.

### Chapter 6 solutions

**6.1.** New weights: w = (0.5, 0.5) − (−0.1824, −0.3649) = (0.6824, 0.8649). New logit: 0.6824 + 2 × 0.8649 ≈ 2.412. New probability: σ(2.412) ≈ 0.918. One step raised the probability of the correct label from 0.818 to 0.918.

**6.2.** softmax(z + c1)ᵢ = e^(zᵢ + c) / Σⱼ e^(zⱼ + c) = e^c e^(zᵢ) / (e^c Σⱼ e^(zⱼ)) = softmax(z)ᵢ. For masking, a score of −∞ contributes e^(−∞) = 0 to both its numerator and the shared denominator, so its weight is 0 and the denominator is the sum over unmasked positions only. The remaining weights are then a softmax over just those positions, so they sum to 1. In code, a large negative number such as −10⁹ is used, and it must be chosen with care in half precision.

**6.3.** The normal equations say Xᵀ(y − Xw\*) = 0, meaning the residual vector is orthogonal to every column of X. One column is all ones, so 1ᵀ(y − Xw\*) = Σᵢ rᵢ = 0. A consequence: the fitted line passes through the point of means (x̄, ȳ).

**6.4.** The average loss has gradient (1/n)Σ(pᵢ − yᵢ)xᵢ. Differentiating pᵢ = σ(wᵀxᵢ) gives ∇pᵢ = pᵢ(1 − pᵢ)xᵢ, so H = (1/n)Σ pᵢ(1 − pᵢ)xᵢxᵢᵀ = (1/n)XᵀSX. For any v, vᵀHv = (1/n)Σ pᵢ(1 − pᵢ)(xᵢᵀv)² ≥ 0, because each pᵢ(1 − pᵢ) is in (0, 1/4\]. So H is PSD and the loss is convex. This also gives Newton’s method for logistic regression, known as iteratively reweighted least squares.

**6.5.** Add 1 only to the slope’s diagonal entry: (XᵀX + diag(0, 1))w = Xᵀy becomes \[\[4, 6\], \[6, 15\]\]w = (9, 18). The determinant is 60 − 36 = 24. So w₀ = (15 × 9 − 6 × 18)/24 = 27/24 = 1.125 and w₁ = (4 × 18 − 6 × 9)/24 = 18/24 = 0.75. The slope shrank from 0.9 to 0.75, and the intercept rose to keep the line near the data. The intercept is usually left unpenalized, because penalizing it would make the fit depend on where the origin of y happens to be.

**6.6.** E\[qᵢkᵢ\] = E\[qᵢ\]E\[kᵢ\] = 0, and Var(qᵢkᵢ) = E\[qᵢ²kᵢ²\] = E\[qᵢ²\]E\[kᵢ²\] = 1. The d\_k terms are independent, so their variances add: Var(qᵀk) = d\_k. Scaling by 1/√d\_k multiplies the variance by 1/d\_k, giving 1.

**6.7.** Let h = ReLU(z⁽ˡ⁻¹⁾). Each zᵢ⁽ˡ⁾ = Σⱼ Wᵢⱼhⱼ is a sum of n independent zero-mean terms, so Var(zᵢ⁽ˡ⁾) = n Var(Wᵢⱼhⱼ) = n v E\[hⱼ²\], using E\[Wᵢⱼ\] = 0 and independence of weights and inputs. Since z⁽ˡ⁻¹⁾ is symmetric about zero, E\[ReLU(z)²\] = E\[z² ; z > 0\] = ½E\[z²\] = ½Var(z). So Var(z⁽ˡ⁾) = (nv/2) Var(z⁽ˡ⁻¹⁾). The variance stays constant when nv/2 = 1, so v = 2/n\_in. With v = 1/n\_in instead, the variance would halve at every layer and shrink by 2⁵⁰ after 50 layers.

**6.8.** For t = 1 the claim is the definition, since ᾱ₁ = α₁ = 1 − β₁. Suppose it holds for t − 1, so x\_{t−1} = √ᾱ\_{t−1} x₀ + √(1 − ᾱ\_{t−1}) ε₁. The forward step gives x\_t = √α\_t x\_{t−1} + √(1 − α\_t) ε₂ with ε₂ independent of ε₁. Substituting, x\_t = √ᾱ\_t x₀ + √(α\_t(1 − ᾱ\_{t−1})) ε₁ + √(1 − α\_t) ε₂. The two noise terms are independent zero-mean Gaussians, so their sum is Gaussian with variance α\_t(1 − ᾱ\_{t−1}) + (1 − α\_t) = 1 − α\_tᾱ\_{t−1} = 1 − ᾱ\_t. That is the claim for t.

**6.9.** Each block’s Jacobian is I + Jₗ with Jₗ = ∂Fₗ/∂h, so ∂h⁽ᴸ⁾/∂h⁽ˡ⁾ = (I + J\_{L−1})⋯(I + J\_l). Expanding the product gives I plus sums of products of the Jₗ. Even if every Jₗ is tiny, the identity term passes the upstream gradient straight through, so ∂L/∂h⁽ˡ⁾ ≈ ∂L/∂h⁽ᴸ⁾ plus corrections. In a plain network the Jacobian is J\_{L−1}⋯J\_l, and if each factor has norm below 1 the product shrinks exponentially with depth. The residual form turns a product of small terms into a sum that always contains a path of length zero, which is why networks with hundreds of residual layers train.

### Chapter 6 reading list

- Trevor Hastie, Robert Tibshirani and Jerome Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, Chapters 3 and 4. Linear and logistic regression in depth; free from the authors.
- Christopher M. Bishop and Hugh Bishop, *Deep Learning: Foundations and Concepts*, Springer, 2024. A modern, mathematically careful treatment that includes transformers and diffusion models.
- George Cybenko, “Approximation by superpositions of a sigmoidal function,” *Mathematics of Control, Signals and Systems* 2, 1989; and Kurt Hornik, “Approximation capabilities of multilayer feedforward networks,” *Neural Networks* 4(2), 1991.
- Xavier Glorot and Yoshua Bengio, “Understanding the difficulty of training deep feedforward neural networks,” *AISTATS*, 2010; and Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, “Delving deep into rectifiers,” *ICCV*, 2015.
- Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, “Deep residual learning for image recognition,” *CVPR*, 2016.
- Ashish Vaswani and colleagues, “Attention is all you need,” *NeurIPS*, 2017.
- Jascha Sohl-Dickstein, Eric Weiss, Niru Maheswaranathan and Surya Ganguli, “Deep unsupervised learning using nonequilibrium thermodynamics,” *ICML*, 2015.
- Jonathan Ho, Ajay Jain and Pieter Abbeel, “Denoising diffusion probabilistic models,” *NeurIPS*, 2020.
- Yang Song and colleagues, “Score-based generative modeling through stochastic differential equations,” *ICLR*, 2021.

## Appendix: Formula sheet and core library

This appendix collects the results you will reach for most often, a short script for checking your own derivations, and the eight books worth owning.

### Formula sheet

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

### Checking your work in code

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

### The core library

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
