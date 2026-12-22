# Appendix C: References


Every web page below was opened and checked on 2026-12-21 or 2026-12-22. Books and papers are listed with their publication details; where a free online edition exists, its page was checked too.

## The game loop and time

1. Nystrom, R. (2014). *Game Programming Patterns*. Genever Benning. Free web edition at [gameprogrammingpatterns.com](https://gameprogrammingpatterns.com/), including the [Game Loop](https://gameprogrammingpatterns.com/game-loop.html) chapter quoted in Section 1.2 and the [Component](https://gameprogrammingpatterns.com/component.html) chapter behind Chapter 6.
2. Fiedler, G. (2004, 10 June). [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/) Gaffer On Games. The accumulator and interpolation of Sections 2.4 and 2.5.
3. Python Software Foundation. [time: Time access and conversions](https://docs.python.org/3/library/time.html), including `time.perf_counter` (Section 2.1).

## pygame and Python tools

4. pygame community. [pygame documentation](https://www.pygame.org/docs/). The library used throughout the book.
5. pygame-ce community. [pygame.mouse](https://pyga.me/docs/ref/mouse.html), including relative mouse mode (Section 5.4), and [pygame.system](https://pyga.me/docs/ref/system.html), including `get_pref_path` (Section 13.6).
6. Python Software Foundation. [profiling: Python profilers](https://docs.python.org/3/library/profiling.html). The `profiling.tracing` and `profiling.sampling` modules added in Python 3.15, and `cProfile` (Section 14.2).
7. Frederickson, B. [py-spy: Sampling profiler for Python programs](https://github.com/benfred/py-spy) (Section 14.2).
8. pygame-web. [pygbag](https://pypi.org/project/pygbag/). Running pygame games in a browser, including the required asynchronous main loop (Section 15.7).
9. PyInstaller Development Team. [Using PyInstaller](https://pyinstaller.org/en/stable/usage.html). Command-line options, including `--onefile`, `--windowed` and `--add-data` (Section 15.7).

## Mathematics

10. Dunn, F. and Parberry, I. (2011). *3D Math Primer for Graphics and Game Development* (2nd ed.). A K Peters/CRC Press. Free online edition at [gamemath.com](https://gamemath.com/). Vectors, matrices and quaternions (Chapters 3 and 4).
11. Shoemake, K. (1985). Animating rotation with quaternion curves. *Computer Graphics (SIGGRAPH '85 Proceedings)*, 19(3), 245–254. Quaternions and slerp (Section 4.9).

## Collision detection and physics

12. Ericson, C. (2005). *Real-Time Collision Detection*. Morgan Kaufmann. The standard reference for Chapter 8.
13. Gilbert, E. G., Johnson, D. W. and Keerthi, S. S. (1988). A fast procedure for computing the distance between complex objects in three-dimensional space. *IEEE Journal of Robotics and Automation*, 4(2), 193–203. The GJK algorithm (Section 8.5).
14. Baumgarte, J. (1972). Stabilization of constraints and integrals of motion in dynamical systems. *Computer Methods in Applied Mechanics and Engineering*, 1(1), 1–16 (Section 9.2).
15. Catto, E. (2006). [Fast and Simple Physics using Sequential Impulses](https://box2d.org/files/ErinCatto_SequentialImpulses_GDC2006.pdf). Game Developers Conference 2006 (Section 9.5).
16. [pymunk](https://pypi.org/project/pymunk/). A Python 2D physics library built on Chipmunk2D (Section 9.5).
17. Rouwé, J. [Jolt Physics](https://github.com/jrouwe/JoltPhysics). An open-source rigid-body engine; its README lists the games that use it (Section 9.5).
18. Godot Engine. [Using Jolt Physics](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html). Godot documentation (Section 9.5).
19. Unity Technologies. [Physics](https://docs.unity3d.com/Manual/PhysicsSection.html). Unity Manual: built-in 3D physics uses Nvidia PhysX (Section 9.5).

## Architecture and state machines

20. Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994). *Design Patterns: Elements of Reusable Object-Oriented Software*. Addison-Wesley. Composition over inheritance (Section 6.1) and the State pattern (Section 7.4).
21. Linietsky, J. (2021, 26 February). [Why isn't Godot an ECS-based game engine?](https://godotengine.org/article/why-isnt-godot-ecs-based-game-engine/) Godot Engine (Section 6.6).
22. Harel, D. (1987). Statecharts: a visual formalism for complex systems. *Science of Computer Programming*, 8(3), 231–274 (Section 7.6).
23. Gregory, J. (2018). *Game Engine Architecture* (3rd ed.). CRC Press. How the systems in this book fit together in a full engine.

## Cameras, input and game feel

24. Keren, I. (2015). [Scroll Back: The Theory and Practice of Cameras in Side-Scrollers](https://www.gamedeveloper.com/design/scroll-back-the-theory-and-practice-of-cameras-in-side-scrollers). Game Developer (Section 10.3).
25. Eiserloh, S. (2016). [Math for Game Programmers: Juicing Your Cameras With Math](https://www.gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing). GDC Vault. Trauma-based screen shake (Section 10.6).
26. Jonasson, M. and Purho, P. [Juice it or lose it](https://www.gdcvault.com/play/1016487/Juice-It-or-Lose). GDC Vault (Section 15.5).
27. Swink, S. (2008). *Game Feel: A Game Designer's Guide to Virtual Sensation*. Morgan Kaufmann (Sections 5.6 and 15.5).
28. Game Accessibility Guidelines. [Allow controls to be remapped / reconfigured](https://gameaccessibilityguidelines.com/allow-controls-to-be-remapped-reconfigured/) (Section 5.8).

## Audio and assets

29. Petersson, T. (DrPetter). [sfxr](https://www.drpetter.se/project_sfxr.html). A small tool for generating retro sound effects (Section 12.2).
30. Tiled. [TMX Map Format](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) and [JSON Map Format](https://doc.mapeditor.org/en/stable/reference/json-map-format/). Tiled documentation (Section 13.3).
31. Kenney. [Support](https://kenney.nl/support). States that Kenney's game assets are released under CC0 (Section 13.7).

## Performance

32. Knuth, D. E. (1974). Structured programming with go to statements. *ACM Computing Surveys*, 6(4), 261–301. The source of "premature optimization is the root of all evil" (Section 14.8).

## In this library

- *Programming Fundamentals with Python*, for the Python this book assumes.
- *Data Structures and Algorithms: A Practical Guide in Python*, for the dictionaries, grids and complexity behind Chapters 8 and 14.
- *Clean Code and Software Design: A Practical Guide in Python*, for structuring larger programs.
- *How Computers Work: A Practical Guide Through C*, for memory, caches and why data-oriented design is fast.
- The next four books in the Game development group: *Building 3D Browser Games with three.js*, *Unity and C# for Game Development*, *Godot 4 and GDScript: Building 2D and 3D Games* and *Game AI: A Practical Guide to Intelligent Characters and Worlds*.
