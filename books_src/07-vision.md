# Computer Vision and Multimodal AI: A Practitioner’s Guide

Dec 19, 2026 · @Mark Gidley

## Preface

This book teaches how machines see: from the physics of a single pixel to vision-language models that read documents, ground phrases in images and act in the physical world. It is written for engineers and researchers who will specialize in computer vision or multimodal AI and need both the durable foundations and a working map of the 2026 state of the art.

### Who it is for

- Machine learning engineers moving into perception, robotics, medical imaging, AR or autonomous systems.
- Graduate students and researchers who want one coherent reference before reading the primary literature.
- Technical leads who must choose architectures, datasets, metrics and deployment targets.

### Prerequisites

You should be comfortable with linear algebra, probability, gradient-based optimization and PyTorch-style deep learning. The companion volumes cover these in depth: *Mathematics for AI* (the workbook), *The AI Specialist’s Handbook* (the broad field map), *Building AI Systems* (production engineering), *Large Language Models in Depth* (transformers and language modelling), *AI Research Methods* (experiment design and statistics) and *AI Safety and Governance*. This book assumes the transformer is familiar and does not re-derive attention from scratch.

### How the book is organised

1. **Foundations (Chapters 1 to 4):** image formation, convolutional networks, vision transformers and self-supervised representation learning.
2. **Core perception tasks (Chapters 5 to 8):** detection, segmentation, video and 3D vision.
3. **Generation and language (Chapters 9 to 11):** generative models in brief, contrastive vision-language pretraining and modern vision-language models.
4. **Practice (Chapters 12 to 14):** evaluation, edge deployment and three application domains.
5. **Frontier (Chapter 15):** where the field stands at the end of 2026 and the open problems worth working on.

Each chapter ends with a summary and a short reading list of primary sources. Equations are given where they carry the idea; worked examples show the numbers.

### A note on sources

Every paper cited is a real, published work, identified by authors, year and venue or arXiv number. Claims about systems released in 2025 and 2026 were checked against public sources at the time of writing and are flagged where details could not be independently confirmed. Benchmarks saturate and leaderboards move quickly, so treat any specific score as a snapshot and check the current figure before relying on it.

### Three ideas to carry through the book

- **Inductive bias trades against data.** Convolutions encode locality and translation equivariance; transformers encode little and learn more from scale. Most design choices in vision are a point on this curve.
- **Representation first, task second.** The strongest systems learn general visual features from large unlabeled or weakly labelled data, then adapt cheaply to each task.
- **Evaluation is part of the model.** A metric that does not match the deployment condition will select the wrong model. Chapter 12 treats this as engineering, not bookkeeping.

## Chapter 1. Image formation and classical vision foundations

An image is a sampled, quantized projection of light from a 3D scene onto a 2D sensor. Every learned vision model inherits the assumptions and failure modes of that process, so a specialist must understand it before trusting a network’s output.

### 1.1 The pinhole camera

The pinhole model maps a 3D point in world coordinates to a pixel through a rigid transform (extrinsics) and a projection (intrinsics). In homogeneous coordinates:

```latex
\lambda \begin{bmatrix} u \\ v \\ 1 \end{bmatrix} = \underbrace{\begin{bmatrix} f_x & s & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}}_{K} \; \underbrace{\begin{bmatrix} R & \mathbf{t} \end{bmatrix}}_{\text{extrinsics}} \begin{bmatrix} X \\ Y \\ Z \\ 1 \end{bmatrix}
```

Here f\_x and f\_y are focal lengths in pixels, (c\_x, c\_y) is the principal point, s is skew (almost always 0), R is a 3×3 rotation and t a translation. The scalar λ equals the point’s depth in the camera frame, which is exactly the information projection destroys.

**Worked example.** A camera has f\_x = f\_y = 800 px, principal point (640, 360), and sits at the world origin looking down the +Z axis (R = I, t = 0). A point at (0.5 m, −0.2 m, 4 m) projects to u = 800 × 0.5 / 4 + 640 = 740 and v = 800 × (−0.2) / 4 + 360 = 320. Move the point to 8 m and it lands at (690, 340): halving apparent size with doubled distance is the depth ambiguity that monocular depth networks (Chapter 8) must learn to resolve from context.

### 1.2 Lenses, distortion and calibration

Real lenses add radial and tangential distortion. The common Brown–Conrady model warps normalized coordinates with r² = x² + y²:

```latex
x_d = x\,(1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + 2p_1 xy + p_2(r^2 + 2x^2)
```

with the analogous expression for y. Calibration estimates K, the distortion coefficients and per-view extrinsics from images of a known pattern, usually by Zhang’s method (Zhang, 2000). Wide-angle and fisheye lenses used in cars and headsets need dedicated models such as Kannala–Brandt. An uncalibrated or wrongly calibrated camera silently corrupts every downstream geometric estimate.

### 1.3 Sampling, sensors and colour

- **Sampling and aliasing.** A sensor samples a continuous signal. Frequencies above half the sampling rate (the Nyquist limit) fold back as aliasing, which is why naive strided downsampling in CNNs harms shift invariance (Zhang, 2019, “Making Convolutional Networks Shift-Invariant Again”).
- **Colour filter arrays.** Most sensors capture one colour per pixel through a Bayer mosaic; demosaicing interpolates the rest. The image a model sees is already heavily processed by the camera’s image signal processor (ISP): white balance, denoising, tone mapping, sharpening and compression.
- **Gamma and colour spaces.** sRGB values are non-linear in light intensity. Physically based operations (blending, exposure, relighting) belong in linear space; most networks are trained on sRGB and are sensitive to ISP differences between cameras, a frequent cause of domain shift in deployment.
- **Quantization and compression.** 8-bit values and JPEG block artefacts are part of the training distribution. Models trained on clean images can fail on heavily compressed or low-light inputs.

### 1.4 Filtering and convolution

Linear filtering slides a kernel over the image. Discrete 2D convolution of image I with kernel k is:

```latex
(I * k)(x, y) = \sum_{i}\sum_{j} I(x - i,\, y - j)\, k(i, j)
```

Gaussian kernels blur and suppress noise; derivative kernels (Sobel, Scharr) estimate gradients; Laplacian-of-Gaussian kernels respond to blobs. Building a Gaussian pyramid by repeated blur-and-subsample gives a multi-scale representation, the ancestor of feature pyramid networks (Chapter 5). Deep learning frameworks implement cross-correlation and call it convolution; the difference is a kernel flip that learning absorbs.

### 1.5 Edges, corners and local features

- **Canny edge detection** (Canny, 1986): smooth, compute gradient magnitude and direction, thin by non-maximum suppression, then link with hysteresis thresholds.
- **Harris corners** (Harris and Stephens, 1988): use the structure tensor M = Σ w(x,y) ∇I ∇Iᵀ; corners have two large eigenvalues, scored by det(M) − κ·trace(M)².
- **SIFT** (Lowe, 2004): scale-space extrema of the difference of Gaussians, an orientation assignment and a 128-dimensional histogram of gradients. SIFT dominated matching for a decade and is still a strong baseline. ORB (Rublee et al., 2011) trades accuracy for speed with binary descriptors.
- **Learned features.** SuperPoint (DeTone et al., 2018) and the matcher SuperGlue (Sarlin et al., 2020), followed by LightGlue (Lindenberger et al., 2023) and dense matchers such as LoFTR (Sun et al., 2021), now outperform hand-crafted pipelines in most matching benchmarks.

### 1.6 Geometry from correspondences

Two views of a planar scene, or two views from a purely rotating camera, are related by a 3×3 homography H with x′ \~ Hx, estimated from four or more point matches by the direct linear transform. Two views of a general scene are related by the fundamental matrix F with x′ᵀ F x = 0, or by the essential matrix E = \[t\]ₓR when intrinsics are known. Because real matches contain outliers, these models are fit inside **RANSAC** (Fischler and Bolles, 1981): repeatedly fit a minimal sample, count inliers, keep the best.

**Worked example: how many RANSAC iterations?** With inlier ratio w, sample size s and desired success probability p, the number of iterations is N = log(1 − p) / log(1 − wˢ). For a homography (s = 4), w = 0.5 and p = 0.99, N = log(0.01) / log(1 − 0.0625) ≈ 72. For the 8-point fundamental matrix at the same inlier ratio, N ≈ 1,177, which is why minimal 5-point and 7-point solvers matter.

### 1.7 Motion and optical flow

Optical flow assigns each pixel a 2D displacement between frames. The brightness constancy assumption I(x + u, y + v, t + 1) = I(x, y, t), linearized, gives one equation per pixel in two unknowns: I\_x u + I\_y v + I\_t = 0. Lucas–Kanade (1981) resolves this by assuming constant flow in a window; Horn–Schunck (1981) adds a global smoothness term. Learned methods, notably RAFT (Teed and Deng, 2020), iteratively refine flow over an all-pairs correlation volume and are the standard reference point.

### 1.8 Why classical vision still matters

Classical geometry gives exact answers where learning gives estimates. Production systems in robotics, AR and mapping still combine learned features with calibrated cameras, RANSAC, bundle adjustment and Kalman filtering. A specialist who can only fine-tune networks will struggle to debug a drifting SLAM system or a mis-registered medical scan.

### Chapter summary

- Projection loses depth; intrinsics, extrinsics and distortion define the camera and must be calibrated.
- The ISP, sampling, gamma and compression shape the input distribution and cause much of real-world domain shift.
- Convolution, pyramids, edges and local features are the conceptual ancestors of CNN components.
- Homographies, epipolar geometry and RANSAC recover structure from correspondences; know the iteration count formula.
- Optical flow rests on brightness constancy; RAFT is the modern learned baseline.

### Reading list

- Hartley, R. and Zisserman, A. *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004.
- Szeliski, R. *Computer Vision: Algorithms and Applications*, 2nd ed., Springer, 2022 (free online edition).
- Zhang, Z. “A flexible new technique for camera calibration.” *IEEE TPAMI*, 2000.
- Lowe, D. “Distinctive image features from scale-invariant keypoints.” *IJCV*, 2004.
- Fischler, M. and Bolles, R. “Random sample consensus.” *Communications of the ACM*, 1981.
- Teed, Z. and Deng, J. “RAFT: Recurrent All-Pairs Field Transforms for Optical Flow.” *ECCV*, 2020.
- Sarlin, P.-E. et al. “SuperGlue: Learning Feature Matching with Graph Neural Networks.” *CVPR*, 2020.

## Chapter 2. Convolutional neural networks and key architectures

Convolutional networks turned vision from feature engineering into representation learning. Their two built-in assumptions, locality and weight sharing, make them data-efficient and fast, and they remain the default backbone wherever latency, memory or small datasets dominate.

### 2.1 The convolutional layer

A convolutional layer with C\_in input channels, C\_out output channels and a k×k kernel has C\_out × C\_in × k² weights plus C\_out biases, regardless of image size. For input size H×W, padding p, stride s and dilation d, the output spatial size is:

```latex
H_{out} = \left\lfloor \frac{H + 2p - d(k-1) - 1}{s} \right\rfloor + 1
```

Convolution is translation-equivariant: shifting the input shifts the feature map. Pooling and striding add approximate local invariance. The **receptive field** of a unit grows with depth; for a stack of layers with kernel k\_l and stride s\_l, the receptive field is r\_L = 1 + Σ\_l (k\_l − 1) ∏\_{i\<l} s\_i. The *effective* receptive field is much smaller and roughly Gaussian (Luo et al., NeurIPS 2016), which motivates explicit global context modules.

**Worked example: parameters and FLOPs.** A 3×3 convolution from 256 to 256 channels on a 56×56 map has 256 × 256 × 9 ≈ 590k weights and about 590k × 56 × 56 ≈ 1.85 billion multiply-accumulates (MACs). A depthwise separable version (3×3 depthwise, then 1×1 pointwise) needs 256 × 9 + 256 × 256 ≈ 67.8k weights and about 0.21 billion MACs: an 8.7× reduction, the core trick behind MobileNet.

### 2.2 Normalization, activation and regularization

- **Batch normalization** (Ioffe and Szegedy, 2015) normalizes each channel over the batch, then applies a learned scale and shift. It stabilizes training but behaves differently at test time and breaks with very small batches. Group normalization (Wu and He, 2018) and layer normalization avoid the batch dependence.
- **Activations:** ReLU is the standard; GELU and SiLU (Swish) are common in modern designs.
- **Regularization and augmentation:** weight decay, dropout, stochastic depth (Huang et al., 2016), label smoothing, Mixup (Zhang et al., 2018), CutMix (Yun et al., 2019), RandAugment (Cubuk et al., 2020). Augmentation policy often matters as much as architecture when comparing models.

### 2.3 The architectural lineage

| Year | Architecture | Key idea | Why it mattered |
| --- | --- | --- | --- |
| 1998 | LeNet-5 (LeCun et al.) | Conv + pool + fully connected, trained end to end | Proof of concept on digits |
| 2012 | AlexNet (Krizhevsky et al.) | ReLU, dropout, GPU training, data augmentation | Won ILSVRC 2012 by a wide margin; started the deep learning era |
| 2014 | VGG (Simonyan and Zisserman) | Deep stacks of 3×3 convolutions | Showed depth with small kernels works |
| 2014 | GoogLeNet / Inception (Szegedy et al.) | Parallel multi-scale branches, 1×1 bottlenecks | Accuracy at low compute |
| 2015 | ResNet (He et al.) | Residual connections y = x + F(x) | Made 100+ layer networks trainable; still a universal baseline |
| 2016 | DenseNet (Huang et al.) | Concatenate all earlier feature maps | Feature reuse, parameter efficiency |
| 2017 | MobileNet, ShuffleNet | Depthwise separable and grouped convolutions | Mobile-scale vision |
| 2017 | SENet (Hu et al.) | Channel attention by squeeze-and-excitation | Cheap accuracy gain, widely reused |
| 2019 | EfficientNet (Tan and Le) | Compound scaling of depth, width and resolution, found by NAS | Strong accuracy per FLOP |
| 2020 | RegNet (Radosavovic et al.) | Design spaces with simple, regular rules | Fast on real hardware |
| 2022 | ConvNeXt (Liu et al.) | Modernised ResNet using transformer-era training and design | Matched Swin Transformer at similar compute |
| 2023 | ConvNeXt V2 (Woo et al.) | Fully convolutional masked autoencoder pretraining | CNNs benefit from self-supervision too |

### 2.4 Residual learning in one equation

A residual block computes y = x + F(x; W). The gradient with respect to x is I + ∂F/∂x, so an identity path always carries signal back through depth. Pre-activation ordering (He et al., ECCV 2016) puts normalization and activation inside F, keeping the identity path clean. This single idea is shared by every modern transformer.

### 2.5 Why CNNs are still relevant in 2026

- **Data efficiency:** with fewer than about a million labelled images and no strong pretrained model, a CNN usually beats a ViT trained from scratch.
- **Hardware friendliness:** convolutions map well to mobile NPUs, DSPs and microcontrollers; attention at high resolution is costlier in memory.
- **High-resolution dense tasks:** segmentation, super-resolution and low-level restoration still frequently use convolutional encoders or hybrids.
- **Hybrids:** many production backbones mix convolution stems or early stages with attention later (e.g. CoAtNet, Dai et al., 2021; MobileViT, Mehta and Rastegari, 2022; FastViT, Vasu et al., 2023).

The ConvNeXt result is the key lesson: much of the gap once attributed to attention came from training recipes, augmentation and macro-design. Compare architectures only under matched recipes.

### 2.6 Training a CNN classifier well: a checklist

1. Start from a pretrained checkpoint whenever one exists for a similar domain.
2. Use AdamW or SGD with momentum, cosine learning rate decay and linear warmup.
3. Apply RandAugment or TrivialAugment, Mixup/CutMix and label smoothing for classification.
4. Track calibration (expected calibration error) as well as accuracy.
5. Evaluate at the deployment resolution and on a held-out set from the deployment camera.
6. Check robustness on corrupted inputs (ImageNet-C style; Hendrycks and Dietterich, ICLR 2019).

### Chapter summary

- Convolution gives locality, weight sharing and equivariance; know the output-size and receptive-field formulas.
- Residual connections enable depth and are the most reused idea in deep learning.
- Efficiency tricks (depthwise separable convolutions, bottlenecks, compound scaling) define mobile vision.
- ConvNeXt showed that recipes and design details explain much of the CNN versus transformer gap.
- CNNs and hybrids remain the right choice for small data, tight latency and edge hardware.

### Reading list

- Krizhevsky, A., Sutskever, I. and Hinton, G. “ImageNet Classification with Deep Convolutional Neural Networks.” *NeurIPS*, 2012.
- He, K., Zhang, X., Ren, S. and Sun, J. “Deep Residual Learning for Image Recognition.” *CVPR*, 2016.
- Howard, A. et al. “MobileNets.” arXiv:1704.04861, 2017; Sandler, M. et al. “MobileNetV2.” *CVPR*, 2018.
- Tan, M. and Le, Q. “EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks.” *ICML*, 2019.
- Liu, Z. et al. “A ConvNet for the 2020s.” *CVPR*, 2022.
- Woo, S. et al. “ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders.” *CVPR*, 2023.

## Chapter 3. Vision transformers

The Vision Transformer (ViT) treats an image as a sequence of patches and applies a standard transformer encoder. With enough data or strong pretraining it matches or beats CNNs, and its uniform token interface is what made today’s vision-language models possible.

### 3.1 From image to tokens

An H×W×C image is cut into non-overlapping P×P patches, giving N = HW / P² tokens. Each patch is flattened and linearly projected to dimension D (equivalent to a P×P convolution with stride P). A learnable \[CLS\] token and position embeddings are added:

```latex
\mathbf{z}_0 = [\mathbf{x}_{cls};\, \mathbf{x}_p^1 E;\, \dots;\, \mathbf{x}_p^N E] + E_{pos}, \qquad E \in \mathbb{R}^{(P^2 C) \times D}
```

Each of L layers applies pre-norm multi-head self-attention and an MLP with residual connections. Self-attention over N tokens costs O(N²D) time and O(N²) memory per head, the central scaling problem for high-resolution vision.

**Worked example: token counts.** A 224×224 image with 16×16 patches gives 196 tokens. At 448×448 it gives 784 tokens and the attention matrix grows 16×. At 1024×1024 with 16×16 patches, N = 4,096 and the attention matrix per head has about 16.8 million entries. This is why detection and segmentation backbones use windowed attention, token merging or convolutional stems, and why VLMs compress visual tokens (Chapter 11).

### 3.2 What ViT taught the field

Dosovitskiy et al. (ICLR 2021) found ViT underperforms ResNets when trained on ImageNet-1k alone but overtakes them when pretrained on 14M to 300M images. Weaker inductive bias means more data or better recipes are needed. DeiT (Touvron et al., ICML 2021) closed much of the gap on ImageNet-1k alone with heavy augmentation, regularization and distillation from a CNN teacher.

### 3.3 Major variants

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

### 3.4 Positional information

- **Learned absolute embeddings** (original ViT) must be interpolated when resolution changes, which degrades accuracy without fine-tuning.
- **Relative position biases** (Swin) add a learned bias indexed by relative offset inside each window.
- **2D rotary embeddings (RoPE)** rotate query and key vectors by position-dependent angles along both axes; they extrapolate better to new resolutions and are common in 2024 to 2026 vision encoders and VLMs.
- **Native-resolution processing.** NaViT (Dehghani et al., NeurIPS 2023) packs patches from images of different sizes and aspect ratios into one sequence, avoiding resizing and padding. Many current VLM encoders adopt a variant of this idea.

### 3.5 Making ViTs efficient

- **Windowed and hierarchical attention** (Swin, Hiera) reduces cost to roughly linear in N.
- **Token merging and pruning.** ToMe (Bolya et al., ICLR 2023) merges similar tokens between layers, giving about 2× throughput on ViT-L with small accuracy loss, without retraining.
- **FlashAttention** (Dao et al., 2022; later versions) is an exact, IO-aware attention kernel that makes long visual sequences practical on GPUs.
- **Registers.** Darcet et al. (ICLR 2024) found large ViTs create high-norm artefact tokens in background regions; adding a few extra learnable “register” tokens removes them and improves dense features.

### 3.6 CNN or ViT? A decision guide

1. **Small labelled dataset, no good pretrained ViT for the domain:** start with a pretrained ConvNeXt or EfficientNet.
2. **Access to a strong self-supervised or CLIP-style ViT:** fine-tune or linear-probe it; this is usually the best accuracy per engineering hour.
3. **Dense, high-resolution tasks:** hierarchical backbones (Swin, Hiera, ConvNeXt) or a plain ViT with windowed attention and a feature pyramid.
4. **Edge deployment under 10 ms:** efficient CNNs or mobile hybrids, benchmarked on the target chip, not on a desktop GPU.
5. **Feeding a language model:** a ViT, because the patch-token interface plugs directly into the LLM sequence.

### Chapter summary

- ViT tokenizes images into patches; attention cost grows quadratically with token count.
- ViTs need more data or stronger recipes than CNNs, but scale and transfer better.
- Hierarchical, windowed and token-merging designs adapt transformers to dense, high-resolution tasks.
- RoPE and native-resolution packing handle variable image sizes; registers fix attention artefacts.
- Choose by data, resolution, latency budget and whether the output feeds a language model.

### Reading list

- Dosovitskiy, A. et al. “An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale.” *ICLR*, 2021.
- Touvron, H. et al. “Training data-efficient image transformers & distillation through attention.” *ICML*, 2021.
- Liu, Z. et al. “Swin Transformer: Hierarchical Vision Transformer using Shifted Windows.” *ICCV*, 2021.
- Dehghani, M. et al. “Patch n’ Pack: NaViT, a Vision Transformer for any Aspect Ratio and Resolution.” *NeurIPS*, 2023.
- Bolya, D. et al. “Token Merging: Your ViT But Faster.” *ICLR*, 2023.
- Darcet, T. et al. “Vision Transformers Need Registers.” *ICLR*, 2024.

## Chapter 4. Self-supervised visual representation learning

Self-supervised learning (SSL) trains visual features from unlabeled images by solving a task whose labels come from the data itself. By 2026 the best SSL encoders, such as DINOv2 and DINOv3, produce features that rival or beat supervised and weakly supervised ones on many dense tasks, and they are the default starting point when labels are scarce.

### 4.1 Three families

1. **Contrastive and instance discrimination:** pull together two augmented views of the same image, push apart other images.
2. **Self-distillation (joint embedding without negatives):** a student matches a slowly updated teacher on different views; collapse is avoided by architecture and centering tricks rather than negatives.
3. **Masked image modelling (MIM):** hide parts of the image and predict the missing pixels, tokens or features.

A fourth line, **joint-embedding predictive architectures** (JEPA), predicts the representation of masked regions in feature space rather than pixel space.

### 4.2 Contrastive learning

The InfoNCE loss for an anchor embedding z\_i, its positive z\_j and a set of negatives, with cosine similarity sim and temperature τ, is:

```latex
\mathcal{L}_i = -\log \frac{\exp(\mathrm{sim}(z_i, z_j)/\tau)}{\sum_{k \neq i} \exp(\mathrm{sim}(z_i, z_k)/\tau)}
```

Minimizing it maximizes a lower bound on the mutual information between views (van den Oord et al., 2018).

- **SimCLR** (Chen et al., ICML 2020): two random augmentations per image, a projection head, and in-batch negatives. Strong augmentation (crop plus colour jitter) is essential; large batches (4,096 or more) help.
- **MoCo** (He et al., CVPR 2020) keeps a queue of negatives encoded by a momentum (exponential moving average) encoder, decoupling the number of negatives from batch size. MoCo v3 (Chen et al., ICCV 2021) applied the idea to ViTs.
- **Augmentations define invariance.** Whatever the augmentation changes, the representation learns to ignore. Heavy colour jitter, for example, harms tasks where colour matters, such as some medical and remote-sensing problems.

**Worked example: the role of temperature.** Suppose an anchor has cosine similarity 0.9 with its positive and 0.5 with each of 255 negatives. At τ = 0.1 the positive’s logit is 9 and each negative’s is 5: the loss is −log(e⁹ / (e⁹ + 255e⁵)) ≈ −log(8103 / (8103 + 37,847)) ≈ 1.73. At τ = 1.0 the logits are 0.9 and 0.5 and the loss is about 5.15, with nearly flat gradients across negatives. Low temperature focuses learning on hard negatives; too low makes training unstable.

### 4.3 Self-distillation without negatives

- **BYOL** (Grill et al., NeurIPS 2020): an online network with a predictor head regresses the output of an EMA target network. No negatives, yet no collapse in practice.
- **SimSiam** (Chen and He, CVPR 2021): shows a stop-gradient on one branch is the essential ingredient.
- **DINO** (Caron et al., ICCV 2021): student and EMA teacher output softmax distributions over K prototypes; the student matches the teacher across global and local crops. Teacher outputs are centered and sharpened to prevent collapse. DINO ViTs produce attention maps that segment objects without supervision.
- **iBOT** (Zhou et al., ICLR 2022): adds a masked patch-level self-distillation loss to DINO.
- **DINOv2** (Oquab et al., TMLR 2024): scales iBOT-style training to a curated, deduplicated set of 142M images, with a ViT-g teacher distilled into smaller models. Its frozen features work well for classification, segmentation, depth and retrieval with only linear heads.
- **DINOv3** (Siméoni et al., arXiv:2508.10104, August 2025): scales the approach to a roughly 7-billion-parameter ViT trained on about 1.7 billion curated images and introduces *Gram anchoring*, a loss that keeps patch-feature similarity structure stable during long training, which otherwise degrades dense features. It reports strong frozen-backbone results on dense tasks, releases a suite of distilled ViT and ConvNeXt models, and includes a study of satellite imagery. (Figures from the paper’s abstract; check the paper before quoting exact numbers.)

### 4.4 Masked image modelling

- **BEiT** (Bao et al., ICLR 2022): predicts discrete visual tokens from a pretrained tokenizer for masked patches.
- **MAE** (He et al., CVPR 2022): masks 75% of patches, encodes only the visible 25% with a ViT, and a lightweight decoder reconstructs pixels. Because the encoder sees only a quarter of the tokens, pretraining is about 3× or more faster. MAE features need fine-tuning (they are weaker under linear probing) but fine-tune extremely well.
- **SimMIM** (Xie et al., CVPR 2022): a simpler variant with a linear prediction head.
- **Feature targets.** Predicting CLIP or teacher features instead of pixels (MaskFeat, EVA) gives more semantic representations.

The MAE reconstruction loss is the mean squared error on masked patches only, usually on per-patch normalized pixels:

```latex
\mathcal{L}_{MAE} = \frac{1}{|\mathcal{M}|} \sum_{i \in \mathcal{M}} \lVert \hat{x}_i - \mathrm{norm}(x_i) \rVert_2^2
```

### 4.5 Joint-embedding predictive architectures

**I-JEPA** (Assran et al., CVPR 2023) predicts the target encoder’s features for several large masked blocks from a context block, without hand-crafted augmentations. Predicting in representation space lets the model ignore unpredictable pixel detail. **V-JEPA** (Bardes et al., 2024) and **V-JEPA 2** (Assran et al., arXiv:2506.09985, June 2025) extend this to video; V-JEPA 2 was pretrained on over a million hours of internet video and, with a small amount of robot interaction data, was used for zero-shot planning in robotic manipulation (see Chapter 7).

### 4.6 Evaluating SSL representations

| Protocol | What it measures | Caveat |
| --- | --- | --- |
| Linear probe | Linear separability of frozen features | Favours contrastive and distillation methods over MAE |
| k-NN classification | Neighbourhood structure, no training | Sensitive to feature normalization |
| Full fine-tuning | Quality as an initialization | Hides differences under strong recipes |
| Frozen dense probes (segmentation, depth) | Spatial quality of patch features | Head design affects ranking |
| Low-shot transfer (1% or 10% labels) | Label efficiency | High variance; report several seeds |

### 4.7 Practical guidance

1. If a public DINOv2 or DINOv3 checkpoint covers your domain reasonably, try frozen features with a linear or small head first; it is cheap and often strong.
2. For a very different domain (microscopy, radiology, SAR, industrial X-ray), continue SSL pretraining on in-domain unlabeled data before fine-tuning.
3. Choose augmentations that respect domain invariances: do not flip chest X-rays horizontally if laterality matters.
4. Curate pretraining data: deduplication and balanced retrieval-based curation, as in DINOv2, matter as much as raw size.

### Chapter summary

- Contrastive methods learn invariance to augmentations; InfoNCE and temperature are the key controls.
- Self-distillation (BYOL, DINO) avoids negatives; DINOv2 and DINOv3 are the strongest general-purpose frozen encoders.
- MAE-style masking is compute-efficient and fine-tunes well; feature-target variants are more semantic.
- JEPA predicts in feature space and extends naturally to video world models.
- Evaluate with several protocols; linear probing alone misleads.

### Reading list

- Chen, T. et al. “A Simple Framework for Contrastive Learning of Visual Representations.” *ICML*, 2020.
- He, K. et al. “Momentum Contrast for Unsupervised Visual Representation Learning.” *CVPR*, 2020.
- Caron, M. et al. “Emerging Properties in Self-Supervised Vision Transformers.” *ICCV*, 2021.
- He, K. et al. “Masked Autoencoders Are Scalable Vision Learners.” *CVPR*, 2022.
- Oquab, M. et al. “DINOv2: Learning Robust Visual Features without Supervision.” *TMLR*, 2024.
- Siméoni, O. et al. “DINOv3.” [arXiv:2508.10104](https://arxiv.org/abs/2508.10104), 2025.
- Assran, M. et al. “Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture.” *CVPR*, 2023.

## Chapter 5. Object detection

Object detection predicts a set of labelled bounding boxes. The field moved from hand-crafted sliding windows, to two-stage region proposals, to dense one-stage predictors, to transformer set prediction, and now to open-vocabulary detectors that accept text prompts. Real-time one-stage detectors and DETR-family models are both production-grade in 2026.

### 5.1 Core definitions

- **Intersection over union (IoU)** of boxes A and B: |A ∩ B| / |A ∪ B|.
- **Precision and recall** at an IoU threshold: a prediction is a true positive if it matches an unmatched ground-truth box of the same class with IoU at or above the threshold.
- **Average precision (AP)** is the area under the precision–recall curve for one class; **mAP** averages over classes. COCO reports AP averaged over IoU thresholds 0.50 to 0.95 in steps of 0.05 (written AP or AP@\[.5:.95\]), plus AP50, AP75 and size-specific AP\_S, AP\_M, AP\_L.
- **Non-maximum suppression (NMS)** removes duplicate detections by keeping the highest-scoring box and discarding others with IoU above a threshold.

**Worked example: IoU.** Ground truth spans (10, 10) to (60, 60), area 2,500. A prediction spans (30, 20) to (80, 70), area 2,500. The intersection is (30, 20) to (60, 60), 30 × 40 = 1,200. The union is 2,500 + 2,500 − 1,200 = 3,800, so IoU = 0.316. The box counts as a miss at IoU 0.5 although it overlaps nearly half the object, which is why localization quality shows up most in AP75.

### 5.2 Two-stage detectors

- **R-CNN** (Girshick et al., CVPR 2014) classified CNN features of external region proposals; **Fast R-CNN** (Girshick, ICCV 2015) shared computation with RoI pooling.
- **Faster R-CNN** (Ren et al., NeurIPS 2015) introduced the Region Proposal Network (RPN), which scores anchor boxes on a feature map and regresses offsets, making proposals learned and nearly free.
- **Feature Pyramid Networks** (Lin et al., CVPR 2017) add a top-down path with lateral connections, giving semantically strong features at every scale; FPN is now standard in almost every detector.
- **Mask R-CNN** (He et al., ICCV 2017) adds a mask branch and RoIAlign (bilinear sampling without quantization), the template for instance segmentation (Chapter 6).
- **Cascade R-CNN** (Cai and Vasconcelos, CVPR 2018) refines boxes through stages trained at increasing IoU thresholds.

Box regression typically predicts normalized offsets from an anchor (x\_a, y\_a, w\_a, h\_a):

```latex
t_x = \frac{x - x_a}{w_a}, \quad t_y = \frac{y - y_a}{h_a}, \quad t_w = \log\frac{w}{w_a}, \quad t_h = \log\frac{h}{h_a}
```

### 5.3 One-stage dense detectors

- **YOLO** (Redmon et al., CVPR 2016) and **SSD** (Liu et al., ECCV 2016) predict boxes and classes in a single pass over a grid or multi-scale anchors.
- **RetinaNet** (Lin et al., ICCV 2017) identified the foreground–background imbalance as the reason one-stage detectors lagged, and fixed it with **focal loss**:

```latex
\mathrm{FL}(p_t) = -\alpha_t (1 - p_t)^{\gamma} \log(p_t)
```

With γ = 2, an easy background example with p\_t = 0.9 is down-weighted 100× relative to cross-entropy, so thousands of easy negatives no longer swamp the gradient.

- **Anchor-free detectors:** FCOS (Tian et al., ICCV 2019) predicts distances to box edges per location plus a centerness score; CenterNet (Zhou et al., 2019) predicts object centers as heatmap peaks.
- **Label assignment** became a central research topic: ATSS (Zhang et al., CVPR 2020), OTA and SimOTA (Ge et al., 2021) choose positives adaptively.
- **The YOLO family** continued as a fast-moving engineering lineage: YOLOv4, YOLOv5, YOLOX (Ge et al., 2021), YOLOv7 (Wang et al., CVPR 2023), Ultralytics YOLOv8 (2023), YOLOv10 with NMS-free consistent dual assignments (Wang et al., NeurIPS 2024), and later Ultralytics and community releases. Version numbers are not a quality ordering; benchmark candidates on your own data and hardware.

### 5.4 Transformer detectors (DETR family)

**DETR** (Carion et al., ECCV 2020) casts detection as direct set prediction. A CNN backbone and transformer encoder produce image features; a decoder turns N learned object queries into N predictions. Training uses Hungarian matching to find the one-to-one assignment σ between predictions and ground truth that minimizes a matching cost, then applies classification and box losses (L1 plus generalized IoU) to matched pairs:

```latex
\hat{\sigma} = \arg\min_{\sigma} \sum_{i=1}^{N} \mathcal{L}_{match}(y_i, \hat{y}_{\sigma(i)})
```

This removes anchors and NMS but originally needed 500 epochs and struggled with small objects. Successors fixed both:

- **Deformable DETR** (Zhu et al., ICLR 2021): attention samples a few learned points around a reference, multi-scale, about 10× faster convergence.
- **DAB-DETR, DN-DETR** (2022): queries as anchor boxes; denoising training stabilizes matching.
- **DINO** (detection model, Zhang et al., ICLR 2023; not to be confused with the self-supervised DINO): contrastive denoising and mixed query selection; first DETR-style model to top COCO.
- **RT-DETR** (Zhao et al., CVPR 2024): an efficient hybrid encoder that makes DETR real-time, competitive with YOLO-class models at similar latency.
- **Co-DETR, DETA** and others combine one-to-many auxiliary assignment with one-to-one inference.

### 5.5 Open-vocabulary and grounded detection

Closed-set detectors recognise only training classes. Open-vocabulary detectors align region features with text embeddings so a user can detect any phrase.

| Model | Approach |
| --- | --- |
| ViLD (Gu et al., ICLR 2022) | Distils CLIP image embeddings into region features |
| GLIP (Li et al., CVPR 2022) | Reformulates detection as phrase grounding; trains on detection plus grounding data |
| OWL-ViT and OWLv2 (Minderer et al., ECCV 2022; NeurIPS 2023) | CLIP-style ViT with per-token box heads; OWLv2 self-trains on web-scale pseudo-boxes |
| Grounding DINO (Liu et al., ECCV 2024) | DETR-style detector with deep text–image fusion; strong zero-shot referring detection |
| YOLO-World (Cheng et al., CVPR 2024) | Real-time open-vocabulary YOLO with offline text embeddings |

These models fail on fine-grained or rare concepts and on negation (“a person not wearing a helmet”). Always measure on your own category list; performance on a public benchmark vocabulary does not transfer.

### 5.6 Practical detection checklist

1. Inspect label quality: box tightness, missing labels and class confusion cap achievable AP.
2. Match input resolution to the smallest object that matters; small objects need higher resolution or tiling (SAHI-style sliced inference).
3. Tune the confidence threshold per class on a validation set for the operating point the product needs, not for mAP.
4. Report per-class AP and a confusion analysis; mAP hides failures on rare, important classes.
5. Profile end-to-end latency including pre-processing and NMS on target hardware.

### Chapter summary

- Know IoU, AP at several thresholds and the COCO protocol; compute IoU by hand once.
- Faster R-CNN plus FPN defined two-stage detection; focal loss made one-stage detection competitive.
- DETR replaced anchors and NMS with set prediction; Deformable DETR, DINO and RT-DETR made it fast and accurate.
- Open-vocabulary detectors (GLIP, OWLv2, Grounding DINO, YOLO-World) accept text prompts but need domain validation.
- Operating thresholds, label quality and latency matter more in production than leaderboard AP.

### Reading list

- Ren, S. et al. “Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks.” *NeurIPS*, 2015.
- Lin, T.-Y. et al. “Feature Pyramid Networks for Object Detection.” *CVPR*, 2017.
- Lin, T.-Y. et al. “Focal Loss for Dense Object Detection.” *ICCV*, 2017.
- Carion, N. et al. “End-to-End Object Detection with Transformers.” *ECCV*, 2020.
- Zhu, X. et al. “Deformable DETR.” *ICLR*, 2021.
- Zhao, Y. et al. “DETRs Beat YOLOs on Real-time Object Detection.” *CVPR*, 2024.
- Liu, S. et al. “Grounding DINO: Marrying DINO with Grounded Pre-Training for Open-Set Object Detection.” *ECCV*, 2024.

## Chapter 6. Segmentation, including promptable segmentation

Segmentation assigns labels to pixels. Semantic segmentation labels every pixel with a class; instance segmentation separates individual objects; panoptic segmentation does both for “things” and “stuff”. Since 2023, promptable foundation models (the Segment Anything family) have turned segmentation into an interactive, general-purpose tool.

### 6.1 Task definitions and metrics

| Task | Output | Standard metric |
| --- | --- | --- |
| Semantic | Class per pixel | Mean IoU (mIoU) over classes |
| Instance | Mask plus class per object | Mask AP (COCO protocol) |
| Panoptic | Class per pixel plus instance ID for things | Panoptic Quality (PQ) |
| Medical (binary or multi-organ) | Mask per structure | Dice coefficient, Hausdorff distance (HD95) |
| Interactive or promptable | Mask per prompt | mIoU vs number of clicks; J&F for video |

The Dice coefficient for prediction P and ground truth G is 2|P ∩ G| / (|P| + |G|); it relates to IoU by Dice = 2·IoU / (1 + IoU). Panoptic Quality (Kirillov et al., CVPR 2019) factors into segmentation and recognition quality:

```latex
\mathrm{PQ} = \underbrace{\frac{\sum_{(p,g) \in TP} \mathrm{IoU}(p,g)}{|TP|}}_{\text{SQ}} \times \underbrace{\frac{|TP|}{|TP| + \tfrac{1}{2}|FP| + \tfrac{1}{2}|FN|}}_{\text{RQ}}
```

Matches require IoU above 0.5, which makes the matching unique.

**Worked example: Dice versus IoU.** A tumour mask prediction overlaps ground truth by 800 pixels; the prediction has 1,000 pixels and the ground truth 1,200. IoU = 800 / (1,000 + 1,200 − 800) = 0.571. Dice = 1,600 / 2,200 = 0.727. Dice always reads higher than IoU for imperfect masks, so never compare a Dice score from one paper with an IoU score from another.

### 6.2 Semantic segmentation architectures

- **Fully Convolutional Networks** (Long et al., CVPR 2015): replace fully connected layers with convolutions and upsample, enabling dense prediction at any input size.
- **U-Net** (Ronneberger et al., MICCAI 2015): a symmetric encoder–decoder with skip connections at every scale. Still the dominant design in medical imaging; **nnU-Net** (Isensee et al., *Nature Methods*, 2021) automatically configures preprocessing, architecture and training and remains one of the strongest medical baselines.
- **DeepLab** (Chen et al., 2017–2018): atrous (dilated) convolution keeps resolution while enlarging receptive field; Atrous Spatial Pyramid Pooling (ASPP) captures multi-scale context. DeepLabv3+ adds a decoder.
- **PSPNet** (Zhao et al., CVPR 2017): pyramid pooling for global context.
- **SegFormer** (Xie et al., NeurIPS 2021): a hierarchical transformer encoder with a lightweight all-MLP decoder; efficient and robust.

### 6.3 Instance and universal segmentation

- **Mask R-CNN** (Chapter 5) predicts a 28×28 mask per detected box.
- **Query-based mask classification.** MaskFormer (Cheng et al., NeurIPS 2021) showed semantic segmentation can be cast as predicting a set of masks, each with a class. **Mask2Former** (Cheng et al., CVPR 2022) adds masked attention, which restricts each query’s cross-attention to its predicted mask region, and achieved state-of-the-art results on semantic, instance and panoptic segmentation with a single architecture.
- **OneFormer** (Jain et al., CVPR 2023) trains one model on all three tasks with a task token.

### 6.4 Promptable segmentation: the Segment Anything family

**SAM** (Kirillov et al., ICCV 2023) defined *promptable segmentation*: given an image and a prompt (points, a box or a coarse mask), return a valid mask. Its design separates a heavy image encoder (an MAE-pretrained ViT run once per image) from a lightweight prompt encoder and mask decoder that run in about 50 ms in a browser. To handle ambiguity, SAM outputs three candidate masks with predicted IoU scores. It was trained on SA-1B, about 1.1 billion masks on 11 million images, built with a model-in-the-loop data engine that moved from assisted manual annotation to fully automatic mask generation.

**SAM 2** (Ravi et al., arXiv:2408.00714, 2024; ICLR 2025) extends promptable segmentation to video. A streaming architecture with a Hiera encoder stores past frame features and predicted masks in a memory bank; memory attention conditions each new frame on that memory, so a click on one frame propagates a masklet through the video and can be corrected on any frame. It was trained with the SA-V dataset (about 35.5 million masks across about 51,000 videos) and is also faster and more accurate than SAM on images.

**SAM 3** (Carion et al., [arXiv:2511.16719](https://arxiv.org/abs/2511.16719), November 2025; ICLR 2026) adds *promptable concept segmentation*: given a short noun phrase (for example “yellow school bus”) or image exemplars, it detects, segments and tracks *every* instance of that concept in images and video, returning instance identities. It pairs an image-level detector with a SAM 2-style memory tracker sharing one backbone, and adds a presence head that decides whether the concept appears at all before localizing it, which reduces false positives. Meta built a large concept-labelled dataset with a human-plus-AI data engine and a new benchmark (SA-Co) for this task. Treat exact dataset sizes and reported gains as figures to confirm in the paper.

### 6.5 Using promptable models in practice

1. **Annotation acceleration.** SAM-class models cut polygon labelling time sharply; pair them with human verification and log correction rates.
2. **Zero-shot pipelines.** Combine an open-vocabulary detector (Grounding DINO, OWLv2) with SAM for text-to-mask (“Grounded-SAM” pattern), or use SAM 3 directly for concept prompts.
3. **Domain adaptation.** SAM is weaker on medical, microscopy and remote-sensing images with low contrast or unusual boundaries. Variants such as MedSAM (Ma et al., *Nature Communications*, 2024) fine-tune on domain data; measure Dice against nnU-Net before adopting.
4. **Edge deployment.** The image encoder dominates cost. Distilled encoders (MobileSAM, EfficientSAM, EfficientViT-SAM) trade some quality for 10× or greater speedups.
5. **Ambiguity.** For point prompts, keep SAM’s multi-mask output and choose by predicted IoU or by a downstream rule rather than always taking the first mask.

### Chapter summary

- Know mIoU, mask AP, PQ and Dice, and never compare Dice with IoU directly.
- U-Net and nnU-Net dominate medical segmentation; DeepLab and SegFormer are strong semantic baselines.
- Mask2Former unified semantic, instance and panoptic segmentation as mask classification.
- SAM made segmentation promptable; SAM 2 added video memory; SAM 3 adds text and exemplar concept prompts that find all instances.
- Validate promptable models on in-domain data; distil the encoder for edge use.

### Reading list

- Ronneberger, O., Fischer, P. and Brox, T. “U-Net: Convolutional Networks for Biomedical Image Segmentation.” *MICCAI*, 2015.
- Isensee, F. et al. “nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation.” *Nature Methods*, 2021.
- Kirillov, A. et al. “Panoptic Segmentation.” *CVPR*, 2019.
- Cheng, B. et al. “Masked-attention Mask Transformer for Universal Image Segmentation.” *CVPR*, 2022.
- Kirillov, A. et al. “Segment Anything.” *ICCV*, 2023.
- Ravi, N. et al. “SAM 2: Segment Anything in Images and Videos.” arXiv:2408.00714, 2024.
- Carion, N. et al. “SAM 3: Segment Anything with Concepts.” [arXiv:2511.16719](https://arxiv.org/abs/2511.16719), 2025.

## Chapter 7. Video understanding

Video adds time: motion, causality, object permanence and events that unfold over seconds to hours. The core difficulty is cost. Video is highly redundant, so the best methods spend compute where change happens and compress the rest.

### 7.1 Tasks

| Task | Question answered | Common benchmarks |
| --- | --- | --- |
| Action recognition | What activity is in this clip? | Kinetics-400/600/700, Something-Something v2 |
| Temporal action localization | When does each action start and end? | ActivityNet, THUMOS14 |
| Multi-object tracking (MOT) | Where is each object, with a consistent ID, over time? | MOT17, MOT20, DanceTrack |
| Video object segmentation (VOS) | Which pixels belong to the target in each frame? | DAVIS, YouTube-VOS, MOSE, SA-V |
| Egocentric understanding | What is the camera wearer doing and about to do? | Ego4D, EPIC-KITCHENS |
| Video question answering and long-video reasoning | Answer free-form questions about video content | Video-MME, MVBench, EgoSchema |

Something-Something v2 matters because its labels (“pushing something from left to right”) require motion; models that recognise scenes from a single frame do well on Kinetics but poorly here.

### 7.2 Architectures through time

- **Two-stream networks** (Simonyan and Zisserman, NeurIPS 2014): one CNN on RGB frames, one on stacked optical flow, fused late.
- **3D convolutions:** C3D (Tran et al., ICCV 2015); **I3D** (Carreira and Zisserman, CVPR 2017) inflates ImageNet-pretrained 2D filters into 3D and introduced the Kinetics dataset; R(2+1)D (Tran et al., CVPR 2018) factorizes 3D kernels into spatial and temporal parts.
- **SlowFast** (Feichtenhofer et al., ICCV 2019): a slow pathway at low frame rate with many channels captures semantics; a fast pathway at high frame rate with few channels captures motion.
- **Video transformers:** TimeSformer (Bertasius et al., ICML 2021) uses divided space-time attention; ViViT (Arnab et al., ICCV 2021) compares factorization schemes; Video Swin (Liu et al., CVPR 2022) uses 3D shifted windows; MViT (Fan et al., ICCV 2021) uses multiscale pooling attention.
- **Masked video pretraining:** VideoMAE (Tong et al., NeurIPS 2022) masks 90% to 95% of space-time “tubelets” because video is so redundant, and is highly data-efficient. **V-JEPA** and **V-JEPA 2** (Chapter 4) predict masked regions in feature space; V-JEPA 2 additionally trains an action-conditioned predictor (V-JEPA 2-AC) on under 100 hours of robot video and uses it for planning pick-and-place tasks zero-shot in new labs, according to the authors.

**Worked example: why video is expensive.** A 16-frame clip at 224×224 with 16×16 spatial patches and 2-frame tubelets yields 8 × 196 = 1,568 tokens. Joint space-time attention over 1,568 tokens costs 64× more than attention over 196 image tokens. Divided attention (temporal attention over 8 tokens at each location, then spatial attention over 196 tokens per frame) costs roughly 8² × 196 + 196² × 8 ≈ 0.32M pairwise scores per layer instead of about 2.46M: nearly an 8× saving.

### 7.3 Tracking

Most practical trackers follow **tracking by detection**: detect objects per frame, then associate detections across frames.

- **SORT** (Bewley et al., 2016): Kalman filter motion prediction plus Hungarian matching on IoU.
- **DeepSORT** (Wojke et al., 2017): adds appearance embeddings for re-identification after occlusion.
- **ByteTrack** (Zhang et al., ECCV 2022): also associates low-confidence detections in a second pass, recovering occluded objects; simple and very strong.
- **End-to-end trackers** such as MOTR (Zeng et al., ECCV 2022) carry track queries across frames in a DETR-style model.
- **Metrics:** MOTA counts misses, false positives and ID switches; IDF1 measures identity consistency; **HOTA** (Luiten et al., IJCV 2021) balances detection, association and localization and is now preferred.

The Kalman filter predict step for a constant-velocity state x = \[position, velocity\] with transition F and process noise Q is:

```latex
\hat{x}_{t|t-1} = F \hat{x}_{t-1}, \qquad P_{t|t-1} = F P_{t-1} F^{\top} + Q
```

### 7.4 Long video and video-language models

Hour-long video cannot be encoded frame by frame at full resolution. Current approaches combine:

1. **Sparse or adaptive frame sampling**, sometimes guided by the question (keyframe retrieval).
2. **Token compression**: pooling, merging or resampling visual tokens per frame (Chapter 11), often to tens of tokens per frame.
3. **Memory**: streaming models that keep a compact state (as in SAM 2’s memory bank or recurrent memory in long-video VLMs).
4. **Long-context language models**: frontier multimodal models accept hundreds of thousands to millions of tokens, which makes direct reasoning over long video feasible at high cost.

Beware benchmark shortcuts: many video QA questions can be answered from one frame or from the question text alone. Report single-frame and blind (text-only) baselines alongside any video result.

### Chapter summary

- Video tasks range from clip classification to tracking, segmentation and long-form question answering.
- Motion-sensitive benchmarks (Something-Something v2) separate true temporal reasoning from scene recognition.
- Architectures progressed from two-stream and 3D CNNs to SlowFast, factorized transformers and masked or predictive pretraining.
- Tracking by detection with Kalman filtering and robust association (ByteTrack) remains a strong default; use HOTA.
- Long video needs sampling, token compression and memory; always report single-frame and blind baselines.

### Reading list

- Carreira, J. and Zisserman, A. “Quo Vadis, Action Recognition? A New Model and the Kinetics Dataset.” *CVPR*, 2017.
- Feichtenhofer, C. et al. “SlowFast Networks for Video Recognition.” *ICCV*, 2019.
- Bertasius, G., Wang, H. and Torresani, L. “Is Space-Time Attention All You Need for Video Understanding?” *ICML*, 2021.
- Tong, Z. et al. “VideoMAE: Masked Autoencoders are Data-Efficient Learners for Self-Supervised Video Pre-Training.” *NeurIPS*, 2022.
- Zhang, Y. et al. “ByteTrack: Multi-Object Tracking by Associating Every Detection Box.” *ECCV*, 2022.
- Assran, M. et al. “V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning.” [arXiv:2506.09985](https://arxiv.org/abs/2506.09985), 2025.

## Chapter 8. 3D vision: geometry, depth, NeRF and Gaussian splatting

3D vision recovers the shape, layout and appearance of the world from images. Classical multi-view geometry, learned monocular depth, neural radiance fields, 3D Gaussian splatting and, since 2024, feed-forward “geometry foundation models” now coexist; a specialist needs all of them.

### 8.1 Stereo and multi-view geometry

For a rectified stereo pair with focal length f (pixels) and baseline B, a point with disparity d has depth:

```latex
Z = \frac{f \, B}{d}, \qquad \frac{\partial Z}{\partial d} = -\frac{Z^2}{f B}
```

The derivative shows depth error grows with the square of distance.

**Worked example.** A stereo rig with f = 1,000 px and B = 0.12 m sees a point at disparity 20 px: Z = 1,000 × 0.12 / 20 = 6 m. A half-pixel disparity error gives a depth error of about 6² / 120 × 0.5 = 0.15 m. The same half-pixel error at 30 m (disparity 4 px) gives about 3.75 m. This quadratic growth is why long-range automotive perception fuses cameras with lidar or radar.

- **Structure from motion (SfM)** jointly estimates camera poses and sparse 3D points from unordered images: feature matching, incremental or global pose estimation, triangulation and **bundle adjustment**, which minimizes total reprojection error over all cameras and points. COLMAP (Schönberger and Frahm, CVPR 2016) is the standard open-source pipeline and supplies the poses most NeRF and Gaussian splatting work depends on.
- **Multi-view stereo (MVS)** densifies SfM output; learned MVS (MVSNet, Yao et al., ECCV 2018) builds cost volumes from warped features.
- **SLAM** (simultaneous localization and mapping) does this online for a moving camera. ORB-SLAM (Mur-Artal et al., 2015; ORB-SLAM3, Campos et al., 2021) is the reference feature-based system; DROID-SLAM (Teed and Deng, NeurIPS 2021) is a strong learned alternative. Visual-inertial odometry fuses an IMU for robustness and metric scale, as in phones and headsets.

Bundle adjustment minimizes, over camera parameters P\_i and 3D points X\_j with observations x\_ij and projection π:

```latex
\min_{\{P_i\},\{X_j\}} \sum_{i,j} \rho\left( \lVert x_{ij} - \pi(P_i, X_j) \rVert^2 \right)
```

where ρ is a robust loss such as Huber.

### 8.2 Monocular depth estimation

A single image cannot determine absolute depth, but learned priors recover it well. Two output types matter: **relative (affine-invariant) depth**, correct up to scale and shift, and **metric depth** in metres.

- **MiDaS** (Ranftl et al., TPAMI 2022) trained on mixed datasets with scale-and-shift-invariant losses; **DPT** (Ranftl et al., ICCV 2021) used a ViT backbone.
- **Depth Anything** (Yang et al., CVPR 2024) and **Depth Anything V2** (Yang et al., NeurIPS 2024) scaled training with large unlabeled image sets pseudo-labelled by a teacher; V2 trains the teacher on precise synthetic data, sharpening fine detail.
- **Metric depth:** ZoeDepth (Bhat et al., 2023), Metric3D (Yin et al., ICCV 2023) and Apple’s Depth Pro (Bochkovskii et al., 2024; ICLR 2025) estimate metric depth zero-shot, the last also estimating focal length.
- **Diffusion-based depth:** Marigold (Ke et al., CVPR 2024) repurposes a Stable Diffusion model as a depth estimator, giving crisp detail from little training data.

### 8.3 Neural radiance fields

A **NeRF** (Mildenhall et al., ECCV 2020) represents a scene as an MLP F(x, d) → (c, σ) mapping 3D position x and view direction d to colour and density. A pixel’s colour is rendered by integrating along its camera ray r(t) = o + t·d:

```latex
C(\mathbf{r}) = \sum_{i=1}^{N} T_i \left(1 - e^{-\sigma_i \delta_i}\right) \mathbf{c}_i, \qquad T_i = \exp\Big(-\sum_{j<i} \sigma_j \delta_j\Big)
```

where δ\_i is the distance between samples and T\_i is accumulated transmittance. Positional encoding with sinusoids of increasing frequency lets the MLP represent fine detail. NeRF is trained per scene from posed images by minimizing photometric error.

The original NeRF needed hours to train and seconds per frame to render. **Instant-NGP** (Müller et al., SIGGRAPH 2022) replaced most of the MLP with a multiresolution hash grid, cutting training to seconds or minutes. Mip-NeRF 360 (Barron et al., CVPR 2022) handles unbounded scenes and aliasing; Zip-NeRF (Barron et al., ICCV 2023) combines both lines.

### 8.4 3D Gaussian splatting

**3D Gaussian Splatting** (Kerbl et al., *ACM TOG*/SIGGRAPH 2023) represents a scene explicitly as millions of anisotropic 3D Gaussians, each with position, covariance (scale and rotation), opacity and view-dependent colour (spherical harmonics). Rendering projects Gaussians to the image and alpha-blends them front to back with a fast tile-based rasterizer, achieving real-time rendering (100+ frames per second at 1080p on a desktop GPU in the paper) at quality comparable to the best NeRFs. Optimization starts from SfM points and adaptively clones, splits and prunes Gaussians.

| Property | NeRF (MLP or grid) | 3D Gaussian splatting |
| --- | --- | --- |
| Representation | Implicit field | Explicit set of Gaussians |
| Rendering | Ray marching, many samples per pixel | Rasterization and alpha blending |
| Speed | Slow to moderate | Real-time |
| Editing | Hard | Easier (move, delete, recolour primitives) |
| Memory | Compact | Large (hundreds of MB per scene before compression) |
| Geometry quality | Smooth density field | Can be noisy; variants such as 2DGS (Huang et al., SIGGRAPH 2024) improve surfaces |

Gaussian splatting became the dominant representation for capture-and-view applications (real estate, heritage, VR) and is being extended to dynamic scenes (4D), avatars and SLAM.

### 8.5 Feed-forward geometry foundation models

Per-scene optimization is slow and needs known camera poses. A new class of models predicts 3D structure directly from images in one forward pass.

- **DUSt3R** (Wang et al., CVPR 2024) regresses a dense *pointmap* (a 3D point per pixel) for an image pair in a shared frame, without camera intrinsics or poses; depth, poses and correspondences follow from the pointmaps. **MASt3R** (Leroy et al., ECCV 2024) adds dense matching features.
- **VGGT** (Wang et al., [arXiv:2503.11651](https://arxiv.org/abs/2503.11651); *CVPR 2025* Best Paper) is a large transformer that takes one to hundreds of views and directly predicts camera parameters, depth maps, pointmaps and point tracks in under a second, often matching or beating optimization-based pipelines.

These models are rapidly replacing COLMAP as the initialization for reconstruction and are a likely component of embodied and AR systems.

### Chapter summary

- Stereo depth is Z = fB/d, and depth error grows with Z².
- SfM, bundle adjustment and SLAM remain the backbone of metric 3D reconstruction.
- Monocular depth models (Depth Anything V2, Depth Pro, Marigold) give strong relative and increasingly metric depth.
- NeRF renders by volume integration; Instant-NGP made it fast; Gaussian splatting made it real-time and editable.
- DUSt3R, MASt3R and VGGT predict geometry feed-forward without known poses.

### Reading list

- Schönberger, J. and Frahm, J.-M. “Structure-from-Motion Revisited.” *CVPR*, 2016.
- Mildenhall, B. et al. “NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis.” *ECCV*, 2020.
- Müller, T. et al. “Instant Neural Graphics Primitives with a Multiresolution Hash Encoding.” *SIGGRAPH*, 2022.
- Kerbl, B. et al. “3D Gaussian Splatting for Real-Time Radiance Field Rendering.” *ACM TOG (SIGGRAPH)*, 2023.
- Yang, L. et al. “Depth Anything V2.” *NeurIPS*, 2024.
- Wang, S. et al. “DUSt3R: Geometric 3D Vision Made Easy.” *CVPR*, 2024.
- Wang, J. et al. “VGGT: Visual Geometry Grounded Transformer.” *CVPR*, 2025.

## Chapter 9. Image and video generation in brief

Generative models matter to a perception specialist for three reasons: they power synthetic training data, their internal features are useful for perception (as Marigold showed for depth), and the same architectures now unify understanding and generation in multimodal models. This chapter gives the essentials; a full treatment would need its own book.

### 9.1 The model families

| Family | Idea | Strength | Weakness |
| --- | --- | --- | --- |
| VAE (Kingma and Welling, 2014) | Encoder–decoder trained with a variational lower bound | Stable, gives a latent space | Blurry samples alone; now used mainly as the latent autoencoder for diffusion |
| GAN (Goodfellow et al., 2014) | Generator and discriminator in a minimax game | Very sharp, fast single-step sampling (StyleGAN, Karras et al., 2019–2021) | Unstable training, mode collapse, weak text control |
| Diffusion (Ho et al., 2020; Song et al., 2021) | Learn to reverse gradual noising | High quality and diversity, flexible conditioning | Many sampling steps (mitigated by distillation) |
| Flow matching / rectified flow (Lipman et al., 2023; Liu et al., 2023) | Learn a velocity field transporting noise to data along near-straight paths | Simpler objective, fewer steps | Same compute class as diffusion |
| Autoregressive over visual tokens | Predict discrete image tokens one at a time or scale by scale | Shares machinery with LLMs | Slow sequential decoding; VAR (Tian et al., NeurIPS 2024) predicts coarse-to-fine scales to speed this up |

### 9.2 Diffusion in three equations

The forward process adds Gaussian noise under a schedule ᾱ\_t, giving a closed form for any step:

```latex
x_t = \sqrt{\bar{\alpha}_t}\, x_0 + \sqrt{1 - \bar{\alpha}_t}\, \epsilon, \qquad \epsilon \sim \mathcal{N}(0, I)
```

A network ε\_θ is trained to predict the noise (the DDPM “simple” loss of Ho et al., 2020):

```latex
\mathcal{L} = \mathbb{E}_{x_0, \epsilon, t} \left[ \lVert \epsilon - \epsilon_\theta(x_t, t, c) \rVert^2 \right]
```

At sampling time, **classifier-free guidance** (Ho and Salimans, 2022) combines conditional and unconditional predictions with guidance scale w to trade diversity for prompt adherence:

```latex
\tilde{\epsilon} = \epsilon_\theta(x_t, \varnothing) + w \left( \epsilon_\theta(x_t, c) - \epsilon_\theta(x_t, \varnothing) \right)
```

### 9.3 Architectures that made it practical

- **Latent diffusion** (Rombach et al., CVPR 2022): run diffusion in the compressed latent space of an autoencoder (typically 8× downsampled), making high-resolution generation affordable. This is the basis of Stable Diffusion.
- **U-Net to transformer.** The Diffusion Transformer (DiT; Peebles and Xie, ICCV 2023) replaced the U-Net with a ViT over latent patches and showed clean scaling with compute. Stable Diffusion 3 (Esser et al., ICML 2024) combined rectified flow with a multimodal DiT; most 2025–2026 image and video models are transformer-based.
- **Fast sampling:** DDIM (Song et al., ICLR 2021), consistency models (Song et al., ICML 2023) and adversarial or distribution-matching distillation reduce sampling to a few steps.
- **Control:** ControlNet (Zhang et al., ICCV 2023) adds spatial conditioning (edges, depth, pose) to a frozen model; adapters such as IP-Adapter condition on reference images.

### 9.4 Video generation

Video diffusion models denoise space-time latents, usually with a 3D-causal video autoencoder and a transformer over space-time patches. OpenAI’s Sora technical report (February 2024) popularized the “spacetime patches” framing; since then Google’s Veo models, OpenAI’s Sora 2 (2025), and open-weight models such as HunyuanVideo (Tencent, 2024) and Wan (Alibaba, 2025) have pushed duration, physical plausibility and synchronized audio. Product capabilities change monthly, so check vendor documentation for current limits. Video generators are increasingly studied as **world models** for robotics and driving simulation (Chapter 15), but they still violate physics and object permanence in ways that matter for safety-critical training data.

### 9.5 Evaluation and responsible use

- **FID** (Heusel et al., 2017) compares Inception feature statistics between real and generated images; lower is better but it is biased by sample size and feature extractor. CLIP score measures text–image alignment. Human preference studies and model-based judges are now standard alongside these.
- **Synthetic data for perception:** useful for rare classes and edge cases, but domain gap persists. Always validate on real data, and mix rather than replace.
- **Provenance:** C2PA content credentials and invisible watermarks (for example Google’s SynthID) help label generated media; neither is robust to all transformations.
- **Misuse:** non-consensual imagery and deceptive media are the main harms; see the companion *AI Safety and Governance* volume for policy and mitigation.

### Chapter summary

- Diffusion and flow matching dominate; know the forward process, the noise-prediction loss and classifier-free guidance.
- Latent diffusion and diffusion transformers made high-resolution generation practical and scalable.
- Video generation uses space-time latents and transformers; it is moving toward world modelling but is not yet physically reliable.
- Generated data helps perception only when validated on real data.

### Reading list

- Ho, J., Jain, A. and Abbeel, P. “Denoising Diffusion Probabilistic Models.” *NeurIPS*, 2020.
- Rombach, R. et al. “High-Resolution Image Synthesis with Latent Diffusion Models.” *CVPR*, 2022.
- Ho, J. and Salimans, T. “Classifier-Free Diffusion Guidance.” arXiv:2207.12598, 2022.
- Peebles, W. and Xie, S. “Scalable Diffusion Models with Transformers.” *ICCV*, 2023.
- Lipman, Y. et al. “Flow Matching for Generative Modeling.” *ICLR*, 2023.
- Esser, P. et al. “Scaling Rectified Flow Transformers for High-Resolution Image Synthesis.” *ICML*, 2024.

## Chapter 10. Contrastive vision-language pretraining

Contrastive vision-language pretraining learns a shared embedding space for images and text from web-scale image–caption pairs. CLIP (2021) showed that this weak, noisy supervision yields zero-shot classifiers, robust features and the vision encoders used inside most vision-language models today.

### 10.1 The CLIP objective

CLIP (Radford et al., ICML 2021) trains an image encoder f and a text encoder g on a batch of N image–text pairs. With L2-normalized embeddings u\_i = f(x\_i) and v\_j = g(t\_j) and a learned temperature τ, the logits are s\_ij = u\_i·v\_j / τ. The loss is a symmetric cross-entropy that asks each image to pick its own caption among N, and each caption to pick its own image:

```latex
\mathcal{L}_{CLIP} = -\frac{1}{2N} \sum_{i=1}^{N} \left[ \log \frac{e^{s_{ii}}}{\sum_{j} e^{s_{ij}}} + \log \frac{e^{s_{ii}}}{\sum_{j} e^{s_{ji}}} \right]
```

CLIP was trained on 400 million pairs (the WIT dataset) with batches of 32,768. Its zero-shot ImageNet accuracy (76.2% for the largest ViT-L/14@336 model) matched a fully supervised ResNet-50 without seeing any ImageNet labels, and it was markedly more robust under distribution shifts such as ImageNet-Sketch and ImageNet-R.

### 10.2 Zero-shot classification and prompt engineering

To classify with CLIP, embed each class name in a template (“a photo of a {class}.”), compute cosine similarity with the image embedding, and take the argmax. Averaging embeddings over many templates (prompt ensembling) improves accuracy by a few points. Learned prompts (CoOp, Zhou et al., IJCV 2022) and lightweight adapters improve few-shot transfer but can reduce out-of-distribution robustness.

**Worked example.** An image embedding u has cosine similarities 0.31, 0.27 and 0.22 with the text embeddings for “dog”, “wolf” and “cat”. With CLIP’s learned logit scale of 100 (τ = 0.01), the logits are 31, 27 and 22, and the softmax probabilities are about 0.982, 0.018 and 0.0001. Small differences in cosine similarity become confident predictions, so calibrate before using CLIP probabilities as confidence scores.

### 10.3 Successors and improvements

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

```latex
\mathcal{L}_{SigLIP} = -\frac{1}{N} \sum_{i=1}^{N} \sum_{j=1}^{N} \log \sigma\big( z_{ij} ( t\, u_i \cdot v_j + b ) \big)
```

### 10.4 What contrastive models are good and bad at

**Good at:** zero-shot classification over open vocabularies, image–text retrieval, robust global features, serving as the vision tower of a VLM, filtering and curating datasets, and scoring text–image alignment.

**Bad at:**

- **Compositionality and binding.** CLIP often treats text as a bag of words; “a horse riding an astronaut” and “an astronaut riding a horse” embed similarly. Benchmarks such as Winoground (Thrush et al., CVPR 2022) and ARO (Yuksekgonul et al., ICLR 2023) expose this.
- **Counting, spatial relations and negation.**
- **Dense, pixel-level tasks** without adaptation, because the training signal is global.
- **Text in images** at small sizes, unless trained with OCR-heavy data.
- **Bias.** Web alt-text carries social biases and geographic skew; CLIP-based filtering propagates them into downstream datasets.

### 10.5 Practical guidance

1. For retrieval and zero-shot classification, start with a strong open SigLIP 2 or OpenCLIP checkpoint at the largest size your latency allows.
2. Evaluate zero-shot accuracy on your own class names; rewrite ambiguous names (“crane” the bird versus the machine).
3. For a fixed label set with some labelled data, a linear probe on frozen features often beats zero-shot by a wide margin; fine-tuning with methods such as WiSE-FT (Wortsman et al., CVPR 2022) preserves robustness.
4. Never use raw softmax probabilities as calibrated confidences.

### Chapter summary

- CLIP aligns image and text embeddings with a symmetric InfoNCE loss over large batches of web pairs.
- Zero-shot classification works by comparing image embeddings with prompted class-name embeddings.
- SigLIP’s sigmoid loss and better data curation (DFN, MetaCLIP) improved efficiency and quality; SigLIP 2 is a common VLM vision tower.
- Contrastive models struggle with composition, counting, spatial relations and fine text.

### Reading list

- Radford, A. et al. “Learning Transferable Visual Models From Natural Language Supervision.” *ICML*, 2021.
- Jia, C. et al. “Scaling Up Visual and Vision-Language Representation Learning With Noisy Text Supervision.” *ICML*, 2021.
- Zhai, X. et al. “Sigmoid Loss for Language Image Pre-Training.” *ICCV*, 2023.
- Cherti, M. et al. “Reproducible scaling laws for contrastive language-image learning.” *CVPR*, 2023.
- Tschannen, M. et al. “SigLIP 2: Multilingual Vision-Language Encoders with Improved Semantic Understanding, Localization, and Dense Features.” arXiv:2502.14786, 2025.
- Thrush, T. et al. “Winoground: Probing Vision and Language Models for Visio-Linguistic Compositionality.” *CVPR*, 2022.

## Chapter 11. Vision-language model architectures, grounding, OCR and documents

A vision-language model (VLM) takes images or video plus text and produces text, and increasingly coordinates, boxes or actions. The dominant 2026 recipe connects a pretrained vision encoder to a pretrained large language model through a small connector, then trains in stages. Natively multimodal models trained on interleaved data from the start sit at the frontier.

### 11.1 Three architectural patterns

| Pattern | How vision enters the LLM | Examples |
| --- | --- | --- |
| Cross-attention fusion | Visual features enter through new cross-attention layers inserted into a frozen LLM | Flamingo (Alayrac et al., NeurIPS 2022), Llama 3.2 Vision |
| Query-based bottleneck | A small set of learned queries attends to image features and outputs a fixed number of tokens | BLIP-2 Q-Former (Li et al., ICML 2023), Flamingo’s Perceiver Resampler |
| Projector into the token stream (“LLaVA-style”) | An MLP maps each visual patch embedding into the LLM embedding space; visual tokens are concatenated with text tokens | LLaVA (Liu et al., NeurIPS 2023), LLaVA-1.5, Qwen-VL series, InternVL, PaliGemma, Molmo |
| Native early fusion | Images are tokenized (discrete or continuous) and trained jointly with text from scratch | Chameleon (Meta, 2024); frontier proprietary models describe themselves as natively multimodal |

The projector pattern won for open models because it is simple, preserves spatial detail and lets the LLM attend to every visual token. Its cost is token count, which drives most VLM engineering.

### 11.2 Visual tokens, resolution and compression

**Worked example: the visual token budget.** A 336×336 image through a ViT-L/14 encoder gives (336/14)² = 576 tokens (LLaVA-1.5). Document reading needs higher resolution, so “AnyRes” tiling (LLaVA-NeXT) splits a high-resolution image into, say, four 336×336 tiles plus a downsampled global view: 5 × 576 = 2,880 tokens. Qwen2-VL (Wang et al., arXiv:2409.12191, 2024) instead processes images at native resolution and merges each 2×2 group of adjacent 14×14 patches into one token, so each token covers 28×28 pixels; a 1,344×896 page then costs 48 × 32 = 1,536 tokens. At a few thousand tokens per image, a 100-frame video would cost hundreds of thousands of tokens, which is why video VLMs sample frames sparsely and pool aggressively.

Techniques to control the budget:

- **Dynamic or native resolution** with 2D rotary position embeddings (Qwen2-VL’s M-RoPE, extended in Qwen2.5-VL and Qwen3-VL).
- **Token merging** inside the connector (2×2 pixel-shuffle or pooling), used by InternVL and Qwen.
- **Resamplers** that emit a fixed number of tokens regardless of input size.
- **Efficient high-resolution encoders.** FastVLM (Vasu et al., CVPR 2025) uses a hybrid convolutional–transformer encoder (FastViTHD) that outputs fewer tokens at high resolution, cutting time to first token substantially on-device.
- **Developer-facing controls.** Commercial APIs expose a resolution or detail setting that trades accuracy for cost, for example Gemini 3’s media\_resolution parameter.

### 11.3 Training stages

1. **Connector alignment:** freeze encoder and LLM; train the projector on image–caption pairs so visual tokens land in the LLM’s embedding space.
2. **Multimodal pretraining:** unfreeze more parameters and train on large interleaved image–text documents, OCR data, charts, grounding data and video.
3. **Visual instruction tuning:** train on (image, instruction, response) conversations. LLaVA bootstrapped this data by prompting a text-only LLM with image captions and boxes; later work uses human-written and model-generated data at scale. Molmo (Deitke et al., CVPR 2025) showed that high-quality human-annotated data (PixMo, including dense spoken descriptions and pointing data) lets fully open models compete without distilling from proprietary VLMs.
4. **Preference optimization and reinforcement learning:** DPO or RL with verifiable rewards (for example correct answers to visual math or grounding tasks) to reduce hallucination and add step-by-step visual reasoning (“thinking” modes).

### 11.4 Grounding: connecting words to pixels

Grounding means linking language to specific image regions: referring expression comprehension (“the mug left of the laptop” → box), phrase grounding, pointing and segmentation.

- **Coordinates as text.** Kosmos-2 (Peng et al., 2023), Shikra (Chen et al., 2023) and Qwen-VL output boxes as tokens, either quantized location tokens or plain numbers. Qwen2.5-VL emits absolute pixel coordinates; check each model’s convention (absolute pixels, normalized 0–1, or 0–1000) before parsing.
- **Pointing.** Molmo outputs 2D points, which are cheaper to annotate than boxes and useful for counting (“point to every apple”) and for robot or UI targets.
- **Segmentation via a mask decoder.** LISA (Lai et al., CVPR 2024) adds a special token whose embedding prompts a SAM-style decoder, producing masks from reasoning queries.
- **GUI grounding.** Computer-use agents must locate buttons and fields on screenshots; benchmarks such as ScreenSpot measure click accuracy. Frontier models in late 2025 marketed screen understanding and pixel-precise pointing as headline features.

### 11.5 OCR and document understanding

Documents combine text, layout, tables, charts and figures. Approaches evolved in three steps:

1. **OCR pipelines plus layout models.** A text detector and recognizer extract words and boxes; LayoutLM (Xu et al., KDD 2020) and LayoutLMv3 (Huang et al., 2022) jointly encode text, position and image patches for forms and receipts.
2. **OCR-free models.** Donut (Kim et al., ECCV 2022) and Pix2Struct (Lee et al., ICML 2023) read pixels directly and generate structured output; Nougat (Blecher et al., 2023) converts scientific PDFs to markup including LaTeX.
3. **General VLMs at high resolution.** Modern VLMs read dense documents, answer questions across pages, and *derender* pages, charts and tables into HTML, Markdown or LaTeX.

| Benchmark | Tests |
| --- | --- |
| DocVQA (Mathew et al., WACV 2021) | Questions on scanned documents (ANLS metric) |
| ChartQA (Masry et al., 2022) | Reasoning over chart values |
| InfographicVQA | Layout-heavy graphics |
| OCRBench (Liu et al., 2024) | Broad text recognition and text-centric QA |
| CharXiv (Wang et al., NeurIPS 2024) | Realistic charts from scientific papers; descriptive and reasoning questions |

Production advice: for regulated workflows (invoices, claims, medical records), keep a deterministic OCR layer whose output can be audited, use the VLM for structure and reasoning, and validate extracted fields against business rules.

### 11.6 Hallucination and reliability

VLMs describe objects that are not present, misread numbers and over-trust text priors. Measure object hallucination with POPE (Li et al., EMNLP 2023) and CHAIR (Rohrbach et al., EMNLP 2018). Mitigations include higher input resolution, grounding outputs in coordinates that can be checked, preference training on hallucination pairs, and asking the model to cite regions. See the companion *Large Language Models in Depth* volume for decoding and alignment methods that carry over.

### 11.7 Representative open model families (late 2025)

| Family | Notable traits |
| --- | --- |
| Qwen3-VL (Alibaba; [arXiv:2511.21631](https://arxiv.org/abs/2511.21631), November 2025) | Dense 2B–32B and MoE 30B-A3B and 235B-A22B models; native 256K context for interleaved text, images and video; interleaved-MRoPE, DeepStack multi-level vision features, text timestamps for video grounding |
| InternVL series (Shanghai AI Lab) | Large InternViT encoders, dynamic tiling, strong benchmark results |
| Molmo (Ai2) | Fully open weights and data, pointing outputs |
| PaliGemma 2 (Google, 2024) | SigLIP plus Gemma 2; built for fine-tuning on specific tasks |
| Llama 3.2 Vision (Meta, 2024) | Cross-attention adapters on Llama 3.1 |

### Chapter summary

- Most VLMs connect a ViT encoder to an LLM through an MLP projector; cross-attention and resamplers are alternatives.
- Visual token count is the central cost; native resolution, merging and efficient encoders control it.
- Training runs alignment, multimodal pretraining, instruction tuning and preference or RL stages.
- Grounding outputs (boxes, points, masks) make answers checkable and enable agents and robots.
- Document AI moved from OCR pipelines to OCR-free models to high-resolution general VLMs; keep auditable OCR where regulation demands.

### Reading list

- Alayrac, J.-B. et al. “Flamingo: a Visual Language Model for Few-Shot Learning.” *NeurIPS*, 2022.
- Li, J. et al. “BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models.” *ICML*, 2023.
- Liu, H. et al. “Visual Instruction Tuning.” *NeurIPS*, 2023.
- Wang, P. et al. “Qwen2-VL: Enhancing Vision-Language Model’s Perception of the World at Any Resolution.” arXiv:2409.12191, 2024.
- Deitke, M. et al. “Molmo and PixMo: Open Weights and Open Data for State-of-the-Art Vision-Language Models.” *CVPR*, 2025.
- Kim, G. et al. “OCR-free Document Understanding Transformer.” *ECCV*, 2022.
- Qwen Team. “Qwen3-VL Technical Report.” [arXiv:2511.21631](https://arxiv.org/abs/2511.21631), 2025.

## Chapter 12. Evaluating vision and multimodal models

A model is only as good as the evidence that it works under deployment conditions. Vision evaluation has three layers: task metrics on held-out data, robustness and fairness under shift, and, for multimodal models, broad capability benchmarks that are noisy, saturate quickly and are often contaminated. Treat evaluation as an engineered system with its own error bars.

### 12.1 Task metrics recap

| Task | Primary metric | Chapter |
| --- | --- | --- |
| Classification | Top-1/top-5 accuracy, macro F1, AUROC for imbalanced or medical tasks | 2 |
| Detection | COCO AP@\[.5:.95\], AP50, per-class AP | 5 |
| Segmentation | mIoU, mask AP, PQ, Dice and HD95 | 6 |
| Tracking | HOTA, IDF1 | 7 |
| Depth | AbsRel, δ < 1.25 | 8 |
| Generation | FID, CLIP score, human preference | 9 |
| Retrieval | Recall@K | 10 |
| Document QA | ANLS, exact match | 11 |

### 12.2 Calibration

A model is calibrated if, among predictions with confidence 0.8, about 80% are correct. Expected calibration error bins predictions into M confidence bins B\_m over n samples:

```latex
\mathrm{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{n} \, \big| \mathrm{acc}(B_m) - \mathrm{conf}(B_m) \big|
```

Modern deep networks are often overconfident (Guo et al., ICML 2017); temperature scaling on a validation set is a cheap, effective fix. Calibration matters whenever a threshold triggers an action: a human review queue, a brake command, a clinical flag.

### 12.3 Robustness and distribution shift

- **Synthetic corruptions:** ImageNet-C (Hendrycks and Dietterich, ICLR 2019) applies 15 corruptions at 5 severities (noise, blur, weather, digital).
- **Natural shifts:** ImageNetV2 (Recht et al., ICML 2019) re-collected the test set and found 11 to 14 point accuracy drops for many models; ImageNet-R (renditions), ImageNet-Sketch, ImageNet-A (natural adversarial examples) and ObjectNet (Barbu et al., NeurIPS 2019; controlled backgrounds, rotations and viewpoints) probe different failure modes.
- **Spurious correlations:** models learn backgrounds and textures; Waterbirds and similar benchmarks measure worst-group accuracy.
- **Deployment shift:** new cameras, ISPs, geographies, seasons, lighting and patient populations. The only reliable test is a held-out set collected the way deployment data will be.

### 12.4 Multimodal capability benchmarks

| Benchmark | What it measures | Known issues |
| --- | --- | --- |
| MMMU (Yue et al., CVPR 2024) and MMMU-Pro | College-level multi-discipline questions with images | Some questions answerable without the image; Pro version filters these |
| MMBench (Liu et al., ECCV 2024) | Broad perception and reasoning skills, circular evaluation of options | Multiple-choice format favours elimination |
| MathVista (Lu et al., ICLR 2024) | Visual mathematical reasoning | Mix of datasets of uneven quality |
| MMStar (Chen et al., NeurIPS 2024) | Curated to require the image and to avoid leakage | Smaller size, wider error bars |
| BLINK (Fu et al., ECCV 2024) | Core perception (depth order, correspondence, reflectance) that humans solve “in a blink” | Showed large gaps between VLMs and humans at release |
| RealWorldQA (xAI, 2024) | Spatial questions on real-world photos | Small |
| Video-MME (Fu et al., 2024), MVBench, EgoSchema | Video understanding across lengths | Single-frame and blind shortcuts |
| POPE, CHAIR | Object hallucination | Narrow scope |
| ScreenSpot and successors | GUI element grounding | Fast saturation |

Two checks expose shortcut-prone benchmarks: run a **blind baseline** (the LLM with the image removed) and a **single-frame baseline** for video. MMStar’s authors found many items in popular benchmarks could be answered without the image or had leaked into training data.

### 12.5 Statistics: error bars are mandatory

For accuracy p on n independent items, the standard error is √(p(1 − p)/n). A normal 95% interval is p ± 1.96·SE.

**Worked example.** Model A scores 72.0% and model B 69.0% on a 500-question benchmark. Each has SE ≈ √(0.7 × 0.3 / 500) ≈ 2.0 points, so each 95% interval is about ±4 points, and the 3-point difference is not clearly significant on unpaired intervals. Because both models answered the same items, use a **paired** test (McNemar’s test, or a paired bootstrap over items): if they disagree on only 60 items and A wins 40 of those, the sign test gives p ≈ 0.013, a much stronger result. Always report the paired analysis when comparing models on the same set, and several seeds for anything trained.

The companion *AI Research Methods* volume covers bootstrap intervals, multiple comparisons and benchmark design in depth.

### 12.6 Model-graded and human evaluation

Open-ended answers (captions, explanations, agent trajectories) need human raters or model judges. Model judges are biased toward longer answers, toward their own outputs and by answer position. Calibrate a judge against a few hundred human ratings, randomize option order, and report agreement (Cohen’s κ). For generation, pairwise human preference with an Elo or Bradley–Terry model is the most trusted signal.

### 12.7 Contamination and saturation

Web-scale pretraining likely includes many public test images and questions. Signs of contamination: near-perfect scores on old benchmarks with weak performance on freshly collected equivalents. Defences: private held-out sets, newly collected items dated after training cutoffs, perturbation tests (rephrase questions, reorder options, crop or re-render images) and canary strings.

### 12.8 Fairness and subgroup evaluation

Report performance by subgroup wherever groups exist: skin tone for dermatology and face analysis, geography and income for recognition (De Vries et al., CVPR Workshops 2019, found commercial recognizers were markedly less accurate on images from lower-income households in the Dollar Street collection), scanner manufacturer for radiology. Worst-group accuracy and the gap between best and worst groups are as important as the mean.

### 12.9 Tooling

Open harnesses such as VLMEvalKit (OpenCompass) and lmms-eval standardize prompts, parsing and scoring across dozens of multimodal benchmarks. Use them for comparability, but pin versions and inspect parsing failures: answer extraction errors are a frequent source of misleading scores.

### Chapter summary

- Choose metrics that match the decision the model supports; add calibration whenever thresholds trigger actions.
- Test under synthetic, natural and deployment shift; collect a deployment-like held-out set.
- Multimodal benchmarks are noisy and shortcut-prone; run blind and single-frame baselines.
- Report error bars and paired tests; a 3-point gap on 500 items may be noise.
- Watch for contamination, judge bias and subgroup gaps.

### Reading list

- Guo, C. et al. “On Calibration of Modern Neural Networks.” *ICML*, 2017.
- Hendrycks, D. and Dietterich, T. “Benchmarking Neural Network Robustness to Common Corruptions and Perturbations.” *ICLR*, 2019.
- Recht, B. et al. “Do ImageNet Classifiers Generalize to ImageNet?” *ICML*, 2019.
- Yue, X. et al. “MMMU: A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI.” *CVPR*, 2024.
- Chen, L. et al. “Are We on the Right Way for Evaluating Large Vision-Language Models?” (MMStar) *NeurIPS*, 2024.
- Fu, X. et al. “BLINK: Multimodal Large Language Models Can See but Not Perceive.” *ECCV*, 2024.

## Chapter 13. Deploying vision on edge devices

Most cameras are not attached to data centres. Phones, cars, drones, factory sensors, medical devices and smart glasses must run perception locally for latency, privacy, bandwidth and reliability. Edge deployment is a co-design problem across model, numerics, runtime and hardware, and the target chip, not a desktop GPU, is the only valid benchmark.

### 13.1 The constraints

| Constraint | Typical range | Consequence |
| --- | --- | --- |
| Latency | 1–33 ms per frame for real-time (30 fps); under 20 ms motion-to-photon for AR rendering | Budget every stage, including pre- and post-processing |
| Memory | Kilobytes (microcontrollers) to a few GB (phones) | Weights plus activations must fit; activations often dominate at high resolution |
| Power and thermals | Milliwatts (always-on sensors) to tens of watts (automotive) | Sustained throughput under thermal throttling is lower than burst |
| Compute | Under 1 to several hundred TOPS (INT8) on mobile and automotive NPUs | Vendor TOPS figures assume ideal operators and sparsity |
| Operator support | Varies by NPU and runtime | Unsupported layers fall back to CPU and destroy latency |

Many vision models on edge accelerators are **memory-bandwidth bound**, not compute bound: moving weights and activations costs more time and energy than multiplying them. The roofline model makes this explicit: attainable throughput = min(peak compute, memory bandwidth × arithmetic intensity), where arithmetic intensity is operations per byte moved. Depthwise convolutions and attention at high resolution have low intensity, which is why FLOP counts mispredict real latency.

### 13.2 Quantization

Uniform affine quantization maps a real value x to an integer q with scale s and zero point z:

```latex
q = \mathrm{clamp}\left( \mathrm{round}\!\left( \frac{x}{s} \right) + z,\; q_{min},\; q_{max} \right), \qquad \hat{x} = s\,(q - z)
```

**Worked example.** Activations in a layer range from −2.0 to 6.0. For unsigned 8-bit (0 to 255), s = 8.0 / 255 ≈ 0.0314 and z = round(2.0 / 0.0314) = 64. The value 1.5 maps to round(1.5 / 0.0314) + 64 = 48 + 64 = 112, which dequantizes to 0.0314 × 48 ≈ 1.506. One outlier activation at 60.0 would stretch the range tenfold and lose most precision for ordinary values, which is why outlier handling (clipping, per-channel scales, SmoothQuant-style rebalancing) matters.

- **Post-training quantization (PTQ):** calibrate ranges on a few hundred representative images. INT8 PTQ usually costs under 1 point of accuracy for CNNs; ViTs are more sensitive because of LayerNorm and softmax outliers.
- **Quantization-aware training (QAT):** simulate quantization in the forward pass with a straight-through estimator for gradients. Recovers most of the accuracy lost to INT8 and enables INT4 weights.
- **Granularity:** per-channel weight scales are standard; per-token or per-group scales help transformers.
- **Mixed precision:** keep sensitive layers (first, last, attention softmax) in FP16.
- **Calibration data must match deployment:** night-time images, a new sensor or a new ISP can push activations outside the calibrated range.

### 13.3 Other compression methods

- **Knowledge distillation** (Hinton et al., 2015): train a small student to match a large teacher’s soft outputs or features. For detection and segmentation, feature distillation and distilled foundation encoders (MobileSAM, EfficientViT-SAM, distilled DINOv2/DINOv3 students) are highly effective.
- **Pruning:** unstructured sparsity rarely speeds up real hardware unless the accelerator supports it; structured pruning (whole channels, heads or blocks) gives real speedups. 2:4 semi-structured sparsity is supported on recent NVIDIA GPUs.
- **Efficient architecture search:** hardware-aware NAS (MnasNet, Tan et al., CVPR 2019; Once-for-All, Cai et al., ICLR 2020) optimizes directly for measured latency on a target device.
- **Token reduction** for ViTs and VLMs: token merging, lower input resolution, region-of-interest cropping and early exits.
- **Temporal reuse:** for video, run the heavy model every Nth frame and track in between, or skip computation where the image has not changed.

### 13.4 Runtimes and toolchains

| Target | Common toolchain |
| --- | --- |
| NVIDIA Jetson, automotive DRIVE, data-centre GPUs | TensorRT, often via ONNX export |
| Apple devices | Core ML (via coremltools), running on the Neural Engine, GPU or CPU |
| Android and cross-platform mobile | LiteRT (formerly TensorFlow Lite), ExecuTorch (PyTorch), ONNX Runtime Mobile, vendor NPU SDKs such as Qualcomm AI Engine Direct |
| Intel CPUs, GPUs and NPUs | OpenVINO |
| Microcontrollers | LiteRT for Microcontrollers, vendor-specific compilers |
| Browsers | WebGPU and WebAssembly backends (ONNX Runtime Web, Transformers.js) |

Export is where many projects lose weeks. Freeze dynamic shapes where possible, replace exotic operators, validate numerical parity layer by layer against the training framework, and keep a regression test that compares outputs on a fixed image set after every conversion.

### 13.5 On-device vision-language models

Small VLMs now run on phones and laptops. The bottleneck is usually the vision encoder’s time to first token at high resolution, not LLM decoding. FastVLM (Vasu et al., CVPR 2025) reduces this with a hybrid encoder that emits fewer, higher-quality tokens. General strategies: a compact encoder (SigLIP-small class or a hybrid), aggressive token merging, an LLM of 0.5–4B parameters with 4-bit weights, and caching image embeddings across turns. For always-on wearables, split the work: a tiny always-on detector or wake model on a low-power core, with the VLM invoked only on user request or on a trigger, possibly offloaded to a paired phone.

### 13.6 A deployment workflow

1. Define the operating envelope: target device, frame rate, resolution, power budget, accuracy floor on a deployment-like test set.
2. Benchmark candidate architectures on the device early, before training at scale.
3. Train or fine-tune with the deployment resolution and augmentations matching the device camera and ISP.
4. Distil and quantize; compare accuracy and latency at each step.
5. Export, verify numerical parity and check that every operator runs on the accelerator.
6. Profile the whole pipeline: capture, ISP, resize, colour conversion, inference, post-processing, rendering.
7. Test sustained performance under thermal load and battery saver modes.
8. Monitor in the field: log confidence distributions and sampled failures (with consent) to catch drift.

### Chapter summary

- Edge vision is bound by latency, memory, power and operator support; measure on the target chip.
- Many models are memory-bandwidth bound; FLOPs mispredict latency.
- INT8 quantization is routine; calibrate on deployment-like data and watch for outliers, especially in ViTs.
- Distillation, structured pruning, hardware-aware NAS and token reduction are the main compression levers.
- On-device VLMs are limited by encoder latency; split always-on sensing from on-demand reasoning.

### Reading list

- Jacob, B. et al. “Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference.” *CVPR*, 2018.
- Hinton, G., Vinyals, O. and Dean, J. “Distilling the Knowledge in a Neural Network.” arXiv:1503.02531, 2015.
- Tan, M. et al. “MnasNet: Platform-Aware Neural Architecture Search for Mobile.” *CVPR*, 2019.
- Cai, H. et al. “Once-for-All: Train One Network and Specialize it for Efficient Deployment.” *ICLR*, 2020.
- Williams, S., Waterman, A. and Patterson, D. “Roofline: An Insightful Visual Performance Model for Multicore Architectures.” *Communications of the ACM*, 2009.
- Vasu, P. K. A. et al. “FastVLM: Efficient Vision Encoding for Vision Language Models.” *CVPR*, 2025 ([arXiv:2412.13303](https://arxiv.org/abs/2412.13303)).

## Chapter 14. Applications: medical imaging, autonomous driving and augmented reality

Three domains show how the methods of this book become products, and how each domain’s constraints reshape them. Medical imaging is bounded by evidence and regulation, autonomous driving by safety under an open world, and augmented reality by latency, power and privacy on the body.

### 14.1 Medical imaging

Medical imaging is the largest regulated market for computer vision. An analysis of the U.S. FDA’s list of AI-enabled devices counted 1,614 devices as of September 2026, of which about 1,230 (roughly 76%) were in radiology ([The Medical Futurist](https://medicalfuturist.com/the-current-state-of-fda-approved-ai-based-medical-devices); the specialty breakdown is the authors’ analysis of the FDA list).

**Tasks and methods.**

- **Detection and triage:** flag intracranial haemorrhage, pulmonary embolism, fractures or lung nodules for prioritized reading.
- **Segmentation:** organs, tumours and lesions for radiotherapy planning and volumetry; nnU-Net (Chapter 6) is the reference baseline, with promptable models (MedSAM) for interactive work.
- **Screening:** diabetic retinopathy from retinal photographs (Gulshan et al., *JAMA*, 2016) and mammography.
- **Computational pathology:** gigapixel whole-slide images are tiled into thousands of patches; multiple-instance learning aggregates patch features into slide-level predictions. Self-supervised pathology foundation models trained on hundreds of thousands to over a million slides, such as UNI (Chen et al., *Nature Medicine*, 2024), Virchow (Vorontsov et al., *Nature Medicine*, 2024) and Prov-GigaPath (Xu et al., *Nature*, 2024), now provide strong frozen features.
- **Report generation and multimodal assistants:** VLMs draft radiology reports and answer questions; frontier vendors report results on medical VQA benchmarks but state their general models are not intended for diagnosis.

**Evidence from a randomized trial.** The Swedish MASAI trial randomized 105,934 women to AI-supported or standard double reading of screening mammograms. Earlier reports found AI support detected 29% more cancers without more false positives and cut radiologists’ screen-reading workload by 44%. Final results reported in *The Lancet* (early 2026) showed sensitivity of 80.5% versus 73.8%, equal specificity (98.5%), and an interval cancer rate of 1.55 versus 1.76 per 1,000, a reduction that was not statistically significant ([ASCO Post summary](https://ascopost.com/articles/2026/02-february/randomized-trial-shows-ai-supported-mammography-improves-sensitivity-and-lowers-interval-cancer-rate/)). This is the kind of prospective evidence the field needs more of.

**What goes wrong.**

1. **Shortcut learning:** pneumonia classifiers learned hospital-specific markers and scanner differences rather than pathology (Zech et al., *PLOS Medicine*, 2018).
2. **Site and scanner shift:** performance drops on data from new hospitals, vendors and protocols; external validation on multiple sites is essential.
3. **Label noise and prevalence:** reference standards are imperfect; enriched test sets inflate positive predictive value compared with real screening prevalence.
4. **Workflow fit:** a tool that adds clicks or alerts without changing decisions brings no benefit.
5. **Subgroup gaps:** dermatology models trained mostly on light skin perform worse on dark skin; report results by subgroup.

**Regulation in brief.** In the United States most imaging AI is cleared through the 510(k) pathway as software as a medical device, with predetermined change control plans now allowing defined post-market updates. In the EU, medical AI falls under the Medical Device Regulation and is high-risk under the AI Act. See *AI Safety and Governance* for detail.

### 14.2 Autonomous driving

A driving stack must perceive, predict and plan in real time with near-zero tolerance for catastrophic error. Commercial driverless robotaxi services operate in several U.S. and Chinese cities, while consumer vehicles mostly offer supervised driver assistance.

**Sensors.** Cameras (rich semantics, cheap, poor depth at range), lidar (accurate 3D, costlier, degraded by heavy rain and fog), radar (velocity, robust to weather, low resolution) and ultrasonic sensors for parking. Camera-only and multi-sensor philosophies coexist in industry; the stereo error analysis in Chapter 8 explains why long-range depth from cameras alone is hard.

**Perception in bird’s-eye view.** Modern stacks lift multi-camera features into a common top-down grid:

- **Lift-Splat-Shoot** (Philion and Fidler, ECCV 2020) predicts a depth distribution per pixel and splats features into BEV.
- **BEVFormer** (Li et al., ECCV 2022) uses spatial cross-attention from BEV queries to image features plus temporal self-attention.
- **BEVFusion** (Liu et al., ICRA 2023) fuses camera and lidar in BEV.
- **Occupancy networks** predict 3D voxel occupancy and semantics, handling arbitrary obstacles that box detectors miss.

**End-to-end and foundation approaches.** UniAD (Hu et al., CVPR 2023 Best Paper) chains detection, tracking, mapping, motion forecasting and planning in one network optimized for the planning goal. Research and industry are moving toward larger end-to-end models, vision-language-action models that can explain decisions, and learned world models used for simulation and closed-loop evaluation. Open-loop metrics (for example L2 error to the logged trajectory) correlate poorly with closed-loop driving quality, so closed-loop simulation (CARLA, nuPlan and successors) matters.

**Benchmarks.** KITTI (Geiger et al., CVPR 2012), nuScenes (Caesar et al., CVPR 2020; NDS metric), Waymo Open Dataset (Sun et al., CVPR 2020) and Argoverse 2.

**Safety engineering.** ISO 26262 (functional safety) and ISO 21448 (SOTIF, safety of the intended functionality) frame how perception limits are analysed. Practitioners focus on the long tail: rare objects, unusual weather, construction zones and emergency vehicles. Data engines that mine fleet data for failure cases, auto-label them with offline models and retrain are the core competitive capability.

### 14.3 Augmented reality and smart glasses

AR overlays digital content anchored to the physical world, on headsets or lightweight glasses. Vision underpins every part of it.

| Function | Vision method | Constraint |
| --- | --- | --- |
| Head tracking (6-DoF pose) | Visual-inertial odometry and SLAM (Chapter 8) | Low drift, high rate, under a few milliwatts per camera on glasses |
| World understanding | Plane detection, depth, meshing, semantic segmentation | Must update as the scene changes |
| Hand tracking | Keypoint estimation from monochrome cameras | Robust to occlusion and fast motion |
| Eye tracking | Infrared cameras and gaze regression | Enables foveated rendering and gaze input; highly sensitive biometric data |
| Visual assistant | On-device or phone-offloaded VLM with OCR and grounding (Chapter 11) | Battery, heat and response time |

**Latency.** Rendered content must stay locked to the world. Motion-to-photon latency under about 20 ms is the common target to avoid perceived swim and discomfort; tracking therefore runs on dedicated low-power hardware, with prediction and late-stage reprojection correcting the final frame.

**Power and thermals.** Glasses-class devices have battery budgets of roughly one to a few watt-hours and must stay cool against the skin. The practical architecture is tiered: always-on tracking on a low-power coprocessor; heavier perception on demand; large VLM queries offloaded to a phone or the cloud. Chapter 13’s quantization, distillation and token-reduction methods are central here.

**Privacy and social acceptability.** Outward cameras capture bystanders. Good practice includes visible recording indicators, on-device processing by default, not storing raw frames, and refusing to identify strangers by face. Eye-tracking data can reveal health and attention and needs strict handling.

### Chapter summary

- Medical imaging AI is mostly radiology; prospective trials such as MASAI show real benefit, while shortcut learning and site shift remain the main risks.
- Driving stacks perceive in bird’s-eye view, are moving toward end-to-end and world-model approaches, and must be evaluated closed-loop on the long tail.
- AR depends on low-latency tracking, tiered compute for power, and privacy-by-design for bystanders and gaze data.

### Reading list

- Gulshan, V. et al. “Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy in Retinal Fundus Photographs.” *JAMA*, 2016.
- Zech, J. et al. “Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs.” *PLOS Medicine*, 2018.
- Lång, K. et al. “Artificial intelligence-supported screen reading versus standard double reading in the Mammography Screening with Artificial Intelligence trial (MASAI).” *The Lancet Oncology*, 2023.
- Chen, R. J. et al. “Towards a general-purpose foundation model for computational pathology.” *Nature Medicine*, 2024.
- Li, Z. et al. “BEVFormer: Learning Bird’s-Eye-View Representation from Multi-Camera Images via Spatiotemporal Transformers.” *ECCV*, 2022.
- Hu, Y. et al. “Planning-oriented Autonomous Driving.” *CVPR*, 2023.
- Campos, C. et al. “ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map SLAM.” *IEEE Transactions on Robotics*, 2021.

## Chapter 15. The late-2026 frontier

At the end of 2026, computer vision is converging into a few large, general systems: geometry foundation models that reconstruct the 3D and 4D world in one pass, promptable perception models that segment and lift any concept, natively multimodal language models that read, point and reason over images and video, and world models and vision-language-action models that connect seeing to acting. This chapter maps those trends, flags what is verified and what is still claim, and lists the open problems most worth a specialist’s time.

### 15.1 Perception is becoming geometric and four-dimensional

The 2025 and 2026 CVPR best papers both went to feed-forward reconstruction. VGGT (CVPR 2025) predicted cameras, depth and point tracks from many views in one pass (Chapter 8). **D4RT** (“Efficiently Reconstructing Dynamic Scenes One D4RT at a Time”, Zhang et al., Google DeepMind, UCL and Oxford), the [CVPR 2026 Best Paper](https://cvpr.thecvf.com/Conferences/2026/News/Best_Papers), extends this to dynamic scenes: one transformer estimates depth, spatio-temporal correspondence and camera parameters from video. The CVPR 2026 Best Student Paper (Xiang et al., “Native and Compact Structured Latents for 3D Generation”) introduced the O-Voxel representation for higher-quality generated 3D assets. Expect optimization-based SfM and per-scene NeRF or splatting to become refinement steps on top of feed-forward predictions.

### 15.2 Promptable perception for any concept, in 2D and 3D

The Segment Anything line now spans images, video (SAM 2), open-vocabulary concepts that return every instance (SAM 3, ICLR 2026) and single-image 3D reconstruction. **SAM 3D** (“SAM 3D: 3Dfy Anything in Images”, Chen et al., Meta; [arXiv:2511.16624](https://arxiv.org/abs/2511.16624)), a CVPR 2026 Best Paper Honorable Mention, generates geometry, texture and layout of objects from one image and reported at least a 5:1 human-preference win rate on real-world objects and scenes. The practical result: annotation, inspection and AR content creation can start from a text prompt or a click rather than a labelled dataset.

### 15.3 Natively multimodal frontier models

Frontier proprietary models now treat vision as a first-class input and output. Google’s description of **Gemini 3 Pro** vision capabilities ([Google blog, December 5, 2025](https://blog.google/technology/developers/gemini-3-pro-vision/)) is representative of the category: document derendering into HTML, Markdown or LaTeX; pixel-coordinate pointing and point tracking; screen understanding for computer-use agents; video reasoning at higher frame rates; and a developer setting that trades visual resolution against token cost. Google reported 80.5% on CharXiv Reasoning, above the human baseline. Open models are close behind: **Qwen3-VL** ([arXiv:2511.21631](https://arxiv.org/abs/2511.21631)) offers dense and mixture-of-experts models up to 235B total parameters with a native 256K-token interleaved context. Vendor benchmark claims are self-reported; check independent evaluations before relying on any single score.

**Reasoning with images.** Since 2025, leading models “think with images”: during a reasoning chain they crop, zoom, rotate or mark up the input with tools, then continue reasoning. Training increasingly uses reinforcement learning with verifiable rewards on visual math, charts, grounding and spatial puzzles. This improves fine-detail tasks but adds latency and cost, and the reasoning traces are not guaranteed to reflect how the answer was produced.

### 15.4 World models

A world model predicts how a scene will evolve, often conditioned on actions. Two styles coexist:

- **Generative, pixel-space world models.** DeepMind’s **Genie 3** ([announced August 5, 2025](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)) generates navigable environments from text at 720p and 24 frames per second, consistent for several minutes with visual memory of about a minute, and supports text-triggered “world events”. DeepMind lists limits: a narrow action space, weak multi-agent interaction, imperfect real-world geography and sessions of minutes, not hours. It was released as a limited research preview.
- **Predictive, latent-space world models.** V-JEPA 2 (Chapter 7) predicts in representation space and uses an action-conditioned predictor for robot planning, avoiding the cost of rendering pixels.

Uses include training agents in simulation, generating rare driving scenarios, and evaluating policies closed-loop. The central open question is physical faithfulness: a world model that looks right can still violate contact, mass and causality in ways that mislead a policy trained inside it.

### 15.5 From seeing to acting: vision-language-action models

Vision-language-action (VLA) models extend VLMs to output robot actions. The line runs from RT-2 (Brohan et al., 2023), which co-fine-tuned a VLM to emit action tokens, through OpenVLA (Kim et al., 2024), an open 7B VLA, and Physical Intelligence’s π0 (Black et al., 2024), which uses flow matching for continuous action chunks, to **Gemini Robotics 1.5** (Google DeepMind, September 2025; [arXiv:2510.03342](https://arxiv.org/abs/2510.03342)), which pairs an embodied-reasoning model that plans and calls tools with a VLA that executes, and reports transfer of skills across different robot bodies. Similar ideas appear in games: NitroGen (Magne et al., NVIDIA and collaborators; CVPR 2026 Honorable Mention) is a vision-action foundation model trained on 40,000 hours of gameplay across more than 1,000 games. Computer-use agents that operate graphical interfaces from screenshots are the software analogue and depend directly on GUI grounding quality (Chapter 11).

### 15.6 Efficiency and the edge

The cost of vision tokens is the binding constraint for VLMs at scale and on devices. Expect continued work on native-resolution encoders with fewer, richer tokens (FastVLM), adaptive resolution chosen per query, video token compression and streaming memory, and distilled students of foundation encoders (DINOv3, SAM-family) for phones, cars and glasses.

### 15.7 Open problems worth working on

1. **Spatial and physical reasoning.** VLMs still fail at counting, relative depth, mental rotation, occlusion reasoning and intuitive physics far more than at recognition (BLINK and successors document this).
2. **Long-horizon video memory.** Reliable recall and reasoning over hours of video, including egocentric streams from wearables, without linear growth in cost.
3. **Grounded faithfulness.** Answers that cite verifiable regions, and reasoning traces that actually reflect the model’s computation.
4. **Physically faithful world models** that can be trusted for policy training and safety validation.
5. **Evaluation that does not saturate or leak.** Private, refreshed, deployment-like test sets and closed-loop evaluation for agents and driving.
6. **Robustness and calibration under shift**, especially in medicine and on new sensors.
7. **Data provenance and rights.** Training data consent, copyright and licensing for images and video remain unresolved legally and technically.
8. **Privacy for always-on cameras.** On-device processing, bystander protection and resistance to face identification misuse.
9. **Energy and cost.** Video models and long-context VLMs are expensive to train and serve; efficiency is a research problem, not only an engineering one.

### 15.8 Building a career in vision and multimodal AI

- **Master the foundations** in Chapters 1 to 4: geometry, convolution, attention and self-supervision do not go out of date.
- **Be fluent with foundation models:** fine-tuning DINO-class encoders, prompting and adapting SAM-family models, and fine-tuning open VLMs with parameter-efficient methods.
- **Own evaluation:** the specialists who can build trustworthy test sets and diagnose failure modes are scarce and valuable.
- **Learn one deployment target deeply:** a mobile NPU, Jetson-class hardware or a cloud serving stack.
- **Pick a domain:** medicine, driving, robotics, AR, remote sensing or documents. Domain knowledge is the hardest part to replace.
- **Read primary sources and reproduce results.** A weekly habit of reading two papers and reproducing one result a month compounds quickly.

### Chapter summary

- Feed-forward 3D and 4D reconstruction (VGGT, D4RT) and promptable 2D/3D perception (SAM 3, SAM 3D) lead perception research.
- Natively multimodal frontier models read documents, point, understand screens and reason with images; open models such as Qwen3-VL follow closely.
- World models (Genie 3, V-JEPA 2) and VLAs (Gemini Robotics 1.5, π0) connect perception to action but are not yet physically reliable.
- Spatial reasoning, long video, faithfulness, evaluation, provenance, privacy and efficiency are the open problems.

### Reading list

- Zhang, C. et al. “Efficiently Reconstructing Dynamic Scenes One D4RT at a Time.” *CVPR*, 2026.
- Chen, X. et al. “SAM 3D: 3Dfy Anything in Images.” [arXiv:2511.16624](https://arxiv.org/abs/2511.16624), 2025.
- Gemini Robotics Team. “Gemini Robotics 1.5.” [arXiv:2510.03342](https://arxiv.org/abs/2510.03342), 2025.
- Brohan, A. et al. “RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control.” *CoRL*, 2023.
- Kim, M. J. et al. “OpenVLA: An Open-Source Vision-Language-Action Model.” *CoRL*, 2024.
- Black, K. et al. "π0: A Vision-Language-Action Flow Model for General Robot Control." arXiv:2410.24164, 2024.
- Google DeepMind. “Genie 3: A new frontier for world models.” [Blog post](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/), August 2025.

## Appendices

### Appendix A. Notation

| Symbol | Meaning |
| --- | --- |
| H, W, C | Image height, width and channels |
| K | Camera intrinsic matrix |
| R, t | Camera rotation and translation (extrinsics) |
| f, B, d | Focal length (pixels), stereo baseline, disparity |
| P | Patch size in a vision transformer |
| N | Number of tokens or batch size (stated in context) |
| D | Embedding dimension |
| τ | Softmax temperature |
| σ(·) | Sigmoid function; σ alone in NeRF is volume density |
| IoU | Intersection over union |
| AP, mAP | Average precision, mean over classes |
| PQ, SQ, RQ | Panoptic, segmentation and recognition quality |
| ECE | Expected calibration error |
| s, z | Quantization scale and zero point |

### Appendix B. Key datasets

| Dataset | Domain | Size (approximate) | Typical use |
| --- | --- | --- | --- |
| ImageNet-1k (Deng et al., CVPR 2009; Russakovsky et al., IJCV 2015) | Object classification | 1.28M training images, 1,000 classes | Classification, pretraining |
| COCO (Lin et al., ECCV 2014) | Everyday scenes | About 118k training images, 80 object classes | Detection, segmentation, captioning |
| LVIS (Gupta et al., CVPR 2019) | Long-tail instance segmentation | Over 1,200 categories on COCO images | Rare-class detection |
| ADE20K (Zhou et al., CVPR 2017) | Scene parsing | About 20k training images, 150 classes in the benchmark | Semantic segmentation |
| Cityscapes (Cordts et al., CVPR 2016) | Urban driving | 5,000 finely annotated images | Segmentation |
| SA-1B (Kirillov et al., 2023) | General segmentation | 11M images, 1.1B masks | Promptable segmentation |
| SA-V (Ravi et al., 2024) | Video segmentation | About 51k videos, 35.5M masks | Video object segmentation |
| Kinetics-700 (Carreira et al., 2019) | Human actions | About 650k clips, 700 classes | Action recognition |
| Something-Something v2 (Goyal et al., ICCV 2017) | Fine-grained motion | About 220k clips, 174 classes | Temporal reasoning |
| Ego4D (Grauman et al., CVPR 2022) | Egocentric video | About 3,670 hours | Wearable and AR research |
| LAION-5B (Schuhmann et al., NeurIPS 2022) | Web image–text pairs | 5.85B pairs | Contrastive pretraining (subject to filtering and licensing review) |
| KITTI, nuScenes, Waymo Open | Autonomous driving | Multi-sensor driving logs | 3D detection, tracking, planning |
| ScanNet (Dai et al., CVPR 2017) | Indoor 3D | About 1,500 RGB-D scans | 3D reconstruction and understanding |
| DocVQA, ChartQA | Documents and charts | Tens of thousands of questions | Document AI |

Before using any dataset, check its licence, consent basis and known label problems. Several widely used web datasets have been withdrawn or filtered after audits found harmful or personal content.

### Appendix C. Master reading list

If you read only twenty works, read these, roughly in this order.

1. Szeliski, R. *Computer Vision: Algorithms and Applications*, 2nd ed., 2022.
2. Hartley, R. and Zisserman, A. *Multiple View Geometry in Computer Vision*, 2nd ed., 2004.
3. Krizhevsky, A. et al. “ImageNet Classification with Deep Convolutional Neural Networks.” *NeurIPS*, 2012.
4. He, K. et al. “Deep Residual Learning for Image Recognition.” *CVPR*, 2016.
5. Ren, S. et al. “Faster R-CNN.” *NeurIPS*, 2015.
6. Ronneberger, O. et al. “U-Net.” *MICCAI*, 2015.
7. Dosovitskiy, A. et al. “An Image is Worth 16x16 Words.” *ICLR*, 2021.
8. Carion, N. et al. “End-to-End Object Detection with Transformers.” *ECCV*, 2020.
9. Chen, T. et al. “SimCLR.” *ICML*, 2020.
10. He, K. et al. “Masked Autoencoders Are Scalable Vision Learners.” *CVPR*, 2022.
11. Oquab, M. et al. “DINOv2.” *TMLR*, 2024.
12. Radford, A. et al. “Learning Transferable Visual Models From Natural Language Supervision.” *ICML*, 2021.
13. Kirillov, A. et al. “Segment Anything.” *ICCV*, 2023.
14. Mildenhall, B. et al. “NeRF.” *ECCV*, 2020.
15. Kerbl, B. et al. “3D Gaussian Splatting.” *SIGGRAPH*, 2023.
16. Rombach, R. et al. “High-Resolution Image Synthesis with Latent Diffusion Models.” *CVPR*, 2022.
17. Liu, H. et al. “Visual Instruction Tuning.” *NeurIPS*, 2023.
18. Alayrac, J.-B. et al. “Flamingo.” *NeurIPS*, 2022.
19. Wang, J. et al. “VGGT: Visual Geometry Grounded Transformer.” *CVPR*, 2025.
20. Recht, B. et al. “Do ImageNet Classifiers Generalize to ImageNet?” *ICML*, 2019.

### Appendix D. Sources checked for recent facts

The following pages were opened to confirm 2025–2026 facts used in this book (accessed December 2026).

- [DINOv3 paper, arXiv:2508.10104](https://arxiv.org/abs/2508.10104)
- [SAM 3 paper, arXiv:2511.16719](https://arxiv.org/abs/2511.16719)
- [SAM 3D paper, arXiv:2511.16624](https://arxiv.org/abs/2511.16624)
- [VGGT paper, arXiv:2503.11651](https://arxiv.org/abs/2503.11651)
- [V-JEPA 2 paper, arXiv:2506.09985](https://arxiv.org/abs/2506.09985)
- [SigLIP 2 paper, arXiv:2502.14786](https://arxiv.org/abs/2502.14786)
- [Qwen3-VL Technical Report, arXiv:2511.21631](https://arxiv.org/abs/2511.21631)
- [FastVLM paper, arXiv:2412.13303](https://arxiv.org/abs/2412.13303)
- [Gemini Robotics 1.5, arXiv:2510.03342](https://arxiv.org/abs/2510.03342)
- [CVPR 2026 Best Papers announcement](https://cvpr.thecvf.com/Conferences/2026/News/Best_Papers)
- [Gemini 3 Pro vision capabilities, Google blog](https://blog.google/technology/developers/gemini-3-pro-vision/)
- [Genie 3 announcement, Google DeepMind](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)
- [MASAI final results summary, ASCO Post](https://ascopost.com/articles/2026/02-february/randomized-trial-shows-ai-supported-mammography-improves-sensitivity-and-lowers-interval-cancer-rate/)
- [FDA AI-enabled device analysis, The Medical Futurist](https://medicalfuturist.com/the-current-state-of-fda-approved-ai-based-medical-devices)

**Not independently verified:** exact dataset sizes and headline gains for SAM 3, and vendor-reported benchmark scores for proprietary models. These are labelled in the text where they appear.
