# Chapter 2: Calculus and matrix calculus


Training a model means repeatedly asking one question: if I nudge each parameter a little, how does the loss change? The answer is the gradient, and backpropagation is simply the chain rule applied efficiently to compute it for millions or billions of parameters at once. This chapter takes you from single-variable derivatives to computing a full network’s gradients by hand.

## 2.1 Intuition

A derivative is a local linear approximation: zoom in far enough on a smooth function and it looks like a straight line, and the derivative is that line’s slope. In many dimensions the same idea gives a tangent plane, and the gradient is the vector that describes its tilt. It points uphill in the steepest direction, so stepping against it reduces the loss. The chain rule says that the local linear approximation of a composition is the composition of the local linear approximations, which in matrix form means multiplying Jacobians.

## 2.2 Partial derivatives and the gradient

For f: ℝⁿ → ℝ, the partial derivative ∂f/∂xᵢ is the ordinary derivative in xᵢ with every other variable held fixed. The gradient collects them into a column vector:

$$
\nabla f(\mathbf{x}) = \left( \frac{\partial f}{\partial x_1}, \ldots, \frac{\partial f}{\partial x_n} \right)^\top
$$


**Directional derivative.** The rate of change of f in the direction of a unit vector u is:

$$
D_{\mathbf{u}} f(\mathbf{x}) = \lim_{h \to 0} \frac{f(\mathbf{x} + h\mathbf{u}) - f(\mathbf{x})}{h} = \nabla f(\mathbf{x})^\top \mathbf{u}
$$


**Why the gradient is the steepest direction.** By Cauchy–Schwarz, ∇f(x)ᵀu ≤ ‖∇f(x)‖ ‖u‖ = ‖∇f(x)‖, with equality exactly when u points along ∇f(x). So the gradient is the direction of steepest increase, its length is the rate of that increase, and −∇f(x) is the direction of steepest decrease. Directions orthogonal to the gradient leave f unchanged to first order, which is why gradients are perpendicular to level sets.

**Worked example 2.1.** Let f(x, y) = x²y + 3y. Then ∂f/∂x = 2xy and ∂f/∂y = x² + 3. At (1, 2), ∇f = (4, 4). The steepest ascent direction is (1, 1)/√2, and the rate of increase in that direction is ‖∇f‖ = 4√2 ≈ 5.66.

## 2.3 Jacobians, Hessians and Taylor expansion

For a vector function g: ℝⁿ → ℝᵐ, the Jacobian is the m × n matrix of all first partial derivatives. Row i is the gradient of output gᵢ, transposed:

$$
J_{\mathbf{g}}(\mathbf{x}) = \frac{\partial \mathbf{g}}{\partial \mathbf{x}} = \begin{pmatrix} \frac{\partial g_1}{\partial x_1} & \cdots & \frac{\partial g_1}{\partial x_n} \\ \vdots & \ddots & \vdots \\ \frac{\partial g_m}{\partial x_1} & \cdots & \frac{\partial g_m}{\partial x_n} \end{pmatrix}
$$


The Jacobian is the best linear approximation of g near x: g(x + δ) ≈ g(x) + J δ.

For a scalar f, the Hessian H is the n × n matrix of second partial derivatives, Hᵢⱼ = ∂²f/∂xᵢ∂xⱼ. When the second derivatives are continuous it is symmetric. The second-order Taylor expansion is the workhorse of optimization theory:

$$
f(\mathbf{x} + \boldsymbol{\delta}) \approx f(\mathbf{x}) + \nabla f(\mathbf{x})^\top \boldsymbol{\delta} + \tfrac{1}{2} \boldsymbol{\delta}^\top H(\mathbf{x})\, \boldsymbol{\delta}
$$


At a point where the gradient is zero, the Hessian decides what kind of point it is: all eigenvalues positive means a local minimum, all negative a local maximum, and mixed signs a saddle point. In high-dimensional neural network losses, saddle points are far more common than poor local minima.

## 2.4 The multivariate chain rule

If y = f(u) and u = g(x), then the Jacobian of the composition is the product of the Jacobians, in the same order as the functions:

$$
\frac{\partial \mathbf{y}}{\partial \mathbf{x}} = \frac{\partial \mathbf{y}}{\partial \mathbf{u}} \, \frac{\partial \mathbf{u}}{\partial \mathbf{x}}
$$


Written out for a single entry, this is a sum over every path from x to y:

$$
\frac{\partial y_i}{\partial x_j} = \sum_{k} \frac{\partial y_i}{\partial u_k} \frac{\partial u_k}{\partial x_j}
$$


The sum is the key fact for backpropagation. When one variable feeds several later computations, its gradient is the sum of the gradients flowing back along each branch. This is why frameworks accumulate gradients with += rather than overwrite them.

## 2.5 Matrix calculus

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

## 2.6 Computational graphs and automatic differentiation

Any program that computes a loss can be drawn as a graph of simple operations. Automatic differentiation (autodiff) applies the chain rule to that graph, operation by operation. There are two orders in which to multiply the chain of Jacobians J\_L ⋯ J₂ J₁.

- **Forward mode** multiplies from the right, pushing a tangent vector from inputs to outputs. One pass gives the derivative of every output with respect to one input direction. Getting a full gradient for n inputs takes n passes.
- **Reverse mode** multiplies from the left, pulling an adjoint vector from the output back to the inputs. One backward pass gives the derivative of one scalar output with respect to every input.

A loss is a single scalar and a network has millions of inputs (its parameters), so reverse mode wins by a factor of roughly n. Backpropagation is reverse-mode autodiff. Its cost is a small constant multiple (typically 2 to 3 times) of the forward pass, but it must store the forward activations, which is why training uses far more memory than inference. Activation checkpointing trades that memory for recomputation.

## 2.7 Backpropagation by hand

For a multilayer perceptron with layers z⁽ˡ⁾ = W⁽ˡ⁾h⁽ˡ⁻¹⁾ + b⁽ˡ⁾ and h⁽ˡ⁾ = φ(z⁽ˡ⁾), define the error signal δ⁽ˡ⁾ = ∂L/∂z⁽ˡ⁾. The four backpropagation equations follow directly from the rules above:

$$
\begin{aligned}
\boldsymbol{\delta}^{(L)} &= \frac{\partial L}{\partial \mathbf{h}^{(L)}} \odot \varphi'(\mathbf{z}^{(L)}) \\
\boldsymbol{\delta}^{(l)} &= \left( W^{(l+1)\top} \boldsymbol{\delta}^{(l+1)} \right) \odot \varphi'(\mathbf{z}^{(l)}) \\
\frac{\partial L}{\partial W^{(l)}} &= \boldsymbol{\delta}^{(l)} \, \mathbf{h}^{(l-1)\top} \\
\frac{\partial L}{\partial \mathbf{b}^{(l)}} &= \boldsymbol{\delta}^{(l)}
\end{aligned}
$$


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

## 2.8 Softmax with cross-entropy

For K classes with logits z, the softmax gives probabilities pᵢ = exp(zᵢ) / Σⱼ exp(zⱼ). For a one-hot label y, the cross-entropy loss is L = −Σᵢ yᵢ log pᵢ.

**Derivation of the gradient.** First write log pᵢ = zᵢ − log Σⱼ exp(zⱼ). For the true class c, L = −z\_c + log Σⱼ exp(zⱼ). The derivative of the log-sum-exp term in zₖ is exp(zₖ) / Σⱼ exp(zⱼ) = pₖ. The derivative of −z\_c in zₖ is −1 if k = c and 0 otherwise, which is −yₖ. Together:

$$
\frac{\partial L}{\partial \mathbf{z}} = \mathbf{p} - \mathbf{y}
$$


This is one of the most important results in the book. The gradient is the prediction minus the target, it is bounded, and it never saturates the way a sigmoid with squared loss does. The same p − y form appears for logistic regression and, with a different link function, for every generalized linear model.

**Worked example 2.3.** With logits z = (2, 1, 0) and true class 1: p = (0.665, 0.245, 0.090), L = −log 0.665 ≈ 0.408, and ∂L/∂z = (−0.335, 0.245, 0.090). The gradient raises the true logit and lowers the others, in proportion to how much probability they took.

**Numerical stability.** exp(1000) overflows. Since softmax(z) = softmax(z − c) for any constant c, subtract c = max(z) before exponentiating. Compute log-softmax directly as z − max(z) − log Σ exp(z − max(z)), never as log(softmax(z)). This is why frameworks offer a single fused cross-entropy-with-logits function.

## 2.9 Gradient checking

When you write a gradient by hand, check it against the central difference:

$$
\frac{\partial f}{\partial \theta_i} \approx \frac{f(\boldsymbol{\theta} + \varepsilon \mathbf{e}_i) - f(\boldsymbol{\theta} - \varepsilon \mathbf{e}_i)}{2\varepsilon}
$$


The error of the central difference shrinks like ε², compared with ε for the one-sided version. Use double precision and ε around 10⁻⁵ to 10⁻⁶. Compare with the relative error |a − b| / max(|a|, |b|); values below about 10⁻⁷ indicate a correct gradient. Points where a ReLU’s input is near zero can give false alarms because the function has a kink there.

## Chapter 2 practice problems

**2.1 (Level 1).** Find the gradient of f(x, y) = x²y + sin(xy) at the point (1, π).

**2.2 (Level 1).** Find the Jacobian of g(x, y) = (xy, x + y², eˣ).

**2.3 (Level 2).** Let f(z) = log Σᵢ exp(zᵢ). Show that ∇f = softmax(z) and that the Hessian is diag(p) − ppᵀ, where p = softmax(z). Then show this Hessian is positive semidefinite, so f is convex.

**2.4 (Level 2).** Show that the sigmoid satisfies σ′(z) = σ(z)(1 − σ(z)) and that tanh′(z) = 1 − tanh²(z). What is the largest possible value of each derivative?

**2.5 (Level 2).** A single neuron computes h = tanh(wx + b) with loss L = (h − t)². With x = 1, w = 0.5, b = 0 and t = 1, compute L, ∂L/∂w and ∂L/∂b.

**2.6 (Level 2).** Find the gradient of the ridge regression objective J(w) = ‖Xw − y‖² + λ‖w‖² and solve for the minimizer.

**2.7 (Level 3).** A batched linear layer computes Y = XW, where X is n × d (one example per row) and W is d × k. Given the upstream gradient G = ∂L/∂Y, derive ∂L/∂W and ∂L/∂X, and confirm the shapes.

**2.8 (Level 3).** With label smoothing, the target becomes q = (1 − ε)y + ε/K for K classes. Show that the gradient of the cross-entropy −Σ qᵢ log pᵢ with respect to the logits is p − q, and explain why this stops logits from growing without bound.

**2.9 (Level 3).** Let f = f\_L ∘ ⋯ ∘ f₁ map ℝⁿ to ℝ, with each intermediate of size about n. Compare the number of operations needed to get the full gradient by forward mode and by reverse mode, using the order of the Jacobian products.

## Chapter 2 solutions

**2.1.** ∂f/∂x = 2xy + y cos(xy) and ∂f/∂y = x² + x cos(xy). At (1, π), cos(π) = −1, so ∂f/∂x = 2π − π = π and ∂f/∂y = 1 − 1 = 0. The gradient is (π, 0).

**2.2.** Each row is the gradient of one output:

$$
J = \begin{pmatrix} y & x \\ 1 & 2y \\ e^{x} & 0 \end{pmatrix}
$$


**2.3.** ∂f/∂zₖ = exp(zₖ) / Σⱼ exp(zⱼ) = pₖ, so ∇f = p. Next, ∂pₖ/∂zₗ = pₖ(1\[k = l\] − pₗ) by the quotient rule, so H = diag(p) − ppᵀ. For any v: vᵀHv = Σₖ pₖvₖ² − (Σₖ pₖvₖ)². This is the variance of a random variable that takes value vₖ with probability pₖ, so it is ≥ 0. Hence H is PSD and f is convex. This is the reason softmax regression has a convex loss.

**2.4.** σ(z) = (1 + e⁻ᶻ)⁻¹, so σ′(z) = e⁻ᶻ / (1 + e⁻ᶻ)². Note that 1 − σ(z) = e⁻ᶻ / (1 + e⁻ᶻ), so σ′ = σ(1 − σ). It peaks at z = 0 with value 0.25. For tanh = sinh/cosh, the quotient rule gives (cosh² − sinh²)/cosh² = 1 − tanh², which peaks at z = 0 with value 1. This is one reason tanh trained better than sigmoid in hidden layers before ReLU took over.

**2.5.** a = wx + b = 0.5 and h = tanh(0.5) ≈ 0.4621. L = (0.4621 − 1)² ≈ 0.2893. By the chain rule, ∂L/∂w = 2(h − t)(1 − h²)x = 2(−0.5379)(0.7865)(1) ≈ −0.846. Since x = 1, ∂L/∂b is the same, about −0.846. Both are negative, so gradient descent increases w and b, pushing h toward the target.

**2.6.** Using the table, ∇J = 2Xᵀ(Xw − y) + 2λw. Setting this to zero gives (XᵀX + λI)w = Xᵀy, so w\* = (XᵀX + λI)⁻¹Xᵀy. For λ > 0 the matrix XᵀX + λI is positive definite, so it is always invertible, even when features are collinear. This is a numerical reason to regularize, beyond preventing overfitting.

**2.7.** dL = tr(Gᵀ dY) and dY = X dW + dX W. The first term gives tr(GᵀX dW) = tr((XᵀG)ᵀ dW), so ∂L/∂W = XᵀG, of shape (d × n)(n × k) = d × k, matching W. The second term gives tr(GᵀdX W) = tr(WGᵀ dX) = tr((GWᵀ)ᵀ dX), so ∂L/∂X = GWᵀ, of shape (n × k)(k × d) = n × d, matching X. Note that XᵀG sums the per-example outer products, so the weight gradient automatically accumulates over the batch.

**2.8.** L = −Σᵢ qᵢ log pᵢ = −Σᵢ qᵢ zᵢ + (Σᵢ qᵢ) log Σⱼ exp(zⱼ). Since q sums to 1, ∂L/∂zₖ = −qₖ + pₖ, so the gradient is p − q. With hard labels, the gradient for the true class is p\_c − 1, which stays negative until p\_c reaches 1, so the logit gap keeps growing forever. With smoothing, the gradient vanishes when p = q, which happens at a finite logit gap, so the model stops becoming overconfident.

**2.9.** The gradient is the 1 × n product J\_L J\_\{L−1\} ⋯ J₁, where J\_L is 1 × n and the others are about n × n. Reverse mode multiplies from the left: (J\_L J\_\{L−1\}) is a vector–matrix product costing about n², and every later step is another vector–matrix product, for a total of about Ln². Forward mode multiplies from the right: J₂J₁ is a matrix–matrix product costing about n³, for a total of about Ln³. Equivalently, forward mode needs n separate passes of cost Ln² each. Reverse mode is about n times cheaper for a scalar loss, which is why every deep learning framework uses it.

## Chapter 2 reading list

- Kaare Brandt Petersen and Michael Syskind Pedersen, *The Matrix Cookbook*, Technical University of Denmark, 2012 version. The standard reference table of identities.
- Jan R. Magnus and Heinz Neudecker, *Matrix Differential Calculus with Applications in Statistics and Econometrics*, 3rd ed., Wiley, 2019. The rigorous treatment of the differential method used above.
- Atılım Güneş Baydin, Barak A. Pearlmutter, Alexey Andreyevich Radul and Jeffrey Mark Siskind, “Automatic differentiation in machine learning: a survey,” *Journal of Machine Learning Research* 18(153), 2018.
- David E. Rumelhart, Geoffrey E. Hinton and Ronald J. Williams, “Learning representations by back-propagating errors,” *Nature* 323, 1986. The paper that made backpropagation standard.
- Ian Goodfellow, Yoshua Bengio and Aaron Courville, *Deep Learning*, MIT Press, 2016, Chapters 4 and 6.5. Numerical computation and back-propagation in detail.
