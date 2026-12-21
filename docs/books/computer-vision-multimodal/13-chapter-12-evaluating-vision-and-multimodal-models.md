# Chapter 12. Evaluating vision and multimodal models


A model is only as good as the evidence that it works under deployment conditions. Vision evaluation has three layers: task metrics on held-out data, robustness and fairness under shift, and, for multimodal models, broad capability benchmarks that are noisy, saturate quickly and are often contaminated. Treat evaluation as an engineered system with its own error bars.

## 12.1 Task metrics recap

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

## 12.2 Calibration

A model is calibrated if, among predictions with confidence 0.8, about 80% are correct. Expected calibration error bins predictions into M confidence bins B\_m over n samples:

$$
\mathrm{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{n} \, \big| \mathrm{acc}(B_m) - \mathrm{conf}(B_m) \big|
$$


Modern deep networks are often overconfident (Guo et al., ICML 2017); temperature scaling on a validation set is a cheap, effective fix. Calibration matters whenever a threshold triggers an action: a human review queue, a brake command, a clinical flag.

## 12.3 Robustness and distribution shift

- **Synthetic corruptions:** ImageNet-C (Hendrycks and Dietterich, ICLR 2019) applies 15 corruptions at 5 severities (noise, blur, weather, digital).
- **Natural shifts:** ImageNetV2 (Recht et al., ICML 2019) re-collected the test set and found 11 to 14 point accuracy drops for many models; ImageNet-R (renditions), ImageNet-Sketch, ImageNet-A (natural adversarial examples) and ObjectNet (Barbu et al., NeurIPS 2019; controlled backgrounds, rotations and viewpoints) probe different failure modes.
- **Spurious correlations:** models learn backgrounds and textures; Waterbirds and similar benchmarks measure worst-group accuracy.
- **Deployment shift:** new cameras, ISPs, geographies, seasons, lighting and patient populations. The only reliable test is a held-out set collected the way deployment data will be.

## 12.4 Multimodal capability benchmarks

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

## 12.5 Statistics: error bars are mandatory

For accuracy p on n independent items, the standard error is √(p(1 − p)/n). A normal 95% interval is p ± 1.96·SE.

**Worked example.** Model A scores 72.0% and model B 69.0% on a 500-question benchmark. Each has SE ≈ √(0.7 × 0.3 / 500) ≈ 2.0 points, so each 95% interval is about ±4 points, and the 3-point difference is not clearly significant on unpaired intervals. Because both models answered the same items, use a **paired** test (McNemar’s test, or a paired bootstrap over items): if they disagree on only 60 items and A wins 40 of those, the sign test gives p ≈ 0.013, a much stronger result. Always report the paired analysis when comparing models on the same set, and several seeds for anything trained.

The companion *AI Research Methods* volume covers bootstrap intervals, multiple comparisons and benchmark design in depth.

## 12.6 Model-graded and human evaluation

Open-ended answers (captions, explanations, agent trajectories) need human raters or model judges. Model judges are biased toward longer answers, toward their own outputs and by answer position. Calibrate a judge against a few hundred human ratings, randomize option order, and report agreement (Cohen’s κ). For generation, pairwise human preference with an Elo or Bradley–Terry model is the most trusted signal.

## 12.7 Contamination and saturation

Web-scale pretraining likely includes many public test images and questions. Signs of contamination: near-perfect scores on old benchmarks with weak performance on freshly collected equivalents. Defences: private held-out sets, newly collected items dated after training cutoffs, perturbation tests (rephrase questions, reorder options, crop or re-render images) and canary strings.

## 12.8 Fairness and subgroup evaluation

Report performance by subgroup wherever groups exist: skin tone for dermatology and face analysis, geography and income for recognition (De Vries et al., CVPR Workshops 2019, found commercial recognizers were markedly less accurate on images from lower-income households in the Dollar Street collection), scanner manufacturer for radiology. Worst-group accuracy and the gap between best and worst groups are as important as the mean.

## 12.9 Tooling

Open harnesses such as VLMEvalKit (OpenCompass) and lmms-eval standardize prompts, parsing and scoring across dozens of multimodal benchmarks. Use them for comparability, but pin versions and inspect parsing failures: answer extraction errors are a frequent source of misleading scores.

## Chapter summary

- Choose metrics that match the decision the model supports; add calibration whenever thresholds trigger actions.
- Test under synthetic, natural and deployment shift; collect a deployment-like held-out set.
- Multimodal benchmarks are noisy and shortcut-prone; run blind and single-frame baselines.
- Report error bars and paired tests; a 3-point gap on 500 items may be noise.
- Watch for contamination, judge bias and subgroup gaps.

## Reading list

- Guo, C. et al. “On Calibration of Modern Neural Networks.” *ICML*, 2017.
- Hendrycks, D. and Dietterich, T. “Benchmarking Neural Network Robustness to Common Corruptions and Perturbations.” *ICLR*, 2019.
- Recht, B. et al. “Do ImageNet Classifiers Generalize to ImageNet?” *ICML*, 2019.
- Yue, X. et al. “MMMU: A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI.” *CVPR*, 2024.
- Chen, L. et al. “Are We on the Right Way for Evaluating Large Vision-Language Models?” (MMStar) *NeurIPS*, 2024.
- Fu, X. et al. “BLINK: Multimodal Large Language Models Can See but Not Perceive.” *ECCV*, 2024.
