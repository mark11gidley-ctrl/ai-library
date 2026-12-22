# Preface


This book teaches you to make games with the Unity engine and the C# language at the same time. You learn each piece of C# at the moment a game needs it, and you learn each part of Unity by writing the code that drives it. By the last chapter you will have built, profiled, packaged and published a small but complete game called **Ember Run**.

## Who it is for

It is for programmers who want to make games and for game makers who want to program properly. You should already be able to write a working program in some language: variables, functions, loops, conditionals and basic classes. If you are not there yet, read the programming fundamentals book in this Coding series first. You do not need to know C#; Chapters 2 and 3 teach the parts of it that game code uses, and later chapters add more as it becomes useful.

## What this book covers

Unity is large, and no one book covers all of it. This one covers the parts that every small game needs and that every larger project is built on:

- **Part I, Foundations (Chapters 1 to 3):** what Unity is in late 2026, how to install it and how its licences work; then C# for games, from types and classes to events, interfaces, coroutines and `async`.
- **Part II, How Unity thinks (Chapters 4 to 6):** the editor, GameObjects and components, the MonoBehaviour lifecycle, and how prefabs and scenes organise a game.
- **Part III, Making it play (Chapters 7 to 10):** input, physics, user interface, animation and audio.
- **Part IV, Making it last (Chapters 11 to 14):** data-driven design with ScriptableObjects, saving and loading, 2D and 3D workflows, and performance.
- **Part V, Shipping (Chapter 15):** finishing Ember Run, building it for desktop and the web, and publishing it.
- **Appendices:** solutions to every exercise, a glossary, references, and how the code in this book was checked.

## The running project

Most chapters add a piece to Ember Run. The player steers a small lantern-bearer around an arena at night, collecting embers before a timer runs out while drones try to knock them off the platform. It is small enough to finish and has every part a real game has: movement, physics, enemies, a heads-up display, menus, sound, saved settings and a high score. Chapter 13 also builds a short 2D platformer level, so you see both workflows.

## Where this book sits in the series

This is the third of five game development books in the Coding series. The others are:

- **Game programming fundamentals:** the game loop, vectors and transforms, collision maths, state machines and game architecture, independent of any engine. This book assumes those ideas and points there for the maths.
- **Browser 3D games with three.js:** making games for the web without an engine editor.
- **Godot and GDScript:** the leading open-source engine. Comparing its nodes and scenes with Unity's GameObjects and prefabs is a good way to understand both.
- **Game AI:** steering, pathfinding, behaviour trees and utility AI. This book's drones use simple chasing; that book shows how to make them smart.

From the general coding books, the clean code and software design book is the best companion. Unity projects become hard to change in the same ways other programs do, and Chapter 11 of this book applies several of its ideas.

## How to use the code

There are two kinds of code listing in this book, and each one says which it is on its first line.

- **Plain C# listings** start with `// Plain C# (C# 9). Compiled and run.` They use only the .NET base library, so you can paste them into any C# console project or into Unity. Each was compiled with the C# language version set to 9.0, the version Unity's compiler accepts, and executed with the .NET 8 SDK on 2026-12-21. A listing that ends with `// Expected output:` printed exactly those lines.
- **Unity listings** start with `// Unity 6.7 listing. Checked against the docs; not run.` They need the engine, which could not run where this book was written. Every Unity API they use was checked against the Unity 6.7 manual and scripting reference, and every listing was compiled for syntax. They were not executed inside Unity. If you find one that misbehaves, check the API page linked in the chapter, because Unity occasionally renames members between versions.

Appendix D gives the counts and explains the checks.

## Versions

This edition targets **Unity 6.7 LTS**, released in December 2026, with the **Universal Render Pipeline (URP)** and the **Input System** package. Unity's long-term support (LTS) releases get two years of fixes, so 6.7 is the version to learn on and ship with in 2027. A preview of Unity 7 appeared a few days after 6.7 shipped; Chapter 1 explains what that means for you, which for now is very little.

## A note on sources

Facts about Unity's versions, licences and APIs come from Unity's own documentation and announcements, linked where they are used and collected in Appendix C. Where advice is a matter of experience rather than documented fact, the text says so.
