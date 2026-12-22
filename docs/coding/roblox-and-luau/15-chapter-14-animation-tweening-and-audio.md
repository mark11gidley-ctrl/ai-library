# Chapter 14: Animation, tweening and audio


Motion and sound are what make a game feel alive. Roblox gives you three tools: `TweenService` for smoothly changing any property, the `Animator` for playing character animations made in the Animation Editor, and sound objects for music and effects. This chapter covers each, and where each should run.

## 14.1 Tweens

A *tween* changes one or more properties from their current values to target values over time, with an easing curve. Any numeric-like property can be tweened: numbers, `Vector3`, `CFrame`, `Color3`, `UDim2`, and more.

```lua
--!strict
-- Studio · opening a door with a tween
local TweenService = game:GetService("TweenService")

local door = workspace:WaitForChild("Arena"):WaitForChild("Door") :: BasePart
local closed = door.CFrame
local open = closed * CFrame.new(0, door.Size.Y, 0) -- slide up by its own height

local info = TweenInfo.new(
	0.8,                         -- duration in seconds
	Enum.EasingStyle.Quad,       -- curve shape
	Enum.EasingDirection.Out,    -- ease out: fast start, gentle stop
	0,                           -- repeat count (-1 repeats forever)
	false,                       -- reverses after each play
	0                            -- delay before starting
)

local openTween = TweenService:Create(door, info, { CFrame = open })
local closeTween = TweenService:Create(door, info, { CFrame = closed })

openTween:Play()
openTween.Completed:Wait()
task.wait(3)
closeTween:Play()
```

`Tween:Play()`, `Pause()` and `Cancel()` control it; `Completed` fires with the final `PlaybackState`. Starting a new tween on the same property overrides the old one, so you rarely need to cancel by hand.

Easing styles worth knowing: `Linear` (constant speed, mechanical), `Quad` and `Cubic` (natural), `Back` (overshoots slightly, playful), `Elastic` and `Bounce` (cartoonish), `Sine` (gentle, good for loops). `Exponential` and `Circular` are snappier.

**Where to tween.** A tween run on the server changes a replicated property, so the server sends updates many times a second for its whole length. For gameplay objects all players must agree on (a door that blocks a path), that is fine. For anything decorative, run the tween on each client: smoother (no network jitter) and free for the server. A common pattern is for the server to set the *final* state (the door is open) and clients to animate towards it.

Tweens cannot follow a moving target or chain complicated motion. For those, update properties yourself in a `PreRender` or `Heartbeat` handler with `Lerp`: `part.CFrame = part.CFrame:Lerp(target, 1 - math.exp(-10 * deltaTime))` moves smoothly towards a moving target at the same rate regardless of frame rate.

## 14.2 Character animation

Character animation uses three objects:

- An **`Animation`** instance holds an `AnimationId` such as `"rbxassetid://1234567890"`, pointing at an animation asset.
- The **`Animator`** inside a character's `Humanoid` (or inside an `AnimationController` for non-humanoid rigs) loads animations.
- **`Animator:LoadAnimation(animation)`** returns an **`AnimationTrack`**, which you play and stop.

```lua
--!strict
-- Studio · playing a one-shot animation on the local character
local Players = game:GetService("Players")

local celebrate = Instance.new("Animation")
celebrate.AnimationId = "rbxassetid://0000000000" -- replace with your uploaded animation's id

local function playCelebrate()
	local character = Players.LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if animator then
		local track = animator:LoadAnimation(celebrate)
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = false
		track:Play(0.2) -- fade in over 0.2 seconds
		track.Ended:Once(function()
			track:Destroy()
		end)
	end
end
```

Key facts:

- **Animations you play on a player's own character from their client replicate to everyone**, because the client owns the character. You do not need a remote to show other players your emote. Animations on objects the client does not own play only on that client.
- **Priority** decides which animation wins when several play at once: `Core` (lowest, the default walk and idle), `Idle`, `Movement`, `Action`, then `Action2` to `Action4`. An attack should be `Action` so it overrides walking.
- `track:Play(fadeTime, weight, speed)` and `track:AdjustSpeed(speed)` shape playback. `track.TimePosition` reads or sets where it is.
- **Animation events.** Put named markers on keyframes in the Animation Editor, then `track:GetMarkerReachedSignal("Hit"):Connect(...)` runs code at exactly that frame: the moment a sword connects, a footstep.
- Load a track once and reuse it rather than calling `LoadAnimation` every time you play.

Animations are made in Studio's **Animation Editor** (Avatar tab) on a rig, then published as assets. An animation plays only in experiences owned by the same user or group that owns the animation asset, so publish animations under the account or group that owns the game.

The default walk, run, jump and idle animations come from the `Animate` script Roblox puts in each character. To change them, replace the IDs in that script's `StringValue`s, or set them through the character's `HumanoidDescription`.

## 14.3 Sound

A `Sound` instance plays an audio asset:

| Property or method | Meaning |
| --- | --- |
| `SoundId` | `"rbxassetid://..."` of an uploaded or licensed audio asset |
| `Volume` | 0 to 10; 0.5 is the default |
| `Looped`, `PlaybackSpeed`, `TimePosition` | Looping, pitch-and-speed, position |
| `RollOffMinDistance`, `RollOffMaxDistance`, `RollOffMode` | How 3D sound fades with distance |
| `SoundGroup` | Which `SoundGroup` mixes it (for volume sliders) |
| `:Play()`, `:Stop()`, `:Pause()`, `:Resume()` | Control |
| `Ended`, `Loaded` | Events |

Where a sound lives decides how it sounds:

- **Inside a part or attachment**: 3D positional sound, louder when you are near.
- **In `SoundService` or in the interface**: 2D, the same everywhere. Music and interface clicks.

Sounds played from a server script are heard by everyone. Sounds played from a client script are heard only by that client. For a pickup sound only the collector should hear, play it on their client. For an explosion everyone should hear, play it on each client in response to the server's event, which is smoother than a server-played sound and keeps the server out of it.

Roblox also has a newer, modular audio system built from `AudioPlayer`, `AudioEmitter`, `AudioListener`, `AudioDeviceOutput` and effect instances joined by `Wire`s, which allows effects chains and voice processing. `Sound` remains simpler for most games, and this book uses it.

Audio assets must be uploaded to your account (or chosen from Roblox's licensed audio library in the Toolbox) and allowed for use in your experience. An asset another creator has not shared with you will not play.

## 14.4 Sound groups and settings

Put sounds into `SoundGroup`s (in `SoundService`) such as `Music` and `Effects`, and expose each group's `Volume` as a setting. Players expect to be able to turn music off; many play with their own music.

## 14.5 Shard Rush: sounds and music

Clients play a pickup chime and a rarer sparkle for epic shards, and loop background music that respects the player's saved setting. The setting lives in the profile (`settings.music`, Chapter 15) and replicates to the client as a player attribute, `MusicOn`:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/AudioController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local localPlayer = Players.LocalPlayer
local AudioController = {}

local function makeGroup(name: string, volume: number): SoundGroup
	local group = Instance.new("SoundGroup")
	group.Name = name
	group.Volume = volume
	group.Parent = SoundService
	return group
end

local function makeSound(id: string, group: SoundGroup, parent: Instance): Sound
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.SoundGroup = group
	sound.Parent = parent
	return sound
end

function AudioController.start()
	local effects = makeGroup("Effects", 0.8)
	local musicGroup = makeGroup("Music", 0.4)

	-- Replace these ids with audio you own or from the licensed library.
	local chime = makeSound("rbxassetid://0000000001", effects, SoundService)
	local sparkle = makeSound("rbxassetid://0000000002", effects, SoundService)
	local music = makeSound("rbxassetid://0000000003", musicGroup, SoundService)
	music.Looped = true

	Remotes.ShardCollected.OnClientEvent:Connect(function(who: Player, amount: number)
		if who ~= localPlayer then
			return
		end
		local sound = if amount >= 25 then sparkle else chime
		sound.PlaybackSpeed = 0.95 + math.random() * 0.1 -- slight variety
		SoundService:PlayLocalSound(sound)
	end)

	local function applyMusicSetting()
		local on = localPlayer:GetAttribute("MusicOn")
		if on == false then
			music:Stop()
		elseif not music.IsPlaying then
			music:Play()
		end
	end
	applyMusicSetting()
	localPlayer:GetAttributeChangedSignal("MusicOn"):Connect(applyMusicSetting)
end

return AudioController
```

`SoundService:PlayLocalSound` plays a sound for this client only without moving it, and lets the same sound overlap itself when several shards are collected in quick succession. The small random change in playback speed stops a repeated sound sounding mechanical.

The music toggle in the settings menu sends a request to the server, which updates `profile.settings.music` and the `MusicOn` attribute; the client reacts to the attribute. Changing only the client would work for this session but forget the choice next time.

## 14.6 Shard Rush: celebrating the winner

At the end of a round (Chapter 21), the server tells every client who won. Each client plays a celebration on its own character if it is the winner, and the animation replicates to everyone:

```lua
--!strict
-- Studio · RoundController: the winner celebrates
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local celebrate = Instance.new("Animation")
celebrate.AnimationId = "rbxassetid://0000000000" -- your published celebration

Remotes.RoundState.OnClientEvent:Connect(function(phase: string, winner: Player?)
	if phase ~= "ended" or winner ~= Players.LocalPlayer then
		return
	end
	local humanoid = winner.Character and winner.Character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if animator then
		local track = animator:LoadAnimation(celebrate)
		track.Priority = Enum.AnimationPriority.Action
		track:Play()
	end
end)
```

## 14.7 Procedural animation

Not every motion needs a keyframed animation. *Procedural* animation computes poses in code every frame:

- **Sine-wave motion** for bobbing, breathing, swaying (Shard Rush's shards, Chapter 10).
- **Springs** for motion that overshoots and settles: a camera that lags slightly behind, a menu that bounces into place. A critically damped spring follows a target smoothly without the fixed duration of a tween.
- **Inverse kinematics.** Roblox's `IKControl` instance bends a chain of joints so an end part reaches a target: a hand onto a door handle, feet planted on uneven ground, a head looking at a point. Set its `Type` (`Transform`, `Position`, `Rotation`, `LookAt`), `ChainRoot`, `EndEffector` and `Target`, and it blends with playing animations through its `Weight`.

A small spring, useful for anything that should chase a target gently:

```lua
--!strict
-- Runs in any Luau
-- A damped spring on one number. Call step(dt) every frame; read .position.
local function newSpring(initial: number, stiffness: number, damping: number)
	local spring = { position = initial, velocity = 0, target = initial }
	function spring.step(dt: number)
		local force = (spring.target - spring.position) * stiffness - spring.velocity * damping
		spring.velocity += force * dt
		spring.position += spring.velocity * dt
	end
	return spring
end

local s = newSpring(0, 120, 2 * math.sqrt(120)) -- critically damped: no overshoot
s.target = 10
for _ = 1, 60 do s.step(1 / 60) end
print(string.format("%.2f", s.position)) -- close to 10 after one simulated second
```

For stability at low frame rates, step springs in small fixed increments (several substeps per frame) rather than one large step.

## 14.8 Camera effects

Camera shake, field-of-view kicks and smooth zooms sell impact. They are client-only:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/CameraShake (client)
local RunService = game:GetService("RunService")

local CameraShake = {}
local intensity = 0

function CameraShake.shake(amount: number)
	intensity = math.max(intensity, amount)
end

function CameraShake.start()
	RunService:BindToRenderStep("CameraShake", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if intensity <= 0.001 then
			intensity = 0
			return
		end
		local camera = workspace.CurrentCamera
		local t = os.clock() * 25
		local offset = CFrame.Angles(
			math.noise(t, 0) * intensity * 0.05,
			math.noise(0, t) * intensity * 0.05,
			0
		)
		camera.CFrame *= offset
		intensity *= math.exp(-6 * dt) -- fade out
	end)
end

return CameraShake
```

Binding at `Enum.RenderPriority.Camera.Value + 1` runs the shake right after Roblox's camera scripts position the camera each frame, so the shake is added on top instead of being overwritten. `math.noise` gives smooth randomness instead of jitter. Offer a setting to turn shake off: some players get motion sick.

## 14.9 Common mistakes

- **Tweening decorations on the server.** It costs replication for every client. Tween on clients.
- **Loading animations every time you play them.** Load once per character, keep the track, and call `Play` again.
- **Forgetting priorities.** An attack animation left at `Core` priority is hidden by walking.
- **Animations owned by the wrong account.** An animation published by you will not play in a game owned by your group. Publish under the game's owner.
- **Playing sounds on the server for one player's feedback.** Play client feedback on the client.
- **Not stopping looped sounds and animations** when their object is removed; use a cleanup object (Chapter 18).

## Exercises

1. Write a client function `pulse(part: BasePart)` that tweens a part's `Size` up by 20% and back again, forever, with `Sine` easing. Why should this run on the client?
2. Make the shop window from Chapter 13 slide in from the bottom of the screen when it opens and slide out when it closes, using one tween each way.
3. Add an animation marker named `"Stomp"` to a celebration animation and, when it is reached, play a thud sound at the character's feet that everyone nearby hears. Which machine plays the sound?
4. Add a volume slider (a draggable bar) for the `Effects` sound group. Save the value in the profile, using a remote the server validates as a number between 0 and 1.
5. A teammate plays footstep sounds from a server script inside each character. List the problems this causes and describe a better design.
6. Use the spring from section 14.7 to make the shard counter's number "roll" smoothly up to the new value instead of jumping, while the pop animation from Chapter 13 still plays.
7. Shake the camera lightly for the local player whenever they collect an epic shard, and add a `CameraShake` setting (on by default) saved in the profile.
