# Chapter 6: The mathematics behind key models


This chapter puts the previous five to work. Each model below is derived from first principles using only tools you have already practiced: linear regression from projection and Gaussian likelihood, logistic regression from cross-entropy and convexity, neural networks from the chain rule and variance arguments, attention from dot products and softmax, and diffusion models from Gaussian algebra and the ELBO.

## 6.1 Intuition

Every model here is the same recipe with different ingredients. Choose a family of functions with parameters. Choose a probability model for the outputs, which fixes the loss as a negative log-likelihood. Minimize that loss with gradients. What changes from model to model is the function family: a line, a line followed by a sigmoid, a stack of layers, a weighted average whose weights are computed from the data, or a network that learns to remove noise.

## 6.2 Linear regression

**Model.** Predict ŷ = wᵀx, folding the intercept into w by giving every x a constant feature 1. For n examples stacked in an n × d matrix X, the predictions are Xw.

**Least squares is Gaussian maximum likelihood.** Assume yᵢ = wᵀxᵢ + εᵢ with independent noise εᵢ \~ N(0, σ²). The negative log-likelihood is:

$$
-\log p(\mathbf{y} \mid X, \mathbf{w}) = \frac{n}{2} \log(2\pi\sigma^2) + \frac{1}{2\sigma^2} \|\mathbf{y} - X\mathbf{w}\|^2
$$


Only the second term depends on w, so maximizing the likelihood is the same as minimizing the sum of squared errors. Squared error is not an arbitrary choice; it is what a Gaussian noise assumption implies, and it is sensitive to outliers for the same reason the Gaussian has thin tails.

**Normal equations.** From Chapter 2, the gradient of ‖Xw − y‖² is 2Xᵀ(Xw − y). Setting it to zero:

$$
X^\top X \mathbf{w}^* = X^\top \mathbf{y} \quad \Longrightarrow \quad \mathbf{w}^* = (X^\top X)^{-1} X^\top \mathbf{y}
$$


Geometrically (Problem 1.8), Xw\* is the projection of y onto the column space of X. In practice, solve with a QR decomposition or the SVD rather than inverting XᵀX. Ridge regression adds λ‖w‖² and gives w\* = (XᵀX + λI)⁻¹Xᵀy (Problem 2.6), the MAP estimate under a Gaussian prior (Problem 3.6).

**Worked example 6.1.** Fit y = w₀ + w₁x to the points (0, 1), (1, 2), (2, 2), (3, 4).

1. With a column of ones, XᵀX = \[\[4, 6\], \[6, 14\]\] (4 points; Σx = 6; Σx² = 14) and Xᵀy = (9, 18) (Σy = 9; Σxy = 0 + 2 + 4 + 12 = 18).
2. det(XᵀX) = 56 − 36 = 20. So w₀ = (14 × 9 − 6 × 18)/20 = 18/20 = 0.9 and w₁ = (4 × 18 − 6 × 9)/20 = 18/20 = 0.9.
3. The fitted line is ŷ = 0.9 + 0.9x. The residuals are 0.1, 0.2, −0.7 and 0.4. They sum to zero (Problem 6.3), and the sum of squared errors is 0.70.

## 6.3 Logistic regression

**Model.** For binary labels y in \{0, 1\}, predict p = P(y = 1 | x) = σ(wᵀx). The logit wᵀx is the log-odds, log(p/(1 − p)), so each weight is the change in log-odds per unit of its feature.

**Loss.** Under a Bernoulli model, the negative log-likelihood per example is the binary cross-entropy:

$$
\ell(\mathbf{w}) = -\big[ y \log p + (1 - y) \log (1 - p) \big], \qquad p = \sigma(\mathbf{w}^\top \mathbf{x})
$$


**Gradient.** Using σ′ = σ(1 − σ) from Problem 2.4, ∂ℓ/∂p = −y/p + (1 − y)/(1 − p), and ∂p/∂w = p(1 − p)x. Multiplying, the p(1 − p) factors cancel:

$$
\nabla_{\mathbf{w}} \ell = (p - y)\, \mathbf{x}, \qquad \nabla_{\mathbf{w}} \frac{1}{n}\sum_i \ell_i = \frac{1}{n} X^\top (\mathbf{p} - \mathbf{y})
$$


This is the same prediction-minus-target form as softmax cross-entropy in Chapter 2, and it is no coincidence: logistic regression is softmax regression with two classes. The Hessian is (1/n)XᵀSX with S = diag(pᵢ(1 − pᵢ)), which is positive semidefinite, so the loss is convex (Problem 6.4). On linearly separable data there is no finite minimizer: the weights grow forever to push p toward 0 and 1. L2 regularization fixes this.

**Worked example 6.2.** One example with x = (1, 2), label y = 1 and current weights w = (0.5, 0.5).

1. Logit z = 0.5 + 1.0 = 1.5, so p = σ(1.5) ≈ 0.818.
2. Loss = −log 0.818 ≈ 0.201.
3. Gradient = (p − y)x = −0.182 × (1, 2) ≈ (−0.182, −0.365).
4. A gradient step with η = 1 gives w ≈ (0.682, 0.865), raising the logit to about 2.41 and p to about 0.918.

## 6.4 Neural networks

A multilayer perceptron alternates affine maps and element-wise nonlinearities: h⁽ˡ⁾ = φ(W⁽ˡ⁾h⁽ˡ⁻¹⁾ + b⁽ˡ⁾). Without the nonlinearity, any stack of layers collapses into a single linear map, because a product of matrices is a matrix. The universal approximation theorem (Cybenko 1989; Hornik 1991) says that one hidden layer with enough units can approximate any continuous function on a compact set to any accuracy. It says nothing about how many units are needed or whether gradient descent will find the weights; depth makes many functions far more efficient to represent.

The gradients come from the four backpropagation equations in Chapter 2. Two further pieces of mathematics make deep networks trainable.

**Initialization by variance analysis.** Consider one layer z = Wh with n inputs, weights drawn independently with mean 0 and variance v, independent of the inputs. Each zᵢ is a sum of n independent terms, so:

$$
\operatorname{Var}(z_i) = n \, v \, \mathbb{E}[h_j^2]
$$


If the scale of z changes by a constant factor at each layer, it explodes or vanishes exponentially with depth. For tanh-like activations near zero, E\[hⱼ²\] ≈ Var(z) from the layer below, so keeping the variance constant needs v = 1/n. Glorot and Bengio balanced the forward and backward passes with v = 2/(n\_in + n\_out). For ReLU, half of a symmetric input is zeroed, so E\[h²\] = Var(z)/2, and keeping the variance constant needs v = 2/n\_in. That is He initialization (Problem 6.7). The same argument applied to the backward pass gives the same factor, with n\_out in place of n\_in.

**Residual connections and normalization.** A residual block computes h⁽ˡ⁺¹⁾ = h⁽ˡ⁾ + F(h⁽ˡ⁾). Its Jacobian is I + ∂F/∂h, so the gradient always has a direct identity path back through the network (Problem 6.9). Layer normalization rescales each vector to zero mean and unit variance across its features, then applies a learned scale γ and shift β: LN(h) = γ ⊙ (h − μ)/√(σ² + ε) + β. This keeps activations in a stable range regardless of depth. Together, these two ideas are what allow transformers to be trained with hundreds of layers.

## 6.5 Attention

Attention lets each position in a sequence build its output as a weighted average of information from every other position, with the weights computed from the data itself. For n queries, m keys and values, and key dimension d\_k, with queries Q (n × d\_k), keys K (m × d\_k) and values V (m × d\_v):

$$
\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\!\left( \frac{Q K^\top}{\sqrt{d_k}} \right) V
$$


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

## 6.6 Diffusion models

A diffusion model learns to generate data by learning to undo a gradual noising process. The mathematics is mostly the Gaussian algebra of Chapter 3.

**Forward process.** Starting from a data point x₀, add a little Gaussian noise at each of T steps, using a schedule β₁, …, β\_T of small variances:

$$
q(\mathbf{x}_t \mid \mathbf{x}_{t-1}) = \mathcal{N}\big(\sqrt{1 - \beta_t}\, \mathbf{x}_{t-1}, \ \beta_t I\big)
$$


The factor √(1 − β\_t) shrinks the signal so that the total variance stays bounded. Define α\_t = 1 − β\_t and ᾱ\_t = α₁α₂⋯α\_t. Because sums of independent Gaussians are Gaussian, the marginal at any step has a closed form (Problem 6.8):

$$
q(\mathbf{x}_t \mid \mathbf{x}_0) = \mathcal{N}\big(\sqrt{\bar\alpha_t}\, \mathbf{x}_0, \ (1 - \bar\alpha_t) I\big), \qquad \text{so} \quad \mathbf{x}_t = \sqrt{\bar\alpha_t}\, \mathbf{x}_0 + \sqrt{1 - \bar\alpha_t}\, \boldsymbol{\epsilon}, \ \ \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0}, I)
$$


This lets training jump straight to any noise level without simulating the steps in between. As ᾱ\_T approaches 0, x\_T becomes indistinguishable from pure noise N(0, I).

**Worked example 6.4.** Take β₁ = 0.1 and β₂ = 0.2, a data value x₀ = 2 and a noise draw ε = 0.5.

1. ᾱ₁ = 0.9 and ᾱ₂ = 0.9 × 0.8 = 0.72.
2. x₂ = √0.72 × 2 + √0.28 × 0.5 ≈ 0.849 × 2 + 0.529 × 0.5 ≈ 1.962.
3. After two steps, the signal is scaled by about 0.85 and the noise has standard deviation about 0.53.

**Reverse process and training objective.** Generation runs the chain backward from noise, using a learned Gaussian pθ(x\_\{t−1\} | x\_t). The model is trained by maximizing an ELBO, as in Chapter 5. Ho, Jain and Abbeel showed that with a particular parameterization, in which a network εθ predicts the noise that was added, the ELBO reduces (up to weighting of the terms) to a simple regression loss:

$$
L_{\text{simple}} = \mathbb{E}_{t,\, \mathbf{x}_0,\, \boldsymbol{\epsilon}} \Big[ \big\| \boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta\big(\sqrt{\bar\alpha_t}\, \mathbf{x}_0 + \sqrt{1 - \bar\alpha_t}\, \boldsymbol{\epsilon}, \ t\big) \big\|^2 \Big]
$$


Training is therefore: pick a data point, a random step t and a random noise vector; make the noisy version in one shot; and teach the network to predict the noise. Song and colleagues showed the deeper connection: the optimal noise predictor is proportional to the score, εθ(x\_t, t) ≈ −√(1 − ᾱ\_t) ∇log q(x\_t), the direction in which the noisy data density increases fastest. Sampling follows that direction step by step, back to the data.

## Chapter 6 practice problems

**6.1 (Level 1).** In Worked example 6.2, verify the updated logit and probability after the gradient step.

**6.2 (Level 1).** Show that softmax(z + c1) = softmax(z) for any constant c. Explain why setting masked scores to −∞ gives exactly zero attention weight to those positions while the remaining weights still sum to 1.

**6.3 (Level 2).** Show that when a linear regression model includes an intercept, the least-squares residuals sum to zero.

**6.4 (Level 2).** Derive the Hessian of the average logistic loss and show that it is positive semidefinite.

**6.5 (Level 2).** Refit the data from Worked example 6.1 with ridge regression, λ = 1, penalizing only the slope and not the intercept.

**6.6 (Level 2).** Let q and k have independent components with mean 0 and variance 1. Show that Var(qᵀk) = d\_k, and that Var(qᵀk/√d\_k) = 1.

**6.7 (Level 3).** Derive He initialization: for z⁽ˡ⁾ = W⁽ˡ⁾ReLU(z⁽ˡ⁻¹⁾), with zero-mean weights of variance v and z⁽ˡ⁻¹⁾ symmetric about zero, show that Var(z⁽ˡ⁾) = (n v / 2) Var(z⁽ˡ⁻¹⁾), and find the v that keeps the variance constant across layers.

**6.8 (Level 3).** Prove the closed-form diffusion marginal q(x\_t | x₀) = N(√ᾱ\_t x₀, (1 − ᾱ\_t)I) by induction on t.

**6.9 (Level 3).** For a residual network with h⁽ˡ⁺¹⁾ = h⁽ˡ⁾ + Fₗ(h⁽ˡ⁾), write ∂h⁽ᴸ⁾/∂h⁽ˡ⁾ as a product of Jacobians. Explain why the gradient reaching early layers does not vanish even when every ∂Fₗ/∂h is small, in contrast with a plain network.

## Chapter 6 solutions

**6.1.** New weights: w = (0.5, 0.5) − (−0.1824, −0.3649) = (0.6824, 0.8649). New logit: 0.6824 + 2 × 0.8649 ≈ 2.412. New probability: σ(2.412) ≈ 0.918. One step raised the probability of the correct label from 0.818 to 0.918.

**6.2.** softmax(z + c1)ᵢ = e^(zᵢ + c) / Σⱼ e^(zⱼ + c) = e^c e^(zᵢ) / (e^c Σⱼ e^(zⱼ)) = softmax(z)ᵢ. For masking, a score of −∞ contributes e^(−∞) = 0 to both its numerator and the shared denominator, so its weight is 0 and the denominator is the sum over unmasked positions only. The remaining weights are then a softmax over just those positions, so they sum to 1. In code, a large negative number such as −10⁹ is used, and it must be chosen with care in half precision.

**6.3.** The normal equations say Xᵀ(y − Xw\*) = 0, meaning the residual vector is orthogonal to every column of X. One column is all ones, so 1ᵀ(y − Xw\*) = Σᵢ rᵢ = 0. A consequence: the fitted line passes through the point of means (x̄, ȳ).

**6.4.** The average loss has gradient (1/n)Σ(pᵢ − yᵢ)xᵢ. Differentiating pᵢ = σ(wᵀxᵢ) gives ∇pᵢ = pᵢ(1 − pᵢ)xᵢ, so H = (1/n)Σ pᵢ(1 − pᵢ)xᵢxᵢᵀ = (1/n)XᵀSX. For any v, vᵀHv = (1/n)Σ pᵢ(1 − pᵢ)(xᵢᵀv)² ≥ 0, because each pᵢ(1 − pᵢ) is in (0, 1/4\]. So H is PSD and the loss is convex. This also gives Newton’s method for logistic regression, known as iteratively reweighted least squares.

**6.5.** Add 1 only to the slope’s diagonal entry: (XᵀX + diag(0, 1))w = Xᵀy becomes \[\[4, 6\], \[6, 15\]\]w = (9, 18). The determinant is 60 − 36 = 24. So w₀ = (15 × 9 − 6 × 18)/24 = 27/24 = 1.125 and w₁ = (4 × 18 − 6 × 9)/24 = 18/24 = 0.75. The slope shrank from 0.9 to 0.75, and the intercept rose to keep the line near the data. The intercept is usually left unpenalized, because penalizing it would make the fit depend on where the origin of y happens to be.

**6.6.** E\[qᵢkᵢ\] = E\[qᵢ\]E\[kᵢ\] = 0, and Var(qᵢkᵢ) = E\[qᵢ²kᵢ²\] = E\[qᵢ²\]E\[kᵢ²\] = 1. The d\_k terms are independent, so their variances add: Var(qᵀk) = d\_k. Scaling by 1/√d\_k multiplies the variance by 1/d\_k, giving 1.

**6.7.** Let h = ReLU(z⁽ˡ⁻¹⁾). Each zᵢ⁽ˡ⁾ = Σⱼ Wᵢⱼhⱼ is a sum of n independent zero-mean terms, so Var(zᵢ⁽ˡ⁾) = n Var(Wᵢⱼhⱼ) = n v E\[hⱼ²\], using E\[Wᵢⱼ\] = 0 and independence of weights and inputs. Since z⁽ˡ⁻¹⁾ is symmetric about zero, E\[ReLU(z)²\] = E\[z² ; z > 0\] = ½E\[z²\] = ½Var(z). So Var(z⁽ˡ⁾) = (nv/2) Var(z⁽ˡ⁻¹⁾). The variance stays constant when nv/2 = 1, so v = 2/n\_in. With v = 1/n\_in instead, the variance would halve at every layer and shrink by 2⁵⁰ after 50 layers.

**6.8.** For t = 1 the claim is the definition, since ᾱ₁ = α₁ = 1 − β₁. Suppose it holds for t − 1, so x\_\{t−1\} = √ᾱ\_\{t−1\} x₀ + √(1 − ᾱ\_\{t−1\}) ε₁. The forward step gives x\_t = √α\_t x\_\{t−1\} + √(1 − α\_t) ε₂ with ε₂ independent of ε₁. Substituting, x\_t = √ᾱ\_t x₀ + √(α\_t(1 − ᾱ\_\{t−1\})) ε₁ + √(1 − α\_t) ε₂. The two noise terms are independent zero-mean Gaussians, so their sum is Gaussian with variance α\_t(1 − ᾱ\_\{t−1\}) + (1 − α\_t) = 1 − α\_tᾱ\_\{t−1\} = 1 − ᾱ\_t. That is the claim for t.

**6.9.** Each block’s Jacobian is I + Jₗ with Jₗ = ∂Fₗ/∂h, so ∂h⁽ᴸ⁾/∂h⁽ˡ⁾ = (I + J\_\{L−1\})⋯(I + J\_l). Expanding the product gives I plus sums of products of the Jₗ. Even if every Jₗ is tiny, the identity term passes the upstream gradient straight through, so ∂L/∂h⁽ˡ⁾ ≈ ∂L/∂h⁽ᴸ⁾ plus corrections. In a plain network the Jacobian is J\_\{L−1\}⋯J\_l, and if each factor has norm below 1 the product shrinks exponentially with depth. The residual form turns a product of small terms into a sum that always contains a path of length zero, which is why networks with hundreds of residual layers train.

## Chapter 6 reading list

- Trevor Hastie, Robert Tibshirani and Jerome Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, Chapters 3 and 4. Linear and logistic regression in depth; free from the authors.
- Christopher M. Bishop and Hugh Bishop, *Deep Learning: Foundations and Concepts*, Springer, 2024. A modern, mathematically careful treatment that includes transformers and diffusion models.
- George Cybenko, “Approximation by superpositions of a sigmoidal function,” *Mathematics of Control, Signals and Systems* 2, 1989; and Kurt Hornik, “Approximation capabilities of multilayer feedforward networks,” *Neural Networks* 4(2), 1991.
- Xavier Glorot and Yoshua Bengio, “Understanding the difficulty of training deep feedforward neural networks,” *AISTATS*, 2010; and Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, “Delving deep into rectifiers,” *ICCV*, 2015.
- Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, “Deep residual learning for image recognition,” *CVPR*, 2016.
- Ashish Vaswani and colleagues, “Attention is all you need,” *NeurIPS*, 2017.
- Jascha Sohl-Dickstein, Eric Weiss, Niru Maheswaranathan and Surya Ganguli, “Deep unsupervised learning using nonequilibrium thermodynamics,” *ICML*, 2015.
- Jonathan Ho, Ajay Jain and Pieter Abbeel, “Denoising diffusion probabilistic models,” *NeurIPS*, 2020.
- Yang Song and colleagues, “Score-based generative modeling through stochastic differential equations,” *ICLR*, 2021.
