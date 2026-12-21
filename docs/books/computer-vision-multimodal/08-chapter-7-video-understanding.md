# Chapter 7. Video understanding


Video adds time: motion, causality, object permanence and events that unfold over seconds to hours. The core difficulty is cost. Video is highly redundant, so the best methods spend compute where change happens and compress the rest.

## 7.1 Tasks

| Task | Question answered | Common benchmarks |
| --- | --- | --- |
| Action recognition | What activity is in this clip? | Kinetics-400/600/700, Something-Something v2 |
| Temporal action localization | When does each action start and end? | ActivityNet, THUMOS14 |
| Multi-object tracking (MOT) | Where is each object, with a consistent ID, over time? | MOT17, MOT20, DanceTrack |
| Video object segmentation (VOS) | Which pixels belong to the target in each frame? | DAVIS, YouTube-VOS, MOSE, SA-V |
| Egocentric understanding | What is the camera wearer doing and about to do? | Ego4D, EPIC-KITCHENS |
| Video question answering and long-video reasoning | Answer free-form questions about video content | Video-MME, MVBench, EgoSchema |

Something-Something v2 matters because its labels (“pushing something from left to right”) require motion; models that recognise scenes from a single frame do well on Kinetics but poorly here.

## 7.2 Architectures through time

- **Two-stream networks** (Simonyan and Zisserman, NeurIPS 2014): one CNN on RGB frames, one on stacked optical flow, fused late.
- **3D convolutions:** C3D (Tran et al., ICCV 2015); **I3D** (Carreira and Zisserman, CVPR 2017) inflates ImageNet-pretrained 2D filters into 3D and introduced the Kinetics dataset; R(2+1)D (Tran et al., CVPR 2018) factorizes 3D kernels into spatial and temporal parts.
- **SlowFast** (Feichtenhofer et al., ICCV 2019): a slow pathway at low frame rate with many channels captures semantics; a fast pathway at high frame rate with few channels captures motion.
- **Video transformers:** TimeSformer (Bertasius et al., ICML 2021) uses divided space-time attention; ViViT (Arnab et al., ICCV 2021) compares factorization schemes; Video Swin (Liu et al., CVPR 2022) uses 3D shifted windows; MViT (Fan et al., ICCV 2021) uses multiscale pooling attention.
- **Masked video pretraining:** VideoMAE (Tong et al., NeurIPS 2022) masks 90% to 95% of space-time “tubelets” because video is so redundant, and is highly data-efficient. **V-JEPA** and **V-JEPA 2** (Chapter 4) predict masked regions in feature space; V-JEPA 2 additionally trains an action-conditioned predictor (V-JEPA 2-AC) on under 100 hours of robot video and uses it for planning pick-and-place tasks zero-shot in new labs, according to the authors.

**Worked example: why video is expensive.** A 16-frame clip at 224×224 with 16×16 spatial patches and 2-frame tubelets yields 8 × 196 = 1,568 tokens. Joint space-time attention over 1,568 tokens costs 64× more than attention over 196 image tokens. Divided attention (temporal attention over 8 tokens at each location, then spatial attention over 196 tokens per frame) costs roughly 8² × 196 + 196² × 8 ≈ 0.32M pairwise scores per layer instead of about 2.46M: nearly an 8× saving.

## 7.3 Tracking

Most practical trackers follow **tracking by detection**: detect objects per frame, then associate detections across frames.

- **SORT** (Bewley et al., 2016): Kalman filter motion prediction plus Hungarian matching on IoU.
- **DeepSORT** (Wojke et al., 2017): adds appearance embeddings for re-identification after occlusion.
- **ByteTrack** (Zhang et al., ECCV 2022): also associates low-confidence detections in a second pass, recovering occluded objects; simple and very strong.
- **End-to-end trackers** such as MOTR (Zeng et al., ECCV 2022) carry track queries across frames in a DETR-style model.
- **Metrics:** MOTA counts misses, false positives and ID switches; IDF1 measures identity consistency; **HOTA** (Luiten et al., IJCV 2021) balances detection, association and localization and is now preferred.

The Kalman filter predict step for a constant-velocity state x = \[position, velocity\] with transition F and process noise Q is:

$$
\hat{x}_{t|t-1} = F \hat{x}_{t-1}, \qquad P_{t|t-1} = F P_{t-1} F^{\top} + Q
$$


## 7.4 Long video and video-language models

Hour-long video cannot be encoded frame by frame at full resolution. Current approaches combine:

1. **Sparse or adaptive frame sampling**, sometimes guided by the question (keyframe retrieval).
2. **Token compression**: pooling, merging or resampling visual tokens per frame (Chapter 11), often to tens of tokens per frame.
3. **Memory**: streaming models that keep a compact state (as in SAM 2’s memory bank or recurrent memory in long-video VLMs).
4. **Long-context language models**: frontier multimodal models accept hundreds of thousands to millions of tokens, which makes direct reasoning over long video feasible at high cost.

Beware benchmark shortcuts: many video QA questions can be answered from one frame or from the question text alone. Report single-frame and blind (text-only) baselines alongside any video result.

## Chapter summary

- Video tasks range from clip classification to tracking, segmentation and long-form question answering.
- Motion-sensitive benchmarks (Something-Something v2) separate true temporal reasoning from scene recognition.
- Architectures progressed from two-stream and 3D CNNs to SlowFast, factorized transformers and masked or predictive pretraining.
- Tracking by detection with Kalman filtering and robust association (ByteTrack) remains a strong default; use HOTA.
- Long video needs sampling, token compression and memory; always report single-frame and blind baselines.

## Reading list

- Carreira, J. and Zisserman, A. “Quo Vadis, Action Recognition? A New Model and the Kinetics Dataset.” *CVPR*, 2017.
- Feichtenhofer, C. et al. “SlowFast Networks for Video Recognition.” *ICCV*, 2019.
- Bertasius, G., Wang, H. and Torresani, L. “Is Space-Time Attention All You Need for Video Understanding?” *ICML*, 2021.
- Tong, Z. et al. “VideoMAE: Masked Autoencoders are Data-Efficient Learners for Self-Supervised Video Pre-Training.” *NeurIPS*, 2022.
- Zhang, Y. et al. “ByteTrack: Multi-Object Tracking by Associating Every Detection Box.” *ECCV*, 2022.
- Assran, M. et al. “V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning.” [arXiv:2506.09985](https://arxiv.org/abs/2506.09985), 2025.
