# Appendix D: How the code was checked


Every C# listing in this book carries a first-line comment saying how it was checked.

- **Plain C# listings** (`// Plain C# (C# 9). Compiled and run.`) were each compiled as a console program with the .NET 8 SDK (8.0.134, from Ubuntu's package archive), with `LangVersion` set to 9.0 to match Unity's compiler, nullable reference types off and no implicit `using` directives, as in Unity. Each was run on 2026-12-21, and its output was compared line by line with the `// Expected output:` block. **All 24 plain C# listings passed.**
- **Unity listings** (`// Unity 6.7 listing. Checked against the docs; not run.`) cannot run without the Unity engine, which was not available where the book was written. Each was compiled for syntax with the same compiler settings (Unity's own types are unavailable outside Unity, so only syntax errors could be checked), and the Unity APIs used were checked against the Unity 6.7 manual and scripting reference cited in Appendix C. **All 45 Unity listings passed the syntax check.**
- The UXML, USS, JSON and shell examples were checked by reading against the relevant documentation.

Two cautions follow. First, a syntax check does not prove that a Unity listing behaves as described; it proves only that it is well-formed C#. Run the listings in Unity 6.7 as you work through the chapters, and treat any surprise as a reason to check the API page. Second, Unity occasionally renames members between versions (`velocity` became `linearVelocity` in Unity 6, for example). If you use a later version and a listing does not compile, the scripting reference for your version will show the new name.
