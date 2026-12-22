# Chapter 1: What game AI is, and what it is not


Game AI is the code that makes non-player things in a game appear to think: characters, opponents, companions, crowds, and the hidden systems that pace the experience. This chapter explains what that code is for, how it is usually structured, and the constraints that shape every technique in the rest of the book.

## 1.1 The goal is the player's experience

In academic AI, an agent is judged by how well it achieves its goal. A chess engine that wins more often is better. In games, the AI's goal is to create an experience for a human player, and winning is often the wrong goal.

Consider a guard in a stealth game. A guard that always knows where the player is, never misses a shot and never gives up would be easy to build: give it the player's position every frame and aim perfectly. It would also make the game unplayable. A good stealth guard is deliberately imperfect. It has a limited view cone, it hears footsteps only within a range, it gets suspicious before it gets certain, it says out loud what it is doing so the player can react, and it eventually gives up the search. Every one of those features is a design decision about the player's experience, not an attempt to be smart.

This leads to the first principle of the field:

> Game AI should be judged by what the player perceives, not by what the code computes.

A character that makes a clever decision the player cannot see has wasted the computation. A character that makes a simple decision and announces it ("Flanking left!") seems intelligent. Developers of the first *Halo* games and of *F.E.A.R.* both described this effect in their talks: players credited the AI with intelligence it did not have whenever its behaviour was visible and readable (Isla 2005; Orkin 2006).

## 1.2 What players want from AI

Across genres, players respond well to AI that is:

- **Readable.** The player can tell what a character is doing and why. Animation, barks (short spoken lines), and clear state changes all help.
- **Consistent.** The same situation produces similar behaviour, so the player can learn and plan. Randomness is fine within limits; arbitrary behaviour is not.
- **Fair.** The AI plays by rules the player believes in. An enemy that sees through walls feels like cheating even if it makes the game easier to build.
- **Challenging at the right level.** Hard enough to need skill, not so hard it feels hopeless. Chapter 13 covers how to adjust this.
- **Varied.** Different enemy types and personalities, so the game does not feel repetitive.
- **Responsive.** Characters react to what the player does, including things the designers did not plan for.

Notice that "optimal" is not on the list. Many of the hardest problems in game AI are about making characters worse in believable ways.

## 1.3 The three layers

Most game AI code can be divided into three layers, a structure popularised by Millington's textbook (Millington 2019) and used throughout this book.

1. **Movement** turns a decision into motion. Given "go to the door" or "chase the player", it computes velocities and steering. Chapters 2 to 4.
2. **Decision-making** chooses what to do. Given the character's knowledge, it picks a behaviour such as patrol, attack, flee or reload. Chapters 5 to 8.
3. **Strategy** coordinates many characters or plans over long time scales. Given the whole situation, it decides where squads go, what to build, which region to defend. Chapters 10 and 11.

Around these sit two supporting systems: **perception**, which decides what each character knows about the world (Chapter 9), and **world representation**, which describes the level in a form the AI can reason about, such as navigation meshes, cover points and influence maps.

The layers talk to each other through simple interfaces. A decision layer that says "move to cover point 17" does not care whether the movement layer uses A* on a grid or a navigation mesh. Keeping these interfaces small is one of the most useful habits in game AI programming, because it lets you replace one layer without rewriting the others.

## 1.4 The frame budget

A game runs a loop. Each pass through the loop, called a frame or a tick, reads input, updates the world, and draws it. At 60 frames per second each frame has about 16.7 milliseconds for everything, and AI usually gets a small share of that, often one to three milliseconds, shared among every character. *Game Programming Fundamentals* covers the loop itself; here is what it means for AI.

**AI does not have to run every frame.** Movement and steering usually update every frame because motion must be smooth. Decisions can update a few times a second; a guard that reconsiders its plan five times a second still seems responsive. Strategic layers can update once every few seconds. Spreading this work over time is called **time slicing**.

**Expensive work is spread across frames.** A pathfinding request for a distant goal can be computed over several frames while the character starts walking in roughly the right direction. Chapter 4 shows how.

**Characters far from the player can be simplified.** A technique called **level of detail (LOD) for AI** runs full logic for characters near the camera and cheaper logic for distant ones. An off-screen villager does not need to path around every chair.

Here is the shape of an AI update inside a fixed-step game loop. It is pseudocode, because the details belong to the engine.

```text
every frame (dt seconds):
    sense:    update what each agent can perceive         (cheap, staggered)
    think:    for agents whose decision timer expired:
                  choose a behaviour                       (a few times a second)
    act:      for every agent:
                  steering/movement toward current target  (every frame)
    strategy: if the strategy timer expired:
                  re-plan squads, economy, director        (every few seconds)
```

## 1.5 Agents, the sense-think-act loop and knowledge

The basic unit of game AI is the **agent**: something that perceives its surroundings, decides and acts. The cycle of sensing, thinking and acting is the oldest idea in the field and still the most useful way to organise agent code.

An important detail is what the agent is allowed to know. Code can read anything in the game's memory, including the player's exact position. Good agents do not. They act on a **knowledge model**, a record of what they have perceived and remember, which may be out of date or wrong. A guard who saw the player run behind a crate should search behind the crate, even if the player has since crawled away. Acting on stale knowledge is what makes stealth games work. Chapter 9 builds this properly.

## 1.6 Authoring: designers are your users

AI programmers rarely work alone. Designers decide how characters should behave, and they need to tune that behaviour without asking a programmer to change code. This shapes the choice of technique:

- **Finite state machines** are easy to draw and understand but become tangled as they grow.
- **Behavior trees** are editable in visual tools and reusable, which is why most major engines ship a behavior tree editor.
- **Utility systems** expose numbers and curves that designers can tune.
- **Planners** let designers add actions and goals without wiring every transition, but are harder to predict.
- **Machine-learned policies** are the hardest to author: you shape them indirectly through rewards and data.

There is no single best technique. Many shipped games combine several: a behavior tree for overall structure, utility scores for choosing targets, a planner for a few complex characters, and steering for movement.

## 1.7 A short history

Game AI grew alongside games. The ghosts in Namco's *Pac-Man* (1980) are a famous early example of distinct personalities from simple rules: each ghost chooses a different target tile relative to the player, so their combined behaviour seems coordinated. In the 1990s, real-time strategy games drove pathfinding research, and Craig Reynolds' steering behaviours (Reynolds 1987, 1999) gave characters natural movement. The 2000s brought behavior trees, popularised by Damian Isla's account of *Halo 2* (Isla 2005), and goal-oriented action planning, popularised by Jeff Orkin's work on *F.E.A.R.* (Orkin 2006). Utility AI was codified in the late 2000s and 2010s (Mark 2009; Dill and Mark 2010), and pacing systems such as *Left 4 Dead*'s AI Director (Booth 2009) showed AI shaping the whole experience rather than single characters.

Machine learning arrived in game AI research through game-playing milestones such as DeepMind's Atari agents (Mnih et al. 2015), AlphaGo (Silver et al. 2016), AlphaStar for *StarCraft II* (Vinyals et al. 2019), OpenAI Five for *Dota 2* (Berner et al. 2019) and Sony's GT Sophy for *Gran Turismo* (Wurman et al. 2022). Those projects showed that learning can reach superhuman play, at very large cost. Since 2023, large language models have been used to drive conversational characters and agent simulations (Park et al. 2023). Chapter 14 covers where these stand in shipped games.

## 1.8 Common mistakes

- **Building the smartest AI instead of the most fun.** Start from the experience you want and work back.
- **Letting agents read the truth.** Acting on information the agent could not have perceived feels like cheating.
- **Hiding the AI's reasoning.** If the player cannot see why a character acted, the cleverness is wasted.
- **Running everything every frame.** Decisions rarely need it; budget the work.
- **Tangling layers.** Decisions that compute their own paths, or movement code that makes decisions, become impossible to change.

## 1.9 Summary

Game AI exists to create an experience for the player. It should be readable, consistent, fair and appropriately challenging, not optimal. Most game AI divides into movement, decision-making and strategy, supported by perception and world representation. It runs inside a tight frame budget, so work is time-sliced and simplified for distant characters. Agents act on their own knowledge rather than the game's truth. The choice of technique depends as much on who authors and tunes the behaviour as on what the behaviour is.

## 1.10 Exercises

1. Pick a game you know well. Describe one AI character in terms of the three layers: how it moves, how it decides and whether any strategy layer coordinates it.
2. List three ways a stealth guard could be made deliberately imperfect, and say what each adds to the player's experience.
3. A game has 200 villagers and a 2 millisecond AI budget per frame at 60 frames per second. If a villager's decision costs 0.05 milliseconds and its movement update costs 0.004 milliseconds, can every villager decide every frame? Propose a schedule that fits.
4. Explain the difference between the game's state and an agent's knowledge model, with an example where they differ.
5. A designer says "I want the enemies to feel smarter." Write three questions you would ask before writing any code.
