# Appendix B. Mathematics reference


This appendix collects the formulas used in the book, with the chapter where each appears. The second book’s Appendix B covers quaternions, Bezier curves, the f, ζ, r spring, two-bone IK, inertialisation and skinning, and is not repeated here.

## Phase and synchronised blending (Chapter 2)

For clips with cycle lengths T₁ and T₂ blended with weight w, a sync group uses one normalised phase φ ∈ [0, 1) and a blended cycle length T = (1 − w)T₁ + wT₂, advancing φ by Δt / T each frame. Each clip is sampled at φ times its own length. With sync markers, φ is defined piecewise: between consecutive markers mᵢ and mᵢ₊₁ in each clip, time is mapped linearly so the markers coincide.

## Gradient band interpolation (Chapter 2)

For sample points pᵢ and a query p, each sample’s raw influence is hᵢ(p) = min over j ≠ i of [1 − (p − pᵢ)·(pⱼ − pᵢ) / |pⱼ − pᵢ|²], clamped below at 0. Weights are wᵢ = hᵢ / Σⱼ hⱼ. The polar variant measures differences in angle and magnitude separately.

## Critically damped spring prediction (Chapter 3)

With half-life h, define y = 2 ln 2 / h. For a velocity v, acceleration a and goal velocity v_g, let j₀ = v − v_g and j₁ = a + j₀y. After time t:

- v(t) = e^(−yt)(j₀ + j₁t) + v_g
- a(t) = e^(−yt)(a − j₁yt)
- x(t) = x + e^(−yt)(−j₁/y² + (−j₀ − j₁t)/y) + j₁/y² + j₀/y + v_g t

From rest toward a goal, the remaining velocity gap after time t is (1 + yt)e^(−yt) of the initial gap.

## Bounding-box lower bound (Chapter 3)

For a box with per-feature minimum l and maximum u, a query q and weights w, no frame inside the box can cost less than Σₖ [wₖ · max(0, lₖ − qₖ, qₖ − uₖ)]². Any box whose bound is at least the best cost found so far can be skipped without changing the result.

## Smallest-three quaternion encoding (Chapter 4)

Find the component of largest magnitude, flip the quaternion’s sign if that component is negative, store its index in 2 bits, and quantise the other three, each of which lies in [−1/√2, 1/√2]. With b bits, a value c is stored as round((c + 1/√2) / √2 · (2ᵇ − 1)). Decode the three, then recover the fourth as √(1 − a² − b² − c²). The quantisation step is √2 / (2ᵇ − 1), so each extra bit halves the step and roughly halves the error.

## Object-space error of a chain (Chapter 4)

A rotation error δ (radians) at a joint moves a point at distance r beyond it by about rδ. The error at the end of a chain is bounded by the sum of each joint’s error times its distance to the end, which is why tolerances must be set at the end of the chain, not per joint.

## XPBD distance constraint (Chapter 6)

For particles i and j with inverse masses wᵢ, wⱼ, rest length L₀, compliance α and time step Δt: C = |pⱼ − pᵢ| − L₀, n = (pⱼ − pᵢ)/|pⱼ − pᵢ|, α̃ = α / Δt². Each iteration computes Δλ = (−C − α̃λ) / (wᵢ + wⱼ + α̃), adds it to λ (reset to 0 each step), and moves pᵢ by −wᵢΔλn and pⱼ by +wⱼΔλn. With α = 0 this is plain, rigid PBD. A hanging chain of N particles of mass m below a fixed point stretches by α g m N(N + 1)/2 in total.

## Stable (implicit) PD control (Chapter 7)

Evaluating the PD terms at the end of the step and solving for the new velocity gives, for one joint with inertia I, gains kₚ and k_d, target q_t and external torque τ:

v′ = (I v + Δt(kₚ(q_t − q) + τ)) / (I + Δt k_d + Δt² kₚ), then q′ = q + Δt v′.

The denominator grows with the gains, so the update stays bounded for any kₚ and k_d. The explicit form is stable only roughly while Δt√(kₚ/I) < 2 and Δt k_d / I < 2.

## Linear inverted pendulum and capture point (Chapter 7)

With centre-of-mass height z and ω = √(g / z), the horizontal dynamics are ẍ = ω²(x − p), where p is the centre of pressure, limited to the support polygon. The capture point is ξ = x + ẋ/ω, and ξ̇ = ω(ξ − p). The body can stop without stepping only if ξ can be kept inside the support polygon. The largest instantaneous push a standing body absorbs is Δv = (distance from the centre of mass to the edge of support) × ω.

## FABRIK (Chapter 8)

For joints p₀ … pₙ with lengths dᵢ = |pᵢ₊₁ − pᵢ| and target t: if |t − p₀| ≥ Σdᵢ, straighten the chain toward t. Otherwise repeat until the end is within tolerance: set pₙ = t and for i = n−1 down to 0 set pᵢ = pᵢ₊₁ + dᵢ (pᵢ − pᵢ₊₁)/|pᵢ − pᵢ₊₁|; then set p₀ to the root and for i = 0 to n−1 set pᵢ₊₁ = pᵢ + dᵢ (pᵢ₊₁ − pᵢ)/|pᵢ₊₁ − pᵢ|. A pole constraint rotates intermediate joints about the root-to-end axis toward the pole after each pass.

## Bounded, regularised least squares (Chapter 10)

To solve min |Bw − y|² + wᵀRw + s|w − w_prev|² subject to 0 ≤ w ≤ 1, set H = BᵀB + R + sI and g = Bᵀy + s w_prev, and iterate w ← clip(w − η(Hw − g), 0, 1) with step η = 1/λ_max(H). The condition number of B (largest over smallest singular value) measures how ambiguous the shape set is for the given landmarks.

## Principal components (Chapter 12)

Standardise the data (subtract the mean, divide by the standard deviation per channel), form the covariance matrix, and take its eigenvalues in decreasing order. The fraction of variance explained by the first k components is the sum of the first k eigenvalues over the sum of all.

## Drop-frame timecode (Chapter 15)

At 30000/1001 fps, labels ;00 and ;01 are skipped at the start of every minute not divisible by ten. A ten-minute block holds 17,982 frames and a non-tenth minute 1,798. From a frame count f: d = ⌊f / 17982⌋, m = f mod 17982, and f′ = f + 18d + 2⌊(m − 2) / 1798⌋ when m > 1 (otherwise f′ = f + 18d); then FF = f′ mod 30, SS = ⌊f′/30⌋ mod 60, MM = ⌊f′/1800⌋ mod 60, HH = ⌊f′/108000⌋. In reverse, with total minutes M = 60·HH + MM: f = 30(3600·HH + 60·MM + SS) + FF − 2(M − ⌊M/10⌋).
