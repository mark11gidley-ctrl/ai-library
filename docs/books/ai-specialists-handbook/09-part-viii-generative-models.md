# Part VIII: Generative models


Generative models learn the distribution of their training data so they can produce new samples: images, audio, video, molecules and text. Five families matter, and diffusion and flow-matching models now lead for images, video and audio, while autoregressive transformers lead for text.

## 1. The families at a glance

| Family | Core idea | Strengths | Weaknesses | Key paper |
| --- | --- | --- | --- | --- |
| Autoregressive | Factor p(x) into a product of conditionals, generate one token at a time | Exact likelihood, scales superbly | Sequential, slow sampling | PixelCNN (arXiv:1601.06759); GPT series |
| Variational autoencoder (VAE) | Encoder to a latent distribution, decoder back, trained on a lower bound | Fast sampling, useful latent space | Blurrier samples | Kingma and Welling (arXiv:1312.6114) |
| Generative adversarial network (GAN) | Generator and discriminator in a minimax game | Sharp images, fast sampling | Unstable training, mode collapse | Goodfellow et al. (arXiv:1406.2661) |
| Normalizing flow | Invertible transforms with tractable Jacobians | Exact likelihood | Architectural constraints | RealNVP (arXiv:1605.08803), Glow (arXiv:1807.03039) |
| Diffusion and flow matching | Learn to reverse a gradual noising process, or a velocity field from noise to data | Highest sample quality, stable training, flexible conditioning | Many sampling steps (being reduced) | Ho et al. (arXiv:2006.11239); Lipman et al. (arXiv:2210.02747) |

## 2. Variational autoencoders

A VAE maximizes the evidence lower bound (ELBO): reconstruct the input well while keeping the latent distribution close to a simple prior.

$$
\log p_\theta(x) \ge \mathbb{E}_{q_\phi(z \mid x)}\big[ \log p_\theta(x \mid z) \big] - D_{\mathrm{KL}}\big( q_\phi(z \mid x) \,\Vert\, p(z) \big)
$$


The reparameterization trick, z = μ + σ ⊙ ε with ε drawn from a standard Gaussian, lets gradients flow through sampling. VAEs, and their discrete cousin VQ-VAE (arXiv:1711.00937), now serve mainly as compressors that map images or audio into a compact latent space where other generative models work.

## 3. GANs

The generator G maps noise to samples; the discriminator D tries to tell real from fake. StyleGAN produced the first photorealistic faces (arXiv:1812.04948). GANs are harder to train than diffusion models but remain useful where single-step generation and sharpness matter, and adversarial losses are often added to other models to sharpen outputs.

## 4. Diffusion models

A forward process adds Gaussian noise to data over many steps until only noise remains. A neural network (a U-Net or, increasingly, a diffusion transformer) learns to predict the noise at each step, and sampling runs the process in reverse. The standard training loss is simple:

$$
\mathcal{L} = \mathbb{E}_{x_0, \epsilon, t}\big[ \lVert \epsilon - \epsilon_\theta(x_t, t) \rVert^2 \big], \qquad x_t = \sqrt{\bar{\alpha}_t}\, x_0 + \sqrt{1 - \bar{\alpha}_t}\, \epsilon
$$


**Key developments**

- **Denoising diffusion probabilistic models** (Ho et al., arXiv:2006.11239) and the score-based SDE view (Song et al., arXiv:2011.13456).
- **Faster sampling:** DDIM (arXiv:2010.02502), better ODE solvers, consistency models (arXiv:2303.01469) and distillation to a few steps.
- **Guidance:** classifier-free guidance trades diversity for prompt adherence (Ho and Salimans, arXiv:2207.12598).
- **Latent diffusion:** run diffusion in a VAE’s latent space for efficiency, the basis of Stable Diffusion (Rombach et al., arXiv:2112.10752).
- **Diffusion transformers (DiT)** replace the U-Net with a transformer and scale well (Peebles and Xie, arXiv:2212.09748).
- **Flow matching and rectified flow** learn straight paths from noise to data, simplifying training and sampling (Lipman et al., arXiv:2210.02747; Liu et al., arXiv:2209.03003). Many current image and video models use this formulation.
- **Control:** ControlNet adds spatial conditioning such as edges or poses (arXiv:2302.05543).

## 5. Applications beyond images

- **Video generation** extends diffusion transformers over space and time.
- **Audio and music** use diffusion or autoregressive models over codec tokens.
- **Science:** protein structure prediction and design (AlphaFold 2, Nature 2021; RFdiffusion, Nature 2023; AlphaFold 3, Nature 2024), materials and molecule generation.
- **Discrete diffusion for text** is an active research direction that may allow parallel text generation.

## 6. Evaluating generative models

- **Image quality and diversity:** Fréchet Inception Distance (FID, arXiv:1706.08500), precision and recall for distributions, and CLIP score for prompt alignment. These metrics are imperfect; human preference studies remain the gold standard.
- **Likelihood** (bits per dimension) for models that provide it.
- **Memorization checks:** diffusion models can reproduce training images (Carlini et al., arXiv:2301.13188), which matters for privacy and copyright.

## 7. Responsible use

Generative models enable deepfakes, non-consensual imagery and disinformation. Provenance and watermarking tools, such as C2PA content credentials and SynthID-style watermarks, help but can be removed or forged. Treat dataset licensing, consent and misuse safeguards as part of the engineering work (Part XII).

## Summary

- Autoregressive transformers lead for text; diffusion and flow matching lead for images, video and audio.
- VAEs now mostly provide latent spaces; GANs survive where single-step sharpness matters.
- Evaluate with several metrics plus human judgment, and check for memorization.

## Further reading

- Prince, *Understanding Deep Learning*, chapters 14 to 18 on generative models.
- Bishop and Bishop, *Deep Learning: Foundations and Concepts*, chapters on VAEs, GANs, flows and diffusion.
- Lilian Weng, *What are Diffusion Models?* (2021 blog post, updated).
- Karras et al., *Elucidating the Design Space of Diffusion-Based Generative Models* (arXiv:2206.00364).
