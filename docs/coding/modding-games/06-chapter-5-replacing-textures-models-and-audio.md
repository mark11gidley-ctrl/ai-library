# Chapter 5: Replacing Textures, Models and Audio


Asset replacement is where most modders start, because it needs art skills more than code. It is also where many mods look wrong: blurry textures, oversized models, sounds far louder than the base game. This chapter covers the technical rules that make replacement assets look and sound native.

## 5.1 The replacement workflow

1. **Find the original** and keep an untouched copy. Note its exact path, file name and case.
2. **Measure it:** resolution, format, compression, alpha channel, for a model its bone names and scale, for audio its sample rate and length.
3. **Make yours** in source formats (layered `.kra` or `.psd`, `.blend`) kept in your `art-src` folder.
4. **Export to match** the original’s technical properties unless you have a reason not to.
5. **Install as an override** using the game’s rule (loose file, later archive, resource pack).
6. **Compare in game** side by side, in several lighting conditions and distances.

## 5.2 Textures

A texture is an image the GPU wraps over a model or draws as a sprite. Several technical properties matter.

- **Resolution.** Many engines expect sizes that are powers of two (64, 128, 256, 512, 1024, 2048), because mipmaps and GPU compression work on them. A 100 by 60 texture may be rejected, stretched or blurred.
- **Mipmaps** are smaller pre-scaled copies used at a distance. If the original has them, yours needs them, or distant objects shimmer.
- **Compression.** DDS files store GPU formats: BC1 for colour without alpha, BC3 for colour with smooth alpha, BC5 for normal maps, BC7 for high quality colour with alpha. Match the original format unless the game’s guides say otherwise.
- **Colour space.** Colour (albedo) textures are sRGB. Normal, roughness and mask textures are linear data. Exporting a normal map as sRGB makes lighting look wrong.
- **Normal map conventions.** Engines disagree on the direction of the green channel (often called DirectX style versus OpenGL style). If your bumps look inverted, flip the green channel.
- **Texture sets.** A modern material uses several textures together, often with suffixes such as `_d` (diffuse), `_n` (normal), `_s` or `_m` (specular or mask). Replace the whole set consistently.
- **Sprites and atlases.** 2D games often pack many images into one sheet (an atlas) and read regions from it. Keep each sprite exactly in its original cell.

This checker reads PNG headers without any image library and flags sizes that are not powers of two. With no arguments it writes two test images and checks them:

```python
"""Check PNG textures without any image library: size, power-of-two, colour type.
Usage: python3 png_check.py file.png [more.png ...]"""
import struct
import sys
import zlib

COLOUR = {0: "grey", 2: "RGB", 3: "palette", 4: "grey+alpha", 6: "RGBA"}


def read_header(path):
    with open(path, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("not a PNG file")
        length, kind = struct.unpack(">I4s", f.read(8))
        if kind != b"IHDR":
            raise ValueError("PNG has no IHDR chunk first")
        w, h, depth, colour = struct.unpack(">IIBB", f.read(10))
    return w, h, depth, COLOUR.get(colour, "unknown")


def pow2(n):
    return n > 0 and n & (n - 1) == 0


def make_png(path, w, h):
    """Write a tiny solid RGBA PNG, used for the self-test below."""
    raw = b"".join(b"\x00" + b"\x88\x44\x22\xff" * w for _ in range(h))
    chunk = lambda k, d: (struct.pack(">I", len(d)) + k + d +
                          struct.pack(">I", zlib.crc32(k + d)))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    paths = sys.argv[1:]
    if not paths:  # self-test
        make_png("good_64.png", 64, 64)
        make_png("odd_100x60.png", 100, 60)
        paths = ["good_64.png", "odd_100x60.png", __file__]
    for p in paths:
        try:
            w, h, depth, colour = read_header(p)
        except (ValueError, OSError, struct.error) as e:
            print(f"{p}: ERROR {e}")
            continue
        flag = "ok" if pow2(w) and pow2(h) else "WARNING: not power-of-two"
        print(f"{p}: {w}x{h} {colour} {depth}-bit  {flag}")
```

```text
$ python3 png_check.py
good_64.png: 64x64 RGBA 8-bit  ok
odd_100x60.png: 100x60 RGBA 8-bit  WARNING: not power-of-two
png_check.py: ERROR not a PNG file
```

(The third line comes from passing the script itself, which shows the error path working.) The `n & (n - 1) == 0` test is a classic trick: a power of two has exactly one bit set, so subtracting one flips that bit and every bit below it, and the AND of the two is zero.

## 5.3 Models

A replacement model must fit everything the game expects of the original.

- **Scale and axes.** Engines differ in units (metres, centimetres, game units) and in which axis points up. Import the original into Blender first and build your model around it.
- **Skeleton.** Animated models are bound to a skeleton. A replacement must use the same bone names and hierarchy, or animations will twist it. Weight-paint to the original skeleton rather than making a new one.
- **Pivot and origin.** Weapons and props rotate around their origin. Put it where the original’s is, usually the grip point.
- **Level of detail (LOD).** Many games swap in simpler models at a distance. If the original has LOD meshes, supply them too or the object will pop.
- **Collision.** Physics usually uses a separate simple mesh. Keep the original collision unless your shape is very different.
- **Budget.** Match the original’s polygon count and material count roughly. A model ten times heavier hurts every player’s frame rate.

For game formats Blender cannot open natively, the community usually maintains import and export add-ons. *Blender for Game Developers* in this library covers modelling, UVs, rigging and baking in depth.

## 5.4 Audio

- **Format and sample rate.** Match the original: commonly OGG Vorbis at 44.1 or 48 kHz.
- **Mono or stereo.** Sounds placed in the 3D world are usually mono so the engine can position them. Music and interface sounds are usually stereo.
- **Loudness.** Match the perceived loudness of the sound you replace. Loudness meters measure LUFS (loudness units relative to full scale); bring your sound within a decibel or two of the original. Nothing makes a mod feel amateur faster than a sound twice as loud as everything around it.
- **Loops.** Ambient and music loops must start and end at zero crossings, or they click at the seam.
- **Middleware.** Many games use FMOD or Wwise, which pack sounds into banks with their own event logic. Replacing those sounds needs the game’s middleware project or community tools.

## 5.5 Interface and fonts

UI art follows the same rules as textures, with two extra cautions. Interfaces are often scaled, so test at several resolutions and UI scale settings. And fonts are software with their own licences: use only fonts whose licence allows embedding and redistribution, such as fonts under the SIL Open Font License.

## 5.6 Resource packs: replacement done right

Some games make asset replacement an official feature. Minecraft Java Edition’s resource packs are the classic example: a folder or ZIP with a `pack.mcmeta` file and an `assets` tree that mirrors the game’s own. The game layers packs in an order the player chooses. Since Java Edition 1.21.9, `pack.mcmeta` declares a range of supported formats instead of a single number:

```json
{
  "pack": {
    "description": "Warm stone textures",
    "min_format": 84,
    "max_format": 84
  }
}
```

Format 84 is the resource pack format for Java Edition 26.1. Format numbers change with most releases, so look up the number for your version on the Minecraft Wiki’s pack format page, and widen `max_format` only after testing on newer versions. A replacement stone texture then lives at `assets/minecraft/textures/block/stone.png`, the same path as the original.

## Exercises

1. Run `png_check.py` over a folder of game icons or your own images. Which would a power-of-two engine reject?
2. A modder’s new sword model appears tiny and lies flat on the ground when held. Name the two most likely causes and how to fix each.
3. Write the full file path for a resource pack that replaces Minecraft’s diamond sword item texture, given that item textures live under `textures/item/`.
