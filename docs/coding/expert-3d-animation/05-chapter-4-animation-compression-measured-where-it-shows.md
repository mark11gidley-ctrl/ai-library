# Chapter 4. Animation compression, measured where it shows


Animation data is one of the largest parts of a game. A 70-bone character sampled at 30 frames per second, storing a rotation, a translation and a scale for every bone, needs about 2,100 transforms a second of animation, and a game may have thousands of clips for dozens of characters. Engines compress it, and the compression decides what animators see: a slow, invisible drift of a hand off a weapon grip, a foot that slides on a planted step, fingers that tremble. The second book named the three standard tools in a paragraph. This chapter measures them, and shows why the error has to be measured at the ends of the chain, in object space, not bone by bone.

## Where the bytes go

Uncompressed, a rotation is four 32-bit floats (16 bytes), a translation three (12 bytes) and a scale three (12 bytes). Compression attacks four things:

1. **Channels that never change.** Scale is constant on almost every bone, and translation is constant on every bone that only rotates. Storing one value instead of a track removes most of the data before anything clever happens.
2. **Range.** A track that only moves a little can be stored relative to its own minimum and range (**range reduction**), so every bit of precision is spent where the values actually are.
3. **Precision per value**: quantisation.
4. **Number of samples**: key reduction, or curve fitting.

## Quantising rotations: smallest three

A unit quaternion has four components, but they satisfy w² + x² + y² + z² = 1, so one of them can be recomputed from the other three. The **smallest-three** encoding stores the index of the largest component in two bits and drops it, flips signs so the dropped component is positive (q and −q are the same rotation), and quantises the remaining three. Because the dropped one is the largest, the others always lie between −1/√2 and +1/√2, so the quantisation range is small and fixed.

The listing animates a seven-bone arm chain (clavicle, upper arm, forearm, hand and three finger segments, 0.92 m in total) for two seconds, compresses every key at several bit depths and measures the error at the fingertip.

```python
# c04_compress.py (quantisation part)
def smallest_three(q, bits):
    q = q * np.where(q[np.arange(len(q)), np.abs(q).argmax(1)] < 0, -1, 1)[:, None]
    big = np.abs(q).argmax(1)
    lim, levels = 1/np.sqrt(2), 2**bits - 1
    out = np.empty_like(q)
    for i, (qi, k) in enumerate(zip(q, big)):
        rest = np.delete(qi, k)
        rest = np.round((rest + lim) / (2*lim) * levels) / levels * 2*lim - lim
        full = np.insert(rest, k, np.sqrt(max(0.0, 1 - (rest**2).sum())))
        out[i] = full
    return out
```

Output (run, first part):

```text
smallest-three   bytes/key   fingertip error (max)
  16 bits/comp     6.25         0.04 mm
  12 bits/comp     4.75         0.74 mm
  10 bits/comp     4.00         2.83 mm
   8 bits/comp     3.25        12.21 mm
   6 bits/comp     2.50        47.43 mm
```

Every two bits removed from each component multiplies the error by about four, as you would expect from halving the step size twice. Twelve bits per component (4.75 bytes a key, against 16 uncompressed) keeps the fingertip within a millimetre; eight bits puts it more than a centimetre off, which is visible on a hand resting on a table. Errors are largest at the fingertip because every bone’s small rotation error is carried to the end of the chain by the bones after it.

## Key reduction: judge the error where it shows

The obvious way to reduce keys is bone by bone: for each track, delete every key that can be recovered by interpolating its neighbours within some angle tolerance. The problem is that an angle means different things on different bones. Half a degree at the clavicle can move the fingertip 8 mm, because the fingertip can be up to 0.92 m from the clavicle joint; half a degree on the last finger segment moves it a fraction of a millimetre.

The listing compares that per-bone rule with one that judges every deletion by what it does to the fingertip in object space, processing bones from the root outward so later decisions see the errors earlier ones left.

```python
# c04_compress.py (key reduction part, abridged: quaternion helpers and FK omitted)
def reduce_track(track, ok):
    """Greedy: try deleting each interior key; keep the deletion if ok() still holds."""
    keep = list(range(len(track)))
    for f in range(1, len(track) - 1):
        trial = [k for k in keep if k != f]
        if ok(rebuild(track, trial)): keep = trial
    return keep

for tol_mm in (1.0, 5.0):       # judged at the fingertip, in object space, root first
    Qc = Q.copy(); kept = 0
    for b in range(NB):
        def ok(tr, b=b):
            trial = Qc.copy(); trial[:, b] = tr
            return err_mm(trial) < tol_mm
        k = reduce_track(Q[:, b], ok)
        Qc[:, b] = rebuild(Q[:, b], k); kept += len(k)
```

Output (run, second part):

```text
key reduction rule                       keys kept   fingertip error (max)
  per bone, 0.5 deg local tolerance          305         8.75 mm
  per bone, 2.0 deg local tolerance          177        33.97 mm
  object space, 1.0 mm at the fingertip      305         0.98 mm
  object space, 5.0 mm at the fingertip      153         4.97 mm
  (uncompressed: 427 keys)
```

With the per-bone 0.5 degree rule, the clip keeps 305 of its 427 keys and the fingertip ends up nearly 9 mm off. The object-space rule keeps exactly the same number of keys and holds the fingertip under 1 mm: same size, nine times more accurate, because it spends keys on the bones near the root, where small errors grow large, and removes them from the fingers, where they do not matter. At a looser setting the gap is even wider: the per-bone 2 degree rule keeps 177 keys for a 34 mm error, while the 5 mm object-space rule keeps fewer keys (153) for a seventh of the error.

This is the central idea behind modern compression libraries. Nicholas Frechette’s open-source **Animation Compression Library** (ACL), which Unreal Engine has used as its default animation codec since version 5.3 after years as a plugin, measures error on **virtual vertices**: as Frechette described in a 2016 article on measuring accuracy, two points placed at a fixed distance from each bone, at right angles to each other, transformed through the full object-space hierarchy, standing in for the skin the bone moves. A clip is compressed as far as possible while no virtual vertex moves more than the error threshold. ACL also chooses a bit rate per track automatically (a search he described in a 2017 article on advanced quantisation), so a slowly drifting clavicle can use few bits and a fast wrist many.

## Practical rules for animators and technical animators

- **Set error thresholds in distance, not degrees,** and set them per skeleton or per clip type. Hands holding props, feet on the ground and faces need tighter thresholds than a body flailing in a ragdoll.
- **Mark contacts as special.** Feet, hands on weapons and anything that touches something else should be checked at the contact point. Some engines let you raise the precision of named bones.
- **Watch long chains.** Tails, tentacles and long spines amplify root error the same way arms do.
- **Keep bind poses and scale sane.** Huge or tiny scales and translations push values outside the range the codec expects. A character modelled 100 times too large compresses badly.
- **Don’t compress twice.** Reducing keys in the DCC (Blender, Maya) and then compressing in the engine stacks two sets of errors. Export dense, baked keys and let the engine’s codec, which knows its own error metric, do the work.
- **Check on the character, in context.** Play compressed clips on the final mesh with props attached, slowly and at full speed, and look at contacts. Engines show the compressed result next to the source and report the measured error.

## Curves instead of keys

Some codecs fit curves (splines or polynomials) to each track or remove samples; others keep every sample and rely on quantisation and range reduction, because simply laid-out samples make decompression fast and predictable: the runtime knows exactly where the two samples it needs live. ACL keeps every sample; Frechette’s 2019 series “Pitfalls of linear sample reduction” argues that this gives little metadata, consistently fast decompression and fewer cache misses than sample-removal codecs. Fitted curves compress more for smooth motion but cost more to decode and can ring around sharp changes such as contacts. Which wins depends on whether memory or CPU time is the tighter budget on the platform.

## Root motion and precision

Root motion tracks deserve their own care: an error of a millimetre a frame in a root translation becomes a character who drifts tens of centimetres over a long clip. Store root motion at high precision, or as a separate, lightly compressed curve, and check that a long walk ends where the uncompressed one does.

## Exercises

1. **Mixed precision.** Change the quantisation so the clavicle and upper arm use 14 bits and the finger segments 8. What is the fingertip error, and how many bytes per frame does it save against 12 bits everywhere?
2. **Leaf first.** Run the object-space key reduction from the fingertip inward instead of from the root outward. Does it keep more or fewer keys for the same tolerance, and why?
3. **Contact check.** Write a function that takes a compressed and an uncompressed clip and a list of frames on which the hand holds a cup, and reports the largest hand displacement on those frames only. Why is that a better acceptance test for a cup-drinking clip than the maximum over the whole clip?
