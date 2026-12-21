# Chapter 1: Linear algebra


Every object a model touches, from an image to a sentence to a weight layer, is stored as a vector or a matrix, and every layer is a linear map followed by something simple. This chapter builds the tools to reason about those maps: inner products, rank, eigendecomposition, the singular value decomposition (SVD), and principal component analysis (PCA).

## 1.1 Intuition

Think of a vector as an arrow or a point in space, and a matrix as a machine that moves every point at once. A matrix can stretch, rotate, reflect, shear or flatten space, but it always keeps straight lines straight and the origin fixed. Eigenvectors are the directions a matrix only stretches. The SVD says that every matrix, however messy, is just a rotation, then a stretch along the axes, then another rotation. PCA uses that fact to find the few directions in which your data varies the most.

## 1.2 Vectors, inner products and norms

A vector x in ℝⁿ is an ordered list of n real numbers, written as a column. The inner (dot) product of x and y is:

$$
\mathbf{x}^\top \mathbf{y} = \sum_{i=1}^{n} x_i y_i = \|\mathbf{x}\|\,\|\mathbf{y}\|\cos\theta
$$


The second form gives the geometry: the dot product measures how much two vectors point the same way. Two vectors are orthogonal when their dot product is 0. Cosine similarity, used everywhere for embeddings, is just cos θ = xᵀy / (‖x‖ ‖y‖).

**Cauchy–Schwarz inequality.** For all x and y, |xᵀy| ≤ ‖x‖ ‖y‖, with equality exactly when one is a multiple of the other. This is why cosine similarity always lies in \[−1, 1\].

**Norms.** A norm measures size. The three you will meet most:

$$
\|\mathbf{x}\|_1 = \sum_i |x_i|, \qquad \|\mathbf{x}\|_2 = \sqrt{\sum_i x_i^2}, \qquad \|\mathbf{x}\|_\infty = \max_i |x_i|
$$


L2 regularization penalizes ‖w‖₂² and shrinks all weights smoothly. L1 regularization penalizes ‖w‖₁ and drives many weights exactly to zero, which is why it produces sparse models. For matrices, the Frobenius norm ‖A‖\_F = √(Σᵢⱼ Aᵢⱼ²) treats the matrix as one long vector.

**Projection.** The projection of b onto the line through a is the point on that line closest to b:

$$
\operatorname{proj}_{\mathbf{a}}(\mathbf{b}) = \frac{\mathbf{a}^\top \mathbf{b}}{\mathbf{a}^\top \mathbf{a}}\,\mathbf{a}
$$


*Derivation.* We want the scalar t that minimizes ‖b − ta‖². Expanding gives bᵀb − 2t aᵀb + t² aᵀa. Setting the derivative in t to zero gives −2aᵀb + 2t aᵀa = 0, so t = aᵀb / aᵀa. The leftover b − ta is orthogonal to a, which you can check by taking its dot product with a.

**Worked example 1.1.** Project b = (2, 3) onto a = (1, 1).

1. aᵀb = 2 + 3 = 5 and aᵀa = 2, so t = 2.5.
2. The projection is 2.5 × (1, 1) = (2.5, 2.5).
3. The residual is b − (2.5, 2.5) = (−0.5, 0.5), and (−0.5)(1) + (0.5)(1) = 0, so it is orthogonal to a, as expected.

## 1.3 Matrices as linear maps

An m × n matrix A maps ℝⁿ to ℝᵐ. The most useful way to read Ax is as a weighted sum of the columns of A:

$$
A\mathbf{x} = x_1 \mathbf{a}_1 + x_2 \mathbf{a}_2 + \cdots + x_n \mathbf{a}_n
$$


A dense layer y = Wx + b does exactly this: each input feature scales one column of W, and the results add up. Matrix multiplication AB is composition: first apply B, then A. That is why (AB)ᵀ = BᵀAᵀ and (AB)⁻¹ = B⁻¹A⁻¹ reverse the order.

Four subspaces describe what a matrix can and cannot do.

- **Column space:** all outputs Ax. Its dimension is the rank r.
- **Null space:** all x with Ax = 0. These inputs are destroyed.
- **Row space and left null space:** the same two ideas for Aᵀ.
- **Rank–nullity theorem:** for an m × n matrix, rank + dim(null space) = n.

A square matrix is invertible exactly when its rank is n, which is equivalent to its determinant being nonzero, its null space being \{0\}, and 0 not being an eigenvalue. The determinant has a geometric meaning: |det A| is the factor by which A scales volume, and det A = 0 means A flattens space into a lower dimension.

A square matrix Q is orthogonal when QᵀQ = I. Orthogonal matrices are rotations and reflections: they preserve lengths and angles, and their inverse is just their transpose.

## 1.4 Eigendecomposition

A nonzero vector v is an eigenvector of a square matrix A, with eigenvalue λ, when:

$$
A\mathbf{v} = \lambda \mathbf{v}
$$


The matrix only stretches v, by the factor λ. To find eigenvalues, note that (A − λI)v = 0 has a nonzero solution only when A − λI is singular, which gives the characteristic equation det(A − λI) = 0. Each root λ is an eigenvalue; solving (A − λI)v = 0 then gives its eigenvectors.

If A has n linearly independent eigenvectors, stack them as the columns of V and put the eigenvalues on the diagonal of Λ. Then A = VΛV⁻¹. This makes powers cheap, since Aᵏ = VΛᵏV⁻¹, which is why eigenvalues govern whether repeated application of a matrix (as in a recurrent network or an iterative optimizer) explodes or decays.

**Spectral theorem.** Every real symmetric matrix S has real eigenvalues and an orthonormal set of eigenvectors, so:

$$
S = Q \Lambda Q^\top = \sum_{i=1}^{n} \lambda_i \mathbf{q}_i \mathbf{q}_i^\top, \qquad Q^\top Q = I
$$


Covariance matrices, Hessians and kernel matrices are all symmetric, so this theorem is used constantly.

**Positive semidefinite (PSD) matrices.** A symmetric S is PSD if xᵀSx ≥ 0 for every x, and positive definite (PD) if xᵀSx > 0 for every nonzero x. Equivalently, all eigenvalues are ≥ 0 (or > 0). Every covariance matrix is PSD, and a function whose Hessian is PSD everywhere is convex (Chapter 4).

**Worked example 1.2.** Diagonalize A = \[\[2, 1\], \[1, 2\]\].

1. det(A − λI) = (2 − λ)² − 1 = λ² − 4λ + 3 = (λ − 3)(λ − 1), so λ₁ = 3 and λ₂ = 1.
2. For λ = 3: A − 3I = \[\[−1, 1\], \[1, −1\]\], so v₁ is proportional to (1, 1). Normalized, q₁ = (1, 1)/√2.
3. For λ = 1: A − I = \[\[1, 1\], \[1, 1\]\], so q₂ = (1, −1)/√2.
4. The eigenvectors are orthogonal, as the spectral theorem promises. Both eigenvalues are positive, so A is positive definite.
5. Check: trace = 2 + 2 = 4 = 3 + 1, and det = 4 − 1 = 3 = 3 × 1.

Geometrically, A stretches space by 3 along the diagonal (1, 1) and leaves the anti-diagonal (1, −1) unchanged.

## 1.5 The singular value decomposition

Eigendecomposition needs a square matrix and may fail even then. The SVD works for every matrix.

**Theorem (SVD).** Every real m × n matrix A of rank r can be written as:

$$
A = U \Sigma V^\top = \sum_{i=1}^{r} \sigma_i \mathbf{u}_i \mathbf{v}_i^\top
$$


Here U (m × m) and V (n × n) are orthogonal, and Σ (m × n) is zero except for the singular values σ₁ ≥ σ₂ ≥ … ≥ σᵣ > 0 on its diagonal. Read right to left, A rotates (Vᵀ), stretches along the axes (Σ), and rotates again (U).

**Connection to eigenvalues.** Substituting the SVD gives:

$$
A^\top A = V \Sigma^\top \Sigma V^\top, \qquad A A^\top = U \Sigma \Sigma^\top U^\top
$$


So the columns of V are eigenvectors of AᵀA, the columns of U are eigenvectors of AAᵀ, and the squared singular values are their shared nonzero eigenvalues. This also gives a practical recipe: find V from AᵀA, then uᵢ = Avᵢ / σᵢ.

**Eckart–Young theorem.** Keeping only the k largest singular values gives the best rank-k approximation of A in both the spectral and Frobenius norms:

$$
A_k = \sum_{i=1}^{k} \sigma_i \mathbf{u}_i \mathbf{v}_i^\top, \qquad \|A - A_k\|_2 = \sigma_{k+1}, \qquad \|A - A_k\|_F = \sqrt{\sum_{i>k} \sigma_i^2}
$$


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

## 1.6 Principal component analysis

PCA finds the orthogonal directions along which data varies most, so you can describe high-dimensional data with a few coordinates.

Let X be an n × d data matrix with one example per row. First center it by subtracting the column means to get X\_c. The sample covariance matrix is:

$$
C = \frac{1}{n-1} X_c^\top X_c
$$


**Derivation.** Project each centered point onto a unit direction w. The projections are X\_c w, and their sample variance is wᵀCw. We want to maximize this subject to wᵀw = 1. Form the Lagrangian (Chapter 4 covers this method in full):

$$
\mathcal{L}(\mathbf{w}, \lambda) = \mathbf{w}^\top C \mathbf{w} - \lambda(\mathbf{w}^\top \mathbf{w} - 1)
$$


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

## 1.7 Where this shows up in AI

- **Embeddings:** similarity search is dot products and cosine similarity in high-dimensional spaces.
- **Layers:** a dense or attention projection is a matrix multiply; its rank limits what information can pass through.
- **Training dynamics:** the eigenvalues of the Hessian set the largest stable learning rate (Chapter 4).
- **Compression:** the SVD justifies low-rank adapters and the pruning of weight matrices.
- **Data analysis:** PCA is the first tool for visualizing activations and embeddings.

## Chapter 1 practice problems

**1.1 (Level 1).** Let u = (1, 2, 2) and v = (3, 0, 4). Compute ‖u‖, ‖v‖, uᵀv and the angle between them.

**1.2 (Level 1).** Find the rank and a basis for the null space of M = \[\[1, 2, 3\], \[2, 4, 6\], \[1, 0, 1\]\].

**1.3 (Level 1).** Find the eigenvalues and eigenvectors of B = \[\[4, 1\], \[2, 3\]\].

**1.4 (Level 2).** Prove that eigenvectors of a real symmetric matrix that belong to different eigenvalues are orthogonal.

**1.5 (Level 2).** Show that for a diagonalizable matrix A, the trace equals the sum of the eigenvalues and the determinant equals their product.

**1.6 (Level 2).** Show that for any matrix A, the matrix AᵀA is positive semidefinite, and that A and AᵀA have the same null space.

**1.7 (Level 2).** Let Q be orthogonal. Show that ‖Qx‖ = ‖x‖ for every x, and that every real eigenvalue of Q is +1 or −1.

**1.8 (Level 3).** Let A be m × n with linearly independent columns. Derive the least-squares solution of Ax ≈ b, show that the matrix P = A(AᵀA)⁻¹Aᵀ projects onto the column space of A, and prove that P² = P and Pᵀ = P.

**1.9 (Level 3).** Let X\_c be centered data with SVD UΣVᵀ, and let X̂ be the reconstruction from the first k principal components. Show that the total squared reconstruction error ‖X\_c − X̂‖\_F² equals (n − 1) times the sum of the discarded eigenvalues of C.

## Chapter 1 solutions

**1.1.** ‖u‖ = √(1 + 4 + 4) = 3 and ‖v‖ = √(9 + 0 + 16) = 5. uᵀv = 3 + 0 + 8 = 11. So cos θ = 11/15 ≈ 0.733, and θ ≈ 42.8 degrees.

**1.2.** Row 2 is twice row 1, while row 3 is not a multiple of row 1, so the rank is 2. By rank–nullity the null space has dimension 3 − 2 = 1. Solve x + 2y + 3z = 0 and x + z = 0. The second gives x = −z; substituting gives 2y + 2z = 0, so y = −z. Taking z = −1 gives the basis vector (1, 1, −1). Check: M(1, 1, −1) = (1 + 2 − 3, 2 + 4 − 6, 1 + 0 − 1) = (0, 0, 0).

**1.3.** det(B − λI) = (4 − λ)(3 − λ) − 2 = λ² − 7λ + 10 = (λ − 5)(λ − 2). For λ = 5, B − 5I = \[\[−1, 1\], \[2, −2\]\], so v = (1, 1). For λ = 2, B − 2I = \[\[2, 1\], \[2, 1\]\], so v = (1, −2). These are not orthogonal, which is allowed because B is not symmetric.

**1.4.** Let Sv₁ = λ₁v₁ and Sv₂ = λ₂v₂ with λ₁ ≠ λ₂. Compute v₁ᵀSv₂ two ways. Directly, it equals λ₂v₁ᵀv₂. Using S = Sᵀ, it equals (Sv₁)ᵀv₂ = λ₁v₁ᵀv₂. Subtracting gives (λ₁ − λ₂)v₁ᵀv₂ = 0, and since λ₁ ≠ λ₂, v₁ᵀv₂ = 0.

**1.5.** Write A = VΛV⁻¹. The trace is cyclic, tr(XY) = tr(YX), so tr(A) = tr(VΛV⁻¹) = tr(ΛV⁻¹V) = tr(Λ) = Σλᵢ. The determinant is multiplicative, so det(A) = det(V) det(Λ) det(V)⁻¹ = det(Λ) = Πλᵢ. (Both results also hold for non-diagonalizable matrices, by comparing coefficients of the characteristic polynomial.)

**1.6.** For any x, xᵀAᵀAx = (Ax)ᵀ(Ax) = ‖Ax‖² ≥ 0, so AᵀA is PSD. If Ax = 0 then AᵀAx = 0. Conversely, if AᵀAx = 0 then xᵀAᵀAx = ‖Ax‖² = 0, so Ax = 0. The null spaces are equal, and by rank–nullity so are the ranks.

**1.7.** ‖Qx‖² = xᵀQᵀQx = xᵀx = ‖x‖². If Qv = λv with v ≠ 0 and λ real, then ‖v‖ = ‖Qv‖ = |λ| ‖v‖, so |λ| = 1 and λ is +1 or −1. (Complex eigenvalues also have modulus 1, which is why rotations by angles other than 0 or 180 degrees have no real eigenvectors.)

**1.8.** Minimize f(x) = ‖Ax − b‖² = xᵀAᵀAx − 2bᵀAx + bᵀb. Its gradient is 2AᵀAx − 2Aᵀb (Chapter 2 derives these identities). Setting it to zero gives the normal equations AᵀAx = Aᵀb. AᵀA is invertible because A has independent columns (Problem 1.6), so x\* = (AᵀA)⁻¹Aᵀb. The fitted vector is Ax\* = A(AᵀA)⁻¹Aᵀb = Pb, which lies in the column space of A, and the residual b − Pb is orthogonal to every column of A because Aᵀ(b − Ax\*) = 0 by the normal equations. So P is the orthogonal projection onto the column space. Finally, P² = A(AᵀA)⁻¹AᵀA(AᵀA)⁻¹Aᵀ = A(AᵀA)⁻¹Aᵀ = P, and Pᵀ = A((AᵀA)⁻¹)ᵀAᵀ = P because AᵀA is symmetric.

**1.9.** The reconstruction from k components is X̂ = X\_cVₖVₖᵀ, where Vₖ holds the first k columns of V. Since X\_cV = UΣ, we get X\_cVₖ = UₖΣₖ, so X̂ = UₖΣₖVₖᵀ = Σᵢ≤ₖ σᵢuᵢvᵢᵀ. The error is X\_c − X̂ = Σᵢ>ₖ σᵢuᵢvᵢᵀ. The rank-one terms uᵢvᵢᵀ are orthonormal under the Frobenius inner product, so ‖X\_c − X̂‖\_F² = Σᵢ>ₖ σᵢ². Each eigenvalue of C is λᵢ = σᵢ²/(n − 1), so the error is (n − 1) Σᵢ>ₖ λᵢ. This shows that PCA is also the linear method with the smallest reconstruction error, the same answer reached from the variance view.

## Chapter 1 reading list

- Gilbert Strang, *Introduction to Linear Algebra*, 6th ed., Wellesley-Cambridge Press, 2023. The clearest first course, built around the four subspaces.
- Sheldon Axler, *Linear Algebra Done Right*, 4th ed., Springer, 2024. The proof-based view; read after Strang.
- Marc Peter Deisenroth, A. Aldo Faisal and Cheng Soon Ong, *Mathematics for Machine Learning*, Cambridge University Press, 2020, Chapters 2 to 4 and 10. Linear algebra and PCA with machine learning in mind.
- Lloyd N. Trefethen and David Bau III, *Numerical Linear Algebra*, SIAM, 1997. How the SVD and eigensolvers are actually computed, and why stability matters.
- Carl Eckart and Gale Young, “The approximation of one matrix by another of lower rank,” *Psychometrika* 1(3), 1936. The original low-rank approximation result.
