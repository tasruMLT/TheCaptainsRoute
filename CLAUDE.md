# Harbour Run: desktop and Android stay in step

The Android app (`android/`) is a WebView wrapper that runs the same game files as the desktop
version (`index.html`, `game.js`, `render3d.js`, `audio.js`, `style.css`, `assets/`, `vendor/`).

- **Every desktop change must reach the Android app**, unless the change is specific to one
  platform. After any game change:
  1. make the change in the shared files (never in a copy under `android/`);
  2. if it adds a control or menu action that needs a keyboard or mouse, give it a touch path too
     (touch UI turns on for `pointer: coarse` or `IS_ANDROID_APP`);
  3. rebuild the APK: `powershell -NoProfile -ExecutionPolicy Bypass -File android\build-apk.ps1`
     (output `dist\HarbourRun-<version>-debug.apk`) and say so in the reply.
- New top-level `.html/.css/.js/.json` files and anything under `assets/` or `vendor/` are copied
  into the APK automatically (`copyWebFiles` in `android/build.gradle`). A new desktop-only file
  must be added to that task's `exclude` list; a new folder must be added to its `include` list.
- **Platform-specific changes stay on their platform:** Android-only behaviour is gated by
  `IS_ANDROID_APP` (or lives in `android/`); desktop-only behaviour (e.g. the service worker,
  `serve.js`) stays out of the app.
- Bump `GAME_VERSION` in `game.js` with every change; the app's version follows it.
- Player 2 has no touch controls on purpose (Android 2-player is planned as two networked phones).

# Hidden places (standing rule)

Hidden places (Harbour B, waterfalls, hidden creeks, a village or pilot camp the player must find,
map edges, anything not yet sighted) are never given away. Before any change to game, mission,
story, UI, briefing, chart, radar, navigator or dialogue text, verify that it reveals no hidden
place: no name, label, map mark, chart line, bearing, course, coordinates, or description that
points at it.

- **Tips are allowed**, but they must be indirect hints about how to search, not references to a
  specific place or a sighting ("Some creeks are blind" is fine; "the winch is up the creek to the
  north-west" is not).
- If a change could reveal a hidden place, do not ship it. Remove or reword it, then say so in
  the reply.
- Story text (the story log, intros, outros, site messages) follows the same rule.

# Ropes (standing rule)

Every rope in the 3D view, existing or new (mooring and tow lines, rigging, coils, tackles,
lanyards), is textured laid rope that lies naturally. Never draw one as a plain cylinder, box,
tube or line. All the helpers are in `render3d.js`:

- Shape: `ropeGeometry` (twisted three-strand outline) with a rope material: `hempMat`,
  `tarredMat` (standing rigging), `runningMat`, or `M.cord` inside a bridge.
- Lie: `ropeCurve(a, b, { sag, kink, floor })` between two fixings, `ropeCoil` for spare rope.
  It is rarely dead straight, rests on water or stone instead of passing through it, and both
  ends are made fast to something solid, never left in mid-air or run through a hull.
- Ropes are heavy and stiff, on every vessel: a made-fast line runs straight with a shallow
  belly (no sideways wiggle, kink or swing) and moves because the ship moves. Only slight
  stirring elsewhere: `sway` (and `spans`) in the `ropeGeometry` list for ropes built into a
  model; a faint `swing` on the tow rope.
- A rope is one unbroken piece: one curve from its inboard end to its far fixing, never two
  tubes that must meet. `ropeCurve` never moves its two ends. Check close-ups at the holes.
- A line goes aboard through a hole or opening, never against bare plating: `hawseHole` on
  code-built hulls; a new modelled ship needs a mooring deck in its Blender script with the
  accommodation above it, and its leads listed in `render3d.js` (see `mooring_leads` in
  `tools/cruise_model.py` and `CRUISE_LEADS`).
- A mooring line stays outside the hull (its lead's place on the hull sees to that; check every
  ship, both ways round) and on top of the quay (`floor`). A line let go is hauled aboard in
  tangling loops (`haulCurves`, held outside the hull by `keep`), never just removed. Moored
  ships have five lines, the first a long head line (`MOORING_LINES`).
- A ship's rigging goes in with `addRigging`, which keeps it out of ray tests, the camera's
  solids and the hiding of parts around the helm.
- A rope modelled in Blender (`tools/*.py`) needs the same twist.
- Steel wire, chain, hoses and electric cables are not ropes.

# Rating: 8+ (standing rule)

Harbour Run is rated 8+ (PEGI 8). Every change, story line, scene, text and asset must keep to it. If a request would break it, say so and ask before building it.

- **No deaths.** Serious harm costs money, time, licence and relationships. Nobody dies on screen or in the story.
- **No gore or blood.** Injuries are shown calmly (a hand on a shoulder, someone helped to sit).
- **Violence:** weapon fire at vessels is allowed (rockets and missiles from pirate skiffs), and a hit may capsize or sink a ship. No person is shown being hit, hurt or killed by a weapon, and nobody is shown being beaten. Crew can be hurt in an accident at sea, shown calmly.
- **Threats** reach John only as a letter, a text message on his mobile or a verbal warning. No visits, no injuries to people close to him.
- **Crime** is shown through its business and its consequences (paperwork, cargo, licence, bank, hearings), never glamorised.
- **No drugs, no sexual content, no strong language** in the story, dialogue or text.
