# Appendix B. Translating between Blender, Maya and other programs


The concepts in this book are the same in every major 3D package; the names differ. Use this table when you move between programs or read tutorials written for another one.

| Concept | Blender | Maya | 3ds Max | Houdini | Cinema 4D |
| --- | --- | --- | --- | --- | --- |
| Skeleton object | Armature | Joints (skeleton) | Bones, Biped or CAT | Bones (KineFX skeleton) | Joints |
| Pose the skeleton | Pose Mode | Select controls in the viewport | Animation mode | KineFX rig pose and Character Blend tools | Animation mode |
| Skinning | Armature modifier with vertex groups | Bind Skin (skinCluster) | Skin modifier | Capture and Deform (KineFX joint capture) | Skin object with weight tag |
| Weight editing | Weight Paint mode | Paint Skin Weights | Skin weight tools | Capture Layer Paint | Weight tool |
| Blend shapes | Shape keys | Blend shapes | Morpher modifier | Blend shapes | Pose Morph tag |
| Expression-driven values | Drivers | Set Driven Keys and expressions | Wire parameters and controllers | Channel references and expressions | XPresso and constraints |
| Curve editor | Graph Editor | Graph Editor | Curve Editor | Animation Editor | F-Curve Manager |
| Key overview | Dope Sheet | Dope Sheet and Time Slider | Dope Sheet | Dope Sheet | Dope Sheet |
| Non-linear clips and layers | NLA Editor | Time Editor, animation layers | Motion Mixer, layers | Motion clips (KineFX) | Motion system |
| Viewport preview render | Viewport Render Animation | Playblast | Make Preview | Flipbook | Make Preview |
| Auto-rigger | Rigify | HumanIK, Advanced Skeleton | Biped, CAT | APEX and KineFX autorig tools | Character object |

Houdini’s rigging tools (KineFX and APEX) have changed quickly between releases; check the current documentation for exact node names.

## Habits that transfer everywhere

- Block in stepped (constant) interpolation, then spline.
- Keep controls zeroed in the rest pose so they reset cleanly.
- Name sides consistently (`.L`/`.R` in Blender; usually `L_`/`R_` or `_L`/`_R` in Maya).
- Snap keys to whole frames before export.
- Use the curve editor’s tangent types: Blender’s Vector, Free, Aligned and Auto Clamped correspond roughly to Maya’s Linear, broken tangents, unified tangents and Auto or Clamped tangents.

## Default viewport keys for animators in Blender

| Task | Key |
| --- | --- |
| Insert key on selected | I |
| Play and stop | Space |
| Next and previous keyframe | Up and Down arrows |
| Jump to start or end | Shift Left, Shift Right |
| Reset location, rotation, scale | Alt G, Alt R, Alt S |
| Copy and paste pose (Pose Mode) | Ctrl C, Ctrl V; paste flipped Shift Ctrl V |
| Interpolation menu (Graph Editor, Dope Sheet) | T |
| Handle type menu (Graph Editor) | V |
| Extrapolation menu | Shift E |
| Frame all curves | Home |
