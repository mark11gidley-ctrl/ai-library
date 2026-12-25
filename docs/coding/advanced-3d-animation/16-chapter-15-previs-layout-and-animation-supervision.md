# Chapter 15. Previs, layout and animation supervision


Senior animators spend more and more of their time on decisions before and around the animation: what the shot should be, how it is staged and cut, who animates it, how long it will take, and whether it is working. This chapter covers previsualisation and layout, then the craft of leading: casting shots, estimating, giving notes and running reviews.

## The visualisation family

| Stage | When | What it answers |
| --- | --- | --- |
| Pitchvis | Before a project is approved | Can this idea sell? A short, polished sequence to win funding |
| Previs | Pre-production | How is the sequence staged and cut? Rough 3D animation with real lenses and timing |
| Techvis | Before shooting or building | Can it be done? Exact camera positions, crane moves, set sizes and speeds taken from the previs |
| Stuntvis | Before action shoots | How does the stunt or fight play, and is it safe? Often built from capture of the stunt team |
| Postvis | After shooting live action | Rough effects and characters added to the footage so the editor can cut |
| Layout | Production, before animation | Final cameras, set dressing and character blocking positions for each shot |

Previs is animation for the edit, not for the audience. Characters may slide, cameras may pass through walls, and nobody polishes anything, because previs exists to find the best version of the sequence quickly and cheaply. The animator’s skills that matter most here are staging, timing for the cut, and knowing lenses (the first book’s chapter on cameras). Speed matters more than finish: a previs artist who delivers five versions of a sequence in a day is more useful than one who delivers one beautiful version.

## Layout

Layout turns approved story reels or previs into the starting file for every shot: the final camera, its lens and its moves; the set dressed as it will be rendered; and the characters placed in their starting positions, often with rough blocking for their path through the shot. Layout also owns **continuity**: screen direction across cuts, eye lines that match between shot and reverse shot, and props that stay where they were left.

For animators, the layout file is a contract. Changing the camera after layout ripples into lighting and effects, so if the camera needs to change for the performance to work, raise it with layout and the supervisor rather than moving it yourself. Many pipelines lock the layout camera and give animators a separate camera for working views.

## Virtual production and virtual cameras

A **virtual camera** is a tracked device (a tablet, a rig with handles, sometimes a phone) whose position drives the 3D camera, so a director or camera operator can film inside the 3D scene with real handheld motion. It is used in previs, in layout and on stages with LED walls where the 3D environment is rendered in real time behind live actors. For animators, virtual cameras change the order of work: the performance may be captured first and the camera found afterward by filming the captured scene, which means animation must work from many angles until the camera is chosen.

## The approval gates

Productions approve animation in stages so that expensive work is never done on an unapproved idea. Names vary, but the gates look like this:

1. **Reference and thumbnails**: the plan for the performance. The cheapest stage to change the idea.
2. **Blocking**: key poses with stepped timing. Approves the acting choices, staging and timing.
3. **Blocking plus** (or splined blocking): breakdowns added, still stepped or roughly splined. Approves the rhythm.
4. **Spline / first pass**: full motion. Approves the mechanics.
5. **Polish / final**: overlap, arcs, contacts, faces, fingers. Approved for lighting.

The lead’s job is to make sure that big notes are given at the early gates. A note at polish that changes the acting choice throws away most of the shot’s cost.

## Casting shots

Supervisors cast shots to animators as a director casts actors. The considerations:

- **Strengths**: one animator is superb at subtle facial acting, another at action and creatures.
- **Continuity of character**: one animator handling a character across a sequence keeps the performance consistent.
- **Growth**: give developing animators one shot slightly beyond their comfort zone, with support, rather than only shots they can already do.
- **Load**: spread the hardest shots so no one person holds the schedule’s critical path.

## Estimating

Animation is scheduled in finished seconds per animator per week. The rate depends enormously on the medium, the style and the shot’s difficulty, so every studio sets its own from past projects; treat any number you hear as specific to the place that quoted it. The structure of an estimate, though, is the same everywhere: shots with lengths and a difficulty grade, a rate per grade, and contingency for notes and changes.

```python
# estimate.py
FPS = 24
# shot, frames, difficulty (1 = simple, 2 = acting, 3 = complex multi-character or creature)
shots = [("sq010_sh0010", 96, 1), ("sq010_sh0020", 168, 2), ("sq010_sh0030", 72, 3),
         ("sq020_sh0010", 240, 2), ("sq020_sh0020", 120, 3), ("sq020_sh0030", 48, 1)]
RATE = {1: 6.0, 2: 3.5, 3: 2.0}     # finished seconds per animator-week (set per project)
CONTINGENCY = 0.2                    # notes, retakes and changes

total_s = sum(f for _, f, _ in shots) / FPS
weeks = sum(f / FPS / RATE[d] for _, f, d in shots) * (1 + CONTINGENCY)
print(f"{len(shots)} shots, {total_s:.1f} s of animation")
print(f"estimate: {weeks:.1f} animator-weeks including {CONTINGENCY:.0%} contingency")
for team in (2, 3, 4):
    print(f"  {team} animators: about {weeks / team:.1f} weeks")
```

Output (run):

```text
6 shots, 31.0 s of animation
estimate: 11.8 animator-weeks including 20% contingency
  2 animators: about 5.9 weeks
  3 animators: about 3.9 weeks
  4 animators: about 3.0 weeks
```

The rates in the listing are placeholders to show the method, not industry figures. Two cautions apply to any estimate. Adding animators does not divide time perfectly: each extra person adds reviews, handovers and consistency work, so four animators rarely finish in exactly a quarter of the time. And the last 10 percent of a show (final notes, fixes after lighting, retakes after an edit change) consistently takes longer than planned, which is what contingency is for.

## Giving notes

A lead’s notes decide whether a team improves or burns out. Notes that work:

1. **Story first.** Start with whether the shot does its job in the sequence. Mechanics come after.
2. **What and why, not how.** “The hesitation before she answers is getting lost; it’s the most important beat” lets the animator solve it. “Add 6 frames at 40” teaches nothing and may not be the best fix.
3. **Prioritise.** Mark the one or two notes that must be addressed for the next review. A list of twenty equal notes paralyses.
4. **Be specific.** Frame numbers, which control, which body part. Draw over the frame when you can.
5. **Say what works.** Animators need to know what to protect while they change the rest.
6. **Match the gate.** Do not give polish notes on blocking. They waste the animator’s time and hide the notes that matter now.

When notes come from a director, translate them before passing them on. A director’s “it feels weird” is a symptom; the lead’s job is to diagnose it (“the weight shift arrives before the push, so the push has no effort”) and give the animator something actionable.

## Running dailies

- Start on time, keep a running order, and give each shot a time budget.
- Play each shot at full speed with sound twice before anyone speaks.
- One person gives the notes; others add only what is new.
- Record notes against the shot and version immediately (Chapter 14).
- Protect the room: critique the work, not the person. Developing animators learn more from good dailies than from anything else in a studio.

## Exercises

1. **Your own rates.** Time yourself on three short shots of different difficulty, from reference to polish. Work out your own seconds per week per difficulty grade and run the estimate above with your numbers.
2. **Rewrite the notes.** Rewrite these notes so they follow the rules above: “Make it better”; “Move the hand up 10 cm on frame 52”; “It looks robotic”; “I don’t like the ending”.
3. **Previs sprint.** In two hours, previs a 20-second chase through a room with three camera setups. Then do a second version with a different cut. Which version tells the story better, and why?
