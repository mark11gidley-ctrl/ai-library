# Chapter 10. Contrastive vision-language pretraining


Contrastive vision-language pretraining learns a shared embedding space for images and text from web-scale image–caption pairs. CLIP (2021) showed that this weak, noisy supervision yields zero-shot classifiers, robust features and the vision encoders used inside most vision-language models today.

## 10.1 The CLIP objective

CLIP (Radford et al., ICML 2021) trains an image encoder f and a text encoder g on a batch of N image–text pairs. With L2-normalized embeddings u\_i = f(x\_i) and v\_j = g(t\_j) and a learned temperature τ, the logits are s\_ij = u\_i·v\_j / τ. The loss is a symmetric cross-entropy that asks each image to pick its own caption among N, and each caption to pick its own image:

$$
\mathcal{L}_{CLIP} = -\frac{1}{2N} \sum_{i=1}^{N} \left[ \log \frac{e^{s_{ii}}}{\sum_{j} e^{s_{ij}}} + \log \frac{e^{s_{ii}}}{\sum_{j} e^{s_{ji}}} \right]
$$


CLIP was trained on 400 million pairs (the WIT dataset) with batches of 32,768. Its zero-shot ImageNet accuracy (76.2% for the largest ViT-L/14@336 model) matched a fully supervised ResNet-50 without seeing any ImageNet labels, and it was markedly more robust under distribution shifts such as ImageNet-Sketch and ImageNet-R.

## 10.2 Zero-shot classification and prompt engineering

To classify with CLIP, embed each class name in a template (“a photo of a \{class\}.”), compute cosine similarity with the image embedding, and take the argmax. Averaging embeddings over many templates (prompt ensembling) improves accuracy by a few points. Learned prompts (CoOp, Zhou et al., IJCV 2022) and lightweight adapters improve few-shot transfer but can reduce out-of-distribution robustness.

**Worked example.** An image embedding u has cosine similarities 0.31, 0.27 and 0.22 with the text embeddings for “dog”, “wolf” and “cat”. With CLIP’s learned logit scale of 100 (τ = 0.01), the logits are 31, 27 and 22, and the softmax probabilities are about 0.982, 0.018 and 0.0001. Small differences in cosine similarity become confident predictions, so calibrate before using CLIP probabilities as confidence scores.

## 10.3 Successors and improvements

| Model | Change | Effect |
| --- | --- | --- |
| ALIGN (Jia et al., ICML 2021) | 1.8B noisy alt-text pairs, minimal filtering | Scale compensates for noise |
| OpenCLIP and LAION-5B (Schuhmann et al., NeurIPS 2022; Cherti et al., CVPR 2023) | Open reproduction on open data | Reproducible scaling laws for contrastive models |
| LiT (Zhai et al., CVPR 2022) | Freeze a pretrained image tower, train only text | Cheaper, strong zero-shot |
| CoCa (Yu et al., 2022) | Adds a captioning decoder loss | Better generative and retrieval transfer |
| SigLIP (Zhai et al., ICCV 2023) | Pairwise sigmoid loss instead of softmax | No global normalization across the batch; efficient and strong at smaller batches |
| EVA-CLIP (Sun et al., 2023) | MIM-pretrained encoder, improved recipe | Strong open CLIP models |
| DFN (Fang et al., ICLR 2024) | Learned data filtering networks | Data quality beats data quantity |
| MetaCLIP (Xu et al., ICLR 2024) | Transparent, metadata-balanced curation | Reproduces CLIP’s data distribution openly |
| SigLIP 2 (Tschannen et al., arXiv:2502.14786, 2025) | Adds captioning, self-distillation and masked prediction; multilingual; native aspect ratio variant | Better dense features and localization; common VLM vision tower |

The SigLIP loss treats each image–text pair as an independent binary classification, with label z\_ij = 1 for matching pairs and −1 otherwise, and learned temperature t and bias b:

$$
\mathcal{L}_{SigLIP} = -\frac{1}{N} \sum_{i=1}^{N} \sum_{j=1}^{N} \log \sigma\big( z_{ij} ( t\, u_i \cdot v_j + b ) \big)
$$


## 10.4 What contrastive models are good and bad at

**Good at:** zero-shot classification over open vocabularies, image–text retrieval, robust global features, serving as the vision tower of a VLM, filtering and curating datasets, and scoring text–image alignment.

**Bad at:**

- **Compositionality and binding.** CLIP often treats text as a bag of words; “a horse riding an astronaut” and “an astronaut riding a horse” embed similarly. Benchmarks such as Winoground (Thrush et al., CVPR 2022) and ARO (Yuksekgonul et al., ICLR 2023) expose this.
- **Counting, spatial relations and negation.**
- **Dense, pixel-level tasks** without adaptation, because the training signal is global.
- **Text in images** at small sizes, unless trained with OCR-heavy data.
- **Bias.** Web alt-text carries social biases and geographic skew; CLIP-based filtering propagates them into downstream datasets.

## 10.5 Practical guidance

1. For retrieval and zero-shot classification, start with a strong open SigLIP 2 or OpenCLIP checkpoint at the largest size your latency allows.
2. Evaluate zero-shot accuracy on your own class names; rewrite ambiguous names (“crane” the bird versus the machine).
3. For a fixed label set with some labelled data, a linear probe on frozen features often beats zero-shot by a wide margin; fine-tuning with methods such as WiSE-FT (Wortsman et al., CVPR 2022) preserves robustness.
4. Never use raw softmax probabilities as calibrated confidences.

## Chapter summary

- CLIP aligns image and text embeddings with a symmetric InfoNCE loss over large batches of web pairs.
- Zero-shot classification works by comparing image embeddings with prompted class-name embeddings.
- SigLIP’s sigmoid loss and better data curation (DFN, MetaCLIP) improved efficiency and quality; SigLIP 2 is a common VLM vision tower.
- Contrastive models struggle with composition, counting, spatial relations and fine text.

## Reading list

- Radford, A. et al. “Learning Transferable Visual Models From Natural Language Supervision.” *ICML*, 2021.
- Jia, C. et al. “Scaling Up Visual and Vision-Language Representation Learning With Noisy Text Supervision.” *ICML*, 2021.
- Zhai, X. et al. “Sigmoid Loss for Language Image Pre-Training.” *ICCV*, 2023.
- Cherti, M. et al. “Reproducible scaling laws for contrastive language-image learning.” *CVPR*, 2023.
- Tschannen, M. et al. “SigLIP 2: Multilingual Vision-Language Encoders with Improved Semantic Understanding, Localization, and Dense Features.” arXiv:2502.14786, 2025.
- Thrush, T. et al. “Winoground: Probing Vision and Language Models for Visio-Linguistic Compositionality.” *CVPR*, 2022.
