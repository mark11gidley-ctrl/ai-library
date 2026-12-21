# Chapter 5: Information theory


Information theory gives AI its most common loss function and its most common way of comparing distributions. Cross-entropy trains nearly every classifier and language model, KL divergence appears in variational autoencoders, reinforcement learning from human feedback and knowledge distillation, and mutual information underpins contrastive representation learning. This chapter builds all three from one idea: surprise.

## 5.1 Intuition

An event that was certain tells you nothing when it happens; a rare event tells you a lot. Information theory turns this into a number. Entropy is the average surprise of a distribution, which equals the shortest average code length needed to describe its outcomes. Cross-entropy is the average code length if you use a code designed for the wrong distribution, and KL divergence is the extra cost of that mistake. Training a model by minimizing cross-entropy means teaching it to be as little surprised by real data as possible.

## 5.2 Information and entropy

The information content (surprisal) of an outcome with probability p is −log p. It is 0 for a certain event and grows as p shrinks, and the information of two independent events adds up, which is why the logarithm is the right choice. With log₂ the unit is bits; with the natural log it is nats (1 nat ≈ 1.443 bits).

The **entropy** of a discrete distribution is its expected surprisal:

$$
H(X) = -\sum_x p(x) \log p(x) = \mathbb{E}_{x \sim p}\big[-\log p(x)\big]
$$


Properties to remember: H ≥ 0; H = 0 only for a certain outcome; and for K outcomes H ≤ log K, with equality only for the uniform distribution (Problem 5.4). Shannon’s source coding theorem gives entropy its operational meaning: no lossless code can use fewer than H bits per symbol on average, and codes can get arbitrarily close.

**Worked example 5.1.**

1. A fair coin: H = −(0.5 log₂ 0.5 + 0.5 log₂ 0.5) = 1 bit.
2. A fair six-sided die: H = log₂ 6 ≈ 2.585 bits.
3. A coin with P(heads) = 0.9: H = −(0.9 log₂ 0.9 + 0.1 log₂ 0.1) ≈ 0.469 bits. It is predictable, so on average it carries less than half a bit per flip.

For continuous variables, the differential entropy is h(X) = −∫ p(x) log p(x) dx. Unlike discrete entropy it can be negative, but differences and KL divergences behave well. For a Gaussian, h = ½ log(2πeσ²): entropy grows with the log of the spread.

## 5.3 Joint entropy, conditional entropy and mutual information

For two variables, the joint entropy H(X, Y) is the entropy of the pair, and the conditional entropy H(Y | X) = −Σ p(x, y) log p(y | x) is the average uncertainty left in Y once X is known. They obey the chain rule H(X, Y) = H(X) + H(Y | X).

**Mutual information** is how much knowing one variable reduces uncertainty about the other:

$$
I(X; Y) = H(X) - H(X \mid Y) = H(X) + H(Y) - H(X, Y) = \sum_{x, y} p(x, y) \log \frac{p(x, y)}{p(x)\, p(y)}
$$


It is symmetric, always ≥ 0, and zero exactly when X and Y are independent (Problem 5.7). Unlike correlation, it detects any kind of dependence, not only linear dependence.

**Worked example 5.2.** The joint distribution of X and Y (rows are X = 0, 1; columns are Y = 0, 1) is \[\[0.3, 0.2\], \[0.1, 0.4\]\].

1. Marginals: p(X) = (0.5, 0.5) and p(Y) = (0.4, 0.6).
2. H(X) = 1 bit and H(Y) = −(0.4 log₂ 0.4 + 0.6 log₂ 0.6) ≈ 0.971 bits.
3. H(X, Y) = −(0.3 log₂ 0.3 + 0.2 log₂ 0.2 + 0.1 log₂ 0.1 + 0.4 log₂ 0.4) ≈ 1.846 bits.
4. I(X; Y) = 1 + 0.971 − 1.846 ≈ 0.125 bits. Knowing X removes about 0.125 of Y’s 0.971 bits of uncertainty.

**Data processing inequality.** If X → Y → Z form a Markov chain (Z depends on X only through Y), then I(X; Z) ≤ I(X; Y). No processing of Y, however clever, can create information about X that Y did not contain. Each layer of a network can only keep or lose information about its input.

## 5.4 Cross-entropy and KL divergence

For a true distribution p and a model q over the same outcomes:

$$
H(p, q) = -\sum_x p(x) \log q(x), \qquad D_{\mathrm{KL}}(p \,\|\, q) = \sum_x p(x) \log \frac{p(x)}{q(x)}, \qquad H(p, q) = H(p) + D_{\mathrm{KL}}(p \,\|\, q)
$$


The identity on the right is the key: cross-entropy equals the irreducible entropy of the data plus the KL penalty for using q instead of p. Since H(p) does not depend on the model, minimizing cross-entropy and minimizing KL divergence from the data are the same thing.

**Gibbs’ inequality: KL divergence is never negative.** The function −log is convex, so Jensen’s inequality, E\[φ(Z)\] ≥ φ(E\[Z\]) for convex φ, gives:

$$
D_{\mathrm{KL}}(p \,\|\, q) = \mathbb{E}_{p}\left[ -\log \frac{q(x)}{p(x)} \right] \ge -\log \mathbb{E}_{p}\left[ \frac{q(x)}{p(x)} \right] = -\log \sum_x q(x) = -\log 1 = 0
$$


Equality holds only when q = p. So KL behaves like a distance, but it is not one: it is not symmetric and does not satisfy the triangle inequality.

**Worked example 5.3.** Let P = (0.5, 0.5) and Q = (0.9, 0.1), in nats.

1. D\_KL(P ‖ Q) = 0.5 log(0.5/0.9) + 0.5 log(0.5/0.1) = 0.5(−0.588) + 0.5(1.609) ≈ 0.511.
2. D\_KL(Q ‖ P) = 0.9 log(0.9/0.5) + 0.1 log(0.1/0.5) = 0.9(0.588) + 0.1(−1.609) ≈ 0.368.
3. Check the identity: H(P, Q) = −(0.5 log 0.9 + 0.5 log 0.1) ≈ 1.204, and H(P) + D\_KL(P ‖ Q) = 0.693 + 0.511 = 1.204.

**Forward versus reverse KL.** The asymmetry matters when choosing an objective. Forward KL, D\_KL(p ‖ q), averages over p, so it punishes q heavily wherever p > 0 but q ≈ 0. A model trained this way spreads out to cover every mode of the data (mode-covering); maximum likelihood is forward KL. Reverse KL, D\_KL(q ‖ p), averages over q, so it punishes q for putting mass where p has little. A model trained this way locks onto one mode (mode-seeking); variational inference and the KL penalty in RLHF are reverse KL, which is one reason fine-tuned models become less diverse.

## 5.5 Cross-entropy as a training loss

Given training data drawn from p\_data, the average negative log-likelihood of a model qθ is the cross-entropy between the empirical data distribution and the model:

$$
-\frac{1}{N} \sum_{i=1}^{N} \log q_\theta(y_i \mid \mathbf{x}_i) \approx H(p_{\text{data}}, q_\theta) = H(p_{\text{data}}) + D_{\mathrm{KL}}(p_{\text{data}} \,\|\, q_\theta)
$$


So three views of training coincide: maximum likelihood, minimizing cross-entropy, and minimizing forward KL from the data. The loss can never go below H(p\_data), the inherent unpredictability of the data. A language model’s loss plateauing well above zero does not mean it is failing; text is genuinely uncertain.

**Perplexity.** Language models report perplexity, the exponential of the per-token cross-entropy in nats (or 2 to the power of the cross-entropy in bits):

$$
\mathrm{PPL} = \exp\Big( -\frac{1}{T} \sum_{t=1}^{T} \log q_\theta(w_t \mid w_{<t}) \Big)
$$


A perplexity of k means the model is, on average, as uncertain as if it were choosing uniformly among k tokens. Perplexities are comparable only between models that use the same tokenizer, because a different tokenizer changes how many tokens the same text becomes. Bits per byte or bits per character avoids that problem.

## 5.6 KL between Gaussians and the evidence lower bound

For univariate Gaussians, the KL divergence has a closed form (Problem 5.5):

$$
D_{\mathrm{KL}}\big(\mathcal{N}(\mu_1, \sigma_1^2) \,\|\, \mathcal{N}(\mu_2, \sigma_2^2)\big) = \log \frac{\sigma_2}{\sigma_1} + \frac{\sigma_1^2 + (\mu_1 - \mu_2)^2}{2 \sigma_2^2} - \frac{1}{2}
$$


The case used in every variational autoencoder (VAE) is a diagonal Gaussian q = N(μ, diag(σ²)) against the standard normal prior N(0, I):

$$
D_{\mathrm{KL}}\big(q \,\|\, \mathcal{N}(\mathbf{0}, I)\big) = \frac{1}{2} \sum_{j=1}^{d} \left( \sigma_j^2 + \mu_j^2 - 1 - \log \sigma_j^2 \right)
$$


**The evidence lower bound (ELBO).** A latent-variable model generates x from a hidden z, so p(x) = ∫ p(x | z) p(z) dz, which is usually intractable. Introduce any approximate posterior q(z | x). Then (Problem 5.8):

$$
\log p(\mathbf{x}) = \underbrace{\mathbb{E}_{q(\mathbf{z} \mid \mathbf{x})}\big[\log p(\mathbf{x} \mid \mathbf{z})\big] - D_{\mathrm{KL}}\big(q(\mathbf{z} \mid \mathbf{x}) \,\|\, p(\mathbf{z})\big)}_{\text{ELBO}} + D_{\mathrm{KL}}\big(q(\mathbf{z} \mid \mathbf{x}) \,\|\, p(\mathbf{z} \mid \mathbf{x})\big)
$$


The last term is ≥ 0, so the ELBO is a lower bound on the log-likelihood. Maximizing it both fits the data (the reconstruction term) and keeps the approximate posterior close to the prior (the KL term). The VAE maximizes the ELBO with gradient descent, using the reparameterization trick from Chapter 3 to differentiate through the sampling of z. Diffusion models (Chapter 6) are trained with an ELBO too.

## 5.7 Maximum entropy and mutual information in practice

**Maximum entropy principle.** Among all distributions consistent with what you know, choose the one with the largest entropy, because it assumes nothing more. With no constraints on K outcomes, this gives the uniform distribution. With a known mean and variance on the real line, it gives the Gaussian. With constraints on the expected values of features, it gives p(i) ∝ exp(λᵀf(i)), the softmax and exponential family form (Problem 5.9). This is a principled reason why softmax outputs and Gaussian noise assumptions appear everywhere.

**Mutual information in representation learning.** Contrastive methods such as CPC and CLIP train an encoder to tell a matching pair apart from N − 1 mismatched ones, with a softmax cross-entropy called the InfoNCE loss. Oord, Li and Vinyals showed that I(X; Y) ≥ log N − L\_InfoNCE, so minimizing the loss maximizes a lower bound on the mutual information between the paired views. The bound can never exceed log N, which is one reason contrastive learning benefits from large batches.

## Chapter 5 practice problems

**5.1 (Level 1).** Compute, in bits, the entropy of a fair six-sided die and of a coin with P(heads) = 0.9. Which has more uncertainty per outcome, and by how much?

**5.2 (Level 1).** For P = (0.5, 0.5) and Q = (0.9, 0.1), compute D\_KL(P ‖ Q) and D\_KL(Q ‖ P) in nats, and verify that H(P, Q) = H(P) + D\_KL(P ‖ Q).

**5.3 (Level 1).** A language model assigns probabilities 0.5, 0.25, 0.125 and 0.5 to the four tokens of a sentence. Compute its cross-entropy in bits per token and its perplexity.

**5.4 (Level 2).** Use a Lagrange multiplier to show that the maximum-entropy distribution on K outcomes is uniform, with entropy log K.

**5.5 (Level 2).** Derive the KL divergence between N(μ₁, σ₁²) and N(μ₂, σ₂²). Evaluate it for N(1, 4) against N(0, 1).

**5.6 (Level 2).** A VAE encoder outputs μ = (0.5, −1) and σ² = (1, 0.25) for one input. Compute the KL term against N(0, I).

**5.7 (Level 2).** Show that I(X; Y) = D\_KL(p(x, y) ‖ p(x)p(y)). Conclude that I(X; Y) ≥ 0 with equality exactly when X and Y are independent, and that conditioning cannot increase entropy on average: H(X | Y) ≤ H(X).

**5.8 (Level 3).** Derive the ELBO decomposition of log p(x) given in Section 5.6.

**5.9 (Level 3).** Find the distribution p on outcomes 1, …, K that maximizes entropy subject to Σpᵢ = 1 and Σpᵢfᵢ = c for given feature values fᵢ. Show it has the softmax form, and identify what plays the role of the logits.

## Chapter 5 solutions

**5.1.** The die has H = log₂ 6 ≈ 2.585 bits. The biased coin has H = −0.9 log₂ 0.9 − 0.1 log₂ 0.1 ≈ 0.137 + 0.332 = 0.469 bits. The die carries about 2.1 more bits of uncertainty per outcome, roughly 5.5 times as much.

**5.2.** As in Worked example 5.3: D\_KL(P ‖ Q) ≈ 0.511 nats and D\_KL(Q ‖ P) ≈ 0.368 nats, which differ. H(P) = log 2 ≈ 0.693 and H(P, Q) = −0.5(log 0.9 + log 0.1) ≈ 0.5(0.105 + 2.303) = 1.204 = 0.693 + 0.511.

**5.3.** The surprisals in bits are 1, 2, 3 and 1, so the cross-entropy is 7/4 = 1.75 bits per token. The perplexity is 2¹·⁷⁵ ≈ 3.36. The model is about as uncertain as a uniform choice among 3.36 tokens.

**5.4.** Maximize −Σpᵢ log pᵢ subject to Σpᵢ = 1. The Lagrangian is −Σpᵢ log pᵢ + λ(Σpᵢ − 1). Setting ∂/∂pᵢ = −log pᵢ − 1 + λ = 0 gives pᵢ = e^(λ−1), the same for every i, so pᵢ = 1/K. Entropy is concave, so this stationary point is the maximum, and H = −Σ(1/K) log(1/K) = log K.

**5.5.** D\_KL = E\_p\[log p(x) − log q(x)\]. With p = N(μ₁, σ₁²) and q = N(μ₂, σ₂²):

$$
\log p(x) - \log q(x) = \log \frac{\sigma_2}{\sigma_1} - \frac{(x - \mu_1)^2}{2\sigma_1^2} + \frac{(x - \mu_2)^2}{2\sigma_2^2}
$$


Under p, E\[(x − μ₁)²\] = σ₁² and E\[(x − μ₂)²\] = σ₁² + (μ₁ − μ₂)². Substituting gives log(σ₂/σ₁) − 1/2 + (σ₁² + (μ₁ − μ₂)²)/(2σ₂²), the formula in Section 5.6. For N(1, 4) against N(0, 1): log(1/2) + (4 + 1)/2 − 1/2 = −0.693 + 2 = 1.307 nats.

**5.6.** Dimension 1: 1 + 0.25 − 1 − log 1 = 0.25. Dimension 2: 0.25 + 1 − 1 − log 0.25 = 0.25 + 1.386 = 1.636. The KL term is ½(0.25 + 1.636) ≈ 0.943 nats. Most of it comes from the second dimension, whose variance of 0.25 is much narrower than the prior’s.

**5.7.** I(X; Y) = H(X) + H(Y) − H(X, Y) = Σ p(x, y)\[−log p(x) − log p(y) + log p(x, y)\] = Σ p(x, y) log(p(x, y)/(p(x)p(y))), which is the stated KL divergence. Gibbs’ inequality makes it ≥ 0, with equality exactly when p(x, y) = p(x)p(y), that is, independence. Since I(X; Y) = H(X) − H(X | Y) ≥ 0, we get H(X | Y) ≤ H(X). A specific observation can increase uncertainty, but on average information never hurts.

**5.8.** By Bayes’ rule, p(z | x) = p(x | z)p(z)/p(x), so log p(x) = log p(x | z) + log p(z) − log p(z | x) for every z. Add and subtract log q(z | x), then take the expectation under q(z | x); the left side does not depend on z:

$$
\log p(\mathbf{x}) = \mathbb{E}_q\big[\log p(\mathbf{x} \mid \mathbf{z})\big] + \mathbb{E}_q\left[\log \frac{p(\mathbf{z})}{q(\mathbf{z} \mid \mathbf{x})}\right] + \mathbb{E}_q\left[\log \frac{q(\mathbf{z} \mid \mathbf{x})}{p(\mathbf{z} \mid \mathbf{x})}\right]
$$


The middle term is −D\_KL(q(z | x) ‖ p(z)) and the last term is D\_KL(q(z | x) ‖ p(z | x)), giving the decomposition. Since the last KL is ≥ 0, log p(x) ≥ ELBO, with equality when q equals the true posterior.

**5.9.** The Lagrangian is −Σpᵢ log pᵢ + α(Σpᵢ − 1) + β(Σpᵢfᵢ − c). Setting the derivative in pᵢ to zero gives −log pᵢ − 1 + α + βfᵢ = 0, so pᵢ ∝ exp(βfᵢ). Normalizing gives pᵢ = exp(βfᵢ)/Σⱼ exp(βfⱼ), which is a softmax with logits βfᵢ. The multiplier β is chosen so that the mean constraint holds; in physics it is the inverse temperature, which is exactly the temperature parameter used when sampling from language models. With several constraints the logits become λᵀf(i), a linear function of features, which is the multinomial logistic regression model.

## Chapter 5 reading list

- Thomas M. Cover and Joy A. Thomas, *Elements of Information Theory*, 2nd ed., Wiley, 2006. The standard graduate text.
- David J. C. MacKay, *Information Theory, Inference, and Learning Algorithms*, Cambridge University Press, 2003. Connects information theory directly to machine learning; free online from the author.
- Claude E. Shannon, “A mathematical theory of communication,” *Bell System Technical Journal* 27, 1948. The founding paper, still readable.
- Diederik P. Kingma and Max Welling, “Auto-encoding variational Bayes,” *ICLR*, 2014. The VAE, the ELBO and the reparameterization trick.
- Aaron van den Oord, Yazhe Li and Oriol Vinyals, “Representation learning with contrastive predictive coding,” arXiv:1807.03748, 2018. The InfoNCE bound.
- E. T. Jaynes, “Information theory and statistical mechanics,” *Physical Review* 106(4), 1957. The maximum entropy principle.
