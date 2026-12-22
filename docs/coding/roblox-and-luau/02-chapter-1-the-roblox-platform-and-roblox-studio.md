# Chapter 1: The Roblox platform and Roblox Studio


Roblox is a platform, not just an engine: you build in Studio, publish to Roblox's cloud, and Roblox runs every server your game needs. This chapter explains what that means for you as a programmer, installs Studio, and gets a first script running.

## 1.1 What Roblox gives you, and what it asks in return

When you publish a game (Roblox calls it an *experience*), Roblox takes over jobs that would take a small team months elsewhere:

- **Hosting.** Roblox starts a fresh server for each group of players and shuts it down when they leave. You never rent a machine.
- **Accounts and social features.** Every player already has an account, a friends list, an avatar, chat and, where allowed, voice.
- **Distribution.** One publish reaches phones, tablets, PCs, Macs, Xbox, PlayStation and VR headsets.
- **Payments.** Players buy with Robux, Roblox's virtual currency, through prompts Roblox shows. You never touch a card number.
- **Moderation and safety.** Uploaded images, audio and text go through Roblox's moderation; chat is filtered for you.

In return you accept Roblox's rules. You write scripts in Luau, inside Roblox's sandbox. You cannot open arbitrary network sockets or read files on the player's device. Your game must follow the Roblox Community Standards and Terms of Use, fill in the Maturity & Compliance questionnaire, and filter any text one player can show another. And your game always runs as a client-server program, even with one player.

## 1.2 The client-server shape of every game

Every Roblox game runs in at least two places:

- **The server** is a Roblox machine in a data centre. It holds the authoritative copy of the game world and runs your server scripts. Players cannot see or change its code.
- **Each client** is a player's device. It shows the world, reads input and runs your client scripts. The player controls it completely: a cheater can read every client script, change values in memory and send any message your remotes accept.

Roblox keeps the two in step by *replication*: changes the server makes to the world are copied to clients automatically. Changes a client makes stay on that client, with a few exceptions such as the player's own character, which the client simulates so movement feels instant.

Hold on to one sentence from this chapter: **the server decides, the client asks.** Chapter 8 explains the machinery and Chapter 9 the reasons in depth.

## 1.3 Installing Studio and making a place

Download Roblox Studio from create.roblox.com and sign in with a Roblox account. Studio runs on Windows and macOS. Studio is free, and so is publishing.

From Studio's start page, create a new experience from the **Baseplate** template. You get a *place*: a world with a grey floor, a spawn location, lighting and a camera. One experience can hold several places (a lobby and several arenas, say) that players teleport between; Shard Rush uses one.

A tour of the windows you will use daily (all under the **View** menu if one is closed):

- **Explorer** shows the *data model*, the tree of every object in the place. Workspace, Players, Lighting and the services under them are all here. Chapter 5 covers it properly.
- **Properties** shows the selected object's properties, such as a part's `Size`, `Color` and `Anchored`.
- **Output** shows `print` output, warnings and errors, each with the script and line it came from. Keep it open always.
- **Toolbox** holds free models, images and sounds made by others. Treat anything in it as untrusted code (section 1.6).
- **Script editor** opens when you double-click a script. It has autocomplete for Roblox APIs and shows type errors as you type.

## 1.4 Your first script

In the Explorer, hover over **ServerScriptService**, click the plus button and insert a **Script**. Rename it `Hello`. Replace its contents with:

```lua
-- Studio · ServerScriptService/Hello
local Players = game:GetService("Players")

print("The server has started")

Players.PlayerAdded:Connect(function(player)
	print(`Welcome, {player.DisplayName}!`)
end)
```

Press **Play** (F5). Studio starts a local server and a client in one window and drops you into the baseplate as your avatar. The Output shows both lines.

Three things in those six lines are pure Roblox:

1. `game` is the root of the data model. `game:GetService("Players")` fetches the Players service, which tracks who is connected. Always fetch services with `GetService`, never by name with `game.Players`: `GetService` works even if a service has been renamed and creates services that are not loaded yet.
2. `Players.PlayerAdded` is an *event* (Roblox's type for it is `RBXScriptSignal`). `:Connect(handler)` runs the handler every time the event fires.
3. The backtick string with `{player.DisplayName}` inside is Luau's string interpolation. Lua 5.x has nothing like it. Chapter 2 lists Luau's other additions.

Now stop the test, insert a **Part** into Workspace from the **Home** tab, and add a Script inside the part itself:

```lua
-- Studio · Workspace/Part/Spin
local RunService = game:GetService("RunService")

local part = script.Parent
part.Anchored = true

RunService.Heartbeat:Connect(function(deltaTime)
	part.CFrame = part.CFrame * CFrame.Angles(0, math.rad(90) * deltaTime, 0)
end)
```

`script` is a global that refers to the script object itself, so `script.Parent` is the part. `Heartbeat` fires once per frame after physics, passing the seconds since the last frame. Turning by 90 degrees times `deltaTime` gives a steady quarter turn per second whatever the frame rate. `CFrame` is Roblox's position-plus-rotation type; Chapter 10 explains it.

Scripts inside parts work, but they do not scale: a hundred spinning parts means a hundred scripts. Chapter 6 shows the structure real games use instead.

## 1.5 Testing modes

The **Test** tab has several ways to run your place:

- **Play** runs a server and one client together, with you as the player.
- **Run** runs only the server simulation, with no player. Useful for physics or AI.
- **Start** with a player count opens a server window and several client windows. Use it often: bugs that only appear with two players, such as one player's shop state leaking into another's, are common.

While a test runs, the Explorer shows the server's view or the client's view; the **Current: Client / Server** button switches between them. When something exists on the server but not the client (or the reverse), this button is how you see it. Many beginner bugs are in fact replication misunderstandings found this way.

Studio's debugger lets you set breakpoints by clicking in the editor's margin, step through code and watch variables. Learn it early; it beats sprinkling `print` calls.

## 1.6 Free models and safety

The Toolbox makes it tempting to drop in a finished sword or vehicle. Some free models contain hidden scripts that give their author admin powers in your game, insert their own purchase prompts, or call `require` on a remote module ID that can be changed later. Before you use a model:

- Search inside it for every `Script`, `LocalScript` and `ModuleScript` and read them.
- Be suspicious of `require(` followed by a number, of `getfenv`, and of long strings of gibberish.
- Prefer models from Roblox itself or creators you know.

Studio warns about scripts in inserted models; read the warning rather than clicking through it.

## 1.7 Creator Hub and the shape of a project

Studio is where you build; the **Creator Hub** at create.roblox.com is where you manage. There you set an experience's name, icon and thumbnails, create game passes and developer products, read analytics, manage collaborators and answer the Maturity & Compliance questionnaire. You will visit it in Chapters 17 and 21.

Your place file is saved to Roblox's cloud when you publish (**File ⟩ Publish to Roblox**) and can also be saved locally as an `.rbxl` file. Teams usually work in Team Create, where several people edit one cloud place at once, or keep scripts in Git as files and sync them into Studio with a tool such as Rojo (Chapter 19).

## 1.8 Setting up Shard Rush

Create a new Baseplate experience called *Shard Rush*. Build a simple arena: a large anchored floor part, four walls and a `SpawnLocation` in the middle. Make the walls transparent if you like; they only stop players running off.

Then create this skeleton of folders and scripts. You will fill them in over the coming chapters:

```text
ReplicatedStorage
  Shared            (Folder)   modules both sides use
  Remotes           (Folder)   RemoteEvents and RemoteFunctions
  Client            (Script, RunContext = Client)  client entry point
  Controllers       (Folder)   client modules
ServerScriptService
  Server            (Script)   server entry point
  Services          (Folder)   server modules
ServerStorage
  ShardTemplates    (Folder)   shard models the server clones
Workspace
  Arena             (Model)    floor, walls, spawn
  Shards            (Folder)   live shards go here
```

Studio does not let you set a script's `RunContext` before you insert it; insert a Script into ReplicatedStorage, then set **RunContext** to **Client** in its Properties. Chapter 6 explains why one client Script in ReplicatedStorage beats many LocalScripts scattered through Starter folders.

## 1.9 Studio settings worth changing on day one

A few minutes in **File ⟩ Studio Settings** (or the gear icon) saves hours later:

- **Script Editor ⟩ Format on paste and Format on type** keep indentation consistent.
- **Script Editor ⟩ Show whitespace** reveals mixed tabs and spaces, which confuse diffs.
- **Studio ⟩ Auto-save** protects local files; published places also keep a version history you can restore in the Creator Hub.
- **Beta Features** (File menu) lists features Roblox is testing. Try them in a throwaway place first; do not build a game on a beta that may change.
- **Script Analysis** (View menu) lists every type error and warning in the place at once, not just in the open script. Keep it empty: a warning you ignore today hides the one that matters tomorrow.

## 1.10 A first debugging habit

When something does not work, check three things before anything else:

1. **Is there an error in the Output?** Scroll up: the first error is usually the real one.
2. **Did the script run at all?** Put a `print` on its first line. A script in the wrong container (Chapter 6) silently never starts.
3. **Which side am I looking at?** Use the **Current: Client / Server** toggle. Something visible on the client but missing on the server (or the reverse) is a replication question, not a bug in the object.

Chapter 7 covers the debugger, error messages and logging properly.

## 1.11 Common mistakes

- **Editing a live game's place file during a test.** Changes made while a test is running are lost when you stop. Stop the test, then edit.
- **Using `game.Players` or `game.Workspace` instead of `GetService`.** It mostly works, until a service is not loaded yet or has been renamed.
- **Scripts inside every part.** It works for one spinning part and becomes unmanageable for a hundred. Learn tags early (Chapter 5).
- **Trusting free models.** Read every script inside before publishing.
- **Testing only alone.** Many bugs need two players; use **Start** with two or more.

## Exercises

1. Change the `Hello` script so that it also prints a goodbye message when a player leaves. (Hint: Players has a `PlayerRemoving` event.)
2. Make the spinning part bob up and down as it spins, by one stud either side of its starting height, once every two seconds.
3. Start a test with two players. In one client window, select a part in the Explorer and change its colour. Does the other client see the change? Does the server? Explain what you saw using section 1.2.
4. List three things a Roblox game cannot do that a downloadable PC game can, and for each say which part of the platform makes up for it, if any.
5. Turn on **Script Analysis** in a place that contains the two scripts from this chapter. Introduce a typo in a service name (`game:GetService("Playres")`). What does Script Analysis report, and what does the Output report when you run it?
6. Write the list of folders and scripts you would create for a simple obstacle course ("obby") with checkpoints and a timer, following the skeleton in section 1.8. Which parts are server-side and which client-side?
