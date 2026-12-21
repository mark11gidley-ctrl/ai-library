# Chapter 6. Segmentation, including promptable segmentation


Segmentation assigns labels to pixels. Semantic segmentation labels every pixel with a class; instance segmentation separates individual objects; panoptic segmentation does both for “things” and “stuff”. Since 2023, promptable foundation models (the Segment Anything family) have turned segmentation into an interactive, general-purpose tool.

## 6.1 Task definitions and metrics

| Task | Output | Standard metric |
| --- | --- | --- |
| Semantic | Class per pixel | Mean IoU (mIoU) over classes |
| Instance | Mask plus class per object | Mask AP (COCO protocol) |
| Panoptic | Class per pixel plus instance ID for things | Panoptic Quality (PQ) |
| Medical (binary or multi-organ) | Mask per structure | Dice coefficient, Hausdorff distance (HD95) |
| Interactive or promptable | Mask per prompt | mIoU vs number of clicks; J&F for video |

The Dice coefficient for prediction P and ground truth G is 2|P ∩ G| / (|P| + |G|); it relates to IoU by Dice = 2·IoU / (1 + IoU). Panoptic Quality (Kirillov et al., CVPR 2019) factors into segmentation and recognition quality:

$$
\mathrm{PQ} = \underbrace{\frac{\sum_{(p,g) \in TP} \mathrm{IoU}(p,g)}{|TP|}}_{\text{SQ}} \times \underbrace{\frac{|TP|}{|TP| + \tfrac{1}{2}|FP| + \tfrac{1}{2}|FN|}}_{\text{RQ}}
$$


Matches require IoU above 0.5, which makes the matching unique.

**Worked example: Dice versus IoU.** A tumour mask prediction overlaps ground truth by 800 pixels; the prediction has 1,000 pixels and the ground truth 1,200. IoU = 800 / (1,000 + 1,200 − 800) = 0.571. Dice = 1,600 / 2,200 = 0.727. Dice always reads higher than IoU for imperfect masks, so never compare a Dice score from one paper with an IoU score from another.

## 6.2 Semantic segmentation architectures

- **Fully Convolutional Networks** (Long et al., CVPR 2015): replace fully connected layers with convolutions and upsample, enabling dense prediction at any input size.
- **U-Net** (Ronneberger et al., MICCAI 2015): a symmetric encoder–decoder with skip connections at every scale. Still the dominant design in medical imaging; **nnU-Net** (Isensee et al., *Nature Methods*, 2021) automatically configures preprocessing, architecture and training and remains one of the strongest medical baselines.
- **DeepLab** (Chen et al., 2017–2018): atrous (dilated) convolution keeps resolution while enlarging receptive field; Atrous Spatial Pyramid Pooling (ASPP) captures multi-scale context. DeepLabv3+ adds a decoder.
- **PSPNet** (Zhao et al., CVPR 2017): pyramid pooling for global context.
- **SegFormer** (Xie et al., NeurIPS 2021): a hierarchical transformer encoder with a lightweight all-MLP decoder; efficient and robust.

## 6.3 Instance and universal segmentation

- **Mask R-CNN** (Chapter 5) predicts a 28×28 mask per detected box.
- **Query-based mask classification.** MaskFormer (Cheng et al., NeurIPS 2021) showed semantic segmentation can be cast as predicting a set of masks, each with a class. **Mask2Former** (Cheng et al., CVPR 2022) adds masked attention, which restricts each query’s cross-attention to its predicted mask region, and achieved state-of-the-art results on semantic, instance and panoptic segmentation with a single architecture.
- **OneFormer** (Jain et al., CVPR 2023) trains one model on all three tasks with a task token.

## 6.4 Promptable segmentation: the Segment Anything family

**SAM** (Kirillov et al., ICCV 2023) defined *promptable segmentation*: given an image and a prompt (points, a box or a coarse mask), return a valid mask. Its design separates a heavy image encoder (an MAE-pretrained ViT run once per image) from a lightweight prompt encoder and mask decoder that run in about 50 ms in a browser. To handle ambiguity, SAM outputs three candidate masks with predicted IoU scores. It was trained on SA-1B, about 1.1 billion masks on 11 million images, built with a model-in-the-loop data engine that moved from assisted manual annotation to fully automatic mask generation.

**SAM 2** (Ravi et al., arXiv:2408.00714, 2024; ICLR 2025) extends promptable segmentation to video. A streaming architecture with a Hiera encoder stores past frame features and predicted masks in a memory bank; memory attention conditions each new frame on that memory, so a click on one frame propagates a masklet through the video and can be corrected on any frame. It was trained with the SA-V dataset (about 35.5 million masks across about 51,000 videos) and is also faster and more accurate than SAM on images.

**SAM 3** (Carion et al., [arXiv:2511.16719](https://arxiv.org/abs/2511.16719), November 2025; ICLR 2026) adds *promptable concept segmentation*: given a short noun phrase (for example “yellow school bus”) or image exemplars, it detects, segments and tracks *every* instance of that concept in images and video, returning instance identities. It pairs an image-level detector with a SAM 2-style memory tracker sharing one backbone, and adds a presence head that decides whether the concept appears at all before localizing it, which reduces false positives. Meta built a large concept-labelled dataset with a human-plus-AI data engine and a new benchmark (SA-Co) for this task. Treat exact dataset sizes and reported gains as figures to confirm in the paper.

## 6.5 Using promptable models in practice

1. **Annotation acceleration.** SAM-class models cut polygon labelling time sharply; pair them with human verification and log correction rates.
2. **Zero-shot pipelines.** Combine an open-vocabulary detector (Grounding DINO, OWLv2) with SAM for text-to-mask (“Grounded-SAM” pattern), or use SAM 3 directly for concept prompts.
3. **Domain adaptation.** SAM is weaker on medical, microscopy and remote-sensing images with low contrast or unusual boundaries. Variants such as MedSAM (Ma et al., *Nature Communications*, 2024) fine-tune on domain data; measure Dice against nnU-Net before adopting.
4. **Edge deployment.** The image encoder dominates cost. Distilled encoders (MobileSAM, EfficientSAM, EfficientViT-SAM) trade some quality for 10× or greater speedups.
5. **Ambiguity.** For point prompts, keep SAM’s multi-mask output and choose by predicted IoU or by a downstream rule rather than always taking the first mask.

## Chapter summary

- Know mIoU, mask AP, PQ and Dice, and never compare Dice with IoU directly.
- U-Net and nnU-Net dominate medical segmentation; DeepLab and SegFormer are strong semantic baselines.
- Mask2Former unified semantic, instance and panoptic segmentation as mask classification.
- SAM made segmentation promptable; SAM 2 added video memory; SAM 3 adds text and exemplar concept prompts that find all instances.
- Validate promptable models on in-domain data; distil the encoder for edge use.

## Reading list

- Ronneberger, O., Fischer, P. and Brox, T. “U-Net: Convolutional Networks for Biomedical Image Segmentation.” *MICCAI*, 2015.
- Isensee, F. et al. “nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation.” *Nature Methods*, 2021.
- Kirillov, A. et al. “Panoptic Segmentation.” *CVPR*, 2019.
- Cheng, B. et al. “Masked-attention Mask Transformer for Universal Image Segmentation.” *CVPR*, 2022.
- Kirillov, A. et al. “Segment Anything.” *ICCV*, 2023.
- Ravi, N. et al. “SAM 2: Segment Anything in Images and Videos.” arXiv:2408.00714, 2024.
- Carion, N. et al. “SAM 3: Segment Anything with Concepts.” [arXiv:2511.16719](https://arxiv.org/abs/2511.16719), 2025.
