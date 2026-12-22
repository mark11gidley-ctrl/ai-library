# Appendix C: References


Every page below was opened and read on 20 or 21 December 2026 while this book was written; the facts cited from it are as they stood then. Package versions were read from the npm registry on 21 December 2026, and three.js behaviour was checked against the r188 source code itself.

## Specifications and platform documentation

- Khronos Group. [glTF 2.0 Specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), version 2.0.1. Units, axes, GLB container. Chapter 6.
- MDN Web Docs. [Pointer Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_Lock_API). Engagement gestures, `movementX`/`movementY`, `unadjustedMovement`, the promise-based form. Chapter 8.
- MDN Web Docs. [Gamepad API](https://developer.mozilla.org/en-US/docs/Web/API/Gamepad_API). `getGamepads`, connection events. Chapter 8.
- Chrome for Developers. [Autoplay policy in Chrome](https://developer.chrome.com/blog/autoplay). Suspended `AudioContext` until a user gesture, since Chrome 71. Chapter 11.

## Libraries and tools

- three.js. [Migration Guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide). Release-by-release breaking changes, including `Clock` to `Timer` (r183), `PostProcessing` to `RenderPipeline` (r183), `RGBELoader` to `HDRLoader` (r180) and `PCFSoftShadowMap` (deprecated r182, removed r186). Preface and Chapters 5, 7, 10.
- three.js r188 source, npm package `three@0.188.0`. Checked for `Timer`, shadow map types, the `SunLight` and `CSM` addons, the `EffectComposer` render target type, `compileAsync`, every addon file path used in this book, and deprecation notices.
- Dimforge. [Rapier: Getting started (JavaScript)](https://rapier.rs/docs/user_guides/javascript/getting_started_js). The two npm packages and initialisation. Chapter 9.
- Dimforge. [Rapier: Character controller (JavaScript)](https://rapier.rs/docs/user_guides/javascript/character_controller). Offset, slopes, autostep, snap-to-ground, impulses. Chapter 9.
- Vite. [Deploying a static site](https://vite.dev/guide/static-deploy). The `base` setting and the GitHub Pages workflow with pinned action versions. Chapter 15.
- glTF Transform command-line interface, version 4.5.1, from the output of `gltf-transform optimize --help`. Chapter 6.
- npm registry entries checked on 21 December 2026: `three` 0.188.0 (published 21 December 2026), `@types/three` 0.188.0, `@dimforge/rapier3d-compat` and `@dimforge/rapier3d` 0.21.0, `vite` 8.4.5, `create-vite` 9.4.2, `typescript` 7.1.2, `vitest` 5.1.2, `@gltf-transform/cli` 4.5.1, `postprocessing` 6.39.6, `three-mesh-bvh` 0.10.1.

## Articles

- Glenn Fiedler. [“Fix Your Timestep!”](https://gafferongames.com/post/fix_your_timestep/), Gaffer On Games, 10 June 2004. The accumulator loop and render interpolation. Chapter 7.

## Publishing platforms

- itch.io. [Uploading HTML5 games](https://itch.io/docs/creators/html5). Zip structure, file and size limits, embed options. Chapter 15.
- itch.io. [Pushing builds with butler](https://itch.io/docs/butler/pushing). Push syntax, channels, `--userversion`. Chapter 15.
- CrazyGames. [Technical requirements](https://docs.crazygames.com/requirements/technical/). Size, file count, initial download, browser, device and SDK requirements. Chapters 6, 8, 11 and 15.
- Poki for Developers. [Working with Poki](https://developers.poki.com/guide/working-with-poki). Exclusivity and revenue share. Chapter 15.
- Poki for Developers. [Requirements](https://developers.poki.com/guide/requirements-quality). Loading time, layout, SDK event timing, ads, storage and bundling rules. Chapter 15.

## Companion books in this library

- Game programming fundamentals: game loops in depth, entity patterns, collision theory, game feel.
- Game AI: steering, pathfinding, behaviour trees and utility AI for enemies like Scrap Arena’s drones.
- Unity and C#, and Godot and GDScript: the same game ideas in full engines with editors.
- Programming fundamentals with Python, and The Developer’s Toolkit (Git, the command line and developer tools), for readers new to programming or to the tools used here.
