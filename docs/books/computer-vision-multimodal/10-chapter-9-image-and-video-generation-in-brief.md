# Chapter 9. Image and video generation in brief


Generative models matter to a perception specialist for three reasons: they power synthetic training data, their internal features are useful for perception (as Marigold showed for depth), and the same architectures now unify understanding and generation in multimodal models. This chapter gives the essentials; a full treatment would need its own book.

## 9.1 The model families

| Family | Idea | Strength | Weakness |
| --- | --- | --- | --- |
| VAE (Kingma and Welling, 2014) | Encoder–decoder trained with a variational lower bound | Stable, gives a latent space | Blurry samples alone; now used mainly as the latent autoencoder for diffusion |
| GAN (Goodfellow et al., 2014) | Generator and discriminator in a minimax game | Very sharp, fast single-step sampling (StyleGAN, Karras et al., 2019–2021) | Unstable training, mode collapse, weak text control |
| Diffusion (Ho et al., 2020; Song et al., 2021) | Learn to reverse gradual noising | High quality and diversity, flexible conditioning | Many sampling steps (mitigated by distillation) |
| Flow matching / rectified flow (Lipman et al., 2023; Liu et al., 2023) | Learn a velocity field transporting noise to data along near-straight paths | Simpler objective, fewer steps | Same compute class as diffusion |
| Autoregressive over visual tokens | Predict discrete image tokens one at a time or scale by scale | Shares machinery with LLMs | Slow sequential decoding; VAR (Tian et al., NeurIPS 2024) predicts coarse-to-fine scales to speed this up |

## 9.2 Diffusion in three equations

The forward process adds Gaussian noise under a schedule ᾱ\_t, giving a closed form for any step:

$$
x_t = \sqrt{\bar{\alpha}_t}\, x_0 + \sqrt{1 - \bar{\alpha}_t}\, \epsilon, \qquad \epsilon \sim \mathcal{N}(0, I)
$$


A network ε\_θ is trained to predict the noise (the DDPM “simple” loss of Ho et al., 2020):

$$
\mathcal{L} = \mathbb{E}_{x_0, \epsilon, t} \left[ \lVert \epsilon - \epsilon_\theta(x_t, t, c) \rVert^2 \right]
$$


At sampling time, **classifier-free guidance** (Ho and Salimans, 2022) combines conditional and unconditional predictions with guidance scale w to trade diversity for prompt adherence:

$$
\tilde{\epsilon} = \epsilon_\theta(x_t, \varnothing) + w \left( \epsilon_\theta(x_t, c) - \epsilon_\theta(x_t, \varnothing) \right)
$$


## 9.3 Architectures that made it practical

- **Latent diffusion** (Rombach et al., CVPR 2022): run diffusion in the compressed latent space of an autoencoder (typically 8× downsampled), making high-resolution generation affordable. This is the basis of Stable Diffusion.
- **U-Net to transformer.** The Diffusion Transformer (DiT; Peebles and Xie, ICCV 2023) replaced the U-Net with a ViT over latent patches and showed clean scaling with compute. Stable Diffusion 3 (Esser et al., ICML 2024) combined rectified flow with a multimodal DiT; most 2025–2026 image and video models are transformer-based.
- **Fast sampling:** DDIM (Song et al., ICLR 2021), consistency models (Song et al., ICML 2023) and adversarial or distribution-matching distillation reduce sampling to a few steps.
- **Control:** ControlNet (Zhang et al., ICCV 2023) adds spatial conditioning (edges, depth, pose) to a frozen model; adapters such as IP-Adapter condition on reference images.

## 9.4 Video generation

Video diffusion models denoise space-time latents, usually with a 3D-causal video autoencoder and a transformer over space-time patches. OpenAI’s Sora technical report (February 2024) popularized the “spacetime patches” framing; since then Google’s Veo models, OpenAI’s Sora 2 (2025), and open-weight models such as HunyuanVideo (Tencent, 2024) and Wan (Alibaba, 2025) have pushed duration, physical plausibility and synchronized audio. Product capabilities change monthly, so check vendor documentation for current limits. Video generators are increasingly studied as **world models** for robotics and driving simulation (Chapter 15), but they still violate physics and object permanence in ways that matter for safety-critical training data.

## 9.5 Evaluation and responsible use

- **FID** (Heusel et al., 2017) compares Inception feature statistics between real and generated images; lower is better but it is biased by sample size and feature extractor. CLIP score measures text–image alignment. Human preference studies and model-based judges are now standard alongside these.
- **Synthetic data for perception:** useful for rare classes and edge cases, but domain gap persists. Always validate on real data, and mix rather than replace.
- **Provenance:** C2PA content credentials and invisible watermarks (for example Google’s SynthID) help label generated media; neither is robust to all transformations.
- **Misuse:** non-consensual imagery and deceptive media are the main harms; see the companion *AI Safety and Governance* volume for policy and mitigation.

## Chapter summary

- Diffusion and flow matching dominate; know the forward process, the noise-prediction loss and classifier-free guidance.
- Latent diffusion and diffusion transformers made high-resolution generation practical and scalable.
- Video generation uses space-time latents and transformers; it is moving toward world modelling but is not yet physically reliable.
- Generated data helps perception only when validated on real data.

## Reading list

- Ho, J., Jain, A. and Abbeel, P. “Denoising Diffusion Probabilistic Models.” *NeurIPS*, 2020.
- Rombach, R. et al. “High-Resolution Image Synthesis with Latent Diffusion Models.” *CVPR*, 2022.
- Ho, J. and Salimans, T. “Classifier-Free Diffusion Guidance.” arXiv:2207.12598, 2022.
- Peebles, W. and Xie, S. “Scalable Diffusion Models with Transformers.” *ICCV*, 2023.
- Lipman, Y. et al. “Flow Matching for Generative Modeling.” *ICLR*, 2023.
- Esser, P. et al. “Scaling Rectified Flow Transformers for High-Resolution Image Synthesis.” *ICML*, 2024.
