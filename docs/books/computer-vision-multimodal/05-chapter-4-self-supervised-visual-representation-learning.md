# Chapter 4. Self-supervised visual representation learning


Self-supervised learning (SSL) trains visual features from unlabeled images by solving a task whose labels come from the data itself. By 2026 the best SSL encoders, such as DINOv2 and DINOv3, produce features that rival or beat supervised and weakly supervised ones on many dense tasks, and they are the default starting point when labels are scarce.

## 4.1 Three families

1. **Contrastive and instance discrimination:** pull together two augmented views of the same image, push apart other images.
2. **Self-distillation (joint embedding without negatives):** a student matches a slowly updated teacher on different views; collapse is avoided by architecture and centering tricks rather than negatives.
3. **Masked image modelling (MIM):** hide parts of the image and predict the missing pixels, tokens or features.

A fourth line, **joint-embedding predictive architectures** (JEPA), predicts the representation of masked regions in feature space rather than pixel space.

## 4.2 Contrastive learning

The InfoNCE loss for an anchor embedding z\_i, its positive z\_j and a set of negatives, with cosine similarity sim and temperature τ, is:

$$
\mathcal{L}_i = -\log \frac{\exp(\mathrm{sim}(z_i, z_j)/\tau)}{\sum_{k \neq i} \exp(\mathrm{sim}(z_i, z_k)/\tau)}
$$


Minimizing it maximizes a lower bound on the mutual information between views (van den Oord et al., 2018).

- **SimCLR** (Chen et al., ICML 2020): two random augmentations per image, a projection head, and in-batch negatives. Strong augmentation (crop plus colour jitter) is essential; large batches (4,096 or more) help.
- **MoCo** (He et al., CVPR 2020) keeps a queue of negatives encoded by a momentum (exponential moving average) encoder, decoupling the number of negatives from batch size. MoCo v3 (Chen et al., ICCV 2021) applied the idea to ViTs.
- **Augmentations define invariance.** Whatever the augmentation changes, the representation learns to ignore. Heavy colour jitter, for example, harms tasks where colour matters, such as some medical and remote-sensing problems.

**Worked example: the role of temperature.** Suppose an anchor has cosine similarity 0.9 with its positive and 0.5 with each of 255 negatives. At τ = 0.1 the positive’s logit is 9 and each negative’s is 5: the loss is −log(e⁹ / (e⁹ + 255e⁵)) ≈ −log(8103 / (8103 + 37,847)) ≈ 1.73. At τ = 1.0 the logits are 0.9 and 0.5 and the loss is about 5.15, with nearly flat gradients across negatives. Low temperature focuses learning on hard negatives; too low makes training unstable.

## 4.3 Self-distillation without negatives

- **BYOL** (Grill et al., NeurIPS 2020): an online network with a predictor head regresses the output of an EMA target network. No negatives, yet no collapse in practice.
- **SimSiam** (Chen and He, CVPR 2021): shows a stop-gradient on one branch is the essential ingredient.
- **DINO** (Caron et al., ICCV 2021): student and EMA teacher output softmax distributions over K prototypes; the student matches the teacher across global and local crops. Teacher outputs are centered and sharpened to prevent collapse. DINO ViTs produce attention maps that segment objects without supervision.
- **iBOT** (Zhou et al., ICLR 2022): adds a masked patch-level self-distillation loss to DINO.
- **DINOv2** (Oquab et al., TMLR 2024): scales iBOT-style training to a curated, deduplicated set of 142M images, with a ViT-g teacher distilled into smaller models. Its frozen features work well for classification, segmentation, depth and retrieval with only linear heads.
- **DINOv3** (Siméoni et al., arXiv:2508.10104, August 2025): scales the approach to a roughly 7-billion-parameter ViT trained on about 1.7 billion curated images and introduces *Gram anchoring*, a loss that keeps patch-feature similarity structure stable during long training, which otherwise degrades dense features. It reports strong frozen-backbone results on dense tasks, releases a suite of distilled ViT and ConvNeXt models, and includes a study of satellite imagery. (Figures from the paper’s abstract; check the paper before quoting exact numbers.)

## 4.4 Masked image modelling

- **BEiT** (Bao et al., ICLR 2022): predicts discrete visual tokens from a pretrained tokenizer for masked patches.
- **MAE** (He et al., CVPR 2022): masks 75% of patches, encodes only the visible 25% with a ViT, and a lightweight decoder reconstructs pixels. Because the encoder sees only a quarter of the tokens, pretraining is about 3× or more faster. MAE features need fine-tuning (they are weaker under linear probing) but fine-tune extremely well.
- **SimMIM** (Xie et al., CVPR 2022): a simpler variant with a linear prediction head.
- **Feature targets.** Predicting CLIP or teacher features instead of pixels (MaskFeat, EVA) gives more semantic representations.

The MAE reconstruction loss is the mean squared error on masked patches only, usually on per-patch normalized pixels:

$$
\mathcal{L}_{MAE} = \frac{1}{|\mathcal{M}|} \sum_{i \in \mathcal{M}} \lVert \hat{x}_i - \mathrm{norm}(x_i) \rVert_2^2
$$


## 4.5 Joint-embedding predictive architectures

**I-JEPA** (Assran et al., CVPR 2023) predicts the target encoder’s features for several large masked blocks from a context block, without hand-crafted augmentations. Predicting in representation space lets the model ignore unpredictable pixel detail. **V-JEPA** (Bardes et al., 2024) and **V-JEPA 2** (Assran et al., arXiv:2506.09985, June 2025) extend this to video; V-JEPA 2 was pretrained on over a million hours of internet video and, with a small amount of robot interaction data, was used for zero-shot planning in robotic manipulation (see Chapter 7).

## 4.6 Evaluating SSL representations

| Protocol | What it measures | Caveat |
| --- | --- | --- |
| Linear probe | Linear separability of frozen features | Favours contrastive and distillation methods over MAE |
| k-NN classification | Neighbourhood structure, no training | Sensitive to feature normalization |
| Full fine-tuning | Quality as an initialization | Hides differences under strong recipes |
| Frozen dense probes (segmentation, depth) | Spatial quality of patch features | Head design affects ranking |
| Low-shot transfer (1% or 10% labels) | Label efficiency | High variance; report several seeds |

## 4.7 Practical guidance

1. If a public DINOv2 or DINOv3 checkpoint covers your domain reasonably, try frozen features with a linear or small head first; it is cheap and often strong.
2. For a very different domain (microscopy, radiology, SAR, industrial X-ray), continue SSL pretraining on in-domain unlabeled data before fine-tuning.
3. Choose augmentations that respect domain invariances: do not flip chest X-rays horizontally if laterality matters.
4. Curate pretraining data: deduplication and balanced retrieval-based curation, as in DINOv2, matter as much as raw size.

## Chapter summary

- Contrastive methods learn invariance to augmentations; InfoNCE and temperature are the key controls.
- Self-distillation (BYOL, DINO) avoids negatives; DINOv2 and DINOv3 are the strongest general-purpose frozen encoders.
- MAE-style masking is compute-efficient and fine-tunes well; feature-target variants are more semantic.
- JEPA predicts in feature space and extends naturally to video world models.
- Evaluate with several protocols; linear probing alone misleads.

## Reading list

- Chen, T. et al. “A Simple Framework for Contrastive Learning of Visual Representations.” *ICML*, 2020.
- He, K. et al. “Momentum Contrast for Unsupervised Visual Representation Learning.” *CVPR*, 2020.
- Caron, M. et al. “Emerging Properties in Self-Supervised Vision Transformers.” *ICCV*, 2021.
- He, K. et al. “Masked Autoencoders Are Scalable Vision Learners.” *CVPR*, 2022.
- Oquab, M. et al. “DINOv2: Learning Robust Visual Features without Supervision.” *TMLR*, 2024.
- Siméoni, O. et al. “DINOv3.” [arXiv:2508.10104](https://arxiv.org/abs/2508.10104), 2025.
- Assran, M. et al. “Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture.” *CVPR*, 2023.
