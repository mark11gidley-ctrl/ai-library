# Chapter 3. Vision transformers


The Vision Transformer (ViT) treats an image as a sequence of patches and applies a standard transformer encoder. With enough data or strong pretraining it matches or beats CNNs, and its uniform token interface is what made today’s vision-language models possible.

## 3.1 From image to tokens

An H×W×C image is cut into non-overlapping P×P patches, giving N = HW / P² tokens. Each patch is flattened and linearly projected to dimension D (equivalent to a P×P convolution with stride P). A learnable \[CLS\] token and position embeddings are added:

$$
\mathbf{z}_0 = [\mathbf{x}_{cls};\, \mathbf{x}_p^1 E;\, \dots;\, \mathbf{x}_p^N E] + E_{pos}, \qquad E \in \mathbb{R}^{(P^2 C) \times D}
$$


Each of L layers applies pre-norm multi-head self-attention and an MLP with residual connections. Self-attention over N tokens costs O(N²D) time and O(N²) memory per head, the central scaling problem for high-resolution vision.

**Worked example: token counts.** A 224×224 image with 16×16 patches gives 196 tokens. At 448×448 it gives 784 tokens and the attention matrix grows 16×. At 1024×1024 with 16×16 patches, N = 4,096 and the attention matrix per head has about 16.8 million entries. This is why detection and segmentation backbones use windowed attention, token merging or convolutional stems, and why VLMs compress visual tokens (Chapter 11).

## 3.2 What ViT taught the field

Dosovitskiy et al. (ICLR 2021) found ViT underperforms ResNets when trained on ImageNet-1k alone but overtakes them when pretrained on 14M to 300M images. Weaker inductive bias means more data or better recipes are needed. DeiT (Touvron et al., ICML 2021) closed much of the gap on ImageNet-1k alone with heavy augmentation, regularization and distillation from a CNN teacher.

## 3.3 Major variants

| Model | Core change | Best used for |
| --- | --- | --- |
| ViT (Dosovitskiy et al., 2021) | Plain patch transformer, global attention | Large-scale pretraining, VLM encoders |
| DeiT (Touvron et al., 2021) | Data-efficient recipe, distillation token | Training on moderate data |
| Swin Transformer (Liu et al., ICCV 2021) | Shifted local windows, hierarchical stages | Dense prediction, detection backbones |
| PVT (Wang et al., 2021) | Pyramid with spatial-reduction attention | Dense prediction at lower cost |
| CaiT, DeiT III (Touvron et al.) | Deeper training recipes, LayerScale | Strong supervised baselines |
| MaxViT (Tu et al., ECCV 2022) | Blocked local plus dilated global attention | Mixed local and global context |
| ViTDet (Li et al., ECCV 2022) | Plain ViT backbone with simple feature pyramid | Detection with MAE-pretrained ViTs |
| Hiera (Ryali et al., ICML 2023) | Hierarchical ViT stripped of extras, MAE-pretrained | Fast hierarchical backbone (used by SAM 2) |
| EVA, EVA-02 (Fang et al., 2023) | Masked image modelling toward CLIP features | Strong general-purpose encoders |
| SigLIP / SigLIP 2 (Zhai et al., 2023; Tschannen et al., 2025) | ViT trained with a sigmoid image-text loss | VLM vision towers |

## 3.4 Positional information

- **Learned absolute embeddings** (original ViT) must be interpolated when resolution changes, which degrades accuracy without fine-tuning.
- **Relative position biases** (Swin) add a learned bias indexed by relative offset inside each window.
- **2D rotary embeddings (RoPE)** rotate query and key vectors by position-dependent angles along both axes; they extrapolate better to new resolutions and are common in 2024 to 2026 vision encoders and VLMs.
- **Native-resolution processing.** NaViT (Dehghani et al., NeurIPS 2023) packs patches from images of different sizes and aspect ratios into one sequence, avoiding resizing and padding. Many current VLM encoders adopt a variant of this idea.

## 3.5 Making ViTs efficient

- **Windowed and hierarchical attention** (Swin, Hiera) reduces cost to roughly linear in N.
- **Token merging and pruning.** ToMe (Bolya et al., ICLR 2023) merges similar tokens between layers, giving about 2× throughput on ViT-L with small accuracy loss, without retraining.
- **FlashAttention** (Dao et al., 2022; later versions) is an exact, IO-aware attention kernel that makes long visual sequences practical on GPUs.
- **Registers.** Darcet et al. (ICLR 2024) found large ViTs create high-norm artefact tokens in background regions; adding a few extra learnable “register” tokens removes them and improves dense features.

## 3.6 CNN or ViT? A decision guide

1. **Small labelled dataset, no good pretrained ViT for the domain:** start with a pretrained ConvNeXt or EfficientNet.
2. **Access to a strong self-supervised or CLIP-style ViT:** fine-tune or linear-probe it; this is usually the best accuracy per engineering hour.
3. **Dense, high-resolution tasks:** hierarchical backbones (Swin, Hiera, ConvNeXt) or a plain ViT with windowed attention and a feature pyramid.
4. **Edge deployment under 10 ms:** efficient CNNs or mobile hybrids, benchmarked on the target chip, not on a desktop GPU.
5. **Feeding a language model:** a ViT, because the patch-token interface plugs directly into the LLM sequence.

## Chapter summary

- ViT tokenizes images into patches; attention cost grows quadratically with token count.
- ViTs need more data or stronger recipes than CNNs, but scale and transfer better.
- Hierarchical, windowed and token-merging designs adapt transformers to dense, high-resolution tasks.
- RoPE and native-resolution packing handle variable image sizes; registers fix attention artefacts.
- Choose by data, resolution, latency budget and whether the output feeds a language model.

## Reading list

- Dosovitskiy, A. et al. “An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale.” *ICLR*, 2021.
- Touvron, H. et al. “Training data-efficient image transformers & distillation through attention.” *ICML*, 2021.
- Liu, Z. et al. “Swin Transformer: Hierarchical Vision Transformer using Shifted Windows.” *ICCV*, 2021.
- Dehghani, M. et al. “Patch n’ Pack: NaViT, a Vision Transformer for any Aspect Ratio and Resolution.” *NeurIPS*, 2023.
- Bolya, D. et al. “Token Merging: Your ViT But Faster.” *ICLR*, 2023.
- Darcet, T. et al. “Vision Transformers Need Registers.” *ICLR*, 2024.
