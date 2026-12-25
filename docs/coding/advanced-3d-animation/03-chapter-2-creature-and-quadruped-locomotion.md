# Chapter 2. Creature and quadruped locomotion


A biped walk has one rhythm: left, right. A horse has four feet that can strike in at least five useful patterns, a spine that flexes, and a head that nods in time with the front legs. Get the pattern wrong and audiences who have never studied horses still know something is off. This chapter gives you the patterns as data, a way to scale timing to any size of animal, and the body mechanics that sit on top.

## Footfall patterns

Biomechanists describe a gait with two numbers per foot: the **phase**, when in the cycle the foot strikes the ground, as a fraction from 0 to 1; and the **duty factor**, the fraction of the cycle the foot stays on the ground. Milton Hildebrand’s studies of gaits in the 1960s and 1970s established this way of describing them, and it maps directly onto animation: the phase is where you put the contact key in the cycle, and the duty factor is how long the foot stays planted.

| Gait | Footfall order (LH = left hind, LF = left fore) | Duty factor | Beats | Flight |
| --- | --- | --- | --- | --- |
| Walk | LH, LF, RH, RF, a quarter cycle apart (lateral sequence) | Above 0.5 | 4 | Never |
| Trot | Diagonal pairs together: LH with RF, then RH with LF | About 0.5 or less | 2 | Brief, twice per cycle at speed |
| Pace | Same-side pairs together: LH with LF, then RH with RF | About 0.5 or less | 2 | Brief, twice per cycle |
| Canter | One hind, then the other hind with the opposite fore together, then the last fore | Below 0.5 | 3 | Once per cycle |
| Transverse gallop (horses) | LH, RH, LF, RF: the fronts land in the same left-right order as the hinds | Low | 4 | Once, after the fronts push off |
| Rotary gallop (dogs, cats, cheetahs) | LH, RH, RF, LF: the order goes round the body | Low | 4 | Twice: gathered and extended |

The listing turns each gait into a footfall diagram, the same chart that animators sketch on paper before blocking a cycle. Each row is a foot, each column a slice of the cycle, and `#` means the foot is on the ground.

```python
# gaits.py (part 1): footfall diagrams from phase and duty factor
GAITS = {
    "walk (lateral sequence)": ({"LH": 0.00, "LF": 0.25, "RH": 0.50, "RF": 0.75}, 0.65),
    "trot":                    ({"LH": 0.00, "RF": 0.00, "RH": 0.50, "LF": 0.50}, 0.45),
    "pace":                    ({"LH": 0.00, "LF": 0.00, "RH": 0.50, "RF": 0.50}, 0.45),
    "transverse gallop":       ({"LH": 0.00, "RH": 0.10, "LF": 0.45, "RF": 0.55}, 0.30),
    "rotary gallop":           ({"LH": 0.00, "RH": 0.10, "RF": 0.45, "LF": 0.55}, 0.25),
}

def diagram(phases, duty, cols=24):
    rows = []
    for foot in ("LF", "RF", "LH", "RH"):
        line = ""
        for c in range(cols):
            on = ((c / cols - phases[foot]) % 1.0) < duty
            line += "#" if on else "."
        rows.append(f"  {foot} {line}")
    flight = [c for c in range(cols)
              if not any(((c/cols - phases[f]) % 1.0) < duty for f in phases)]
    return "\n".join(rows), flight
```

Output (run, three of the five gaits):

```text
walk (lateral sequence), duty factor 0.65
  LF ......################..
  RF ##########........######
  LH ################........
  RH ####........############
  airborne columns: none

trot, duty factor 0.45
  LF ............###########.
  RF ###########.............
  LH ###########.............
  RH ............###########.
  airborne columns: [11, 23]

rotary gallop, duty factor 0.25
  LF ..............######....
  RF ...........######.......
  LH ######..................
  RH ...######...............
  airborne columns: [9, 10, 20, 21, 22, 23]
```

Read the walk diagram column by column and you see the rule animators memorise: in a walk the animal is always supported by two or three feet, and a hind foot lands just before the fore foot on the same side, which is why a horse’s hind hoof often lands in or near the print of the front hoof. The trot shows the two moments of flight at columns 11 and 23. The rotary gallop shows two flights: one with the legs gathered under the body (columns 9 and 10), one stretched out (columns 20 to 23).

Use the diagram as your blocking plan. With a 24-frame cycle, each column is a frame. Key every foot’s contact on its first `#`, its passing position halfway through its `.` run, and its lift on its last `#`.

## Timing any animal: the Froude number

How long should a cat’s walk cycle be compared with a horse’s? Big animals move their legs more slowly, but by how much? R. McNeill Alexander showed in the 1970s that animals of very different sizes move in similar ways when they travel at the same **Froude number**, Fr = v² / (g · h), where v is speed, g is gravity and h is hip height. Most animals, people included, change from walking to running or trotting near Fr = 0.5, and Alexander’s fit for stride length is roughly stride / h = 2.3 · Fr^0.3.

That is enough to set the cycle length for any creature from one measurement, its hip height.

```python
# gaits.py (part 2): cycle length from hip height
g = 9.81
for animal, h in [("mouse", 0.03), ("cat", 0.25), ("dog", 0.55), ("horse", 1.4), ("elephant", 1.6)]:
    for gait, fr in [("walk", 0.25), ("trot", 1.0)]:
        v = math.sqrt(fr * g * h)
        stride = 2.3 * fr**0.3 * h
        cycle = stride / v
        print(animal, gait, round(v, 2), round(stride, 2), round(cycle, 2), round(cycle * 24, 1))
```

Output (run):

```text
animal     hip h(m)  gait   Fr    speed(m/s)  stride(m)  cycle(s)  frames@24
mouse         0.03  walk  0.25       0.27       0.05      0.17       4.0
cat           0.25  walk  0.25       0.78       0.38      0.48      11.6
dog           0.55  walk  0.25       1.16       0.83      0.72      17.2
dog           0.55  trot  1.00       2.32       1.26      0.54      13.1
horse         1.40  walk  0.25       1.85       2.12      1.15      27.5
horse         1.40  trot  1.00       3.71       3.22      0.87      20.9
elephant      1.60  walk  0.25       1.98       2.43      1.23      29.4
```

The horse’s walk comes out at about 1.15 seconds per cycle, which matches what you will count on reference footage, and the dog’s at 17 frames. Treat the numbers as a starting point, not a law. Elephants never trot or leave the ground; at speed they keep a walking footfall and simply move faster, so the elephant’s trot row from the full run is left out above. Small animals often move in short bursts with pauses rather than steady cycles. And a stylised creature should move at the size the audience believes, not its real size: a giant shot to feel huge gets the timing of something huge.

## Legs with three segments

Most four-legged animals stand on their toes. A dog or cat is **digitigrade** (on its toes, heel high in the air), a horse or deer is **unguligrade** (on the tip of one or two toes, the hoof), and bears and people are **plantigrade** (flat-footed). The “backwards knee” on a dog’s hind leg is its ankle. That matters for rigging, because a digitigrade leg has three long segments above the toes, and a standard two-bone IK chain cannot decide how to bend three.

Common solutions:

- **Spring IK** (Maya’s ikSpringSolver) keeps the three segments in proportion as the leg compresses.
- **Two-bone IK plus a driven ankle**: IK drives the thigh and shin, and the metatarsal (the long foot bone) follows a control or a driver from the shin angle. Rigify’s paw limb types build this kind of chain in Blender.
- **A reverse foot** with pivots at the toe tips, the ball and the heel, as in the first book, but with an extra roll stage for the pad and the toe tips.

Give animators a **leg compression** attribute on the foot control that folds all three segments together, because that is the motion they key constantly.

## The body on top of the legs

The legs make the pattern; the body sells the weight.

1. **Shoulders and hips go up and down out of step.** In a walk each girdle rises as its leg passes under it and drops at contact, so shoulders and pelvis alternate and the spine twists a little between them.
2. **The head nods with the front legs.** A walking horse dips its head as a front hoof lands and lifts it as the hoof leaves. The nod is a counterweight, and a lame horse nods harder on the sound leg, which is how vets spot lameness. An animated horse without the nod looks like a toy.
3. **The spine flexes at speed.** In a rotary gallop the back curls up during the gathered flight and stretches out during the extended flight. A cheetah gets much of its stride from this. In a trot the back stays fairly stiff.
4. **The tail and ears overlap.** They follow the hips and head with delay, which Chapter 7 automates with springs.
5. **Weight shifts to three legs.** When one foot lifts, the body moves slightly toward the triangle of support under the other three. A walking dog’s chest sways toward the planted front foot.

## More legs, fewer legs, no legs

**Six legs.** Insects usually walk with an **alternating tripod**: front and back legs on one side move together with the middle leg on the other side (L1, R2, L3, then R1, L2, R3). The body stays balanced on a triangle at every moment. **Eight legs.** Spiders typically use alternating groups of four in a similar way, with each leg slightly out of step with its neighbour, which gives a rippling, wave-like look. In both cases, animate by phase: set each leg’s cycle with an offset, then break the pattern for turns, stops and hesitations, which is where a creature’s personality shows.

**Wings.** The downstroke is the power stroke: the wing pushes air down and back, the body lifts slightly, and the feathers stay closed. On the upstroke the wing folds or twists to slip through the air, and the primary feathers spread and trail. Large birds flap slowly and glide often; small birds flap fast with short gaps. Body bob is opposite to the wing: down as the wings rise, up on the downstroke.

**No legs.** A snake in lateral undulation sends a wave backwards along its body while the head moves forward along the path. Each point on the body follows the head’s path with a delay, which is why a curve-following rig works well: the spine bones slide along a curve that the head draws. Chapter 4 builds a spline spine you can use for this.

## Reference and study

Eadweard Muybridge’s photographic sequences, *Animals in Motion* (1899), are still the classic gait reference and are in the public domain. The animal sections of Richard Williams’s *The Animator’s Survival Kit* cover the drawn version. For live reference, slow-motion footage of the actual breed matters: a greyhound, a bulldog and a horse gallop very differently.

## Exercises

1. **Canter diagram.** Add a canter to `GAITS` with phases RH 0.0, LH 0.3, RF 0.3, LF 0.6 and a duty factor of 0.35, and print its diagram. How many beats do you see, and where is the flight?
2. **Pony and giant.** A pony has a hip height of 0.9 m and a giant robot dog of 4 m. Using Fr = 0.25, how many frames at 24 fps should each walk cycle take?
3. **Tripod.** Write the phases for an insect’s alternating tripod walk (six feet, duty factor 0.55) and print its diagram.
