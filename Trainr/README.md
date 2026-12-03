# Trainr site

Served at https://jerichomagallanes.github.io/Trainr/ from this folder, so the
address the apps and both store listings link to never depends on a repository
name. Plain files: this repository has `.nojekyll`.

- `index.html` is the landing page; edit it directly.
- `privacy-policy.html` and `terms-of-use.html` are rendered from the markdown
  in `src/`. Edit the markdown, then re-render the body with
  `npx --yes marked --gfm -i src/<name>.md -o /tmp/body.html` and paste it
  between `<main>` and `</main>`; the head, header and footer are the same on
  both pages. Bump the "Last updated" date in the markdown.
- `assets/` holds the self-hosted fonts (OFL files beside them), the store
  badges, the screenshots, the link-preview image and `clips/`: the six
  feature videos (MP4 H.264 at 660 px, 24 fps, with a WebP poster each;
  no WebM: iOS Safari picks it and never starts playing). `og.png` is the
  App Store panorama (cards 1–3 side by side) scaled to 1200 px wide and
  cropped from y 56 to 686.
- Re-recording a clip: append `src/ClipTests.swift.txt` to
  `TrainrUITests/OnboardingFlowTests.swift` in a throwaway checkout of the
  iOS repo (it is never committed there), `xcodebuild build-for-testing` for
  the iPhone 17 Pro Max simulator with the status bar set to 9:41, then
  `src/record-clips.sh testClipPlan plan` and so on. The script records the
  simulator with `simctl io recordVideo` while the test drives the app with
  deliberate pauses, and prints `MARK` timestamps. The session clip needs a
  `storeDay` fixture appended to the app's fixtures in the same checkout
  (the snippet is above the test), so today is a strength day with last
  week's numbers beside it.
- Cutting: on a busy Mac the recorder starts seconds late, so the marks drift
  from the video and a cut by marks can end on the home screen. Since 2.1
  the clips are cut by what is on screen: `python3 src/squeeze.py raw.mp4
  start end out.mp4 poster.webp [hold] [final]` keeps every frame with
  motion, holds each still screen for about a second and the last one a
  little longer, so the UI test's waits disappear without a jump. Pick
  `start` and `end` from the raw (ffmpeg's `select='gt(scene,0.012)'`
  lists the changes); end before the app quits. `src/cut-clips.sh` is the
  2.0 cut by marks, still right for the setup clip.
- The Adjust clip needs the on-device model on the host (`TRAINR_MODEL`,
  the GGUF from the app's own download URL). Record it on an iOS 27
  simulator (`UDID=... src/record-clips.sh`): on the iOS 26.2 simulator the
  app keeps running after the read but stops being drawn, and the recording
  shows the home screen. Keep the note about time only; a note that
  mentions pain goes to the pain screen, not a shorter workout, and ask for
  less time than the session has left. The 2.1 clip is four segments joined
  before the squeeze: the workout screen to the note, the typing at 8×
  (the test types one key at a time), a moment of "Reading your note", then
  the read to "Adjusted for today". The progress clip drags a session onto
  another day; a completed day blocks any drag across it, so drop onto an
  unfinished one.
- Motion: the page has a small reveal system (blocks rise in once, children
  staggered), clips that play only while on screen and restart from their
  first frame when they come in, a nav that firms up after the first scroll,
  a hero fan that drifts and tilts with the pointer on desktop, and hover
  lifts on buttons, badges, cards and the feature phones. Everything is
  opacity/transform only, hidden states exist only when JavaScript runs
  (`html.js`), and `prefers-reduced-motion` turns all of it off.
- `src/check-page.mjs <url> <outdir>` drives headless Chrome over CDP as a phone
  and a desktop: reports reveal states and whether each clip plays when
  scrolled in, and saves screenshots. Needs Node 22+ and Google Chrome.
