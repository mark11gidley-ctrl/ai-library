# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| **Action (Input System)** | A named thing the player does, such as *Move* or *Dash*, bound to one or more controls |
| **Action map** | A group of actions enabled and disabled together, such as *Player* or *UI* |
| **Animator Controller** | An asset holding the state machine that decides which animation clips an Animator plays |
| **Asset** | Any file in the project's `Assets` folder: scripts, scenes, prefabs, textures, sounds, ScriptableObjects |
| **Awaitable** | Unity's pooled type for `async` code, with frame- and thread-aware waits |
| **Baked lighting** | Lighting precomputed in the editor into lightmaps and probes; cheap at run time but only for static objects |
| **Blend tree** | An Animator state that mixes several clips by one or two parameters |
| **Build Profile** | A saved set of platform and build settings, edited in **File > Build Profiles** |
| **Cinemachine** | Unity's package for procedural cameras: following, framing, blending and shake |
| **Collider** | A component giving an object a shape for physics contacts and queries |
| **Component** | A unit of behaviour or data attached to a GameObject; scripts derived from `MonoBehaviour` are components |
| **Composite (binding)** | A binding that combines several controls into one value, such as WASD into a `Vector2` |
| **Coroutine** | An iterator method that Unity resumes frame by frame, used for sequences over time |
| **Coyote time** | A short grace period in which a player may still jump after leaving a ledge |
| **CoreCLR** | The modern .NET runtime; experimental in Unity 6.7 and the basis of Unity 7's scripting |
| **Deadzone** | The range of small stick movements treated as zero |
| **Delta time** | The time since the previous frame (`Time.deltaTime`), used to make movement frame-rate independent |
| **Development Build** | A build that includes the Profiler connection and debugging aids |
| **Draw call** | A request from the CPU to the GPU to draw something; too many cost CPU time |
| **Event (C#)** | A delegate others can subscribe to but only the owner can raise |
| **Event function** | A method Unity calls by name at a defined moment, such as `Awake`, `Update` or `OnTriggerEnter` |
| **Fixed timestep** | The constant interval (0.02 s by default) at which physics and `FixedUpdate` run |
| **GameObject** | The basic object in a scene: a container for components, with a Transform |
| **Garbage collector (GC)** | The runtime system that reclaims unused managed memory; allocations in per-frame code cause GC work |
| **Gizmo** | An editor-only drawing in the Scene view, made in `OnDrawGizmos` |
| **Hierarchy** | The window, and the tree, of GameObjects in open scenes |
| **Hysteresis** | Using different thresholds for entering and leaving a state, to stop flickering between states |
| **IL2CPP** | Unity's ahead-of-time compiler that turns C# into C++; required on some platforms |
| **Input buffer** | Remembering a press for a short time so it can take effect when it becomes possible |
| **Inspector** | The window showing and editing the components of the selected object or asset |
| **Interpolation (Rigidbody)** | Drawing a physics object smoothly between fixed-step positions |
| **Kinematic** | A Rigidbody moved only by code, not by forces, which still pushes dynamic bodies |
| **Layer** | A label used by cameras and physics to choose what is drawn and what collides |
| **Layer mask** | A set of layers, used to limit physics queries and rendering |
| **LTS** | Long-Term Support: a Unity release that gets fixes for two years |
| **MonoBehaviour** | The base class for script components |
| **NavMesh** | A baked representation of walkable areas used for pathfinding |
| **Object pooling** | Reusing deactivated objects instead of instantiating and destroying them |
| **Override (prefab)** | A change made to a prefab instance that differs from its asset |
| **Persistent data path** | `Application.persistentDataPath`, the per-user folder for save files |
| **Play mode** | Running the game inside the editor; most changes made during it are undone on stop |
| **Prefab** | A reusable GameObject template stored as an asset |
| **Prefab variant** | A prefab based on another, inheriting its properties and overriding some |
| **Profiler** | Unity's tool for measuring where time and memory go |
| **Quaternion** | The type Unity uses to store rotations |
| **Raycast** | A physics query asking what a ray hits |
| **Rigidbody** | A component that makes an object move under physics |
| **Scene** | An asset holding a hierarchy of GameObjects: a level, menu or other part of the game |
| **ScriptableObject** | A class whose instances are assets, used mainly for shared data and configuration |
| **Serialization** | Saving objects' fields to scenes, prefabs, assets or files, and loading them back |
| **SerializeField** | The attribute that makes a private field saved and editable in the Inspector |
| **Sorting layer** | The 2D mechanism that decides which sprites draw in front of others |
| **Sprite** | A 2D image used as a game object's graphic |
| **Tilemap** | A grid of tiles used to build 2D levels |
| **Time scale** | The speed of game time (`Time.timeScale`); 0 pauses |
| **Transform** | The component storing position, rotation, scale and parent; every GameObject has one |
| **Trigger** | A collider that detects overlaps without blocking movement |
| **UI Toolkit** | Unity's retained-mode UI system using UXML, USS and flexbox layout |
| **uGUI** | Unity's older GameObject-based UI system, still used for world-space UI |
| **URP** | Universal Render Pipeline, Unity's default render pipeline for all platforms |
| **USS / UXML** | UI Toolkit's style sheet and layout file formats |
| **Volume (post-processing)** | A component applying post-processing effects such as bloom and colour grading |
