# Preface


This book explains how games work underneath the engine. By the end you will be able to build a small, complete 2D game from an empty file: a loop that runs at a steady rate, movement that feels the same on every computer, objects that collide and bounce, a camera that follows the player, sound, saved progress, menus, and a finished build that someone else can play. You will also understand what Unity, Godot, Unreal and browser frameworks are doing on your behalf, which makes every engine easier to learn and every strange bug easier to find.

It is the first book in the Game development group of the Coding section of this library. The four books that follow it each take one road further: *Building 3D Browser Games with three.js*, *Unity and C# for Game Development*, *Godot 4 and GDScript*, and *Game AI*. This book is engine-agnostic on purpose. The ideas in it, such as the game loop, fixed timesteps, vectors, transforms, collision detection and state machines, are the same in every engine and every language, and the other four books assume them.

## Who it is for

It is written for three kinds of reader:

1. **Programmers who want to make games.** You can write a function, a loop and a class, but you have never built anything that runs sixty times a second.
2. **Engine users who want to know what is underneath.** You have made something in Unity, Godot or Scratch, and you want to understand why `delta` exists, why objects tunnel through walls, or why your jump is higher on a fast computer.
3. **Students and hobbyists** who want one careful, honest path through the fundamentals before choosing an engine.

You should be comfortable with basic Python: variables, functions, lists, dictionaries, classes and modules. If any of that is new, read *Programming Fundamentals with Python* first, the first book in the General programming group. The mathematics needed is taught here from school algebra and a little trigonometry. Nothing beyond that is assumed.

## Why Python and pygame

The examples use Python and **pygame**, a free, open-source library that has been used to teach game programming since 2000. Python lets you see the idea instead of the boilerplate, and pygame is thin: it gives you a window, a way to draw pixels and images, keyboard, mouse and controller input, and sound, and almost nothing else. That is exactly what this book wants. Because pygame does not hide the game loop, the physics or the collision code, you write them yourself and see how they work.

The pure-logic parts of the book, such as vectors, matrices, collision tests, state machines and the entity system, use only the Python standard library, so you can run and test them without a window. Where performance matters, the book says plainly that Python is slower than C++, C# or Rust, and shows how real engines get the speed back.

There is a friendly fork of pygame called **pygame-ce** (Community Edition). Everything in this book works with either, and the fork is a good choice if you want newer features. Install one, not both, because they use the same `import pygame` name.

## How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| The heartbeat | 1 to 2 | The game loop, frame rate, and fixed versus variable timesteps |
| Game mathematics | 3 to 4 | Vectors, matrices, rotations, transforms and coordinate spaces |
| Structure | 5 to 7 | Input, entities and components, and state machines |
| Physical worlds | 8 to 9 | Collision detection in 2D and 3D, collision response and basic physics |
| Presentation | 10 to 12 | Cameras, rendering, and audio |
| Shipping | 13 to 15 | Assets and save files, performance and profiling, and finishing a small game |

Every chapter has the same parts: what it teaches, explanations with worked examples, common mistakes, a summary and exercises. Solutions to every exercise are in Appendix A, the glossary is Appendix B, the references are Appendix C, and Appendix D says exactly how the code was checked.

## How the code was checked

Every code listing in this book was run before publication. On 2026-12-21 and 2026-12-22 every Python listing was extracted from the finished text and run automatically with Python 3.13.18, pygame 2.6.1 and NumPy 2.5.3 on Linux. Programs that open a window were run with SDL's "dummy" video and audio drivers, which do everything except put pixels on a physical screen, and each game loop was ended after 90 frames by a simulated "close window" event. Where a listing is followed by a block marked **Output**, the printed output was compared character for character with what the program printed. Appendix D lists what was run and the few listings that were not.

To run the examples yourself, install pygame with `python -m pip install pygame` (or `pygame-ce`). Section 14.4 and one exercise solution also use NumPy, which installs with `python -m pip install numpy`. When pygame is imported it prints a one-line greeting with its version; the **Output** blocks leave that line out.

## A note on engines and AI assistants

You do not need to build your own engine to make games, and this book does not argue that you should. Most commercial games use an engine, and most hobby games should too. What the book argues is that every engine is built from the ideas here, and a developer who understands them debugs faster, designs better and learns new tools in days instead of months. The same is true of AI coding assistants. They will happily write a game loop for you; this book teaches you to tell whether the one they wrote is correct.
