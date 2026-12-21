# Chapter 14. Applications: medical imaging, autonomous driving and augmented reality


Three domains show how the methods of this book become products, and how each domain’s constraints reshape them. Medical imaging is bounded by evidence and regulation, autonomous driving by safety under an open world, and augmented reality by latency, power and privacy on the body.

## 14.1 Medical imaging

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

## 14.2 Autonomous driving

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

## 14.3 Augmented reality and smart glasses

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

## Chapter summary

- Medical imaging AI is mostly radiology; prospective trials such as MASAI show real benefit, while shortcut learning and site shift remain the main risks.
- Driving stacks perceive in bird’s-eye view, are moving toward end-to-end and world-model approaches, and must be evaluated closed-loop on the long tail.
- AR depends on low-latency tracking, tiered compute for power, and privacy-by-design for bystanders and gaze data.

## Reading list

- Gulshan, V. et al. “Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy in Retinal Fundus Photographs.” *JAMA*, 2016.
- Zech, J. et al. “Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs.” *PLOS Medicine*, 2018.
- Lång, K. et al. “Artificial intelligence-supported screen reading versus standard double reading in the Mammography Screening with Artificial Intelligence trial (MASAI).” *The Lancet Oncology*, 2023.
- Chen, R. J. et al. “Towards a general-purpose foundation model for computational pathology.” *Nature Medicine*, 2024.
- Li, Z. et al. “BEVFormer: Learning Bird’s-Eye-View Representation from Multi-Camera Images via Spatiotemporal Transformers.” *ECCV*, 2022.
- Hu, Y. et al. “Planning-oriented Autonomous Driving.” *CVPR*, 2023.
- Campos, C. et al. “ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map SLAM.” *IEEE Transactions on Robotics*, 2021.
