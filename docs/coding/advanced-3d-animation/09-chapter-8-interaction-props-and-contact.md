# Chapter 8. Interaction, props and contact


Characters become believable when they touch the world: a cup passed between hands, a palm pressed on a table, a punch that lands, a hug that both people feel. Interaction is also where rigs and animation most often break, with props that pop, hands that slide and impacts that look like near misses. This chapter covers the constraint setups and the timing rules that make contact convincing.

## Props and dynamic parenting

A prop needs to belong to different things at different times: the table, then the right hand, then both hands, then the left hand, then the table again. The standard setup is the one from Chapter 4’s space switching, applied to the prop: one Child Of (or parent) constraint per possible owner, with keyed influences and a compensation at each switch.

In Blender, the compensation for a Child Of constraint lives in its **inverse matrix** (the Set Inverse button). If W is the prop’s world matrix just before the switch, T is the new owner’s world matrix on the switch frame and B is the prop’s own local (basis) matrix, the inverse that keeps the prop still is T⁻¹ · W · B⁻¹.

```python
# handoff.py: a cup passed from hand A to hand B at frame 24
ca = prop.constraints.new("CHILD_OF"); ca.name = "in_A"; ca.target = hand_a
cb = prop.constraints.new("CHILD_OF"); cb.name = "in_B"; cb.target = hand_b
prop.location = (0.08, 0, 0)           # the cup sits 8 cm from hand A's pivot
SWITCH = 24
ca.inverse_matrix = Matrix.Identity(4)
for c, before, after in ((ca, 1.0, 0.0), (cb, 0.0, 1.0)):
    c.influence = before; c.keyframe_insert("influence", frame=1)
    c.keyframe_insert("influence", frame=SWITCH - 1)
    c.influence = after; c.keyframe_insert("influence", frame=SWITCH)
# (influence keys set to CONSTANT interpolation)

cb.inverse_matrix = Matrix.Identity(4)
print(f"no inverse on B: cup jumps {(pos(SWITCH) - pos(SWITCH - 1)).length*100:.1f} cm")

# Set Inverse for B at the switch frame: inverse = T^-1 @ W @ B^-1
scene.frame_set(SWITCH - 1); W = prop.matrix_world.copy()
scene.frame_set(SWITCH); T = hand_b.matrix_world.copy()
cb.inverse_matrix = T.inverted() @ W @ prop.matrix_basis.inverted()
print(f"with inverse set at frame {SWITCH}: cup moves {(pos(SWITCH) - pos(SWITCH - 1)).length*100:.2f} cm")

# After the hand-off the cup must ride rigidly with hand B.
d = []
for f in range(SWITCH, 49, 6):
    scene.frame_set(f)
    local = hand_b.matrix_world.inverted() @ prop.matrix_world.translation
    d.append(tuple(round(v, 4) for v in local))
print("cup in hand B's space, frames 24-48:", sorted(set(d)))
```

Output (run):

```text
no inverse on B: cup jumps 5.3 cm at the hand-off
with inverse set at frame 24: cup moves 0.00 cm
cup in hand B's space, frames 24-48: [(0.0267, 0.0, -0.0011)]
```

The hands were animated to meet at frame 24, so even the uncompensated switch only jumps 5.3 cm, but 5 cm is a visible pop on a cup. With the inverse set, the cup does not move at the switch, and the last line proves it then rides rigidly with hand B: its position in the hand’s space is identical on every sampled frame from 24 to 48, even though hand B moves and rotates.

One limitation of the single inverse matrix: a Child Of constraint has one inverse, so a prop that returns to the same hand later needs either a second constraint for that hand or a keyed local offset instead. Many rigs avoid inverse matrices altogether by keying the prop’s local transform at each switch, which is what Chapter 4’s tool does and what Chapter 11 turns into an operator. Maya animators get the same result from parent constraints with keyed weights and the “maintain offset” option, or from dedicated dynamic-parent tools.

## Hands and feet that do not slide

A planted hand on a table or a foot on the ground should stay exactly still until it lifts. Sliding contacts are the most common technical note in reviews, and the usual cause is an IK control in a space that moves (the hips, the chest) when it should be in world space during the contact. The routine:

1. Switch the hand or foot to world space (or table space) for the duration of the contact, with compensation.
2. Key the contact frame and the lift frame; hold every channel flat between them.
3. Let the body move freely; the IK chain absorbs it. If the chain straightens fully (the arm cannot reach), the hand will pull away. Either move the body or allow a small soft-IK stretch so the limb does not snap.
4. Measure: Chapter 9’s foot-slide check works for hands too.

Weight goes through contacts. A hand pressing on a table pushes the shoulder up and takes weight off the legs; when it lifts, the body settles. Without those reactions a contact looks like the hand is merely resting on the surface, or glued to it.

## Two characters touching

Handshakes, hugs, a hand on a shoulder, carrying someone: every contact between two characters needs a **leader** (whose motion drives the contact) and a **follower** (who reacts). Animate the leader first, constrain the contact point on the follower to the leader during the contact, then animate the follower’s body reacting: the shoulder that gives under the hand, the weight shift when the hug lands, the small delay as the receiver registers the touch. For a lift or a carry, animate the carried character’s centre of mass first and let the carrier’s legs and back show the load, as the first book’s chapter on lifting describes for objects.

## Fights

Fight choreography is a conversation in which each move has to read at full speed. Rules that hold across film and games:

- **One action at a time.** Audiences follow one idea per beat. Overlapping attacks read as noise.
- **Anticipation sells the hit, the reaction sells the damage.** A big wind-up tells the audience a strike is coming. The impact frame shows contact. The reaction, travelling from the point of impact through the body (head snaps, then shoulders, then hips, then a stagger step), sells the force.
- **Impact frames are short.** Contact is usually one to three frames. Hold the extreme of the reaction, not the contact.
- **Cheat for camera.** Punches that miss by 30 cm in the room land in the lens if the camera sits on the line of the punch. Stage the fight for the shot, as Chapter 3 said of acting.
- **Hit stop (hit pause) in games.** Many action games freeze the attacker and target for a few frames on a hit (a short pause, often in the range of a few frames to a tenth of a second or so) and add camera shake. It gives the player’s eye time to register the contact and makes hits feel heavy. Tune it per attack: light hits get the shortest pause.
- **Reaction timing in games.** The defender’s hit reaction must start on the frame of contact. A reaction that starts late reads as lag, not as a dramatic delay.

## Crowds and repeats

When many characters share animation, sameness shows quickly. Offset cycle start frames, vary playback speed by a few percent, mirror some clips, and mix a few versions of each action. Crowd tools in Houdini, Maya plug-ins and game engines automate this, but the art direction is the same: no two neighbours should move in step unless they are meant to march.

## Exercises

1. **Back to the table.** Extend `handoff.py` so hand B puts the cup down on a table (a static empty) at frame 48. Add the constraint, compute the inverse at the switch and confirm the cup does not move after frame 48.
2. **Return trip.** The cup goes back to hand A at frame 60. Explain why the existing `in_A` constraint’s inverse no longer works, and give two ways to fix it.
3. **A punch.** Plan a 36-frame punch and reaction at 24 fps: list the frames for wind-up, strike, contact, the reaction’s travel through the body and the recovery, with the hold you would use on each.
