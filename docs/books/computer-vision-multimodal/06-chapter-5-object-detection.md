# Chapter 5. Object detection


Object detection predicts a set of labelled bounding boxes. The field moved from hand-crafted sliding windows, to two-stage region proposals, to dense one-stage predictors, to transformer set prediction, and now to open-vocabulary detectors that accept text prompts. Real-time one-stage detectors and DETR-family models are both production-grade in 2026.

## 5.1 Core definitions

- **Intersection over union (IoU)** of boxes A and B: |A ∩ B| / |A ∪ B|.
- **Precision and recall** at an IoU threshold: a prediction is a true positive if it matches an unmatched ground-truth box of the same class with IoU at or above the threshold.
- **Average precision (AP)** is the area under the precision–recall curve for one class; **mAP** averages over classes. COCO reports AP averaged over IoU thresholds 0.50 to 0.95 in steps of 0.05 (written AP or AP@\[.5:.95\]), plus AP50, AP75 and size-specific AP\_S, AP\_M, AP\_L.
- **Non-maximum suppression (NMS)** removes duplicate detections by keeping the highest-scoring box and discarding others with IoU above a threshold.

**Worked example: IoU.** Ground truth spans (10, 10) to (60, 60), area 2,500. A prediction spans (30, 20) to (80, 70), area 2,500. The intersection is (30, 20) to (60, 60), 30 × 40 = 1,200. The union is 2,500 + 2,500 − 1,200 = 3,800, so IoU = 0.316. The box counts as a miss at IoU 0.5 although it overlaps nearly half the object, which is why localization quality shows up most in AP75.

## 5.2 Two-stage detectors

- **R-CNN** (Girshick et al., CVPR 2014) classified CNN features of external region proposals; **Fast R-CNN** (Girshick, ICCV 2015) shared computation with RoI pooling.
- **Faster R-CNN** (Ren et al., NeurIPS 2015) introduced the Region Proposal Network (RPN), which scores anchor boxes on a feature map and regresses offsets, making proposals learned and nearly free.
- **Feature Pyramid Networks** (Lin et al., CVPR 2017) add a top-down path with lateral connections, giving semantically strong features at every scale; FPN is now standard in almost every detector.
- **Mask R-CNN** (He et al., ICCV 2017) adds a mask branch and RoIAlign (bilinear sampling without quantization), the template for instance segmentation (Chapter 6).
- **Cascade R-CNN** (Cai and Vasconcelos, CVPR 2018) refines boxes through stages trained at increasing IoU thresholds.

Box regression typically predicts normalized offsets from an anchor (x\_a, y\_a, w\_a, h\_a):

$$
t_x = \frac{x - x_a}{w_a}, \quad t_y = \frac{y - y_a}{h_a}, \quad t_w = \log\frac{w}{w_a}, \quad t_h = \log\frac{h}{h_a}
$$


## 5.3 One-stage dense detectors

- **YOLO** (Redmon et al., CVPR 2016) and **SSD** (Liu et al., ECCV 2016) predict boxes and classes in a single pass over a grid or multi-scale anchors.
- **RetinaNet** (Lin et al., ICCV 2017) identified the foreground–background imbalance as the reason one-stage detectors lagged, and fixed it with **focal loss**:

$$
\mathrm{FL}(p_t) = -\alpha_t (1 - p_t)^{\gamma} \log(p_t)
$$


With γ = 2, an easy background example with p\_t = 0.9 is down-weighted 100× relative to cross-entropy, so thousands of easy negatives no longer swamp the gradient.

- **Anchor-free detectors:** FCOS (Tian et al., ICCV 2019) predicts distances to box edges per location plus a centerness score; CenterNet (Zhou et al., 2019) predicts object centers as heatmap peaks.
- **Label assignment** became a central research topic: ATSS (Zhang et al., CVPR 2020), OTA and SimOTA (Ge et al., 2021) choose positives adaptively.
- **The YOLO family** continued as a fast-moving engineering lineage: YOLOv4, YOLOv5, YOLOX (Ge et al., 2021), YOLOv7 (Wang et al., CVPR 2023), Ultralytics YOLOv8 (2023), YOLOv10 with NMS-free consistent dual assignments (Wang et al., NeurIPS 2024), and later Ultralytics and community releases. Version numbers are not a quality ordering; benchmark candidates on your own data and hardware.

## 5.4 Transformer detectors (DETR family)

**DETR** (Carion et al., ECCV 2020) casts detection as direct set prediction. A CNN backbone and transformer encoder produce image features; a decoder turns N learned object queries into N predictions. Training uses Hungarian matching to find the one-to-one assignment σ between predictions and ground truth that minimizes a matching cost, then applies classification and box losses (L1 plus generalized IoU) to matched pairs:

$$
\hat{\sigma} = \arg\min_{\sigma} \sum_{i=1}^{N} \mathcal{L}_{match}(y_i, \hat{y}_{\sigma(i)})
$$


This removes anchors and NMS but originally needed 500 epochs and struggled with small objects. Successors fixed both:

- **Deformable DETR** (Zhu et al., ICLR 2021): attention samples a few learned points around a reference, multi-scale, about 10× faster convergence.
- **DAB-DETR, DN-DETR** (2022): queries as anchor boxes; denoising training stabilizes matching.
- **DINO** (detection model, Zhang et al., ICLR 2023; not to be confused with the self-supervised DINO): contrastive denoising and mixed query selection; first DETR-style model to top COCO.
- **RT-DETR** (Zhao et al., CVPR 2024): an efficient hybrid encoder that makes DETR real-time, competitive with YOLO-class models at similar latency.
- **Co-DETR, DETA** and others combine one-to-many auxiliary assignment with one-to-one inference.

## 5.5 Open-vocabulary and grounded detection

Closed-set detectors recognise only training classes. Open-vocabulary detectors align region features with text embeddings so a user can detect any phrase.

| Model | Approach |
| --- | --- |
| ViLD (Gu et al., ICLR 2022) | Distils CLIP image embeddings into region features |
| GLIP (Li et al., CVPR 2022) | Reformulates detection as phrase grounding; trains on detection plus grounding data |
| OWL-ViT and OWLv2 (Minderer et al., ECCV 2022; NeurIPS 2023) | CLIP-style ViT with per-token box heads; OWLv2 self-trains on web-scale pseudo-boxes |
| Grounding DINO (Liu et al., ECCV 2024) | DETR-style detector with deep text–image fusion; strong zero-shot referring detection |
| YOLO-World (Cheng et al., CVPR 2024) | Real-time open-vocabulary YOLO with offline text embeddings |

These models fail on fine-grained or rare concepts and on negation (“a person not wearing a helmet”). Always measure on your own category list; performance on a public benchmark vocabulary does not transfer.

## 5.6 Practical detection checklist

1. Inspect label quality: box tightness, missing labels and class confusion cap achievable AP.
2. Match input resolution to the smallest object that matters; small objects need higher resolution or tiling (SAHI-style sliced inference).
3. Tune the confidence threshold per class on a validation set for the operating point the product needs, not for mAP.
4. Report per-class AP and a confusion analysis; mAP hides failures on rare, important classes.
5. Profile end-to-end latency including pre-processing and NMS on target hardware.

## Chapter summary

- Know IoU, AP at several thresholds and the COCO protocol; compute IoU by hand once.
- Faster R-CNN plus FPN defined two-stage detection; focal loss made one-stage detection competitive.
- DETR replaced anchors and NMS with set prediction; Deformable DETR, DINO and RT-DETR made it fast and accurate.
- Open-vocabulary detectors (GLIP, OWLv2, Grounding DINO, YOLO-World) accept text prompts but need domain validation.
- Operating thresholds, label quality and latency matter more in production than leaderboard AP.

## Reading list

- Ren, S. et al. “Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks.” *NeurIPS*, 2015.
- Lin, T.-Y. et al. “Feature Pyramid Networks for Object Detection.” *CVPR*, 2017.
- Lin, T.-Y. et al. “Focal Loss for Dense Object Detection.” *ICCV*, 2017.
- Carion, N. et al. “End-to-End Object Detection with Transformers.” *ECCV*, 2020.
- Zhu, X. et al. “Deformable DETR.” *ICLR*, 2021.
- Zhao, Y. et al. “DETRs Beat YOLOs on Real-time Object Detection.” *CVPR*, 2024.
- Liu, S. et al. “Grounding DINO: Marrying DINO with Grounded Pre-Training for Open-Set Object Detection.” *ECCV*, 2024.
