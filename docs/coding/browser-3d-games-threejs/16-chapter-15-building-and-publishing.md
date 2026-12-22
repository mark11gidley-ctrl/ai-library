# Chapter 15: Building and publishing


A browser game is published the moment a static folder of files is online. This chapter takes Scrap Arena from source to a production build, then to three homes: itch.io, the easiest place to share an indie game; GitHub Pages, free hosting tied to your repository; and web game portals such as CrazyGames and Poki, which bring an audience and revenue but set requirements.

## 15.1 The production build

```bash
$ npm test
$ npm run build
$ npm run preview
```

`npm run build` runs `tsc` and then `vite build`, which bundles, minifies and tree-shakes the code, copies `public/` into `dist/`, and gives every JavaScript and CSS file a content hash in its name, such as `index-ByFtjuUx.js`. The hash changes whenever the file’s content changes, so players’ browsers can cache files forever and still get updates: only `index.html`, which is small, needs to be fetched fresh. `npm run preview` serves `dist/` locally at `http://localhost:4173`. Always play the preview before uploading; the development server hides some problems that only appear in a build.

Scrap Arena’s `dist/` on 21 December 2026 held exactly four files: `index.html` and three files in `assets/`. Zipped for upload, it was 1.8 MB.

## 15.2 The pre-flight checklist

Most failed uploads come from the same few mistakes. Check each before publishing anywhere:

| Check | Why it matters | How |
| --- | --- | --- |
| Relative paths everywhere | itch.io, portals and GitHub project pages serve your game from a sub-folder, so `/assets/...` breaks | `base: './'` in Vite, and `./` paths for files in `public/` |
| File name case matches exactly | Your computer may ignore case; web servers do not. `Mech.glb` and `mech.glb` are different files online | Keep all asset names lower-case |
| No external requests you don’t control | Portals block them; third-party CDNs go down | Bundle fonts, decoders and libraries; copy Draco and Basis decoders into `public/` |
| Works without `localStorage` | Private browsing and some embeds restrict it | Wrap storage calls in `try`/`catch` |
| Audio starts after a click | Autoplay policy (Chapter 11) | A Play button that unlocks audio |
| Scales to any size | Embeds and portals use various frame sizes | Resize from the canvas size (Chapter 2) |
| Pause on focus loss | Players switch tabs; portals show ads | Pause on `pointerlockchange` and `visibilitychange` |
| Debug tools off | Stats panels and cheat keys leak into builds | Guard them with `import.meta.env.DEV` |
| Credits and licences | Asset licences often require attribution | A credits screen and a `CREDITS.md` |

`import.meta.env.DEV` is replaced by `true` in the development server and `false` in builds, and the minifier removes code behind `if (import.meta.env.DEV)` entirely, so debug code costs nothing in the shipped game.

## 15.3 Publishing on itch.io

itch.io hosts HTML5 games for free, plays them in the page, and lets you set a price or accept donations. Its [HTML5 documentation](https://itch.io/docs/creators/html5) sets these limits for an uploaded zip (checked December 2026):

| Limit | Value |
| --- | --- |
| Entry point | A file named `index.html` at the top level of the zip |
| Files after extraction | No more than 1,000 |
| Total extracted size | No more than 500 MB |
| Largest single file | 200 MB |
| Path length | 240 characters, including folders |
| File names | Case-sensitive, UTF-8 |

Zip the *contents* of `dist/`, not the folder itself, so `index.html` is at the top level of the zip:

```bash
$ cd dist
$ zip -r ../scrap-arena.zip .
$ cd ..
```

Listing the resulting zip shows `index.html` and `assets/` at its root, which is what itch.io requires. Then:

1. Create a new project on itch.io and set **Kind of project** to **HTML**.
2. Upload the zip and tick **This file will be played in the browser**.
3. Under embed options choose **Embed in page** with a viewport size such as 1280 by 720, or **Click to launch in fullscreen**. Turn on the **Fullscreen button**. Leave **Click to Play** on: the itch.io docs warn that games which start automatically may have audio muted, and the click gives your game its user gesture.
4. Tick **Mobile friendly** only if you have touch controls.
5. Add a cover image, screenshots, a short description, controls and tags, then save as a draft and play-test the page yourself before making it public.

For regular updates, use **butler**, itch.io’s command-line uploader, which sends only the bytes that changed. The [butler documentation](https://itch.io/docs/butler/pushing) gives the form `butler push directory user/game:channel`:

```bash
$ butler login
$ butler push dist yourname/scrap-arena:html5 --userversion 1.0.1
```

After the first push, mark the channel as playable in the browser on the project’s edit page. From then on, one command publishes a new version.

## 15.4 Publishing on GitHub Pages

GitHub Pages serves a static site from a repository for free. Vite’s [static deployment guide](https://vite.dev/guide/static-deploy) gives a GitHub Actions workflow that builds and deploys on every push to `main`. Save it as `.github/workflows/deploy.yml`:

```yaml
# Simple workflow for deploying static content to GitHub Pages
name: Deploy static content to Pages

on:
  # Runs on pushes targeting the default branch
  push:
    branches: ['main']

  # Allows you to run this workflow manually from the Actions tab
  workflow_dispatch:

# Sets the GITHUB_TOKEN permissions to allow deployment to GitHub Pages
permissions:
  contents: read
  pages: write
  id-token: write

# Allow one concurrent deployment
concurrency:
  group: 'pages'
  cancel-in-progress: true

jobs:
  # Single deploy job since we're just deploying
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - name: Set up Node
        uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
        with:
          node-version: lts/*
          cache: 'npm'
      - name: Install dependencies
        run: npm ci
      - name: Build
        run: npm run build
      - name: Setup Pages
        uses: actions/configure-pages@45bfe0192ca1faeb007ade9deae92b16b8254a0d # v6.0.0
      - name: Upload artifact
        uses: actions/upload-pages-artifact@fc324d3547104276b827a68afc52ff2a11cc49c9 # v5.0.0
        with:
          # Upload dist folder
          path: './dist'
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5.0.1
```

The actions are pinned to full commit hashes, as Vite’s guide does: a hash cannot be moved to point at different code later, which protects your build from a compromised tag. Two settings complete the setup:

1. In the repository, go to **Settings**, then **Pages**, and set **Source** to **GitHub Actions**.
2. Set Vite’s `base`. A project site lives at `https://<user>.github.io/<repo>/`, so Vite’s guide recommends `base: '/<repo>/'`. Scrap Arena’s `base: './'` also works there, and keeps the same build working on itch.io and portals.

Push to `main`, and the Actions tab shows the build; a minute later the game is live. Two cautions: a Pages site is public even when the source is in a private repository on plans that allow that, and the `npm test` step is worth adding before the build so a broken commit never deploys.

## 15.5 Web game portals

Portals such as CrazyGames and Poki bring millions of players and share advertising revenue, in exchange for meeting their technical requirements and integrating their SDK. Their rules change, so read each portal’s current developer documentation before you build for it. As of December 2026:

**CrazyGames** ([technical requirements](https://docs.crazygames.com/requirements/technical/)):

| Requirement | Value |
| --- | --- |
| Total size | 250 MB maximum |
| File count | 1,500 files maximum |
| Initial download | 50 MB maximum; 20 MB or less to be eligible for the mobile homepage. With the SDK, measured up to the first gameplay-start event |
| Browsers | Chrome and Edge expected; games that do not work well on Safari are disabled there |
| Low-end devices | Games are disabled on ChromeOS if they don’t run smoothly on a 4 GB RAM device |
| Input | Mouse, keyboard, and touch if mobile is supported |
| SDK | A basic launch needs the gameplay-start event; a full launch adds gameplay start and stop events and other modules |

**Poki** ([working with Poki](https://developers.poki.com/guide/working-with-poki), [requirements](https://developers.poki.com/guide/requirements-quality)) hand-picks games and asks for web exclusivity: you cannot publish the same game on other web portals, though Steam, app stores and consoles remain yours. Players who reach your game through your own links earn you 100 percent of the revenue, and those who arrive through Poki are split 50/50. Its quality requirements include loading in under 10 seconds, a 16:9 layout that scales to fill the frame, calling `gameplayStart()` on the player’s first input and `gameplayStop()` on any pause or interruption, muting audio during ads, wrapping `localStorage` in `try`/`catch`, bundling all external resources, and supporting Escape or Space to pause.

Portal SDKs share a pattern that fits the architecture of this book neatly. The SDK wants to know when gameplay starts and stops, so it can show adverts at natural breaks. Scrap Arena already has those moments as state changes and events, so an adapter in the platform layer is all it takes:

```ts
// In main.ts, with a portal's SDK loaded (names vary by portal):
game.events.on('player:died', () => portal.gameplayStop());
// in play():        portal.gameplayStart();
// on pause:         portal.gameplayStop();
```

Keep the SDK calls in `main.ts` behind a small interface, so the same build can target several portals (where exclusivity allows) and itch.io with no SDK at all. Scrap Arena’s 1.8 MB zip sits comfortably inside every portal’s size limits.

## 15.6 After launch

- **Collect crashes.** Add a `window.addEventListener('error', ...)` and `unhandledrejection` handler that reports the message and browser to a simple endpoint or an error-tracking service. If you collect any personal data, show a privacy notice, as portals require.
- **Watch the numbers that matter.** Time to first frame, the share of players who press Play, average session length and the wave players reach tell you more than total visits.
- **Version visibly.** Show the version in a corner of the title screen, injected at build time with Vite’s `define` option, so bug reports say which build they came from.
- **Iterate in public.** itch.io devlogs and a short changelog bring returning players.

## 15.7 Release checklist

1. `npm test` passes and `npm run build` succeeds with no type errors.
2. The preview build plays from title to game over in Chrome, Firefox and Safari, on desktop and on a phone if you support it.
3. Load time is measured on a throttled connection, with something on screen within a second.
4. Frame rate holds on the weakest machine you have.
5. Audio starts on the Play click; the game pauses on focus loss and resumes cleanly.
6. Debug keys and panels are gone from the build.
7. The zip has `index.html` at its root and lower-case file names.
8. Credits list every third-party asset and its licence.
9. Page text, controls, screenshots and a cover image are ready.
10. The version number is bumped and tagged in Git.

## Exercises

1. Publish Scrap Arena on itch.io as a draft with Embed in page at 1280 by 720, and play it in the itch.io page. Then push an update with butler and confirm only the changed files were uploaded.
2. Set up the GitHub Pages workflow for your own copy, adding an `npm test` step before the build so a failing test stops the deployment.
3. Write a `Portal` interface with `gameplayStart`, `gameplayStop` and `loadingFinished`, a no-op implementation for itch.io, and wire it into `main.ts`.
4. Add a `visibilitychange` listener that pauses the game when the tab is hidden, and verify that the fixed-step loop does not try to catch up when you return.
