# Chapter 3: Probability and statistics


A model never knows the answer; it assigns probabilities. Training is statistical estimation, a loss function is usually a negative log-likelihood, and every claim that one model beats another is a statistical claim. This chapter covers the probability you need to read papers and the statistics you need to avoid fooling yourself.

## 3.1 Intuition

Probability reasons forward from a known process to the data it produces: given a fair coin, how likely are 7 heads in 10 flips? Statistics reasons backward from data to the process: given 7 heads in 10 flips, what is the coin’s bias, and how sure can we be? Machine learning lives in the backward direction. Bayes’ rule is the bridge between the two.

## 3.2 The rules of probability

Probability assigns a number between 0 and 1 to events, with P(everything) = 1 and P(A or B) = P(A) + P(B) when A and B cannot both happen. Three rules follow, and almost all of probabilistic machine learning is built from them.

- **Product rule:** P(A, B) = P(A | B) P(B).
- **Sum rule (marginalization):** P(A) = Σ\_b P(A, B = b), with an integral for continuous variables.
- **Independence:** A and B are independent when P(A, B) = P(A) P(B), equivalently P(A | B) = P(A).

Applying the product rule both ways and dividing gives **Bayes’ rule**:

$$
P(\theta \mid D) = \frac{P(D \mid \theta)\, P(\theta)}{P(D)} = \frac{P(D \mid \theta)\, P(\theta)}{\sum_{\theta'} P(D \mid \theta')\, P(\theta')}
$$


The names matter: P(θ) is the prior, P(D | θ) the likelihood, P(θ | D) the posterior, and P(D) the evidence or marginal likelihood. In words, the posterior is proportional to likelihood times prior.

**Worked example 3.1.** A disease affects 1 percent of people. A test detects it 99 percent of the time and gives a false positive 5 percent of the time. You test positive. How likely is it that you have the disease?

1. P(D) = 0.01, P(+ | D) = 0.99 and P(+ | not D) = 0.05.
2. P(+) = 0.99 × 0.01 + 0.05 × 0.99 = 0.0099 + 0.0495 = 0.0594.
3. P(D | +) = 0.0099 / 0.0594 ≈ 0.167.

Only about 1 in 6. When the base rate is low, false positives from the large healthy group swamp the true positives. Exactly the same arithmetic governs an anomaly detector or a content classifier deployed on rare events, which is why precision on rare classes is often much worse than accuracy suggests.

## 3.3 Random variables, expectation and variance

A random variable X maps outcomes to numbers. A discrete variable has a probability mass function p(x); a continuous one has a density p(x) with ∫ p(x) dx = 1. Note that a density can exceed 1; only its integral over a region is a probability.

$$
\mathbb{E}[X] = \sum_x x\, p(x) \ \text{or} \ \int x\, p(x)\,dx, \qquad \operatorname{Var}(X) = \mathbb{E}\big[(X - \mathbb{E}[X])^2\big] = \mathbb{E}[X^2] - \mathbb{E}[X]^2
$$


Four facts you will use constantly:

1. **Linearity of expectation:** E\[aX + bY\] = aE\[X\] + bE\[Y\], always, even when X and Y are dependent.
2. **Law of the unconscious statistician:** E\[g(X)\] = Σ g(x) p(x); you never need the distribution of g(X) itself.
3. **Variance of a sum:** Var(X + Y) = Var(X) + Var(Y) + 2Cov(X, Y), where Cov(X, Y) = E\[(X − E X)(Y − E Y)\].
4. **Scaling:** Var(aX + b) = a²Var(X).

For a random vector x, the covariance matrix Σ = E\[(x − μ)(x − μ)ᵀ\] is symmetric and positive semidefinite (Chapter 1), and for any fixed matrix A, Cov(Ax) = AΣAᵀ.

## 3.4 Distributions you must know

| Distribution | Mass or density | Mean | Variance | Where it appears |
| --- | --- | --- | --- | --- |
| Bernoulli(p) | pˣ(1 − p)¹⁻ˣ, x in \{0, 1\} | p | p(1 − p) | Binary labels, logistic regression |
| Binomial(n, p) | C(n, k) pᵏ(1 − p)ⁿ⁻ᵏ | np | np(1 − p) | Number correct on a test set |
| Categorical(p) | pₖ for class k | (one-hot) p | diag(p) − ppᵀ | Softmax outputs, next-token prediction |
| Poisson(λ) | λᵏe⁻λ / k! | λ | λ | Counts of events |
| Uniform(a, b) | 1 / (b − a) | (a + b)/2 | (b − a)²/12 | Initialization, random search |
| Gaussian N(μ, σ²) | see below | μ | σ² | Noise models, VAEs, diffusion |
| Exponential(λ) | λe⁻λˣ, x ≥ 0 | 1/λ | 1/λ² | Waiting times |
| Beta(α, β) | x^(α−1)(1 − x)^(β−1) / B(α, β) | α/(α + β) | αβ / ((α + β)²(α + β + 1)) | Prior on a probability |
| Dirichlet(α) | ∝ Π pₖ^(αₖ−1) on the simplex | αₖ / Σα | see Bishop 2.2 | Prior on a categorical, topic models |

The Gaussian deserves special attention. In one dimension and in d dimensions:

$$
\mathcal{N}(x \mid \mu, \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right), \qquad \mathcal{N}(\mathbf{x} \mid \boldsymbol{\mu}, \Sigma) = \frac{1}{(2\pi)^{d/2} |\Sigma|^{1/2}} \exp\!\left(-\tfrac{1}{2} (\mathbf{x}-\boldsymbol{\mu})^\top \Sigma^{-1} (\mathbf{x}-\boldsymbol{\mu})\right)
$$


Its key properties: affine transformations of Gaussians are Gaussian (Problem 3.8), marginals and conditionals of a joint Gaussian are Gaussian, and among all distributions with a given mean and variance it has the largest entropy (Chapter 5). The **reparameterization trick** writes a sample as x = μ + σε with ε \~ N(0, 1), which moves the randomness into ε so that gradients can flow through μ and σ. This is how variational autoencoders and diffusion models are trained.

## 3.5 The law of large numbers and the central limit theorem

Let X₁, …, Xₙ be independent draws with mean μ and finite variance σ², and let X̄ₙ be their average.

- **Law of large numbers:** X̄ₙ converges to μ as n grows. This is why a minibatch gradient estimates the full gradient, and why Monte Carlo estimates work.
- **Central limit theorem:** √n (X̄ₙ − μ) / σ converges in distribution to N(0, 1), whatever the original distribution.

The practical consequence is the **standard error**: the average of n samples has standard deviation σ/√n. To halve your uncertainty, you need four times as much data. For example, the mean of 100 Uniform(0, 1) draws has standard deviation √(1/12)/10 ≈ 0.029.

## 3.6 Estimation: MLE and MAP

An estimator θ̂ is any function of the data that is meant to approximate an unknown parameter θ. Its bias is E\[θ̂\] − θ, and its mean squared error splits into two parts:

$$
\mathbb{E}\big[(\hat\theta - \theta)^2\big] = \underbrace{\big(\mathbb{E}[\hat\theta] - \theta\big)^2}_{\text{bias}^2} + \underbrace{\operatorname{Var}(\hat\theta)}_{\text{variance}}
$$


*Derivation.* Add and subtract E\[θ̂\] inside the square. The cross term is 2(E\[θ̂\] − θ) E\[θ̂ − E\[θ̂\]\], and the second factor is zero. This is the bias–variance trade-off: regularization deliberately adds bias to cut variance.

**Maximum likelihood estimation (MLE).** Choose the parameters that make the observed data most probable. For independent data, the likelihood is a product, so we maximize its logarithm, which turns the product into a sum:

$$
\hat\theta_{\text{MLE}} = \arg\max_\theta \sum_{i=1}^{n} \log p(x_i \mid \theta) = \arg\min_\theta \Big( -\sum_{i=1}^{n} \log p(x_i \mid \theta) \Big)
$$


The second form is the negative log-likelihood (NLL). Minimizing cross-entropy loss on a classifier is exactly MLE for a categorical model, and minimizing squared error is MLE for a Gaussian noise model (Chapter 6).

**Worked example 3.2 (Bernoulli MLE).** Observe k successes in n trials. The log-likelihood is ℓ(p) = k log p + (n − k) log(1 − p). Setting ℓ′(p) = k/p − (n − k)/(1 − p) = 0 gives k(1 − p) = (n − k)p, so p̂ = k/n. The second derivative is negative, so this is a maximum. The MLE is just the observed frequency.

**Gaussian MLE.** For data x₁, …, xₙ from N(μ, σ²), the NLL is (n/2) log(2πσ²) + Σ(xᵢ − μ)²/(2σ²). Setting derivatives to zero gives μ̂ = x̄ and σ̂² = (1/n)Σ(xᵢ − x̄)². The variance estimate is slightly biased (Problem 3.5), which is why sample variance divides by n − 1.

**Maximum a posteriori (MAP) estimation.** Add a prior and maximize the posterior instead. The evidence P(D) does not depend on θ, so it drops out:

$$
\hat\theta_{\text{MAP}} = \arg\max_\theta \Big( \sum_{i=1}^{n} \log p(x_i \mid \theta) + \log p(\theta) \Big)
$$


The log-prior acts as a regularizer. A Gaussian prior on weights gives L2 regularization (Problem 3.6), and a Laplace prior gives L1.

**Worked example 3.3 (Beta–Bernoulli).** You flip a coin 10 times and see 7 heads. Use the prior Beta(2, 2), a gentle belief that the coin is roughly fair.

1. Posterior ∝ p⁷(1 − p)³ × p¹(1 − p)¹ = p⁸(1 − p)⁴, which is Beta(9, 5). The prior is conjugate: the posterior has the same form, with the counts added.
2. MLE: 7/10 = 0.70.
3. MAP (the mode of Beta(9, 5)): (9 − 1) / (9 + 5 − 2) = 8/12 ≈ 0.667.
4. Posterior mean: 9/14 ≈ 0.643.

The prior pulls the estimate toward 0.5, acting like 2 imaginary extra flips, one head and one tail. As n grows the data dominate and all three estimates converge. Laplace (add-one) smoothing in language models is the posterior mean under a uniform Dirichlet prior.

## 3.7 Confidence intervals and hypothesis tests

**Confidence interval for accuracy.** If a model gets a fraction p̂ correct on n independent test examples, the CLT gives an approximate 95 percent confidence interval:

$$
\hat p \pm 1.96 \sqrt{\frac{\hat p (1 - \hat p)}{n}}
$$


For 85 percent accuracy on 1,000 examples, the standard error is √(0.85 × 0.15 / 1000) ≈ 0.0113, so the interval is about \[0.828, 0.872\]. A 1-point difference between two models on a 1,000-example benchmark is usually noise. For small n or accuracies near 0 or 1, use the Wilson interval instead.

**Hypothesis testing.** State a null hypothesis H₀ (for example, the two models are equally accurate). The p-value is the probability, assuming H₀ is true, of a result at least as extreme as the one observed. Rejecting H₀ when p < α controls the false positive (Type I) rate at α. A p-value is not the probability that H₀ is true, and a small p-value says nothing about whether the effect is large enough to matter. Power is the probability of detecting a real effect, and it grows with n.

**Worked example 3.4 (paired comparison).** Models A and B are scored on the same 1,000 test examples. A gets 870 right and B gets 850. On 40 examples A is right and B is wrong; on 20, B is right and A is wrong; on the rest they agree.

1. *Wrong method:* treat the scores as independent samples. A two-proportion z-test gives z ≈ 1.29 and p ≈ 0.20. Not significant.
2. *Right method:* the examples are shared, so only the disagreements carry information. Under H₀, each of the 60 disagreements is equally likely to favor A or B. McNemar’s test with continuity correction gives χ² = (|40 − 20| − 1)² / 60 = 361/60 ≈ 6.02, with 1 degree of freedom, so p ≈ 0.014. The exact binomial version gives p ≈ 0.013.
3. Pairing removes the variance from examples that both models find easy or hard. The same data go from “no evidence” to “significant at the 5 percent level”.

The general lesson: when you compare models on the same benchmark, use a paired test, such as McNemar’s test, a paired t-test on per-example losses, or a paired bootstrap.

**The bootstrap.** When no formula exists for an estimator’s uncertainty, resample. Draw n examples with replacement from your test set, recompute the metric, repeat B times (1,000 to 10,000), and take the 2.5th and 97.5th percentiles of the results as a 95 percent interval. For a paired comparison, resample examples and recompute the difference between models each time. It works for F1, BLEU, AUC and other metrics that have no simple variance formula.

**Multiple comparisons.** Test 20 prompt variants against a baseline at α = 0.05 when none truly helps, and the chance of at least one false “win” is 1 − 0.95²⁰ ≈ 0.64. The Bonferroni correction tests each at α/m. The Benjamini–Hochberg procedure controls the false discovery rate and is less conservative. Reusing a test set to pick among many models is the same problem in disguise, which is why benchmarks lose their meaning as the field tunes on them.

## 3.8 Where this shows up in AI

- **Losses:** cross-entropy and squared error are negative log-likelihoods.
- **Regularization:** weight decay and dropout have Bayesian readings as priors and approximate posteriors.
- **Generative models:** VAEs, diffusion models and language models are all explicit probability models.
- **Evaluation:** confidence intervals, paired tests and the bootstrap separate real gains from noise.
- **Calibration:** a model’s predicted probabilities should match observed frequencies, which is testable.

## Chapter 3 practice problems

**3.1 (Level 1).** Roll two fair six-sided dice. What is the expected value of the larger of the two?

**3.2 (Level 1).** A content filter flags 95 percent of harmful posts and 3 percent of safe posts. 2 percent of posts are harmful. What fraction of flagged posts are actually harmful?

**3.3 (Level 1).** Derive the MLE for the rate λ of a Poisson distribution, and compute it for the counts 2, 0, 3, 1, 4.

**3.4 (Level 2).** Prove that Var(X + Y) = Var(X) + Var(Y) + 2Cov(X, Y). Use it to show that the mean of n independent variables with variance σ² has variance σ²/n.

**3.5 (Level 2).** Show that the MLE of a Gaussian variance satisfies E\[σ̂²\] = ((n − 1)/n)σ². Compute both the MLE and the unbiased estimate for the data 2, 4, 4, 4, 5, 5, 7, 9.

**3.6 (Level 2).** In linear regression, yᵢ = wᵀxᵢ + εᵢ with εᵢ \~ N(0, σ²). Put the prior w \~ N(0, τ²I) on the weights. Show that the MAP estimate is ridge regression, and find λ.

**3.7 (Level 2).** A model scores 85 percent on 1,000 test examples. Give an approximate 95 percent confidence interval. About how many examples would you need for a margin of ±1 percentage point?

**3.8 (Level 3).** Let x \~ N(μ, Σ) and y = Ax + b. Show that y has mean Aμ + b and covariance AΣAᵀ, and that it is Gaussian. Use this to explain how to sample from N(μ, Σ) given standard normal samples.

**3.9 (Level 3).** Prove that the Bonferroni correction controls the family-wise error rate: if each of m tests is run at level α/m, the probability of at least one false positive is at most α.

## Chapter 3 solutions

**3.1.** P(max ≤ k) = (k/6)², so P(max = k) = (k² − (k − 1)²)/36 = (2k − 1)/36. Then E = Σₖ k(2k − 1)/36 = (1 + 6 + 15 + 28 + 45 + 66)/36 = 161/36 ≈ 4.47.

**3.2.** P(flag) = 0.95 × 0.02 + 0.03 × 0.98 = 0.019 + 0.0294 = 0.0484. P(harmful | flag) = 0.019 / 0.0484 ≈ 0.39. Fewer than 4 in 10 flags are correct, despite a 95 percent detection rate and a 3 percent false positive rate.

**3.3.** The log-likelihood is ℓ(λ) = Σ(kᵢ log λ − λ − log kᵢ!). Setting ℓ′ = Σkᵢ/λ − n = 0 gives λ̂ = (1/n)Σkᵢ, the sample mean. For the data, λ̂ = 10/5 = 2.

**3.4.** Let X̃ = X − E X and Ỹ = Y − E Y. Then Var(X + Y) = E\[(X̃ + Ỹ)²\] = E\[X̃²\] + E\[Ỹ²\] + 2E\[X̃Ỹ\], which is the identity. For independent variables, the covariances are zero, so Var(ΣXᵢ) = nσ². Dividing the sum by n multiplies the variance by 1/n², giving σ²/n.

**3.5.** Write Σ(xᵢ − x̄)² = Σ(xᵢ − μ)² − n(x̄ − μ)². Taking expectations gives nσ² − n(σ²/n) = (n − 1)σ², using Problem 3.4 for Var(x̄). Dividing by n gives E\[σ̂²\] = ((n − 1)/n)σ², so dividing by n − 1 instead removes the bias. For the data, the mean is 40/8 = 5, the squared deviations sum to 9 + 1 + 1 + 1 + 0 + 0 + 4 + 16 = 32, so the MLE is 32/8 = 4 and the unbiased estimate is 32/7 ≈ 4.57.

**3.6.** The negative log-posterior, up to constants, is (1/(2σ²))Σ(yᵢ − wᵀxᵢ)² + (1/(2τ²))‖w‖². Multiplying by 2σ² does not change the minimizer and gives ‖y − Xw‖² + (σ²/τ²)‖w‖². This is ridge regression with λ = σ²/τ². A tighter prior (small τ) or noisier data (large σ) means stronger regularization.

**3.7.** The standard error is √(0.85 × 0.15/1000) ≈ 0.0113, so the interval is 0.85 ± 0.022, or about \[0.828, 0.872\]. For a margin of 0.01, solve 1.96√(0.1275/n) = 0.01, giving n = 1.96² × 0.1275 / 0.0001 ≈ 4,898, so a little under 4,900 examples.

**3.8.** By linearity, E\[y\] = AE\[x\] + b = Aμ + b. Then Cov(y) = E\[A(x − μ)(x − μ)ᵀAᵀ\] = AΣAᵀ. To see that y is Gaussian, use the characteristic function E\[exp(itᵀy)\] = exp(itᵀb) E\[exp(i(Aᵀt)ᵀx)\], which equals exp(itᵀ(Aμ + b) − ½ tᵀAΣAᵀt), the characteristic function of N(Aμ + b, AΣAᵀ). For sampling, factor Σ = LLᵀ (for example by Cholesky decomposition), draw ε \~ N(0, I) and set x = μ + Lε. Its covariance is LILᵀ = Σ. This is the multivariate reparameterization trick.

**3.9.** Let Eᵢ be the event that true null hypothesis i is falsely rejected, so P(Eᵢ) ≤ α/m. By the union bound, P(E₁ or … or Eₘ) ≤ ΣP(Eᵢ) ≤ m(α/m) = α. The bound needs no independence between tests, which is why Bonferroni is safe but often conservative.

## Chapter 3 reading list

- Joseph K. Blitzstein and Jessica Hwang, *Introduction to Probability*, 2nd ed., CRC Press, 2019. The best first course in probability, with many worked problems.
- Larry Wasserman, *All of Statistics: A Concise Course in Statistical Inference*, Springer, 2004. Statistics written for people heading into machine learning.
- Christopher M. Bishop, *Pattern Recognition and Machine Learning*, Springer, 2006, Chapters 1 and 2. Distributions, conjugate priors and the Bayesian view.
- Kevin P. Murphy, *Probabilistic Machine Learning: An Introduction*, MIT Press, 2022, Chapters 2 to 5.
- Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman & Hall, 1993.
- Thomas G. Dietterich, “Approximate statistical tests for comparing supervised classification learning algorithms,” *Neural Computation* 10(7), 1998. The standard reference for McNemar’s test and its alternatives in machine learning.
