# Chapter 1: Games as programs: the game loop


Most programs wait. A word processor sits idle until you press a key; a web server sleeps until a request arrives. A game cannot wait, because the world keeps moving whether or not the player does anything. This chapter shows the structure that every game shares, the **game loop**, and builds your first window with something moving in it.

## 1.1 What makes a game program different

A game is a **real-time interactive simulation**. Each of the three words adds a requirement:

- **Simulation:** the program keeps a model of a world (positions, speeds, health, scores) and advances it step by step.
- **Interactive:** the player changes that world while it runs, so input has to be read continuously, not once at the start.
- **Real-time:** the world advances in step with the clock on the wall. One second of game time should take one second, and the screen should be redrawn often enough that motion looks smooth, usually 30 to 144 times per second.

A program that meets all three needs a loop that never blocks. It cannot call `input()` and wait, and it cannot spend half a second on one calculation, because then the picture would freeze.

## 1.2 The three steps

Every game loop, in every engine, does the same three things over and over:

1. **Process input.** Read what happened since last time: keys pressed, mouse moved, controller buttons, the window being closed.
2. **Update.** Advance the simulation by a small step of time: move things, apply physics, check collisions, run enemy logic, count down timers.
3. **Render.** Draw the current state of the world to the screen.

One pass through these three steps is one **frame**. The number of frames per second is the **frame rate**, written FPS. At 60 FPS each frame has a budget of 1000 / 60 ≈ 16.7 milliseconds for all three steps.

Robert Nystrom's *Game Programming Patterns* calls this the Game Loop pattern and gives its intent as decoupling "the progression of game time from user input and processor speed". That second half, processor speed, is the subject of Chapter 2.

## 1.3 A loop without graphics

The structure is easiest to see without a window. This simulation moves a ball along a line and stops when a scripted quit command arrives. The "input" is a scripted list of commands, so the output is the same every time.

```python
# A minimal game loop with scripted input, so it runs the same every time.
script = {3: "faster", 6: "faster", 9: "quit"}   # frame number -> command

position = 0.0
speed = 1.0
frame = 0
running = True

while running:
    # 1. Process input
    command = script.get(frame)
    if command == "faster":
        speed *= 2
    elif command == "quit":
        running = False

    # 2. Update
    position += speed

    # 3. Render
    print(f"frame {frame:2}: " + "." * int(position) + "o")
    frame += 1
```

Output:

```text
frame  0: .o
frame  1: ..o
frame  2: ...o
frame  3: .....o
frame  4: .......o
frame  5: .........o
frame  6: .............o
frame  7: .................o
frame  8: .....................o
frame  9: .........................o
```

Notice the order. The quit command arrives on frame 9, but the loop still updates and renders that frame before `while running` is checked again. Whether a frame finishes after quit is requested is a small design decision every game makes, usually without noticing.

## 1.4 Your first window

Now the same structure with pygame. This program opens a 640 by 360 window and moves a square across it, wrapping round at the right edge.

```python
# file: first_window.py
import pygame

WIDTH, HEIGHT = 640, 360

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("First window")
clock = pygame.time.Clock()

x = 0.0
running = True
while running:
    # 1. Process input
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. Update
    x = (x + 3) % WIDTH

    # 3. Render
    screen.fill((20, 24, 32))                                   # clear to dark blue-grey
    pygame.draw.rect(screen, (240, 180, 60), (int(x), 160, 40, 40))
    pygame.display.flip()                                       # show the finished frame

    clock.tick(60)                                              # wait so we run at most 60 FPS

pygame.quit()
```

Five pieces of pygame appear here, and you will use them in almost every program:

- `pygame.init()` starts pygame's subsystems (display, fonts, sound).
- `pygame.display.set_mode((w, h))` opens the window and returns a **Surface**, an image you can draw on. Whatever you draw on this particular surface is what the window shows.
- `pygame.event.get()` returns every event that happened since the last call and empties the queue. You must call it every frame: if you stop, the operating system decides the program has hung.
- `pygame.display.flip()` shows the finished frame.
- `clock.tick(60)` pauses long enough to keep the loop at no more than 60 frames per second, and returns the number of milliseconds since the previous call. Chapter 2 uses that number.

> **Note.** Move the square by `3` pixels per frame, as here, and it moves 180 pixels per second at 60 FPS but 432 pixels per second on a 144 Hz monitor if you remove the `tick` limit. That is a bug, and Chapter 2 fixes it.

## 1.5 Double buffering

Why draw everything and then call `flip()`, instead of drawing straight to the screen? If the monitor refreshed while you were halfway through drawing, the player would see half a frame: the background cleared but the characters not yet drawn. That flicker was a real problem in early games.

The fix is **double buffering**. You draw into a hidden **back buffer**; when the frame is finished, the back buffer and the visible **front buffer** swap places. The player only ever sees complete frames. In pygame, `display.flip()` performs the swap. Engines do it for you at the end of every frame.

A related artefact is **tearing**, where the swap happens while the monitor is part-way through drawing the screen, so the top and bottom of the picture come from different frames. **Vertical sync** (vsync) waits for the monitor to finish a refresh before swapping. pygame can request it with `pygame.display.set_mode(size, vsync=1)`, though whether the request is honoured depends on the platform and graphics driver.

## 1.6 Structuring the loop

As a game grows, the three steps become functions, and the state they share becomes an object. Here is the moving square again, organised the way the rest of this book organises games.

```python
# file: game_skeleton.py
import pygame


class Game:
    def __init__(self, width=640, height=360):
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        self.clock = pygame.time.Clock()
        self.running = True
        self.x = 0.0

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    def update(self):
        self.x = (self.x + 3) % self.screen.get_width()

    def render(self):
        self.screen.fill((20, 24, 32))
        pygame.draw.rect(self.screen, (240, 180, 60), (int(self.x), 160, 40, 40))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.process_input()
            self.update()
            self.render()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
```

This skeleton has a weakness you may already sense: `update()` takes no notion of time. It assumes every frame is the same length. Chapter 2 gives it a time step.

## 1.7 Where the loop lives in an engine

Engines own the loop and call your code from inside it. The names differ, but the three steps are the same:

| Environment | You write | The engine calls it |
| --- | --- | --- |
| pygame (this book) | the whole `while` loop | (nothing: you are the engine) |
| Unity | `Update()`, `FixedUpdate()`, `LateUpdate()` on a MonoBehaviour | once per frame, once per physics step, after all Updates |
| Godot | `_process(delta)` and `_physics_process(delta)` on a node | once per frame, once per physics tick |
| Browser | a callback passed to `requestAnimationFrame` | before the browser's next repaint |

Once you have written a loop yourself, these hooks stop being magic. The *Unity and C# for Game Development*, *Godot 4 and GDScript* and *Building 3D Browser Games with three.js* books each start from this table.

## Common mistakes

- **Forgetting to read events.** A loop that never calls `pygame.event.get()` freezes the window and the operating system offers to close it.
- **Drawing without clearing.** If you do not fill the screen at the start of each frame, every old position of a moving object stays on screen as a smear.
- **Calling `flip()` more than once per frame,** which shows half-finished frames and wastes time.
- **Blocking the loop** with `input()`, `time.sleep()` for long periods, or a slow file load in the middle of play.
- **Moving by a fixed amount per frame,** which ties game speed to frame rate. Fixed in Chapter 2.

## Summary

- A game is a real-time interactive simulation, so it runs a loop that never waits.
- Every frame does three things: process input, update, render.
- pygame gives you a window surface, an event queue, `display.flip()` and a `Clock`.
- Double buffering shows only finished frames; vsync avoids tearing.
- Engines own the loop and call your `Update` or `_process` from it.

## Exercises

1.1 Change the text simulation in Section 1.3 so the command `"slower"` halves the speed, and add a `"slower"` on frame 7. Predict the output before running it.

1.2 In `first_window.py`, make the square bounce off both edges instead of wrapping. (Hint: keep a direction of `+1` or `-1`.)

1.3 Add a second square that moves vertically at a different speed. Where does the code for it go in each of the three steps?

1.4 Remove `screen.fill(...)` from `first_window.py` and describe what you see. Why does it happen?

1.5 Using the skeleton in Section 1.6, make the space bar toggle a pause, so the square stops moving but the window still responds and can still be closed.
