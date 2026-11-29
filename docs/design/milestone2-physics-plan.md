# HARBOUR RUN: Milestone 2, Physics Plan

*Plan for the physics core. British English. Rating 8+ (CLAUDE.md). The captains steer by hand: there is no autopilot for the player's vessel. Figures marked (T) are starting points, to be checked against sources before the milestone is signed off.*

---

## 1. Goal

A tug, a barge in tow, a fast dark-route boat and a harbour launch, all steered by hand by the captain, that behave like real vessels of their class. Each vessel's turning, stopping, wind drift, tide set, grounding and tow pull must follow the physics and be checkable on a test sheet.

**Done when:** every vessel in Chapter I passes its test sheet, and the same orders give a different result for a skilled captain and an unskilled one.

## 2. What already exists (reuse, do not rewrite)

The repo already has most of the steering model. Milestone 2 audits and extends it.

| Existing | Where | Use in M2 |
|---|---|---|
| Hand steering with rudder rate, turn lag and propeller wash per hull | `game.js` `HELM`, `helmStep` | Core of the player's steering. Audit each hull's values against sources. |
| Turn bleeds off speed | `turnSpeedKeep` | Keep. Check it against stopping and turning figures. |
| Captain helm skill | `crewSkill(ship, "helm")` | The skill that makes captains differ. Define what it changes (response, not outcome). |
| Tug azimuth thrusters (turns on the spot) | `HELM.Tug`, `thrusterInput` | Henrik's tug. Keep. |
| Tow rope that pulls only when taut | `TOW_SLACK`, tow code | The barge tow. Check pull against the tug's power. |
| Wind drift and wind resistance per ship | `updateWind`, `windResistance` | Extend to draught and hull height. |
| Collisions and ice | `updateShipCollisions`, `updateShipIce` | Grounding is a separate new check (below). |

## 3. What is new

1. **Vessel classes for Chapter I:** Tug (Henrik), Barge (in tow), Dark-route boat (Vespera, a fast small craft), Harbour launch (inspector). The coaster (Chapter III) follows in M2 only if the four above pass.
2. **Draught and load:** a loaded vessel sits lower, turns more slowly and stops further. The barge's load and the boat's cargo change the figures.
3. **Tide and current:** tides change the depth of the channel and set vessels sideways (the tow test in Scene 6 depends on this).
4. **Grounding:** a hull over shallow water slows, and a hard touch on the bottom costs speed and sets a damage value. The depth comes from the chart.
5. **Fog:** visibility limits what the captain sees on the chart (the physics stays the same; the chart and radar change).
6. **Cargo in a seaway (Chapter III only):** containers and loose cargo have mass and can shift. Deferred to Chapter III unless it is needed sooner.

## 4. Moving the physics into its own file

The helm code lives inside `game.js`, which runs in the browser. To test it in Node, as `captain.js` is tested, the pure physics moves into `physics.js`:

- Pure functions only: take a vessel state and inputs, return the next state. No drawing, no `window`.
- `game.js` calls it. Behaviour is unchanged until the tests say otherwise.
- `tools/test-physics.js` runs the test sheet in Node.

Each step is a separate, reversible commit with a checkpoint tag (the revert rule in the plan).

## 5. The test sheet

For each vessel class, the test sheet runs scripted manoeuvres and reports the figures:

- **Stopping distance** from full speed, full astern.
- **Turning circle:** advance and transfer at full rudder, and the turn rate.
- **Response:** seconds from a helm order to the first turn, at slow and full speed.
- **Wind drift:** sideways drift at a set wind force, with the engine off.
- **Tide set:** sideways drift in a set current, with the engine at idle.
- **Tow pull:** the force the tug can hold on the tow rope at full power.
- **Grounding:** speed lost and the damage value from a set touch on the bottom.

A test passes when the figure falls inside the range given for its class. The ranges come from the sources in section 6, not from the game's own numbers.

## 6. Where the figures come from

No marine adviser is available (decision 6). The figures are therefore checked against:

- **Published manoeuvring data** for real vessels of each class (tug, small coaster, fast launch), from manufacturers' sea trial reports and published manoeuvring tables.
- **IMO manoeuvring standards** (MSC.137(76) and its guidelines) for the turning and stopping criteria a vessel must meet. Check the current text before relying on it.
- **The source and the figure are written next to each value in `physics.js`**, so anyone can check them.

**Honest limit:** these checks are made by reading sources, not by an expert review. The plan says so openly. Where a figure cannot be sourced, it stays marked (T) and is not claimed as accurate.

## 7. Captain skill

- The helm skill already speeds up the response to a helm order.
- M2 adds what it cannot change: the physics. A skilled captain gets the same ship to turn sooner and hold a line better; they cannot make a tug stop in a shorter distance than it can.
- The skill is shown to the player through results, not numbers on screen: a skilled captain's tow lands clean more often.

## 8. Milestone steps

| Step | Work | Done when |
|---|---|---|
| **M2.1 Audit** | Read the existing helm values against sources; write the table of figures and sources | The table exists and each value is either sourced or marked (T) |
| **M2.2 Move** | Pure physics moved to `physics.js`, game unchanged | The game plays the same, and the existing unit checks still pass |
| **M2.3 Tug and barge** | Load and tow pull as tested functions (done, figures marked T); the barge ship, its model and its wiring into the game (not yet: needs the barge model from Blender and the sourced figures) | Load and tow rules pass their tests (done). Tug and barge pass their test rows (pending) |
| **M2.4 Dark-route boat and launch** | Fast craft and launch classes | Both pass their rows |
| **M2.5 Tide and grounding** | Current, depth from the chart, grounding damage | Tide set and grounding rows pass |
| **M2.6 Captain skill** | Helm skill changes response only | A skilled and an unskilled captain differ in the response row |
| **M2.7 Test sheet** | `tools/test-physics.js` runs all rows | The sheet prints every figure and passes |
| **M2.8 Coaster (optional)** | Coaster class, if the rest passes | Coaster rows pass |

## 9. Risks

- **No adviser.** Figures rest on reading sources. Mitigated by writing each source next to its value and marking unsourced figures (T).
- **Scope.** The coaster and cargo shift can grow. They are kept as optional steps (M2.8) and Chapter III items.
- **Feel versus realism.** A figure can be right and still feel wrong. The test sheet checks the figures; play-testing checks the feel. Both must pass.
- **Android parity.** Every change reaches the Android app and needs an APK rebuild (CLAUDE.md). The APK rebuild happens on the owner's Windows machine.

## 10. Decisions needed

1. **The dark-route boat's class:** a new "Launch" class, or an existing class (for example Pirate, whose helm is the nearest)?
2. **The coaster:** in M2 as an optional step (M2.8), or moved to Chapter III's own milestone?
3. **Cargo in a seaway:** deferred to Chapter III, as drawn here?
4. **Sources:** may I search the web for published manoeuvring data for the tug, the coaster and the launch during M2.1?
