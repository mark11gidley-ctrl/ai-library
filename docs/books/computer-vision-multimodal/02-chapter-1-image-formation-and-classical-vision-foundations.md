# Chapter 1. Image formation and classical vision foundations


An image is a sampled, quantized projection of light from a 3D scene onto a 2D sensor. Every learned vision model inherits the assumptions and failure modes of that process, so a specialist must understand it before trusting a network’s output.

## 1.1 The pinhole camera

The pinhole model maps a 3D point in world coordinates to a pixel through a rigid transform (extrinsics) and a projection (intrinsics). In homogeneous coordinates:

$$
\lambda \begin{bmatrix} u \\ v \\ 1 \end{bmatrix} = \underbrace{\begin{bmatrix} f_x & s & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}}_{K} \; \underbrace{\begin{bmatrix} R & \mathbf{t} \end{bmatrix}}_{\text{extrinsics}} \begin{bmatrix} X \\ Y \\ Z \\ 1 \end{bmatrix}
$$


Here f\_x and f\_y are focal lengths in pixels, (c\_x, c\_y) is the principal point, s is skew (almost always 0), R is a 3×3 rotation and t a translation. The scalar λ equals the point’s depth in the camera frame, which is exactly the information projection destroys.

**Worked example.** A camera has f\_x = f\_y = 800 px, principal point (640, 360), and sits at the world origin looking down the +Z axis (R = I, t = 0). A point at (0.5 m, −0.2 m, 4 m) projects to u = 800 × 0.5 / 4 + 640 = 740 and v = 800 × (−0.2) / 4 + 360 = 320. Move the point to 8 m and it lands at (690, 340): halving apparent size with doubled distance is the depth ambiguity that monocular depth networks (Chapter 8) must learn to resolve from context.

## 1.2 Lenses, distortion and calibration

Real lenses add radial and tangential distortion. The common Brown–Conrady model warps normalized coordinates with r² = x² + y²:

$$
x_d = x\,(1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + 2p_1 xy + p_2(r^2 + 2x^2)
$$


with the analogous expression for y. Calibration estimates K, the distortion coefficients and per-view extrinsics from images of a known pattern, usually by Zhang’s method (Zhang, 2000). Wide-angle and fisheye lenses used in cars and headsets need dedicated models such as Kannala–Brandt. An uncalibrated or wrongly calibrated camera silently corrupts every downstream geometric estimate.

## 1.3 Sampling, sensors and colour

- **Sampling and aliasing.** A sensor samples a continuous signal. Frequencies above half the sampling rate (the Nyquist limit) fold back as aliasing, which is why naive strided downsampling in CNNs harms shift invariance (Zhang, 2019, “Making Convolutional Networks Shift-Invariant Again”).
- **Colour filter arrays.** Most sensors capture one colour per pixel through a Bayer mosaic; demosaicing interpolates the rest. The image a model sees is already heavily processed by the camera’s image signal processor (ISP): white balance, denoising, tone mapping, sharpening and compression.
- **Gamma and colour spaces.** sRGB values are non-linear in light intensity. Physically based operations (blending, exposure, relighting) belong in linear space; most networks are trained on sRGB and are sensitive to ISP differences between cameras, a frequent cause of domain shift in deployment.
- **Quantization and compression.** 8-bit values and JPEG block artefacts are part of the training distribution. Models trained on clean images can fail on heavily compressed or low-light inputs.

## 1.4 Filtering and convolution

Linear filtering slides a kernel over the image. Discrete 2D convolution of image I with kernel k is:

$$
(I * k)(x, y) = \sum_{i}\sum_{j} I(x - i,\, y - j)\, k(i, j)
$$


Gaussian kernels blur and suppress noise; derivative kernels (Sobel, Scharr) estimate gradients; Laplacian-of-Gaussian kernels respond to blobs. Building a Gaussian pyramid by repeated blur-and-subsample gives a multi-scale representation, the ancestor of feature pyramid networks (Chapter 5). Deep learning frameworks implement cross-correlation and call it convolution; the difference is a kernel flip that learning absorbs.

## 1.5 Edges, corners and local features

- **Canny edge detection** (Canny, 1986): smooth, compute gradient magnitude and direction, thin by non-maximum suppression, then link with hysteresis thresholds.
- **Harris corners** (Harris and Stephens, 1988): use the structure tensor M = Σ w(x,y) ∇I ∇Iᵀ; corners have two large eigenvalues, scored by det(M) − κ·trace(M)².
- **SIFT** (Lowe, 2004): scale-space extrema of the difference of Gaussians, an orientation assignment and a 128-dimensional histogram of gradients. SIFT dominated matching for a decade and is still a strong baseline. ORB (Rublee et al., 2011) trades accuracy for speed with binary descriptors.
- **Learned features.** SuperPoint (DeTone et al., 2018) and the matcher SuperGlue (Sarlin et al., 2020), followed by LightGlue (Lindenberger et al., 2023) and dense matchers such as LoFTR (Sun et al., 2021), now outperform hand-crafted pipelines in most matching benchmarks.

## 1.6 Geometry from correspondences

Two views of a planar scene, or two views from a purely rotating camera, are related by a 3×3 homography H with x′ \~ Hx, estimated from four or more point matches by the direct linear transform. Two views of a general scene are related by the fundamental matrix F with x′ᵀ F x = 0, or by the essential matrix E = \[t\]ₓR when intrinsics are known. Because real matches contain outliers, these models are fit inside **RANSAC** (Fischler and Bolles, 1981): repeatedly fit a minimal sample, count inliers, keep the best.

**Worked example: how many RANSAC iterations?** With inlier ratio w, sample size s and desired success probability p, the number of iterations is N = log(1 − p) / log(1 − wˢ). For a homography (s = 4), w = 0.5 and p = 0.99, N = log(0.01) / log(1 − 0.0625) ≈ 72. For the 8-point fundamental matrix at the same inlier ratio, N ≈ 1,177, which is why minimal 5-point and 7-point solvers matter.

## 1.7 Motion and optical flow

Optical flow assigns each pixel a 2D displacement between frames. The brightness constancy assumption I(x + u, y + v, t + 1) = I(x, y, t), linearized, gives one equation per pixel in two unknowns: I\_x u + I\_y v + I\_t = 0. Lucas–Kanade (1981) resolves this by assuming constant flow in a window; Horn–Schunck (1981) adds a global smoothness term. Learned methods, notably RAFT (Teed and Deng, 2020), iteratively refine flow over an all-pairs correlation volume and are the standard reference point.

## 1.8 Why classical vision still matters

Classical geometry gives exact answers where learning gives estimates. Production systems in robotics, AR and mapping still combine learned features with calibrated cameras, RANSAC, bundle adjustment and Kalman filtering. A specialist who can only fine-tune networks will struggle to debug a drifting SLAM system or a mis-registered medical scan.

## Chapter summary

- Projection loses depth; intrinsics, extrinsics and distortion define the camera and must be calibrated.
- The ISP, sampling, gamma and compression shape the input distribution and cause much of real-world domain shift.
- Convolution, pyramids, edges and local features are the conceptual ancestors of CNN components.
- Homographies, epipolar geometry and RANSAC recover structure from correspondences; know the iteration count formula.
- Optical flow rests on brightness constancy; RAFT is the modern learned baseline.

## Reading list

- Hartley, R. and Zisserman, A. *Multiple View Geometry in Computer Vision*, 2nd ed., Cambridge University Press, 2004.
- Szeliski, R. *Computer Vision: Algorithms and Applications*, 2nd ed., Springer, 2022 (free online edition).
- Zhang, Z. “A flexible new technique for camera calibration.” *IEEE TPAMI*, 2000.
- Lowe, D. “Distinctive image features from scale-invariant keypoints.” *IJCV*, 2004.
- Fischler, M. and Bolles, R. “Random sample consensus.” *Communications of the ACM*, 1981.
- Teed, Z. and Deng, J. “RAFT: Recurrent All-Pairs Field Transforms for Optical Flow.” *ECCV*, 2020.
- Sarlin, P.-E. et al. “SuperGlue: Learning Feature Matching with Graph Neural Networks.” *CVPR*, 2020.
