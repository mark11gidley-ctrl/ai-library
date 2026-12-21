# Chapter 4: Optimization


Training is optimization: find parameters that make the loss small. Chapter 2 showed how to compute the gradient; this chapter covers what to do with it. You will learn why convex problems are easy, why learning rates have a hard ceiling set by curvature, how momentum and Adam work step by step, and how to handle constraints with Lagrange multipliers and the KKT conditions.

## 4.1 Intuition

Picture the loss as a landscape and the parameters as your position on it. Gradient descent walks downhill in small steps. Three things make this hard: valleys that are steep in one direction and nearly flat in another (ill-conditioning), noise from using a small batch instead of all the data (stochasticity), and landscapes with many valleys and saddles (non-convexity). Every popular optimizer is a fix for one or more of these.

## 4.2 Optimality conditions

For a smooth function f: ℝⁿ → ℝ, a point x\* is a local minimum if f(x\*) ≤ f(x) for all x near x\*, and a global minimum if this holds everywhere.

- **First-order necessary condition:** at an unconstrained local minimum, ∇f(x\*) = 0.
- **Second-order sufficient condition:** if ∇f(x\*) = 0 and the Hessian H(x\*) is positive definite, then x\* is a strict local minimum.

The second-order Taylor expansion from Chapter 2 explains both: near a stationary point, f(x\* + δ) ≈ f(x\*) + ½ δᵀHδ, which is larger than f(x\*) for every small δ exactly when H is positive definite.

## 4.3 Convexity

A set C is convex if the straight segment between any two of its points stays inside it. A function f is convex if its graph lies on or below every chord:

$$
f(\theta \mathbf{x} + (1-\theta)\mathbf{y}) \le \theta f(\mathbf{x}) + (1-\theta) f(\mathbf{y}) \quad \text{for all } \mathbf{x}, \mathbf{y} \text{ and } \theta \in [0, 1]
$$


For differentiable functions, two equivalent tests are easier to use:

$$
f(\mathbf{y}) \ge f(\mathbf{x}) + \nabla f(\mathbf{x})^\top (\mathbf{y} - \mathbf{x}) \quad \text{(first order)}, \qquad H(\mathbf{x}) \succeq 0 \ \text{everywhere} \quad \text{(second order)}
$$


The first-order test says that every tangent plane lies below the function. Its key consequence: if ∇f(x\*) = 0 then f(y) ≥ f(x\*) for every y, so **for a convex function, every local minimum is a global minimum.** That is why convex problems such as linear regression, logistic regression and support vector machines can be solved reliably, and why deep network training, which is non-convex, needs so many heuristics.

Two more definitions set the speed of convergence.

- **L-smooth:** the gradient changes at most at rate L, ‖∇f(x) − ∇f(y)‖ ≤ L‖x − y‖. For twice-differentiable f, this means every Hessian eigenvalue is at most L.
- **μ-strongly convex:** f curves upward at least as fast as (μ/2)‖x‖², so every Hessian eigenvalue is at least μ > 0.

The ratio κ = L/μ is the **condition number**. It measures how elongated the valleys are, and it controls how many steps gradient descent needs.

Useful rules for building convex functions: non-negative weighted sums of convex functions are convex; composing a convex function with an affine map, f(Ax + b), keeps convexity; and the pointwise maximum of convex functions is convex. These rules show at once that ReLU, hinge loss, ‖Ax − b‖², log-sum-exp and logistic loss are all convex.

## 4.4 Gradient descent

Gradient descent repeats one update with learning rate (step size) η:

$$
\mathbf{x}_{k+1} = \mathbf{x}_k - \eta \nabla f(\mathbf{x}_k)
$$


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

## 4.5 Stochastic gradient descent

The training loss is an average over N examples, f(x) = (1/N)Σᵢ ℓᵢ(x). A minibatch B of size |B| gives the estimate g = (1/|B|)Σ\_\{i∈B\} ∇ℓᵢ(x). If the batch is sampled uniformly, E\[g\] = ∇f(x), so the estimate is unbiased, and its variance falls like 1/|B| (Problem 4.9).

The noise has two effects. It makes each step cheap, so SGD makes far more progress per unit of compute than full-batch descent on large datasets. It also means a constant learning rate cannot converge exactly; the iterates bounce around the minimum in a region whose size grows with η and the gradient variance. This is why learning rates are decayed during training. Linear warmup followed by cosine or linear decay is the standard schedule for large models.

## 4.6 Momentum

Momentum keeps a running velocity, so consistent gradient directions build speed while oscillating directions cancel out. The heavy-ball form, as written in PyTorch:

$$
\mathbf{v}_{k+1} = \beta \mathbf{v}_k + \nabla f(\mathbf{x}_k), \qquad \mathbf{x}_{k+1} = \mathbf{x}_k - \eta \mathbf{v}_{k+1}
$$


With β = 0.9, a constant gradient eventually produces a step 1/(1 − β) = 10 times larger than plain gradient descent would. On ill-conditioned quadratics with tuned η and β, momentum improves the dependence on condition number from κ to √κ. Nesterov momentum evaluates the gradient at the look-ahead point xₖ − ηβvₖ, which gives the optimal rate for smooth convex problems and is often slightly better in practice.

## 4.7 Adaptive methods and Adam

Adaptive methods give each parameter its own effective learning rate, scaled down where gradients have been large. AdaGrad divides by the root of the sum of all past squared gradients, which suits sparse features but makes the learning rate shrink forever. RMSProp replaces the sum with an exponential moving average. Adam combines RMSProp with momentum and corrects both averages for their initialization at zero:

$$
\begin{aligned}
\mathbf{m}_t &= \beta_1 \mathbf{m}_{t-1} + (1-\beta_1)\, \mathbf{g}_t, & \mathbf{v}_t &= \beta_2 \mathbf{v}_{t-1} + (1-\beta_2)\, \mathbf{g}_t^2 \\
\hat{\mathbf{m}}_t &= \frac{\mathbf{m}_t}{1 - \beta_1^t}, & \hat{\mathbf{v}}_t &= \frac{\mathbf{v}_t}{1 - \beta_2^t} \\
\boldsymbol{\theta}_t &= \boldsymbol{\theta}_{t-1} - \eta \, \frac{\hat{\mathbf{m}}_t}{\sqrt{\hat{\mathbf{v}}_t} + \epsilon}
\end{aligned}
$$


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

## 4.8 Constrained optimization

Many problems carry constraints: weights on a simplex, a budget, a norm bound, a trust region. The general form is to minimize f(x) subject to gᵢ(x) ≤ 0 and hⱼ(x) = 0.

**Lagrange multipliers (equality constraints).** At a constrained optimum, you cannot decrease f by moving along the constraint surface, so ∇f must be perpendicular to that surface, which means it is a combination of the constraint gradients. Equivalently, form the Lagrangian and set its gradient to zero:

$$
\mathcal{L}(\mathbf{x}, \boldsymbol{\lambda}) = f(\mathbf{x}) + \sum_j \lambda_j h_j(\mathbf{x}), \qquad \nabla_{\mathbf{x}} \mathcal{L} = \mathbf{0}, \quad h_j(\mathbf{x}) = 0
$$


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

## Chapter 4 practice problems

**4.1 (Level 1).** Which of these functions are convex on the stated domain: x², eˣ, log x (x > 0), |x|, x³, max(0, x)?

**4.2 (Level 1).** Run gradient descent on f(x) = 2x² from x₀ = 1 with η = 0.4 for three steps. For which learning rates does it converge?

**4.3 (Level 1).** Run heavy-ball momentum on f(x) = x² from x₀ = 1 with η = 0.1, β = 0.9 and v₀ = 0 for two steps, and compare with plain gradient descent.

**4.4 (Level 2).** Use the KKT conditions to minimize x² + y² subject to x + y ≥ 1.

**4.5 (Level 2).** Show that Adam’s first update is η × sign(g₁) when ε is negligible. What would the first update be without bias correction?

**4.6 (Level 2).** Prove the descent lemma: if f is L-smooth, then f(y) ≤ f(x) + ∇f(x)ᵀ(y − x) + (L/2)‖y − x‖², and with y = x − (1/L)∇f(x) this gives f(y) ≤ f(x) − ‖∇f(x)‖²/(2L).

**4.7 (Level 2).** Explain, with formulas, why L2 regularization and weight decay are the same for plain SGD but different for Adam.

**4.8 (Level 3).** For f(x) = ½ xᵀHx with eigenvalues between μ and L, show that gradient descent with fixed step η contracts the error by max(|1 − ημ|, |1 − ηL|) per step, that the best η is 2/(L + μ), and that the resulting rate is (κ − 1)/(κ + 1).

**4.9 (Level 3).** Let g be the average of B gradients sampled independently and uniformly from N per-example gradients with mean ∇f and per-example covariance Σ. Show that E\[g\] = ∇f and Cov(g) = Σ/B. Use this to explain the linear scaling heuristic of raising the learning rate in proportion to batch size.

## Chapter 4 solutions

**4.1.** Convex: x² (second derivative 2), eˣ (second derivative eˣ > 0), |x| and max(0, x) (each a maximum of linear functions). Not convex: log x is concave, since its second derivative −1/x² is negative; x³ has second derivative 6x, which is negative for x < 0.

**4.2.** f′(x) = 4x, so the update is x ← x − 1.6x = −0.6x. The iterates are 1, −0.6, 0.36, −0.216: converging, but oscillating. The curvature is λ = 4, so gradient descent converges exactly when 0 < η < 2/4 = 0.5. The fastest choice is η = 1/4, which reaches 0 in one step.

**4.3.** Step 1: v₁ = 0 + 2(1) = 2 and x₁ = 1 − 0.2 = 0.8. Step 2: v₂ = 0.9 × 2 + 2(0.8) = 3.4 and x₂ = 0.8 − 0.34 = 0.46. Plain gradient descent gives 0.8 and then 0.64. Momentum is already ahead after two steps because the velocity accumulates. (Keep going and it overshoots past zero on step 4 before settling, the typical underdamped behavior.)

**4.4.** Write the constraint as g(x, y) = 1 − x − y ≤ 0. Stationarity: 2x − μ = 0 and 2y − μ = 0, so x = y = μ/2. If μ = 0, then x = y = 0, which violates x + y ≥ 1. So μ > 0, complementary slackness forces x + y = 1, giving x = y = 0.5 and μ = 1 ≥ 0. All four conditions hold and the problem is convex, so (0.5, 0.5) is the global minimum, with value 0.5.

**4.5.** m₁ = (1 − β₁)g₁ and v₁ = (1 − β₂)g₁². After correction, m̂₁ = g₁ and v̂₁ = g₁², so the step is ηg₁/|g₁| = η sign(g₁). Without correction, the step would be η(1 − β₁)g₁ / (√(1 − β₂)|g₁|) = η × 0.1/√0.001 × sign(g₁) ≈ 3.16η sign(g₁). Early steps would be more than three times too large, which can destabilize training at the start.

**4.6.** By the fundamental theorem of calculus, f(y) − f(x) = ∫₀¹ ∇f(x + t(y − x))ᵀ(y − x) dt. Subtract ∇f(x)ᵀ(y − x) and use Cauchy–Schwarz with L-smoothness: the remainder is at most ∫₀¹ Lt‖y − x‖² dt = (L/2)‖y − x‖². Now set y − x = −∇f(x)/L: f(y) ≤ f(x) − ‖∇f(x)‖²/L + ‖∇f(x)‖²/(2L) = f(x) − ‖∇f(x)‖²/(2L).

**4.7.** With L2 regularization, the gradient is ∇f + λθ. For SGD the update is θ − η∇f − ηλθ = (1 − ηλ)θ − η∇f, which is exactly weight decay by the factor 1 − ηλ. For Adam, the λθ term enters m and v, and the update divides it by √v̂ element by element, so the decay a parameter receives depends on its gradient history: weights with large gradients are barely regularized. AdamW applies −ηλθ outside the adaptive scaling, restoring uniform decay. Loshchilov and Hutter showed this improves generalization and makes the best λ less dependent on η.

**4.8.** The error eₖ = xₖ − x\* satisfies eₖ₊₁ = (I − ηH)eₖ. The eigenvalues of I − ηH are 1 − ηλᵢ, and since it is symmetric, ‖eₖ₊₁‖ ≤ maxᵢ|1 − ηλᵢ| ‖eₖ‖. The function |1 − ηλ| is convex in λ, so its maximum over \[μ, L\] is at an endpoint: max(|1 − ημ|, |1 − ηL|). As η grows, the first term falls and the second eventually rises, so the maximum is smallest where they are equal: 1 − ημ = ηL − 1, giving η = 2/(L + μ). The rate is then 1 − 2μ/(L + μ) = (L − μ)/(L + μ) = (κ − 1)/(κ + 1). For κ = 10 this is 9/11, as in Worked example 4.1.

**4.9.** Each sampled gradient gᵢ has mean ∇f and covariance Σ. By linearity, E\[g\] = (1/B)ΣE\[gᵢ\] = ∇f. By independence, Cov(g) = (1/B²) × BΣ = Σ/B. An SGD step changes θ by −ηg, whose mean is −η∇f and whose covariance is η²Σ/B. Taking k small steps with batch B moves the mean by about −kη∇f with noise covariance kη²Σ/B. One step with batch kB and rate kη gives the same mean, −kη∇f, and covariance k²η²Σ/(kB) = kη²Σ/B, the same. That is the linear scaling rule of Goyal et al. (2017). It holds only while the gradient changes little over the k steps, so it breaks down at very large batch sizes and needs a warmup.

## Chapter 4 reading list

- Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, Cambridge University Press, 2004. The standard text, free from the authors’ site.
- Jorge Nocedal and Stephen J. Wright, *Numerical Optimization*, 2nd ed., Springer, 2006. Line searches, Newton and quasi-Newton methods, and constrained optimization.
- Yurii Nesterov, *Lectures on Convex Optimization*, 2nd ed., Springer, 2018. Convergence rates and accelerated methods.
- Léon Bottou, Frank E. Curtis and Jorge Nocedal, “Optimization methods for large-scale machine learning,” *SIAM Review* 60(2), 2018. The theory of SGD as it is actually used.
- Diederik P. Kingma and Jimmy Ba, “Adam: A method for stochastic optimization,” *ICLR*, 2015.
- Ilya Loshchilov and Frank Hutter, “Decoupled weight decay regularization,” *ICLR*, 2019. The AdamW paper.
- Priya Goyal and colleagues, “Accurate, large minibatch SGD: Training ImageNet in 1 hour,” arXiv:1706.02677, 2017. The linear scaling rule and warmup.
