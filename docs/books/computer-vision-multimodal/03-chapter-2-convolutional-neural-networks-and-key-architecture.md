# Chapter 2. Convolutional neural networks and key architectures


Convolutional networks turned vision from feature engineering into representation learning. Their two built-in assumptions, locality and weight sharing, make them data-efficient and fast, and they remain the default backbone wherever latency, memory or small datasets dominate.

## 2.1 The convolutional layer

A convolutional layer with C\_in input channels, C\_out output channels and a k×k kernel has C\_out × C\_in × k² weights plus C\_out biases, regardless of image size. For input size H×W, padding p, stride s and dilation d, the output spatial size is:

$$
H_{out} = \left\lfloor \frac{H + 2p - d(k-1) - 1}{s} \right\rfloor + 1
$$


Convolution is translation-equivariant: shifting the input shifts the feature map. Pooling and striding add approximate local invariance. The **receptive field** of a unit grows with depth; for a stack of layers with kernel k\_l and stride s\_l, the receptive field is r\_L = 1 + Σ\_l (k\_l − 1) ∏\_\{i\<l\} s\_i. The *effective* receptive field is much smaller and roughly Gaussian (Luo et al., NeurIPS 2016), which motivates explicit global context modules.

**Worked example: parameters and FLOPs.** A 3×3 convolution from 256 to 256 channels on a 56×56 map has 256 × 256 × 9 ≈ 590k weights and about 590k × 56 × 56 ≈ 1.85 billion multiply-accumulates (MACs). A depthwise separable version (3×3 depthwise, then 1×1 pointwise) needs 256 × 9 + 256 × 256 ≈ 67.8k weights and about 0.21 billion MACs: an 8.7× reduction, the core trick behind MobileNet.

## 2.2 Normalization, activation and regularization

- **Batch normalization** (Ioffe and Szegedy, 2015) normalizes each channel over the batch, then applies a learned scale and shift. It stabilizes training but behaves differently at test time and breaks with very small batches. Group normalization (Wu and He, 2018) and layer normalization avoid the batch dependence.
- **Activations:** ReLU is the standard; GELU and SiLU (Swish) are common in modern designs.
- **Regularization and augmentation:** weight decay, dropout, stochastic depth (Huang et al., 2016), label smoothing, Mixup (Zhang et al., 2018), CutMix (Yun et al., 2019), RandAugment (Cubuk et al., 2020). Augmentation policy often matters as much as architecture when comparing models.

## 2.3 The architectural lineage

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

## 2.4 Residual learning in one equation

A residual block computes y = x + F(x; W). The gradient with respect to x is I + ∂F/∂x, so an identity path always carries signal back through depth. Pre-activation ordering (He et al., ECCV 2016) puts normalization and activation inside F, keeping the identity path clean. This single idea is shared by every modern transformer.

## 2.5 Why CNNs are still relevant in 2026

- **Data efficiency:** with fewer than about a million labelled images and no strong pretrained model, a CNN usually beats a ViT trained from scratch.
- **Hardware friendliness:** convolutions map well to mobile NPUs, DSPs and microcontrollers; attention at high resolution is costlier in memory.
- **High-resolution dense tasks:** segmentation, super-resolution and low-level restoration still frequently use convolutional encoders or hybrids.
- **Hybrids:** many production backbones mix convolution stems or early stages with attention later (e.g. CoAtNet, Dai et al., 2021; MobileViT, Mehta and Rastegari, 2022; FastViT, Vasu et al., 2023).

The ConvNeXt result is the key lesson: much of the gap once attributed to attention came from training recipes, augmentation and macro-design. Compare architectures only under matched recipes.

## 2.6 Training a CNN classifier well: a checklist

1. Start from a pretrained checkpoint whenever one exists for a similar domain.
2. Use AdamW or SGD with momentum, cosine learning rate decay and linear warmup.
3. Apply RandAugment or TrivialAugment, Mixup/CutMix and label smoothing for classification.
4. Track calibration (expected calibration error) as well as accuracy.
5. Evaluate at the deployment resolution and on a held-out set from the deployment camera.
6. Check robustness on corrupted inputs (ImageNet-C style; Hendrycks and Dietterich, ICLR 2019).

## Chapter summary

- Convolution gives locality, weight sharing and equivariance; know the output-size and receptive-field formulas.
- Residual connections enable depth and are the most reused idea in deep learning.
- Efficiency tricks (depthwise separable convolutions, bottlenecks, compound scaling) define mobile vision.
- ConvNeXt showed that recipes and design details explain much of the CNN versus transformer gap.
- CNNs and hybrids remain the right choice for small data, tight latency and edge hardware.

## Reading list

- Krizhevsky, A., Sutskever, I. and Hinton, G. “ImageNet Classification with Deep Convolutional Neural Networks.” *NeurIPS*, 2012.
- He, K., Zhang, X., Ren, S. and Sun, J. “Deep Residual Learning for Image Recognition.” *CVPR*, 2016.
- Howard, A. et al. “MobileNets.” arXiv:1704.04861, 2017; Sandler, M. et al. “MobileNetV2.” *CVPR*, 2018.
- Tan, M. and Le, Q. “EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks.” *ICML*, 2019.
- Liu, Z. et al. “A ConvNet for the 2020s.” *CVPR*, 2022.
- Woo, S. et al. “ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders.” *CVPR*, 2023.
