# Chapter 11: Audio and user interface


Sound tells the player what happened before their eyes catch up, and the interface tells them where they stand. In a browser game both have one firm rule each: audio cannot start until the player interacts with the page, and interface text and menus are best built in HTML on top of the canvas, not inside WebGL.

## 11.1 The autoplay rule

Browsers block sound until the user has interacted with the page. Chrome has applied this to the Web Audio API since Chrome 71: an `AudioContext` created before a user gesture starts in the `"suspended"` state, and you must call `resume()` from a click, tap or key press ([Chrome’s autoplay policy](https://developer.chrome.com/blog/autoplay)). Safari and Firefox behave similarly, and on iOS a suspended context must be resumed inside the gesture handler itself.

The practical consequence for every web game: a title screen with a Play button. The click on that button unlocks audio, requests pointer lock and starts the game, all in one gesture. Scrap Arena’s `play` function does exactly that, in that order, with the `await sfx.unlock()` first so the resume runs while the browser still counts it as part of the click.

## 11.2 Sound effects without sound files

The Web Audio API is a graph: sources (oscillators, decoded audio buffers, noise) flow through processing nodes (gain, filters, panners) to the output. You can synthesise many classic game sounds directly, with no files to download:

```ts
/**
 * Synthesised sound effects with the Web Audio API: no audio files to download.
 * Browsers start an AudioContext "suspended" until a user gesture, so call unlock() from a click or key press.
 */
export class Sfx {
  private ctx: AudioContext | null = null;
  private master: GainNode | null = null;
  private noise: AudioBuffer | null = null;
  volume = 0.5;

  async unlock(): Promise<void> {
    if (!this.ctx) {
      this.ctx = new AudioContext();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.volume;
      this.master.connect(this.ctx.destination);
      // One second of white noise, reused for shots and explosions.
      const buf = this.ctx.createBuffer(1, this.ctx.sampleRate, this.ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      this.noise = buf;
    }
    if (this.ctx.state === 'suspended') await this.ctx.resume();
  }

  setVolume(v: number): void {
    this.volume = v;
    if (this.master && this.ctx) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.05);
  }

  private envelope(peak: number, attack: number, decay: number): GainNode {
    const ctx = this.ctx!;
    const g = ctx.createGain();
    const t = ctx.currentTime;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay);
    g.connect(this.master!);
    return g;
  }

  shoot(): void {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    osc.type = 'square';
    osc.frequency.setValueAtTime(880, t);
    osc.frequency.exponentialRampToValueAtTime(110, t + 0.12);
    osc.connect(this.envelope(0.25, 0.005, 0.12));
    osc.start(t);
    osc.stop(t + 0.15);
  }

  explosion(): void {
    if (!this.ctx || !this.noise) return;
    const t = this.ctx.currentTime;
    const src = this.ctx.createBufferSource();
    src.buffer = this.noise;
    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(2000, t);
    filter.frequency.exponentialRampToValueAtTime(60, t + 0.6);
    src.connect(filter).connect(this.envelope(0.8, 0.01, 0.6));
    src.start(t);
    src.stop(t + 0.7);
  }

  pickup(): void {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    [660, 880, 1320].forEach((f, i) => {
      const osc = this.ctx!.createOscillator();
      osc.type = 'triangle';
      osc.frequency.value = f;
      const g = this.ctx!.createGain();
      g.gain.setValueAtTime(0.0001, t + i * 0.07);
      g.gain.exponentialRampToValueAtTime(0.2, t + i * 0.07 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.07 + 0.2);
      osc.connect(g).connect(this.master!);
      osc.start(t + i * 0.07);
      osc.stop(t + i * 0.07 + 0.25);
    });
  }
}
```

This class type-checks and builds; audio cannot be heard in the writing environment, so it was not run (see the preface). How each sound is made:

- **Shot:** a square wave whose pitch falls from 880 Hz to 110 Hz in 0.12 s. The falling pitch is the classic arcade “pew”.
- **Explosion:** white noise through a low-pass filter whose cut-off falls from 2,000 Hz to 60 Hz, so the bang starts bright and rumbles away.
- **Pickup:** three quick triangle-wave notes rising in pitch, an arpeggio that reads as “reward” in almost every game.

The envelope ramps volume exponentially from near zero to a peak and back. Exponential ramps cannot start or end at exactly zero, hence the 0.0001. Starting a sound at full volume instantly causes an audible click; a 5 millisecond attack removes it. Every node plays once and is then collected by the garbage collector, which the Web Audio API is designed for; there is no need to pool oscillators. All sounds go through one `master` gain node, so the volume setting changes everything at once, smoothly via `setTargetAtTime` to avoid clicks.

## 11.3 Sound files

For real recorded sounds and music, load files and decode them once into `AudioBuffer`s with `ctx.decodeAudioData(arrayBuffer)`, then play each with a new `AudioBufferSourceNode`. Choose formats for support and size:

| Format | Browser support | Use for |
| --- | --- | --- |
| MP3 | Universal | Music and effects when you want one file that works everywhere |
| AAC in .m4a | Universal in current browsers | A good alternative to MP3 at the same bitrate |
| Opus in .webm or .ogg | Chromium and Firefox; check Safari with `canPlayType` before relying on it | Best quality per byte; serve with an MP3 fallback |
| WAV | Universal | Development only: uncompressed and large |

Keep effects short and mono, and music at 96 to 128 kbit/s. Decoded audio is uncompressed in memory: a three-minute stereo track at 48 kHz decodes to about 69 MB (66 MiB) of 32-bit floating-point samples, so stream long music through an `<audio>` element connected with `createMediaElementSource` instead of decoding it whole.

## 11.4 Positional audio in three.js

Three.js wraps Web Audio with classes that tie sounds to objects in the scene: an `AudioListener` (your ears, usually attached to the camera) and `PositionalAudio` (a sound that gets quieter with distance and pans left and right as the source moves around you):

```ts
// Chapter 11: positional sound attached to 3D objects with three.js's audio wrappers.
import * as THREE from 'three';

export async function attachEngineHum(camera: THREE.Camera, mech: THREE.Object3D, url: string) {
  const listener = new THREE.AudioListener(); // wraps one AudioContext; usually a child of the camera
  camera.add(listener);
  const buffer = await new THREE.AudioLoader().loadAsync(url);
  const hum = new THREE.PositionalAudio(listener);
  hum.setBuffer(buffer);
  hum.setLoop(true);
  hum.setRefDistance(4); // full volume within 4 m
  hum.setRolloffFactor(1.5);
  hum.setDistanceModel('inverse');
  mech.add(hum);
  return {
    listener,
    hum,
    /** Call from a click/keydown handler: the AudioContext starts suspended until a user gesture. */
    async start() {
      if (listener.context.state === 'suspended') await listener.context.resume();
      if (!hum.isPlaying) hum.play();
    },
  };
}
```

Because the sound is a child of the mech and the listener a child of the camera, three.js updates the Web Audio panner’s position and orientation every frame automatically. Use positional audio for things the player should locate: enemy engines, gunfire from off-screen, a pickup’s hum. Keep interface sounds and music non-positional (`THREE.Audio`), or they will pan oddly as the camera turns. Each `PositionalAudio` runs an HRTF or equal-power panner, which costs CPU, so cap how many play at once and drop the quietest.

## 11.5 Mixing for clarity

A chaotic fight with every sound at full volume becomes noise. Three habits keep the mix readable:

1. **Buses.** Route sound effects, music and interface sounds through separate gain nodes into the master, so each has its own volume slider in settings.
2. **Priority.** Limit simultaneous instances of the same sound (no more than four shots at once) and give important sounds (the player taking damage, a low-health warning) a reserved slot.
3. **Ducking.** Lower the music gain briefly under big events, such as the player’s mech being destroyed, so the moment lands.

When the game pauses, call `ctx.suspend()` to silence everything at once and save battery, and `resume()` when play continues.

## 11.6 The interface as HTML

Text, buttons, sliders, menus and layout are things the browser already does superbly, with accessibility, localisation, high-resolution text and input handling built in. Drawing them inside WebGL means reimplementing all of that. So most three.js games draw their interface as ordinary HTML on top of the canvas:

```ts
/**
 * HTML overlay for the HUD and menus. The DOM is better than WebGL at text, layout and accessibility,
 * so 3D games on the web usually draw UI as ordinary HTML on top of the canvas.
 */
export class Hud {
  private health: HTMLDivElement;
  private stats: HTMLDivElement;
  private panel: HTMLDivElement;
  private title: HTMLHeadingElement;
  private body: HTMLParagraphElement;
  private button: HTMLButtonElement;
  private lastHealth = -1;

  constructor(root: HTMLElement) {
    root.innerHTML = `
      <div class="crosshair"></div>
      <div class="stats"></div>
      <div class="bar"><div></div></div>
      <div class="panel"><div><h1></h1><p></p><button type="button"></button></div></div>`;
    this.health = root.querySelector('.bar > div')!;
    this.stats = root.querySelector('.stats')!;
    this.panel = root.querySelector('.panel')!;
    this.title = root.querySelector('.panel h1')!;
    this.body = root.querySelector('.panel p')!;
    this.button = root.querySelector('.panel button')!;
  }

  /** Only touch the DOM when a value changed: layout work every frame is a common hidden cost. */
  setHealth(health: number, max: number): void {
    if (health === this.lastHealth) return;
    this.lastHealth = health;
    this.health.style.width = `${(100 * health) / max}%`;
  }

  setStats(text: string): void {
    if (this.stats.textContent !== text) this.stats.textContent = text;
  }

  showPanel(title: string, body: string, buttonLabel: string, onClick: () => void): void {
    this.title.textContent = title;
    this.body.textContent = body;
    this.button.textContent = buttonLabel;
    this.button.onclick = onClick;
    this.panel.classList.remove('hidden');
    this.button.focus();
  }

  hidePanel(): void {
    this.panel.classList.add('hidden');
  }
}
```

The stylesheet places the overlay over the canvas and, crucially, sets `pointer-events: none` on it so clicks pass through to the game, re-enabling them only on the menu panel:

```css
body { user-select: none; -webkit-user-select: none; font-family: system-ui, sans-serif; }
#hud { position: fixed; inset: 0; pointer-events: none; color: #e8f0ff; }
#hud .bar { position: absolute; left: 24px; bottom: 24px; width: 240px; height: 14px;
  background: #0008; border: 1px solid #fff4; border-radius: 4px; overflow: hidden; }
#hud .bar > div { height: 100%; background: linear-gradient(90deg, #ff5a36, #ffc845); }
#hud .stats { position: absolute; left: 24px; bottom: 48px; font-size: 14px; text-shadow: 0 1px 2px #000; }
#hud .crosshair { position: absolute; left: 50%; top: 50%; width: 6px; height: 6px;
  margin: -3px 0 0 -3px; border-radius: 50%; background: #fff; opacity: .8; }
#hud .panel { position: absolute; inset: 0; display: grid; place-items: center;
  background: #000a; pointer-events: auto; text-align: center; }
#hud .panel button { font-size: 18px; padding: 10px 28px; margin-top: 12px; cursor: pointer; }
#hud .hidden { display: none; }
```

The rules that make an HTML interface fast and pleasant in a game:

- **Write to the DOM only when values change.** Setting `style.width` or `textContent` every frame triggers style and layout work even when nothing visible changed. `setHealth` and `setStats` compare before writing.
- **Use `textContent`, never `innerHTML`, for dynamic text.** A player name containing `<img onerror=...>` inserted with `innerHTML` runs script. `textContent` treats everything as text.
- **Disable text selection** with `user-select: none` on the body, or fast clicking selects interface text. CrazyGames’ requirements ask for this on mobile.
- **Animate with CSS transforms and opacity,** which the browser can composite without layout, rather than `left`, `top`, `width` or `height` where possible.
- **Keep the menu keyboard-accessible.** Real `<button>` elements are focusable and respond to Enter and Space for free. `showPanel` focuses the button so a player can press Enter to start.

## 11.7 Interface in the world

Some interface belongs in 3D space: enemy health bars, name tags, waypoint markers. Three options:

| Technique | How | Good for |
| --- | --- | --- |
| `CSS2DRenderer` (addon) | Positions real HTML elements over 3D points each frame | Labels and name tags with crisp text; a few dozen at most |
| `Sprite` with a `SpriteMaterial` | A camera-facing quad in the scene | Many markers, health bars drawn with a texture or canvas |
| Instanced quads with a shader | One draw call for hundreds of bars | Large battles |

Project a world position to the screen yourself with `vector.project(camera)`, which yields normalised device coordinates, then convert to pixels. That is all `CSS2DRenderer` does internally, and doing it by hand lets you clamp off-screen markers to the screen edge with an arrow pointing toward the target.

## 11.8 Menus, pause and settings

A game needs a title screen, a pause screen and a game-over screen at minimum. Scrap Arena uses one panel for all three, driven by the game state (Chapter 12). Pause whenever pointer lock is lost, because that means the player pressed Escape or switched windows. Save settings (volume, sensitivity, invert Y, graphics quality, key bindings) as JSON in `localStorage`, and load them before the first frame. Read stored values defensively, because a player may have an old or corrupted entry.

## Exercises

1. Add a low-health warning: when health drops below 25 percent, play a repeating two-tone beep every 0.8 s and pulse the health bar with a CSS animation.
2. Add music on its own gain bus with a separate volume slider, streamed through an `<audio>` element with `createMediaElementSource`.
3. Give each drone a looping positional hum using `PositionalAudio`, and limit playback to the four nearest drones.
4. Build a settings panel with sliders for master volume, mouse sensitivity and bloom strength, saved to and restored from `localStorage`.
