# Appendix B. Mathematics reference


**Jacobian of a revolute joint.** For a joint at p with unit world axis a and end effector x: ∂x/∂θ = a × (x − p).

**Damped least squares.** Δθ = Jᵀ(JJᵀ + λ²I)⁻¹e minimises |JΔθ − e|² + λ²|Δθ|². Gain per singular value: σ/(σ² + λ²).

**Prioritised IK (two levels).** N₁ = I − J₁⁺J₁ (exact pseudoinverse); Δθ = J₁⁺e₁ + (J₂N₁)⁺(e₂ − J₂J₁⁺e₁).

**Cotangent Laplacian.** (Lw)ᵢ = Σⱼ ½(cot αᵢⱼ + cot βᵢⱼ)(wⱼ − wᵢ); lumped area Aᵢ = ⅓ Σ (areas of triangles at i); Laplace–Beltrami Δ = A⁻¹L.

**Bone heat.** (−Δ + H)wⁱ = Hpⁱ, Hⱼⱼ = c/d(j)² for visible nearest bones, c = 1 in the original paper.

**Biharmonic energy.** wᵀLA⁻¹Lw; bounded biharmonic weights add 0 ≤ w ≤ 1 (and, in the full method, Σw = 1).

**Weighted Kabsch.** Minimise Σᵢ|wᵢ(Rpᵢ + t) − qᵢ|². With p* = Σwᵢ²pᵢ/Σwᵢ², q* = Σwᵢqᵢ/Σwᵢ²: t = q* − Rp*; take the SVD UΣVᵀ = Σᵢ (qᵢ − wᵢq*)(wᵢ(pᵢ − p*))ᵀ and R = U diag(1, 1, det(UVᵀ)) Vᵀ.

**Delta Mush.** x = Dₛ + F(Dₛ)F(Rₛ)ᵀ(p − Rₛ), with Rₛ, Dₛ the smoothed rest and deformed meshes and F an orthonormal frame per vertex.

**ARAP.** E = Σᵢ Σⱼ wᵢⱼ|(p′ᵢ − p′ⱼ) − Rᵢ(pᵢ − pⱼ)|². Local: Sᵢ = Σⱼ wᵢⱼ(pᵢ − pⱼ)(p′ᵢ − p′ⱼ)ᵀ = UΣVᵀ, Rᵢ = VUᵀ (fix reflections). Global: Lp′ = b, bᵢ = Σⱼ (wᵢⱼ/2)(Rᵢ + Rⱼ)(pᵢ − pⱼ).

**Mean value coordinates (2D).** wₖ ∝ (tan(αₖ₋₁/2) + tan(αₖ/2))/|cₖ − x|, normalised.

**Harmonic coordinates.** Δwₖ = 0 inside the cage, wₖ = hat function of vertex k on the cage.

**Projective dynamics step.** (M/h² + Σc wcAcᵀAc)x = (M/h²)y + Σc wcAcᵀpc, y = x + hv + h²g; local step pc = projection of Acx onto its constraint set.

**Long range attachment.** If |xᵢ − aⱼ| > dᵢⱼ (geodesic rest distance), set xᵢ = aⱼ + dᵢⱼ(xᵢ − aⱼ)/|xᵢ − aⱼ|.

**Dynamic follow-the-leader.** pᵢ ← pᵢ₋₁ + L(pᵢ − pᵢ₋₁)/|pᵢ − pᵢ₋₁|, dᵢ = applied displacement; vᵢ = (pᵢ − xᵢ)/Δt + s_damping(−dᵢ₊₁/Δt).

**Displacement and time warps.** c′(t) = c(τ(t)) + d(t), τ monotone (PCHIP), d smooth through keyed offsets.

**Dynamic time warping.** D(i, j) = c(i, j) + min\{D(i − 1, j), D(i, j − 1), D(i − 1, j − 1)\}; Sakoe–Chiba band |j − im/n| ≤ b.

**Ground force from a height curve.** f/(mg) = (z̈ + g)/g, with z̈ ≈ (zₜ₊₁ − 2zₜ + zₜ₋₁)/h².

**Corrective bake.** δ = A⁻¹(x − LBS(p)), A = Σₖwₖ(linear part of SₖBₖ⁻¹); damped: δ = Aᵀ(AAᵀ + λ²I)⁻¹(x − LBS(p)).
