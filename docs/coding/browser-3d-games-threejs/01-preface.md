# Preface


This book teaches you to build real-time 3D games that run in a web browser, using three.js, TypeScript, the Vite build tool and the Rapier physics engine. By the last chapter you will have built, tested and published Scrap Arena, a small but complete third-person mech shooter in which you salvage parts from destroyed drones and bolt them onto your own machine.

A browser game has one huge advantage over every other platform: a link is the whole install. A player clicks, and two seconds later they are playing, on Windows, macOS, Linux, ChromeOS, and often a phone. The cost is that you work inside a sandbox with a fixed frame budget, a download that players feel, and APIs that behave slightly differently in each browser. This book is about doing well inside those limits.

## Who it is for

The book is for programmers who know a little JavaScript or TypeScript and want to make 3D games. You do not need prior 3D graphics experience: every concept, from a vertex to a shadow map, is introduced when it is first needed. You should be comfortable with functions, classes, arrays and `async`/`await`. If those are new, read the programming fundamentals book in this library first.

It is also written for people who already have a three.js project and want to make it into a game that holds together: a loop that behaves the same on a 60 Hz laptop and a 144 Hz monitor, physics that does not jitter, input that does not stick, assets that load quickly and memory that does not leak.

## Where it sits in the series

This is the second of five game development books in this library. The others are written to sit beside it, so this book keeps overlap small and points to them:

| Book | What it covers that this book does not repeat |
| --- | --- |
| Game programming fundamentals | Engine-independent ideas: game design loops, entity patterns, vector maths in depth, collision theory, game feel |
| Building 3D browser games with three.js (this book) | The web platform, three.js rendering, Rapier physics, browser input and audio, shipping to itch.io, portals and GitHub Pages |
| Unity and C# | A full commercial engine and editor workflow |
| Godot and GDScript | An open-source engine with an editor and scene system |
| Game AI | Steering, pathfinding, behaviour trees, utility AI and planning in depth |

Three.js is a rendering library, not an engine. Unity and Godot give you an editor, a scene format, physics, audio and a build pipeline in one box. With three.js you assemble those yourself. That is more work, but you control every byte the player downloads, and you learn how engines work underneath.

## How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Rendering | 1 to 6 | Set up a project, draw scenes, build geometry, light them physically, add textures and shadows, and load glTF models |
| II. Making it a game | 7 to 11 | Run a fixed-timestep loop, animate characters, read keyboard, mouse and gamepad, simulate physics, add effects, sound and a user interface |
| III. Shipping | 12 to 15 | Structure a multi-file game, make it fast, build the complete Scrap Arena game, and publish it |

Read Part I in order. Part II chapters lean on each other but can be read in any order once Chapter 7 is done. Chapter 14 assembles everything into one game, and Chapter 15 ships it.

## Versions used

The web moves quickly, and three.js publishes a new numbered release roughly every month. Everything here was written and checked on 21 December 2026 against these exact versions:

| Tool | Version | Notes |
| --- | --- | --- |
| three.js | r188 (npm `three@0.188.0`) | Released 21 December 2026 |
| TypeScript types for three.js | `@types/three@0.188.0` | Matches the three.js release |
| Rapier physics | `@dimforge/rapier3d-compat@0.21.0` | WebAssembly physics engine |
| Vite | 8.4.5 | Dev server and production bundler |
| TypeScript | 7.1.2 | The native compiler, still run as `tsc` |
| Vitest | 5.1.2 | Test runner used for the book’s tests |
| Node.js | 22.24 LTS | Runs the tools, not the game |

Where three.js changed recently, the text says so. Three changes matter most if you learned three.js from older tutorials. `THREE.Clock` has been deprecated since r183 in favour of `THREE.Timer`. `PCFSoftShadowMap` was deprecated in r182 and removed in r186, so use `PCFShadowMap`, which is now soft too, with a shadow radius. And on the WebGPU side, `PostProcessing` was renamed `RenderPipeline` in r183. The official [migration guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide) lists every breaking change, release by release, and is worth reading whenever you upgrade.

## How the code was tested

Every code listing in this book comes from one project, the Scrap Arena game plus a folder of chapter snippets, and that project was type-checked, built and tested on 21 December 2026:

- `tsc` type-checked every listing in strict mode with no errors.
- `vite build` produced a working production bundle, which was served locally and every file returned correctly.
- 46 automated tests ran under Vitest in Node.js and all passed. They cover the game loop, input handling, scene graph maths, geometry, glTF loading and animation, the Rapier character controller, terrain colliders, sensors and collision groups, the camera, projectiles, pickups, particles, memory disposal, adaptive resolution, several exercise solutions, and a 20-second headless play-through of the whole game.

One thing could not be run in the writing environment: a real browser with a GPU. So nothing that draws pixels (the renderer, shadows, post-processing, Web Audio and the HTML interface) was watched running on screen. That code was type-checked against the official type definitions and built, and the logic around it was tested, but you are the first person to see it render. Listings that draw are marked as built but not run. Appendix D lists exactly what ran and how, and it shows a debugging habit worth stealing: keeping game logic separate from the browser so that most of a game can be tested without one.

## Conventions

- Code is TypeScript. If you prefer JavaScript, delete the type annotations and it will run.
- `$ command` is something you type in a terminal. Do not type the `$`.
- Distances are in metres, angles in radians, time in seconds, and +Y is up. This matches three.js, Rapier and the glTF file format, and mixing units is the most common source of “my game feels wrong” bugs.
- Each chapter ends with exercises. Worked solutions are in Appendix A.

## A note on Scrapborn

The running example is a mech game because one reader of this library is building one: Scrapborn, a free-roam three.js mech game in which you steal parts to grow your machine. Scrap Arena is deliberately small and its own thing, but the patterns in it (a part-based mech hierarchy, a heavy character controller, a spring-arm camera, salvage that changes stats) are the ones that kind of game needs. Wherever a pattern matters more for a bigger open-world game, the text says so.
