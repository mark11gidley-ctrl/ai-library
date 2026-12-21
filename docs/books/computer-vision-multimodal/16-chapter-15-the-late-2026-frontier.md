# Chapter 15. The late-2026 frontier


At the end of 2026, computer vision is converging into a few large, general systems: geometry foundation models that reconstruct the 3D and 4D world in one pass, promptable perception models that segment and lift any concept, natively multimodal language models that read, point and reason over images and video, and world models and vision-language-action models that connect seeing to acting. This chapter maps those trends, flags what is verified and what is still claim, and lists the open problems most worth a specialist’s time.

## 15.1 Perception is becoming geometric and four-dimensional

The 2025 and 2026 CVPR best papers both went to feed-forward reconstruction. VGGT (CVPR 2025) predicted cameras, depth and point tracks from many views in one pass (Chapter 8). **D4RT** (“Efficiently Reconstructing Dynamic Scenes One D4RT at a Time”, Zhang et al., Google DeepMind, UCL and Oxford), the [CVPR 2026 Best Paper](https://cvpr.thecvf.com/Conferences/2026/News/Best_Papers), extends this to dynamic scenes: one transformer estimates depth, spatio-temporal correspondence and camera parameters from video. The CVPR 2026 Best Student Paper (Xiang et al., “Native and Compact Structured Latents for 3D Generation”) introduced the O-Voxel representation for higher-quality generated 3D assets. Expect optimization-based SfM and per-scene NeRF or splatting to become refinement steps on top of feed-forward predictions.

## 15.2 Promptable perception for any concept, in 2D and 3D

The Segment Anything line now spans images, video (SAM 2), open-vocabulary concepts that return every instance (SAM 3, ICLR 2026) and single-image 3D reconstruction. **SAM 3D** (“SAM 3D: 3Dfy Anything in Images”, Chen et al., Meta; [arXiv:2511.16624](https://arxiv.org/abs/2511.16624)), a CVPR 2026 Best Paper Honorable Mention, generates geometry, texture and layout of objects from one image and reported at least a 5:1 human-preference win rate on real-world objects and scenes. The practical result: annotation, inspection and AR content creation can start from a text prompt or a click rather than a labelled dataset.

## 15.3 Natively multimodal frontier models

Frontier proprietary models now treat vision as a first-class input and output. Google’s description of **Gemini 3 Pro** vision capabilities ([Google blog, December 5, 2025](https://blog.google/technology/developers/gemini-3-pro-vision/)) is representative of the category: document derendering into HTML, Markdown or LaTeX; pixel-coordinate pointing and point tracking; screen understanding for computer-use agents; video reasoning at higher frame rates; and a developer setting that trades visual resolution against token cost. Google reported 80.5% on CharXiv Reasoning, above the human baseline. Open models are close behind: **Qwen3-VL** ([arXiv:2511.21631](https://arxiv.org/abs/2511.21631)) offers dense and mixture-of-experts models up to 235B total parameters with a native 256K-token interleaved context. Vendor benchmark claims are self-reported; check independent evaluations before relying on any single score.

**Reasoning with images.** Since 2025, leading models “think with images”: during a reasoning chain they crop, zoom, rotate or mark up the input with tools, then continue reasoning. Training increasingly uses reinforcement learning with verifiable rewards on visual math, charts, grounding and spatial puzzles. This improves fine-detail tasks but adds latency and cost, and the reasoning traces are not guaranteed to reflect how the answer was produced.

## 15.4 World models

A world model predicts how a scene will evolve, often conditioned on actions. Two styles coexist:

- **Generative, pixel-space world models.** DeepMind’s **Genie 3** ([announced August 5, 2025](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)) generates navigable environments from text at 720p and 24 frames per second, consistent for several minutes with visual memory of about a minute, and supports text-triggered “world events”. DeepMind lists limits: a narrow action space, weak multi-agent interaction, imperfect real-world geography and sessions of minutes, not hours. It was released as a limited research preview.
- **Predictive, latent-space world models.** V-JEPA 2 (Chapter 7) predicts in representation space and uses an action-conditioned predictor for robot planning, avoiding the cost of rendering pixels.

Uses include training agents in simulation, generating rare driving scenarios, and evaluating policies closed-loop. The central open question is physical faithfulness: a world model that looks right can still violate contact, mass and causality in ways that mislead a policy trained inside it.

## 15.5 From seeing to acting: vision-language-action models

Vision-language-action (VLA) models extend VLMs to output robot actions. The line runs from RT-2 (Brohan et al., 2023), which co-fine-tuned a VLM to emit action tokens, through OpenVLA (Kim et al., 2024), an open 7B VLA, and Physical Intelligence’s π0 (Black et al., 2024), which uses flow matching for continuous action chunks, to **Gemini Robotics 1.5** (Google DeepMind, September 2025; [arXiv:2510.03342](https://arxiv.org/abs/2510.03342)), which pairs an embodied-reasoning model that plans and calls tools with a VLA that executes, and reports transfer of skills across different robot bodies. Similar ideas appear in games: NitroGen (Magne et al., NVIDIA and collaborators; CVPR 2026 Honorable Mention) is a vision-action foundation model trained on 40,000 hours of gameplay across more than 1,000 games. Computer-use agents that operate graphical interfaces from screenshots are the software analogue and depend directly on GUI grounding quality (Chapter 11).

## 15.6 Efficiency and the edge

The cost of vision tokens is the binding constraint for VLMs at scale and on devices. Expect continued work on native-resolution encoders with fewer, richer tokens (FastVLM), adaptive resolution chosen per query, video token compression and streaming memory, and distilled students of foundation encoders (DINOv3, SAM-family) for phones, cars and glasses.

## 15.7 Open problems worth working on

1. **Spatial and physical reasoning.** VLMs still fail at counting, relative depth, mental rotation, occlusion reasoning and intuitive physics far more than at recognition (BLINK and successors document this).
2. **Long-horizon video memory.** Reliable recall and reasoning over hours of video, including egocentric streams from wearables, without linear growth in cost.
3. **Grounded faithfulness.** Answers that cite verifiable regions, and reasoning traces that actually reflect the model’s computation.
4. **Physically faithful world models** that can be trusted for policy training and safety validation.
5. **Evaluation that does not saturate or leak.** Private, refreshed, deployment-like test sets and closed-loop evaluation for agents and driving.
6. **Robustness and calibration under shift**, especially in medicine and on new sensors.
7. **Data provenance and rights.** Training data consent, copyright and licensing for images and video remain unresolved legally and technically.
8. **Privacy for always-on cameras.** On-device processing, bystander protection and resistance to face identification misuse.
9. **Energy and cost.** Video models and long-context VLMs are expensive to train and serve; efficiency is a research problem, not only an engineering one.

## 15.8 Building a career in vision and multimodal AI

- **Master the foundations** in Chapters 1 to 4: geometry, convolution, attention and self-supervision do not go out of date.
- **Be fluent with foundation models:** fine-tuning DINO-class encoders, prompting and adapting SAM-family models, and fine-tuning open VLMs with parameter-efficient methods.
- **Own evaluation:** the specialists who can build trustworthy test sets and diagnose failure modes are scarce and valuable.
- **Learn one deployment target deeply:** a mobile NPU, Jetson-class hardware or a cloud serving stack.
- **Pick a domain:** medicine, driving, robotics, AR, remote sensing or documents. Domain knowledge is the hardest part to replace.
- **Read primary sources and reproduce results.** A weekly habit of reading two papers and reproducing one result a month compounds quickly.

## Chapter summary

- Feed-forward 3D and 4D reconstruction (VGGT, D4RT) and promptable 2D/3D perception (SAM 3, SAM 3D) lead perception research.
- Natively multimodal frontier models read documents, point, understand screens and reason with images; open models such as Qwen3-VL follow closely.
- World models (Genie 3, V-JEPA 2) and VLAs (Gemini Robotics 1.5, π0) connect perception to action but are not yet physically reliable.
- Spatial reasoning, long video, faithfulness, evaluation, provenance, privacy and efficiency are the open problems.

## Reading list

- Zhang, C. et al. “Efficiently Reconstructing Dynamic Scenes One D4RT at a Time.” *CVPR*, 2026.
- Chen, X. et al. “SAM 3D: 3Dfy Anything in Images.” [arXiv:2511.16624](https://arxiv.org/abs/2511.16624), 2025.
- Gemini Robotics Team. “Gemini Robotics 1.5.” [arXiv:2510.03342](https://arxiv.org/abs/2510.03342), 2025.
- Brohan, A. et al. “RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control.” *CoRL*, 2023.
- Kim, M. J. et al. “OpenVLA: An Open-Source Vision-Language-Action Model.” *CoRL*, 2024.
- Black, K. et al. "π0: A Vision-Language-Action Flow Model for General Robot Control." arXiv:2410.24164, 2024.
- Google DeepMind. “Genie 3: A new frontier for world models.” [Blog post](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/), August 2025.
