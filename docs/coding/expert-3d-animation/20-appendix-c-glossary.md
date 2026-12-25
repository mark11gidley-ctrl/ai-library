# Appendix C. Glossary


**Acceleration structure.** Precomputed data (bounding boxes, a k-d tree) that lets a search skip most of a database without changing its answer.

**Active ragdoll.** A physics-simulated body whose joints have motors that follow an animation.

**Animation bible.** A project document that defines the animation style with references, principles and rules.

**Bone animation texture.** A texture storing bone matrices per frame for GPU skinning, an alternative to vertex animation textures.

**Capture point.** The point on the ground where a falling inverted pendulum would have to step to come to rest; ξ = x + ẋ/ω.

**Centre of pressure.** The point under the feet through which the ground’s reaction acts; it can only move within the support polygon.

**Compliance.** The inverse of stiffness (metres per newton for a distance constraint); the XPBD parameter.

**Component space.** Bone transforms relative to the character’s root; also called model or mesh space.

**Condition number.** The ratio of a matrix’s largest to smallest singular value; large values mean small data errors produce large solution errors.

**Dance card.** A capture plan listing every move an actor must perform to cover a motion-matching database.

**Determinism.** The property that the same inputs always produce exactly the same output, on every machine.

**Drop-frame timecode.** A timecode labelling scheme for 29.97 fps video that skips two labels a minute (except every tenth minute) to stay in step with the clock.

**Duty factor.** The fraction of a gait cycle a foot spends on the ground.

**Evaluate phase.** The part of a runtime’s frame that samples clips, blends poses and runs IK, often on worker threads.

**FABRIK.** Forward And Backward Reaching Inverse Kinematics, an iterative IK solver for chains of any length.

**Feature (motion matching).** A number describing a frame (a future root position, a foot velocity) used to compare frames in a search.

**Genlock.** Locking devices to a common reference signal so they capture or display frames at the same instants.

**Gradient band interpolation.** A method of weighting blend-space samples by influences that fall off toward every other sample.

**Half-life.** The time for a critically damped spring to close half the gap to its goal; the control for trajectory prediction.

**Layer (USD).** A file containing opinions about prims; layers stack, and stronger layers win.

**Leader (sync group).** The clip in a sync group whose time advances normally and drives the others.

**Level of detail (animation).** Reducing animation work for characters that are small on screen: lower update rates, fewer bones, no IK, cheaper representations.

**Linear inverted pendulum.** A model of balance that treats the body as a point mass at constant height above a massless leg.

**Motion matching.** Selecting, several times a second, the frame of a motion database whose features best match the current state and request.

**Override (USD).** An opinion about a prim defined in another layer; animation layers consist of overrides.

**Phase.** A number from 0 to 1 (or an angle) saying how far through a cycle a motion is.

**Pose graph.** A tree of nodes that produce and combine poses; also called an animation graph or blend tree.

**Pose-matching constraint.** A soft constraint pulling a simulated particle or body toward its position in an animation.

**Position-based dynamics (PBD).** A simulation method that corrects predicted positions directly to satisfy constraints.

**Pruning.** Skipping the evaluation of graph branches whose weight is zero.

**Range-of-motion session.** A capture session in which an actor performs each joint movement or facial action in isolation, for calibration.

**Regression test.** An automated test that compares a new version against an approved baseline to catch unintended changes.

**Smallest three.** A quaternion compression that drops the largest component and quantises the other three.

**Solver (facial).** The step that converts tracked facial data into rig control values.

**Stable PD.** A PD controller evaluated at the end of the time step, which stays stable at high gains.

**Stride warping.** Changing locomotion speed by scaling stride length procedurally instead of changing play rate.

**Substep.** One of several smaller simulation steps taken within a frame.

**Support polygon.** The area enclosed by the parts of the feet in contact with the ground.

**Sync marker.** A named event in a clip (such as left foot down) used to align clips in a blend.

**Tag (motion matching).** A label on a range of database frames used to include or exclude them from a search.

**Three-point tracking.** Tracking only the head and two hands, as with a VR headset and controllers.

**Time code (USD).** The unit of time for time samples; time codes per second sets the playback rate.

**Timecode (SMPTE).** A label HH:MM:SS:FF identifying each frame, used to synchronise recordings.

**UsdSkel.** USD’s schema for skeletons, skeletal animation and skinning.

**Update phase.** The part of a runtime’s frame that reads game state, advances clip times and decides weights and transitions.

**Validator.** Code that checks an asset against pipeline rules before it is published.

**Variant set (USD).** A named set of alternatives within an asset, one of which is selected.

**Vertex animation texture (VAT).** A texture storing vertex positions or offsets per frame, played back in the vertex shader.

**Virtual vertex.** A point placed at a fixed distance from a bone and used to measure compression error in object space.

**XPBD.** Extended position-based dynamics, which uses compliance so stiffness does not depend on time step or iteration count.
