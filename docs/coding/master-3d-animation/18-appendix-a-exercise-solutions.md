# Appendix A. Exercise solutions


## Chapter 1

**1.1** Let g = JJᵀe. The remaining error is r(α) = |e − αg|² = |e|² − 2α(e·g) + α²|g|². Setting dr/dα = 0 gives α = (e·g)/|g|², which is the formula. Because JJᵀ is positive semi-definite, e·g ≥ 0, so α ≥ 0 and the step never goes uphill.

**1.2** With J = UΣVᵀ, Jᵀ(JJᵀ + λ²I)⁻¹ = VΣᵀ(ΣΣᵀ + λ²I)⁻¹Uᵀ, which is diagonal in the singular basis with entries σ/(σ² + λ²). The pseudoinverse has 1/σ. The DLS gain is largest where its derivative is zero: (λ² − σ²)/(σ² + λ²)² = 0, so σ = λ = 0.08, and the gain there is 1/(2λ) = 6.25. Directions with σ much smaller than λ are damped toward zero instead of blowing up.

**1.3** Compute the end effector position before and after adding only the null-space term, at the same θ: x(θ + NΔz) − x(θ) should be zero to first order, so check |J N z| (it should be at machine precision when N uses the exact pseudoinverse) and, for a finite step, that the change shrinks quadratically as the step size is halved. Comparing final errors after a fixed number of iterations mixes the null-space test with convergence speed.

**1.4** With projectors N₁ = I − J₁⁺J₁ and N₁₂ = I − [J₁; J₂]⁺[J₁; J₂] (the null space of both higher tasks), the update is Δθ = Δθ₂ + (J₃N₁₂)⁺(e₃ − J₃Δθ₂), where Δθ₂ is the two-level solution from the chapter. The third task must use the projector onto the null space of the *stacked* first two tasks, not N₂ alone, or it could disturb task 1. As in the chapter, build the projectors from exact pseudoinverses and damp only the task solutions.

## Chapter 2

**2.1** Changing `arm_ctlL` dirties armIKL, its five fingers, corrective, skin_body and mesh; changing `face7` dirties face7, skin_face and mesh. The union is 3 + 10 − 1 = 12 nodes, not 13, because `mesh` is shared and is evaluated once per pull. Dirty sets combine as a union, which is why batching several control changes before one evaluation is cheaper than evaluating after each.

**2.2** Levels: the 12 spine bones form 12 serial levels, then all 40 face nodes sit on one level. Total work is 52 node evaluations. With 8 threads the spine still needs 12 steps and the face needs ⌈40/8⌉ = 5, so 17 steps, a best speed-up of 52/17 ≈ 3.1× on 8 threads, limited by the spine.

**2.3** Simple: `clamp(var * 2, 0, 1)`, `sin(frame / 10) * 0.2` and `max(a, b) if c > 0 else 0`. Not simple: `var ** 2` (the power operator is not in the list; write `pow(var, 2)` or `var * var`) and `math.sin(var)` (attribute access on a module is not allowed; write `sin(var)`).

**2.4** From the measurements, one Python driver costs (11.183 − 0.014)/200 ≈ 0.056 ms, so 8 ms affords about 143 of them and nothing else. One simple-expression driver costs about 0.0038 ms, so the same budget holds about 2,100. Real rigs have hundreds of drivers, so Python drivers must be the exception.

## Chapter 3

**3.1** Let W = Σᵢ wⁱ. Summing the equations gives (−Δ + H)W = HΣᵢpⁱ = H·1, because each vertex's p entries sum to 1. The constant vector 1 satisfies this, since Δ1 = 0 (the Laplacian of a constant is zero), and the solution is unique because −Δ + H is positive definite when H has at least one positive entry. So W = 1 exactly.

**3.2** Lowering c weakens the H term relative to the Laplacian, so heat spreads further from each bone before the pull toward the nearest bone dominates. B1's weight at z = 0.15 m (the middle of B0) would rise above 0.09: smoother, wider joints. Larger c makes weights more local and joints sharper.

**3.3** The vertex moves to −0.1·v + 1.1·(v + 0.1 x̂) = v + 0.11 x̂: 11 cm, 10% further than the bone moved. Negative and above-one weights overshoot the motion of the bones, which reads as the surface sliding beyond the skeleton.

**3.4** Bone heat factors one sparse matrix (cost grows with mesh size), then does one cheap back-substitution per bone: 70 bones cost 70 back-substitutions. Bounded biharmonic weights solve a constrained optimisation per bone (or one coupled problem for all bones), and each iteration of that solver costs about as much as a back-substitution, with many iterations needed. Both grow linearly with bones, but the constant is far larger for the constrained problem.

## Chapter 4

**4.1** Rigid bones are what engines, retargeting and compression expect (scale and shear in bone matrices break dual-quaternion skinning, many engines' animation compression and most tools that read skeletons), and rigid bones generalise better: an affine bone can absorb local deformation that should belong to the weights, so the fit is better on training frames and worse on anything else.

**4.2** Since a K = 10 solution can always copy the K = 6 solution and leave four bones unused, the best K = 10 error is at most 0.44 mm. With five restarts, expect the best run to reach roughly that or slightly better (a few tenths of a millimetre), while individual runs vary. If no run beats K = 6, the initialisation, not the model, is the limit; grow bones by splitting the worst one instead.

**4.3** With weight 1, the sum-to-one row counts no more than one coordinate of one frame, so the weights drift from summing to 1 and the result scales the vertex toward or away from the origin: LBS is no longer affine-invariant. With 10⁹, the least-squares problem becomes badly scaled; NNLS may lose precision in the fitting rows, giving noisy weights. A value that dominates the data rows by about three orders of magnitude, as in the listing, is the usual compromise; alternatively eliminate one weight using the constraint.

**4.4** The cache is 20,000 × 3 × 3,000 = 180,000,000 floats (about 720 MB at 4 bytes). The decomposition stores 40 × 12 × 3,000 = 1,440,000 numbers of bone matrices plus 20,000 × 8 = 160,000 for weights and indices, 1.6 million in all: about 112 times smaller, and the bone part compresses further with animation compression.

## Chapter 5

**5.1** At rest, D = R, so Dₛ = Rₛ and F(Dₛ) = F(Rₛ). The formula gives Rₛ + F(Rₛ)F(Rₛ)ᵀ(p − Rₛ) = Rₛ + (p − Rₛ) = p, because F is orthonormal. Nothing depends on the pass count.

**5.2** √n · 2.5 cm = 10 cm gives n = 16 passes. The listing needed about 100, six times more. Each half-step pass diffuses less than the idealised estimate (the step is 0.5, and averaging over six neighbours on a mesh spreads less per pass than the simple random-walk picture suggests), so treat √n·h as an order of magnitude and calibrate on the actual mesh, as the chapter recommends.

**5.3** A frame built from world X has an undefined or flipping tangent wherever the normal is parallel to X: on the sides of the limb facing ±X, the cross product vanishes and the frame spins. The stored deltas then rotate with the spin, and the detail is added back in the wrong direction. The first version of the Chapter 8 listing made exactly this mistake and produced 13 cm errors. A neighbour-based tangent moves with the surface.

**5.4** Laplacian smoothing shrinks any curved surface toward its centre; the deltas compensate at rest, but in a pose the smoothed deformed surface shrinks differently from the smoothed rest surface (more inside a bend, less outside), so the compensation does not match and volume is lost locally. A global scale grows the whole mesh uniformly, so it cannot fix a loss that is concentrated at the joint without inflating everything else.

## Chapter 6

**6.1** The term is Σⱼ wᵢⱼ|e′ⱼ − Rᵢeⱼ|² with eⱼ the rest edges and e′ⱼ the current edges. Expanding, |e′|² and |Re|² = |e|² do not depend on R, leaving −2Σⱼ wᵢⱼ e′ⱼᵀRᵢeⱼ = −2 trace(Rᵢ Σⱼ wᵢⱼ eⱼe′ⱼᵀ) = −2 trace(RᵢSᵢ). Minimising the energy maximises trace(RᵢSᵢ). With Sᵢ = UΣVᵀ, trace(RUΣVᵀ) = trace(VᵀRUΣ) is maximised when VᵀRU = I, that is R = VUᵀ (with the sign fix to stay a rotation).

**6.2** The local step chooses, for fixed positions, the rotations that minimise the energy, so the energy cannot rise; the global step chooses, for fixed rotations, the positions that minimise it, so again it cannot rise. Alternating minimisation of a function bounded below decreases monotonically.

**6.3** The centre line has length ρφ for an arc angle φ; a line on the outer surface at distance r has length (ρ + r)φ, a relative stretch of r/ρ, and the inner one (ρ − r)φ, a compression of r/ρ. With r = 0.1 m and ρ = 2/π ≈ 0.637 m, that is ±15.7%. ARAP's 6.3% RMS edge change averages edges all round the tube and along it, most of which see less than the extreme.

**6.4** Run as many iterations as fit in the frame budget (three or so at 4 ms each with room for drawing), always starting from the last result, and keep iterating while the user holds still, until the energy stops changing. The pose then refines visibly within a fraction of a second of each drag, which feels responsive. Refactor only when handles are added or removed.

## Chapter 7

**7.1** If every cage vertex moves to cₖ + t, the point moves to Σwₖ(cₖ + t) = Σwₖcₖ + tΣwₖ = x + t. If every cage vertex is rotated, c′ₖ = Rcₖ, the point moves to ΣwₖRcₖ = RΣwₖcₖ = Rx. Rigid motions of the cage are reproduced exactly.

**7.2** Inside a convex polygon, every edge subtends an angle αₖ between 0 and π as seen from x, so tan(αₖ/2) > 0, and the numerator of every weight is a sum of two positive terms divided by a positive distance. All weights are positive.

**7.3** At most 128³ = 2,097,152 unknowns per solve (only cells inside the cage are unknowns), and one solve per cage vertex: 400 solves of a two-million-unknown sparse system, plus storing 400 weights per mesh vertex, or more usually the few largest. That is minutes. Afterwards, deforming a vertex is a weighted sum of its stored cage weights: microseconds.

**7.4** Model a small closed cage around the lips and include it with the outer cage when binding (Blender's manual notes that faces inside the main cage, loose or forming smaller cages, add extra control). Harmonic coordinates are then solved in the region between all cage surfaces, so a lip vertex depends mostly on the inner cage's nearby vertices and only weakly on the outer cheek cage. Animate the inner cage with its own controls.

## Chapter 8

**8.1** In the bone's frame the residual is (0, 0, −5 mm) in every such pose. In world space, after a 90° shoulder raise, the same offset points along a different world axis, for example (0, 5 mm, 0). A world-space model must learn that the correction rotates with every joint above the elbow, a nonlinear function of all those joints, before it can learn the crease itself.

**8.2** k = 16: RMS 1.19 mm and worst 10.35 mm meet both limits; k = 8 (3.91 mm, 30.25 mm) does not. k = 32 is no better on the worst vertex (11.48 mm), so the extra size buys nothing.

**8.3** The linear model can only produce coefficients that are linear functions of the sine and cosine features, and the residual's dependence on the pose is nonlinear (smoothing and the bulge interact with both joints). After 8 components, the variance the linear model can explain is exhausted; the extra components hold nonlinear structure only the network can fit.

**8.4** Compute the distance from the current feature vector to the nearest training pose (or to the training mean in units of the training standard deviation, which needs no stored poses) and fade the correction toward zero as that distance grows past a threshold. Clamping each output coefficient to the range seen in training is a cheaper partial safeguard.

## Chapter 9

**9.1** Minimise |d′ − d| over |d′| = r. Writing d′ = r u with |u| = 1, |ru − d|² = r² + |d|² − 2r u·d is smallest when u·d is largest, that is u = d/|d|. So d′ = r d/|d|.

**9.2** Refactor for a new time step (M/h² changes), a new stiffness on any spring (the weights change), and pinning one more particle (the set of unknowns changes). Gravity changes only the right-hand side, and the bone moving only changes the pinned positions on the right-hand side: no refactorisation.

**9.3** For k = 50 N/m, f = √(2,500)/(2π) ≈ 8.0 Hz; for 500 N/m, ≈ 25.2 Hz. A tenfold stiffness raises the frequency by √10 ≈ 3.2. The listing's block settles in 2.02 s at 50 N/m and 0.13 s at 500 N/m: stiffer flesh rings faster and implicit Euler damps faster oscillations more strongly per step, so settling time falls faster than the frequency rises.

**9.4** With the root frame's position r(t) and rotation Q(t), write x = r + Q x̃. Simulating x̃ adds fictitious forces: −m Qᵀ r̈ (the root's linear acceleration, felt as a push the opposite way), plus centrifugal, Coriolis and Euler terms from Q's rotation. Production rigs often keep only a scaled fraction of these so that a running character's flesh reacts to starts and stops without lagging metres behind.

## Chapter 10

**10.1** In an inextensible cloth, any path along the surface keeps its length, so the straight-line distance between two points can never exceed the shortest path between them along the rest surface: the geodesic distance. For a sleeve sculpted bent, the straight-line rest distance from the shoulder to the cuff is shorter than the sleeve; straightening the arm would then violate a Euclidean LRA, pinning the cuff too close to the shoulder. The geodesic distance allows the straightened arm.

**10.2** A correction travels about one particle per iteration, so the 17-particle cape needs about 17 iterations for tension from the shoulders to reach the hem, and more to settle. With 5 iterations the hem never feels the shoulders within a frame (169% stretch); 20 is just enough to propagate (47%); 80 propagates several times (11.5%). LRA connects every particle to the pins directly, which is why it helps most at low iteration counts.

**10.3** Tearing (constraints removed), attaching or detaching cloth to the body or a hand (pins added or removed), and changing the time step or a material's stiffness. Adaptive refinement of the cloth mesh also changes the matrix.

**10.4** Before baking, set the scene start 30 frames earlier than the shot, keep the character in its first pose for those frames (or key the first pose on the earlier frame), bake the cloth over the extended range, then either offset the cache so the shot starts at the settled state or set the cloth's cache start to the pre-roll start and render only the shot's frames. Check that no other simulation in the shot depends on the original start frame.

## Chapter 11

**11.1** FTL sets each point pᵢ = pᵢ₋₁ + L dᵢ/|dᵢ|, a vector of length exactly L from the previous, already final, point. By induction from the root, every segment ends with length L.

**11.2** FTL applies a displacement to point i without the equal and opposite reaction on point i − 1, so the strand's total momentum changes every step with no external cause: energy is injected, and the strand whips. DFTL adds −dᵢ₊₁/Δt to point i's velocity, the velocity change its follower's correction implies, which restores an approximate reaction and removes most of the injected energy, at the price of some damping.

**11.3** A correction needs about 19 Gauss–Seidel steps to cross 19 constraints in one sweep direction, and the listing sweeps root to tip only, so information from the tip back to the root needs several iterations more. In practice tens of iterations are needed, more under fast motion; the measured 55% stretch at 20 iterations is consistent with that.

**11.4** The average of two unit vectors 60° apart has length cos(30°) ≈ 0.866, so the child's first segment is 13.4% short, which is why children should be renormalised where guides diverge.

## Chapter 12

**12.1** A cubic spline with keys 20 frames apart varies on a scale of about 20 frames. A 5-frame moving-average high-pass removes everything slower than a few frames, so it removes almost all of d(t); the high-pass of c + d is nearly the high-pass of c. The tiny remainder (the spline's curvature over a 5-frame window) explains why the correlation is 0.9993 rather than exactly 1.

**12.2** Keys (0, 0), (10, 10), (11, 30), (30, 31): an ordinary cubic through the steep jump between frames 10 and 11 overshoots and dips before it, so the old time decreases for a few frames and the motion runs backwards. PCHIP chooses slopes that preserve monotonicity of the data (setting them to zero where the data's direction changes and limiting them otherwise), so it never overshoots a monotone set of keys.

**12.3** Reduce the gain on the middle and finest bands (for example 0.5) to soften twitches and tremor while keeping the coarse breathing and weight shifts; zeroing them makes the idle stiff and synthetic, because some fine motion is what makes a person look alive. Check what each band holds first, as the chapter shows.

**12.4** Keys at frames 20 (0), 40 (5 cm) and 60 (5 cm) with Bézier interpolation and automatic clamped handles ease out of 0 and into 5 cm, and hold exactly flat between the two equal keys, because clamped handles become horizontal at keys whose neighbours are equal. A clamped cubic spline is smooth across the whole curve, so it cannot be flat between 40 and 60 and curved on either side; it overshoots to 5.98 cm instead.

## Chapter 13

**13.1** Every step of the path moves to (i + 1, j), (i, j + 1) or (i + 1, j + 1): j never decreases as i increases, so later frames of A always map to the same or later frames of B.

**13.2** The B frame matching A's phase u is 74u^(1/1.6), while the diagonal is at 74u. The gap 74(u^0.625 − u) peaks at u ≈ 0.29, where it is about 12.7 frames. A 20-frame band contains the true path; an 8-frame band does not, which matches the listing.

**13.3** Uniform stretching leaves the two takes' peaks at different frames, so at each frame at most one take is at its peak, and averaging combines one peak value with a smaller one. The blend's maximum is below both peaks whenever they do not coincide.

**13.4** Take the path's (i, j) pairs, average j for each i, then fit a monotone cubic (PCHIP) through a thinned set of those points, for example every fifth frame, and use it as the time map of Chapter 12. Optionally fit with a small smoothing penalty to remove staircase steps.

## Chapter 14

**14.1** Flight time T = 20/30 s; for a symmetric ballistic arc, take-off speed v = gT/2 = 3.27 m/s and rise v²/(2g) = 0.545 m. The listing's apex is 1.649 m; 0.545 m below it is 1.10 m, between the 1.05 m height of the last ground frame and the 1.159 m of the first airborne frame, as expected when take-off falls between two frames.

**14.2** Reaching take-off speed v with a constant net force F − mg over distance s needs (F − mg)s = ½mv², so F = mg + mv²/(2s): the extra force falls as 1/s. Squared force penalises large forces most, so the optimiser lengthens s by crouching, until the crouch limit or the extra cost of supporting body weight for longer balances it.

**14.3** Key the flight as a parabola: put keys at take-off and landing with the right vertical speed (± 3.27 m/s) and an apex key with zero slope at the midpoint, and use handles whose slopes match a constant acceleration of −g; or key only take-off and landing and set the curve between them to a quadratic. Then add an anticipation dip before take-off and an absorption dip after landing, which the optimiser shows are what make the jump read.

**14.4** Change the end constraint to 1.30 m (1.00 m plus the box), change the bounds on the landing frames to 0.90 to 1.35 m, and keep the flight constraint. Landing 30 cm higher needs less descent, so the take-off speed can be lower and the solution spends less effort; expect a smaller crouch and a shorter, smaller landing absorption.

## Chapter 15

**15.1** Near a good transition, neighbouring frame pairs are almost as good, so without the local-minimum test each good transition arrives as a cluster of near-duplicates. They multiply the branching factor at every choice point, so the search explores many walks that look the same and runs much slower.

**15.2** A frame i can only start a transition if five frames follow it in the same clip, and a frame j can only end one if five frames precede it. Frames near a clip's end therefore have no transition out, and continuing runs off the end of the clip, so they are dead ends and the strongly connected core drops them. The listing lost 30 of 450 frames in total, which you can break down per clip by printing which frames fall outside the core.

**15.3** r = v/ω = 1.3/0.9 ≈ 1.44 m. A goal 0.6 m to the side lies inside the circle the character traces when turning as hard as it can, so turning toward it passes around it. The character must first move away and then turn back, which a greedy two-second lookahead does not discover.

**15.4** At each decision, enumerate the transitions available in the next two seconds (say b of them, including continuing), simulate each for two seconds, then enumerate the b′ transitions available after each and simulate those, and choose the first move of the best two-step plan. The cost is about b·b′ rollouts per decision, growing as bᵈ with depth d, which is why branch-and-bound pruning or precomputed tables are needed for deeper plans.

## Chapter 16

**16.1** The Armature modifier computes LBS(p + δ) = M[p + δ; 1] = Mp + Aδ = LBS(p) + Aδ = LBS(p) + (x − LBS(p)) = x. This relies on the Armature modifier being exactly linear blend skinning with normalised weights, applied after the shape key; it is not true with Preserve Volume (dual-quaternion skinning) switched on, for which the bake would need the dual-quaternion blend instead.

**16.2** For R a rotation by θ = 150° about the bone axis, the eigenvalues of 0.5(I + R) in the plane at right angles to the axis are 0.5(1 + e^\{±iθ\}), with magnitude cos(θ/2) = cos 75° ≈ 0.259, and 1 along the axis. So A⁻¹ amplifies corrections across the limb by 1/0.259 ≈ 3.86. The test's largest posed correction was 122.1 mm; 122.1 × 3.86 ≈ 471 mm, exactly the 0.47 m the operator reported.

**16.3** δ = Aᵀ(AAᵀ + λ²I)⁻¹c. As λ grows, corrections in near-singular directions are limited, so the key at full strength no longer reproduces the target exactly in the collapsed region (the error there grows with λ), while at partial strength and other poses the key's offsets stay bounded and the limb no longer bulges. Choose λ from the largest offset you can accept, for example the limb radius.

**16.4** After baking, compute the largest rest-space offset of the new key and fail if it exceeds a multiple of the local limb thickness, for example one radius (0.1 m here), or more simply a fixed fraction of the mesh's bounding-box size. Also evaluate the mesh with the key at 0.5 at an intermediate pose and fail if any vertex moves further than that threshold from plain skinning.
