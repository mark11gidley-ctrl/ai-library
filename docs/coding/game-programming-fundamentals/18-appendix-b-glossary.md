# Appendix B: Glossary


The number after each entry is the section where the term is first explained.

| Term | Meaning |
| --- | --- |
| AABB | Axis-aligned bounding box: a rectangle (or box in 3D) whose sides line up with the axes, described by a position and a size (8.2). |
| Accumulator | In a fixed-timestep loop, the store of real time that has passed but has not yet been simulated; each fixed step takes one step's worth out of it (2.4). |
| Action | A named thing the player wants to do, such as "jump", which an input map connects to keys and buttons (5.2). |
| Alpha | A pixel's opacity, from fully transparent (0) to fully opaque (255) (11.1). |
| Asset cache | A dictionary of loaded images, sounds and fonts, so each file is loaded from disk only once (13.2). |
| Back buffer | The hidden image the game draws into; it is swapped with the front buffer when the frame is finished (1.5). |
| Batch | A group of objects drawn together in one draw call because they share a texture and settings (11.9). |
| Blit | To copy one image (surface) onto another at a given position (11.1). |
| Broad phase | The cheap first pass of collision detection that rules out pairs of objects that are far apart (8.1). |
| Camera dead zone | A region in the middle of the screen in which the player can move without the camera following (10.2). |
| Coefficient of restitution | e: how bouncy a collision is, from 0 (no bounce) to 1 (no energy lost) (9.3). |
| Collision layer and mask | Bit flags saying what group an object belongs to (layer) and which groups it collides with (mask) (8.9). |
| Component | A piece of data, or a piece of behaviour, attached to a game object or entity (6.2, 6.3). |
| Contact normal | The unit vector that says which way to push two overlapping objects apart (8.1). |
| Continuous collision detection | Collision tests that check the whole path an object moved along during a step, not just where it ended (8.7). |
| Coordinate space | A frame of reference in which positions are measured, such as local, world, view or screen space (4.6). |
| Core loop | The short cycle of actions the player repeats throughout a game (15.1). |
| Coyote time | A short grace period after leaving a ledge in which a jump still works (5.6). |
| Culling | Skipping work, usually drawing, for objects that cannot be seen (10.7). |
| Data-driven design | Keeping numbers and content in data files that the code reads, rather than in the code itself (13.3). |
| Dead zone (input) | A range of small stick readings that are treated as zero, so a worn or resting stick does not drift (5.5). |
| Decibel (dB) | A logarithmic unit of loudness ratio; −6 dB is about half the amplitude (12.4). |
| Deferred destruction | Marking entities for removal and removing them after the systems have run, so no loop changes a collection it is iterating (6.3). |
| Delta time (dt) | The time, in seconds, covered by one update (2.1, 2.2). |
| Depth buffer | A per-pixel store of distance that lets the GPU draw nearer surfaces over farther ones (11.9). |
| Deterministic | Giving exactly the same result every time for the same inputs and seed (2.8, 15.4). |
| Dot product | a · b = ax·bx + ay·by; it measures how much two vectors point the same way (3.5). |
| Double buffering | Drawing into a hidden back buffer and showing it all at once, so the player never sees a half-drawn frame (1.5). |
| Draw call | One request from the CPU to the GPU to draw something; each has a fixed overhead (11.9). |
| Ducking | Lowering one sound, such as music, while another, such as dialogue, plays (12.8). |
| Entity | In ECS, just an identifier that components are attached to (6.3). |
| Entity component system (ECS) | An architecture where entities are IDs, components are plain data and systems hold all the behaviour (6.3). |
| Envelope | The way a sound's volume changes over time, such as a short fade in and fade out (12.2). |
| Euler angles | Describing a 3D rotation as three angles about fixed axes (4.9). |
| Explicit Euler | An integration method that moves with the old velocity and then updates the velocity; it gains energy over time (2.3). |
| Field of view (FOV) | The angle a camera can see, which sets how strongly a 3D projection shrinks distant objects (10.8). |
| Finite state machine (FSM) | A model in which something is in exactly one of a fixed set of states and moves between them through transitions (7.2). |
| Fixed timestep | Running the simulation in steps of a constant length, however long each rendered frame takes (2.4). |
| Frame | One pass through the game loop, producing one image (1.2). |
| Frame budget | The time available for one frame at the target rate: 16.67 ms at 60 frames per second (14.1). |
| Frame pacing | Delivering frames at even intervals, which matters as much as how many there are (14.7). |
| Frame time | How long one frame took, usually in milliseconds (2.1). |
| Friction | A force along a surface that resists sliding; Coulomb friction limits it to μ times the normal force (9.4). |
| Game loop | The loop that processes input, updates the game and renders a frame, over and over (1.2). |
| Gimbal lock | Losing one axis of rotation when two Euler-angle axes line up (4.9). |
| Homogeneous coordinates | Adding an extra 1 to a position so that translation can be written as a matrix multiplication (4.3). |
| Impulse | An instant change in momentum, applied at a collision to change velocities in one go (9.3). |
| Input buffering | Remembering a press for a short time so an action pressed slightly too early still happens (5.6). |
| Input map | A table from actions to the keys and buttons that trigger them (5.2). |
| Instrumentation | Timing code that you add yourself, such as a section timer, to measure where frame time goes (14.2). |
| Interpolation (rendering) | Drawing objects between their last two simulated positions so that motion looks smooth with a fixed timestep (2.5). |
| Inverse mass | 1 / mass, stored instead of mass so that immovable objects can simply have an inverse mass of 0 (9.1). |
| Juice | Extra feedback, such as shake, particles, sound and easing, that makes actions feel good (15.5). |
| Kinematic body | An object moved by code rather than by forces, which pushes others but is not pushed back (9.6). |
| Lerp | Linear interpolation: a + (b − a) × t, a blend between two values (3.8). |
| Local space | Coordinates relative to an object's own origin and axes (4.6). |
| Migration | Code that upgrades an old save file to the current format, one version at a time (13.5). |
| Narrow phase | The exact collision tests run on the pairs that the broad phase keeps (8.1). |
| Normal (vector) | A unit vector perpendicular to a surface, pointing away from it (3.9). |
| Normalise | To scale a vector to length 1 while keeping its direction (3.4). |
| Object pool | A set of objects created in advance and reused, instead of being created and destroyed repeatedly (6.5). |
| Orthographic projection | A projection with no perspective, in which objects keep their size at any distance (10.8). |
| Painter's algorithm | Drawing from back to front so nearer things cover farther ones (11.4). |
| Parallax scrolling | Moving background layers more slowly than the foreground to suggest depth (10.7). |
| Particle system | Many small, short-lived images updated together to make effects such as sparks or smoke (11.8). |
| Penetration depth | How far two overlapping shapes are inside each other (8.1). |
| Polling | Asking for the current state of a device, such as which keys are held, each frame (5.1). |
| Profiler | A tool that measures how much time each function takes; a sampling profiler checks what is running many times a second (14.2). |
| Projection | Turning 3D camera-space positions into 2D screen positions (10.8). |
| Pushdown automaton | A state machine with a stack of states, used for scene stacks and pause menus (7.5). |
| Quaternion | A four-number representation of a 3D rotation that avoids gimbal lock and blends smoothly (4.9). |
| Ray casting | Finding where a line from a point in a direction first hits a shape (8.6). |
| Sample rate | How many audio samples are played per second, such as 44,100 or 48,000 (12.1). |
| Scene graph | A tree of objects in which each child's transform is relative to its parent's (4.7). |
| Scene stack | A stack of scenes, such as game, pause menu and options, of which the top one receives input (7.5). |
| Semi-implicit Euler | An integration method that updates the velocity first and then moves with the new velocity; it is simple and stable (2.3, 9.1). |
| Separating axis theorem (SAT) | Two convex shapes do not overlap if and only if there is an axis on which their projections do not overlap (8.5). |
| Slab method | A fast ray–box test that intersects the ray with the pair of planes (slabs) on each axis (8.6). |
| Slerp | Spherical linear interpolation: a smooth, constant-speed blend between two rotations (4.9). |
| Spatial hash | A broad phase that puts objects into grid cells stored in a dictionary, so only objects in the same or nearby cells are tested (8.8). |
| Spiral of death | A fixed-timestep loop falling further and further behind because each frame must simulate more steps than the last (2.6). |
| Sprite | A 2D image drawn in the game world, often animated (11.3). |
| Sprite sheet | One image containing many sprite frames, cut up when drawn (11.3). |
| State pattern | Implementing each state of a machine as its own class with enter, update and exit methods (7.4). |
| Surface | pygame's name for an image in memory, including the window's image (1.4, 11.1). |
| System | In ECS, a function that runs every update over all entities with a given set of components (6.3). |
| Tearing | A visible horizontal split when the screen shows parts of two frames at once (1.5). |
| Time scale | A multiplier on game time, used for slow motion and pausing (2.8). |
| Time slicing | Spreading expensive work over several frames, a part each frame (14.3). |
| Transform | A change of position, rotation and scale, usually written as a matrix (4.1). |
| Trauma | A value between 0 and 1 that drives screen shake and decays over time (10.6). |
| Trigger | A collision shape that reports overlaps but does not block movement (8.9). |
| Tunnelling | A fast object passing through a thin one because no step finds them overlapping (2.3, 8.7). |
| Unit vector | A vector of length 1, used to represent a direction (3.4). |
| Variable timestep | Advancing the simulation by however long the last frame took (2.2). |
| Vector | A quantity with a direction and a length, such as a displacement or velocity, written as (x, y) in 2D (3.1). |
| Vertical sync (vsync) | Waiting for the display to finish showing a frame before swapping buffers, which prevents tearing (1.5). |
| World space | The single shared coordinate system of the game world (4.6). |
| Y-sorting | Drawing objects in order of their y position so that lower objects appear in front in a top-down view (11.4). |
