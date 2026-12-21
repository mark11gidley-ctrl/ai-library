# Chapter 8. 3D vision: geometry, depth, NeRF and Gaussian splatting


3D vision recovers the shape, layout and appearance of the world from images. Classical multi-view geometry, learned monocular depth, neural radiance fields, 3D Gaussian splatting and, since 2024, feed-forward “geometry foundation models” now coexist; a specialist needs all of them.

## 8.1 Stereo and multi-view geometry

For a rectified stereo pair with focal length f (pixels) and baseline B, a point with disparity d has depth:

$$
Z = \frac{f \, B}{d}, \qquad \frac{\partial Z}{\partial d} = -\frac{Z^2}{f B}
$$


The derivative shows depth error grows with the square of distance.

**Worked example.** A stereo rig with f = 1,000 px and B = 0.12 m sees a point at disparity 20 px: Z = 1,000 × 0.12 / 20 = 6 m. A half-pixel disparity error gives a depth error of about 6² / 120 × 0.5 = 0.15 m. The same half-pixel error at 30 m (disparity 4 px) gives about 3.75 m. This quadratic growth is why long-range automotive perception fuses cameras with lidar or radar.

- **Structure from motion (SfM)** jointly estimates camera poses and sparse 3D points from unordered images: feature matching, incremental or global pose estimation, triangulation and **bundle adjustment**, which minimizes total reprojection error over all cameras and points. COLMAP (Schönberger and Frahm, CVPR 2016) is the standard open-source pipeline and supplies the poses most NeRF and Gaussian splatting work depends on.
- **Multi-view stereo (MVS)** densifies SfM output; learned MVS (MVSNet, Yao et al., ECCV 2018) builds cost volumes from warped features.
- **SLAM** (simultaneous localization and mapping) does this online for a moving camera. ORB-SLAM (Mur-Artal et al., 2015; ORB-SLAM3, Campos et al., 2021) is the reference feature-based system; DROID-SLAM (Teed and Deng, NeurIPS 2021) is a strong learned alternative. Visual-inertial odometry fuses an IMU for robustness and metric scale, as in phones and headsets.

Bundle adjustment minimizes, over camera parameters P\_i and 3D points X\_j with observations x\_ij and projection π:

$$
\min_{\{P_i\},\{X_j\}} \sum_{i,j} \rho\left( \lVert x_{ij} - \pi(P_i, X_j) \rVert^2 \right)
$$


where ρ is a robust loss such as Huber.

## 8.2 Monocular depth estimation

A single image cannot determine absolute depth, but learned priors recover it well. Two output types matter: **relative (affine-invariant) depth**, correct up to scale and shift, and **metric depth** in metres.

- **MiDaS** (Ranftl et al., TPAMI 2022) trained on mixed datasets with scale-and-shift-invariant losses; **DPT** (Ranftl et al., ICCV 2021) used a ViT backbone.
- **Depth Anything** (Yang et al., CVPR 2024) and **Depth Anything V2** (Yang et al., NeurIPS 2024) scaled training with large unlabeled image sets pseudo-labelled by a teacher; V2 trains the teacher on precise synthetic data, sharpening fine detail.
- **Metric depth:** ZoeDepth (Bhat et al., 2023), Metric3D (Yin et al., ICCV 2023) and Apple’s Depth Pro (Bochkovskii et al., 2024; ICLR 2025) estimate metric depth zero-shot, the last also estimating focal length.
- **Diffusion-based depth:** Marigold (Ke et al., CVPR 2024) repurposes a Stable Diffusion model as a depth estimator, giving crisp detail from little training data.

## 8.3 Neural radiance fields

A **NeRF** (Mildenhall et al., ECCV 2020) represents a scene as an MLP F(x, d) → (c, σ) mapping 3D position x and view direction d to colour and density. A pixel’s colour is rendered by integrating along its camera ray r(t) = o + t·d:

$$
C(\mathbf{r}) = \sum_{i=1}^{N} T_i \left(1 - e^{-\sigma_i \delta_i}\right) \mathbf{c}_i, \qquad T_i = \exp\Big(-\sum_{j<i} \sigma_j \delta_j\Big)
$$


where δ\_i is the distance between samples and T\_i is accumulated transmittance. Positional encoding with sinusoids of increasing frequency lets the MLP represent fine detail. NeRF is trained per scene from posed images by minimizing photometric error.

The original NeRF needed hours to train and seconds per frame to render. **Instant-NGP** (Müller et al., SIGGRAPH 2022) replaced most of the MLP with a multiresolution hash grid, cutting training to seconds or minutes. Mip-NeRF 360 (Barron et al., CVPR 2022) handles unbounded scenes and aliasing; Zip-NeRF (Barron et al., ICCV 2023) combines both lines.

## 8.4 3D Gaussian splatting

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

## 8.5 Feed-forward geometry foundation models

Per-scene optimization is slow and needs known camera poses. A new class of models predicts 3D structure directly from images in one forward pass.

- **DUSt3R** (Wang et al., CVPR 2024) regresses a dense *pointmap* (a 3D point per pixel) for an image pair in a shared frame, without camera intrinsics or poses; depth, poses and correspondences follow from the pointmaps. **MASt3R** (Leroy et al., ECCV 2024) adds dense matching features.
- **VGGT** (Wang et al., [arXiv:2503.11651](https://arxiv.org/abs/2503.11651); *CVPR 2025* Best Paper) is a large transformer that takes one to hundreds of views and directly predicts camera parameters, depth maps, pointmaps and point tracks in under a second, often matching or beating optimization-based pipelines.

These models are rapidly replacing COLMAP as the initialization for reconstruction and are a likely component of embodied and AR systems.

## Chapter summary

- Stereo depth is Z = fB/d, and depth error grows with Z².
- SfM, bundle adjustment and SLAM remain the backbone of metric 3D reconstruction.
- Monocular depth models (Depth Anything V2, Depth Pro, Marigold) give strong relative and increasingly metric depth.
- NeRF renders by volume integration; Instant-NGP made it fast; Gaussian splatting made it real-time and editable.
- DUSt3R, MASt3R and VGGT predict geometry feed-forward without known poses.

## Reading list

- Schönberger, J. and Frahm, J.-M. “Structure-from-Motion Revisited.” *CVPR*, 2016.
- Mildenhall, B. et al. “NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis.” *ECCV*, 2020.
- Müller, T. et al. “Instant Neural Graphics Primitives with a Multiresolution Hash Encoding.” *SIGGRAPH*, 2022.
- Kerbl, B. et al. “3D Gaussian Splatting for Real-Time Radiance Field Rendering.” *ACM TOG (SIGGRAPH)*, 2023.
- Yang, L. et al. “Depth Anything V2.” *NeurIPS*, 2024.
- Wang, S. et al. “DUSt3R: Geometric 3D Vision Made Easy.” *CVPR*, 2024.
- Wang, J. et al. “VGGT: Visual Geometry Grounded Transformer.” *CVPR*, 2025.
