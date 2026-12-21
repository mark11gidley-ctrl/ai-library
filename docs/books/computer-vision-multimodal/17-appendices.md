# Appendices


## Appendix A. Notation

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

## Appendix B. Key datasets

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

## Appendix C. Master reading list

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

## Appendix D. Sources checked for recent facts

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
