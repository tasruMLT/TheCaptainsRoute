# HARBOUR RUN: The Two Tugs

*Plan for the two tugs. British English. Rating 8+ (CLAUDE.md).*

## What the owner decided

- **Adapt the existing tug** to the story: Henrik's tug, a black-hulled steam tug with a single steam stack and smoke.
- **Build a separate tug**: the modern motor tug that stays in the Dockyard. Keeping this one means the existing design is kept, and the adapted one does not replace it.

## What the repo has now

- The Blender script `tools/tug_model.py` builds the tug that every Tug-class ship uses (`render3d.js`, `useTugModel`). It is the modern motor tug: two sooted exhaust stacks, a crane, orange trim.
- The hull colour is set per ship in `game.js` (the Dockyard's "Tug Boat" is orange, `#ee4a16`). The model's paint is tinted by that colour at run time.
- The Dockyard tug is a premium ship (`specialistFleet`).

## Plan

| Step | Work | Who runs it | Done when |
|---|---|---|---|
| **T1. Steam variant** | Add a `--steam` option to `tools/tug_model.py`. In steam mode: one tall steam funnel in place of the two sooted stacks, and an output named `tug_steam` (`assets/models/tug_steam.bin` and its pictures). Hull colour is set to black in the ship data, not in the script. | Written here; run on the desktop with Blender | The desktop run writes `tug_steam.*`, and the funnel reads as steam in the 3D view |
| **T2. Modern tug kept** | The default run keeps writing `tug.*`, unchanged, for the Dockyard tug | Desktop run, unchanged | `tug.*` is unchanged |
| **T3. Model choice in the game** | `render3d.js` loads `tug_steam` for Henrik's tug and `tug` for the Dockyard tug, chosen by the ship's id, not its category | Written here | Each tug shows its own model |
| **T4. Henrik's tug in the game** | A new ship entry for Henrik's tug (steam, black hull, not for sale in the Dockyard) | Written here | Henrik's tug appears in the story and is not sold |
| **T5. Modern tug, a separate build** | If the modern tug needs changes beyond the existing design, they are made in a separate script, so the two tugs do not share edits | Decided later | Only if needed |

## Notes

- **No Blender here.** The geometry of the steam funnel is checked on your desktop (T1), not by reading the script.
- **Premium rule.** The Dockyard tug stays a premium ship. Henrik's tug is part of the story, so it is not sold.
- **Physics.** Both tugs use the Tug handling class (`physics.js`, `HELM.Tug`). Their figures stay placeholders (T) until sourced.
- **Rating.** Smoke and steam are not violence; no change needed.
