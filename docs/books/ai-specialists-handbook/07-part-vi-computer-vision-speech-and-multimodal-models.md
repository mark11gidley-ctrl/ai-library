# Part VI: Computer vision, speech and multimodal models


Vision, speech and language have converged on the same recipe: encode each modality into tokens or embeddings, then process them with transformers trained at scale. A specialist should know the classic tasks of each field and how modern multimodal models join them.

## 1. Computer vision

**Core tasks**

| Task | Output | Typical metric | Landmark methods |
| --- | --- | --- | --- |
| Image classification | One label per image | Top-1 / top-5 accuracy | ResNet, EfficientNet, ViT |
| Object detection | Boxes plus labels | Mean average precision (mAP) | Faster R-CNN (arXiv:1506.01497), YOLO (arXiv:1506.02640), DETR (arXiv:2005.12872) |
| Semantic and instance segmentation | Label per pixel or per object | Mean IoU, mask mAP | U-Net (arXiv:1505.04597), Mask R-CNN (arXiv:1703.06870) |
| Promptable segmentation | Mask for any prompted object | IoU | Segment Anything, SAM (arXiv:2304.02643), and SAM 2 for video (arXiv:2408.00714) |
| Depth, pose and 3-D | Depth maps, keypoints, 3-D scenes | Task-specific error | NeRF (arXiv:2003.08934), 3D Gaussian Splatting (arXiv:2308.04079) |
| Video understanding | Actions, tracks, captions | Accuracy, tracking metrics | Video transformers, SAM 2 |

**Architectures.** CNNs dominated until the Vision Transformer (ViT) showed that splitting an image into 16 × 16 patches and treating them as tokens works at scale (Dosovitskiy et al., arXiv:2010.11929). Swin Transformer added hierarchical windows (arXiv:2103.14030), and ConvNeXt showed modernized CNNs remain competitive. Self-supervised backbones such as DINOv2 provide strong general-purpose features without labels.

**Practice.** Augmentation, transfer learning from pretrained backbones, careful handling of class imbalance and label noise, and evaluation on images that look like deployment conditions (lighting, cameras, demographics) matter more than architecture choice for most applied projects.

## 2. Speech and audio

- **Representations.** Audio is usually converted to a log-mel spectrogram, or learned directly from waveforms with self-supervised encoders such as wav2vec 2.0 (Baevski et al., arXiv:2006.11477) and HuBERT (arXiv:2106.07447).
- **Automatic speech recognition (ASR).** CTC loss (Graves et al., ICML 2006) and encoder–decoder models; Whisper showed that weakly supervised training on 680,000 hours of web audio gives robust multilingual recognition (Radford et al., arXiv:2212.04356). The metric is word error rate (WER).
- **Text to speech (TTS).** Neural vocoders (WaveNet, arXiv:1609.03499) and modern token-based systems that model audio as discrete codec tokens (for example EnCodec, arXiv:2210.13438, and VALL-E, arXiv:2301.02111) produce near-human speech from seconds of reference audio. This capability makes voice cloning a real misuse risk.
- **Speech-native assistants** process and produce audio directly, reducing latency and preserving tone, rather than chaining ASR, an LLM and TTS.

## 3. Multimodal models

- **Contrastive image–text models.** CLIP trains an image encoder and a text encoder so matching pairs have similar embeddings (Radford et al., arXiv:2103.00020). It enables zero-shot classification and powers retrieval and image generation. SigLIP replaces the softmax contrastive loss with a sigmoid loss (arXiv:2303.15343).
- **Vision–language models (VLMs).** A vision encoder’s outputs are projected into a language model’s token space. Flamingo (arXiv:2204.14198), BLIP-2 (arXiv:2301.12597) and LLaVA (Liu et al., *Visual Instruction Tuning*, arXiv:2304.08485) established the pattern. Frontier assistants are now natively multimodal: they read images, documents, charts and screenshots, and many handle audio and video.
- **Document and screen understanding.** Reading PDFs, tables, forms and user interfaces is one of the most commercially important multimodal skills, and it underpins computer-use agents.
- **Embodied and robotics models.** Vision–language–action models map camera input and instructions to robot actions (RT-2, arXiv:2307.15818; OpenVLA, arXiv:2406.09246). Robotics remains data-limited compared with text and images.

## Summary

- Vision moved from CNNs to transformers and self-supervised backbones; detection and segmentation are now often promptable.
- Speech models learn from raw audio at scale; Whisper-style ASR and codec-token TTS are the current standard.
- Multimodal models align encoders with language models; document, screen and video understanding are the practical frontier.

## Further reading

- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed. (Springer, 2022; free online).
- Stanford CS231n (vision) and CS224S (spoken language processing) course materials.
- Prince, *Understanding Deep Learning*, chapters on CNNs and transformers for vision.
- Li et al., *Multimodal Foundation Models: From Specialists to General-Purpose Assistants* (arXiv:2309.10020).
