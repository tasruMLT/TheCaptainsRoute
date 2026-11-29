# HARBOUR RUN: Chapter I Detailed Spec

*Production spec for the Chapter I draft. Numbers marked (T) are tunable starting points. British English. Rating target PEGI 8. No deaths.*

---

## 0. Global rules

**Meters**
- **Company coin:** the business's money, stored in whole minor units (pence). Starts at 0. Pays crew shares, fuel, repairs, fines and doctors. Shown in the player's chosen currency (see Currency below).
- **House fund:** John's own savings for the house, kept apart from the business. It only grows when John chooses to pay himself from the company coin ("Pay myself"); business costs never touch it. The deposit goal is £24,000 (T).
- **Licence:** John's operator licence. Starts at 100. Under 60 is "warned". At 0, licence suspended.
- **Crew wellbeing:** the crew's condition at sea (never John's: he is ashore). A 0 to 10 scale, starts at 10. A scrape costs 1 and a heavy knock 2 and an injury. At 0 a crew member is also injured. Injury means 3 in-game days off work for that person and the doctor's fee (£60, paid by the company). On recovery Wellbeing is at least 6 (T). Nobody dies. (Corrected in Milestone 1: the first draft said 0 to 100, which made the small costs meaningless.)
- **Heat:** starts at 0, cap 10. Above 5 triggers an inspection at the quay in the next scene. Heat cools by 1 every 2 in-game days (T).
- **Bank debt:** starts at £0 owed. A cost the coin cannot pay is borrowed from the bank and shown as debt. A bank reminder is due after 3 in-game days unpaid; a warning after 7. Unpaid debt grows by 5% each full week (T). Incoming money never repays debt by itself: the player pays the bank.

**Currency:** the default is the player's own currency, taken from the device locale. The player can change it in Settings (symbol, position and decimals). Amounts are stored in minor units, so changing currency changes only the display, never the value. Every screen uses the same formatter: ledger, bank letter, dialogue and toasts. Amounts in this spec are written in £ for reference only.

**Ledger screen:** shown after every paid action and at the end of every run. Lists each change in plain figures: "Bonus +£120", "Heat +2".

**Input:** every action has a desktop (mouse/keyboard) path and a touch path. Touch targets are at least 48 px. Choices appear as large buttons stacked vertically on touch, and as a row on desktop.

**Save:** autosave on every scene change and every choice. One save slot in Chapter I.

**Text speed:** dialogue appears word-by-word at 40 characters per second; any tap or key skips to the full line; a second tap advances.

**Accessibility:** subtitles always on; speaker name shown above each line; choice text never depends on colour alone.

---

## Scene 1: The Seawall

**Duration:** 60 seconds, no control.

**View:** side-on 2D painted panorama. Camera slowly pans left to right along the wall, then holds on the horizon.

**On screen:** TEENAGE JOHN (seated, pocket radio), MARCO (beside him, handheld game). Two container ships pass the breakwater; one horn sounds at 0:45.

**Audio:** harbour gulls, distant horn, a crackling radio playing a weather report that reads "fog clearing by morning".

**Dialogue:** 4 lines, as in the draft.

**Skip:** available from 3 seconds.

**Exit:** fade to black; title card "HARBOUR RUN" held 3 seconds.

**Acceptance:** the horn plays exactly once; no HUD visible.

---

## Scene 2: The Flat

**Duration:** 90 seconds, no gameplay.

**View:** interior, kitchen, slightly high angle, morning light through a window.

**On screen:** JOHN in work jacket, ANNA in pyjamas, a kettle, study books, the house brochure on the fridge (a terraced house with a green door, held by a magnet).

**Interaction (optional, one only):** tap or click the brochure to read a short line about the house price and deposit. This sets the goal number shown in the HUD later.
- `[STATE]` `goal.deposit` = £24,000 (T)

**Dialogue:** 7 lines. Anna's trust line sets `flags.anna_trust` = 1.

**HUD:** hidden in this scene.

**Exit:** John walks out the door; camera follows to the driveway. Fades into Scene 3.

**Acceptance:** the goal figure is visible on the brochure and matches the HUD's "House goal" once shown.

---

## Scene 3: Depot (driving tutorial)

**Duration:** 4 to 6 minutes.

**View:** third-person behind the rig, low camera. Fog at 60 metres. Diesel haze as a light overlay.

**Controls**
- Desktop: W/S throttle and reverse, A/D steer, Space brake, C toggle mirror view.
- Touch: right-side slider for throttle and reverse, left-side wheel for steering, a brake button, a mirror button.

**Tutorial prompts (shown once each, dismissable):**
1. "Reverse slowly. Speed is not reward here."
2. "Line the trailer's corners up with the carrier's guides."
3. "Lock the container: stop, then hold the lock button for 2 seconds."

**Success conditions**
- **Clean lock:** trailer alignment within 15 cm of the centre line, speed under 3 km/h at contact.
  - `[STATE]` `coin` +£40, `reputation.port` +1, toast "Clean lock. Gate 4 notes it."
- **Bumped corner:** alignment within 40 cm but speed over 3 km/h at contact.
  - `[STATE]` `coin` +£20, `licence` unchanged, toast "Container seated. Minor scrape."

**Failure:** if alignment is outside 40 cm, the lock button stays inactive and a prompt says "Reposition the trailer." The player can keep trying. No fail state.

**Ambient:** the tug at Pier 9 is visible through the windscreen at a fixed position; smoke moves in the wind.

**Audio:** engine idle, reverse beeper, the carrier's hydraulic hiss on lock.

**Exit:** the phone rings (see Scene 4) once the lock is confirmed.

---

## Scene 4: The Message

**Duration:** 60 to 90 seconds, choice-driven.

**View:** the cab interior, engine idling, fog thinning to pale grey.

**Trigger:** the dashboard phone lights up after the lock in Scene 3.

**Message UI:** a small encrypted-message panel slides in from the bottom. Sender name "MOSS" in monospace. Two messages appear one after the other, 2 seconds apart.

**Dialogue:** as in the draft. Text lines are read from the panel, with the cab audio continuing.

**Choice (3 options)**

| Option | Desktop | Touch | Effects |
|---|---|---|---|
| A. Deliver on time | Press 1 | Tap "Deliver on time" | Bonus +£120; Reputation (legit) +2; flag `bonus_taken` = 1 |
| B. Deliver late and walk to Pier 9 | Press 2 | Tap "Walk to Pier 9" | Coin +£40; flag `pier9_early` = 1; Scene 5 unlocked earlier |
| C. Leave Pier 9 for another day | Press 3 | Tap "Later" | Reputation (legit) +3; flag `pier9_later` = 1 |

**Bonus rule (T):** the bonus is paid only if the delivery is confirmed before noon in-game. Option A's bonus is added at delivery, which is 20 minutes after the lock.

**Default:** option A is pre-highlighted for the first session.

**Acceptance:** each option changes exactly the stated values; the ledger lists them.

---

## Scene 5: Pier 9

**Duration:** 5 to 8 minutes (dialogue plus tug training).

**View:** the pier, third-person on foot. Camera at shoulder height. Gulls, rope creaks, wet timber.

**On foot:** John can walk the pier. He does not go aboard: he is the operator, not a captain. If the player tries to board, Henrik calls out "Not yet."

**Interaction:** tap or click the ledger to open a short screen showing the legit figures (Coin, Reputation, Hull).

**Characters:** CAPTAIN HENRIK on deck. Salt-white whiskers, spotless logbook, slow steady voice.

**Choice (3 options)** as in the draft.

| Option | Effects |
|---|---|
| A. Fair share (30%) | `share.henrik` 0.3; `captain.henrik` hired |
| B. Fixed wage | `share.henrik` 0.1; `loyalty.henrik` 1; `captain.henrik` hired |
| C. Show the ledger first | `loyalty.henrik` +2; `reputation.legit` +1; `captain.henrik` hired |

**If `pier9_later` is set:** Henrik is harder to win over; loyalty starts at 0 and option C is the only one that gives a bonus.

**The first tow (GAMEPLAY): Henrik steers, John gives the orders**

- **Setting:** a 400 m narrow channel, the tug towing a barge behind. John is on the quay with a chart and a radio.
- **View:** chase camera on the tug and barge, or the bridge camera from Henrik's wheelhouse. The player never steers.
- **Orders:** speed (Slow, Half, Full), channel line (Centre, or Keep to the south bank) and tow line (Pay out, Shorten). Desktop: number keys. Touch: three rows of buttons.
- **Hazards:** a tide that pushes the barge sideways (every 20 seconds); a fuel gauge; a port inspector's launch crossing at 90 seconds. All come from the physics. Henrik's skill decides how well he carries out the orders.
- **Success:** barge through the channel without hitting the banks.
  - Company coin +£200 (the barge fee); `hull.tug` +5 (repair fund).
- **Failure:** barge grounds on a bank.
  - `hull.tug` -10; `loyalty.henrik` -1; repair bill £30 (paid by the company).
- **Fuel:** running out of fuel stops the tug; Henrik says it will drift until the engine is back. No penalty beyond the time.

---

## Scene 6: The Back Room

**Duration:** 4 to 5 minutes.

**View:** a small café table, medium shot, rain on the window in the background.

**Characters:** VESPERA (radar printout folded in her coat), KOVACS (grey crew cut, upright). A coffee cup on the table.

**Interaction:** the bank letter in John's inside pocket. Tap or click the pocket to read it. It shows the balance owed (£0 at this point) and the reminder date. This sets the tension without a number pressure.

**Choice (3 options)**

| Option | Effects |
|---|---|
| A. Share the profit evenly | `share.shadow` 0.33 each; Heat +1 |
| B. Pay Vespera for the route, Kovacs for the paperwork | `share.shadow` by role; Heat +2; Licence exposure +1 |
| C. Turn it down for now | flag `shadow_offered` = 1; reminder date set for next scene |

**Note on the exposure value:** licence exposure is a hidden counter. It does not drop the Licence meter directly. It raises the chance of a later inspection finding the paperwork.

---

## Scene 7: The Dark Run

**Duration:** 6 to 9 minutes.

**View:** John is in the dock office above Pier 9 with a chart table, a radar plot and a radio. The 3D view follows Vespera's boat: chase camera by default, bridge camera on request. Fog reduces visibility to 80 m. The player never steers: Vespera is the captain.

**Orders (given by radio)**
- Desktop: number keys for the fork and the launch, L for the lamp (lamp on/off can be ordered at any time).
- **Lamp starts on** at the harbour mouth.
- Touch: order buttons along the bottom, and a lamp button.

**Route**
- Start: the harbour mouth, 1 km.
- Decision 1 at the fork (around 200 m): the shoal channel or the long channel.
- Decision 2 at around 600 m: the inspector's launch crosses the route.
- Finish: the south warehouse landing.

**Decision 1: The shoal channel**
- Shorter by 400 m; depth uncertain.
- Scrape target: about 20% of runs in Chapter I, for an average captain (T); the figure comes from the physics, it is not a dice roll. Depth shown on the chart as "probably deep". Rises to about 35% from Chapter II (T).
- Coin per run: £320 (T) on success; £240 if the scrape costs time.

**Decision 1: The long channel**
- Safe; depth known.
- Coin per run: £150 (T).

**Decision 2: The inspector's launch**
- Launch crosses at 600 m with its lamp on.
- Hold back: lose 90 seconds; Heat stays; no exposure.
- Push on: about even odds of being seen if the lamp is on; about one in seven if it is off (targets; they come from the visibility and distance the physics gives).
  - Seen: Heat +2; written warning on the licence file (Licence -10).
  - Not seen: no change.

**Hazards**
- Fog: 80 m visibility. Under 40 m, the chart can't be read; Vespera slows to 3 knots by herself.
- Shoal: a scrape knocks crew wellbeing -1 per scrape.
- Heavy knock (only on the shoal channel, and only when the physics and the orders go wrong together): crew wellbeing -2 and injury consequences for Lee Pryce. Shown with a calm animation: Lee holds a shoulder, Vespera cuts the engine and says "Easy now, Lee. Stay down." No blood, no gore.

**Outcomes**

| Outcome | Effects |
|---|---|
| Clean arrival (long channel) | Coin +£150; Heat +1 |
| Clean arrival (shoal channel) | Coin +£320; Heat +1 |
| Seen by the launch | Heat +2; Licence -10; inspection at the quay next morning |
| Hull scrape | Crew wellbeing -1; repair cost £40 (company) |
| Heavy knock | Crew wellbeing -2; Lee Pryce injured, off work 3 days; the run goes on with Vespera at the helm; doctor's fee £60 (company) |
| Caught with cargo (seen and boarded) | **Not reachable in Chapter I.** Chapter I's worst outcome is the written warning above. Seizure, suspension and hearing start Chapter II. (Provisional: pending your confirmation.) |

**Ledger screen** after each run: payout, crew shares, heat change, crew wellbeing and licence changes, costs, net coin to the company. All in plain figures. Paying himself from the company coin into the House fund is a separate choice for John at the dock office.

---

## Scene 8: Morning Ledger

**Duration:** 60 to 90 seconds.

**View:** Pier 9 at dawn, wide shot. The black tug and a grey-hulled second vessel moored side by side.

**Interaction:** two text messages arrive at the phone at 2-second intervals: MOSS first, then the bank.

**Bank message detail:** shows "Payment reminder: balance outstanding £[amount]". The amount is £0 if no debt has been taken on, or the value of any debt taken in Scene 6 (none in Chapter I).

**Dialogue:** John's voice-over line appears as text over the camera, then fades.

**Exit:** title card "CHAPTER II: THE LONG LEDGER", 3 seconds, then Chapter II loads.

---

## Art and audio needs (Chapter I only)

| Asset | Scenes |
|---|---|
| Seawall panorama, dusk | 1 |
| Kitchen interior, brochure | 2 |
| Depot yard, straddle carrier, 40 ft container, rig cab | 3 |
| Pier 9, black tug, grey vessel, barge | 3, 5, 8 |
| Cab interior, dashboard phone | 4 |
| Café interior, rain | 6 |
| Boat wheelhouse, paper chart, fog | 7 |
| Characters: John (all ages), Marco, Anna, Dev, Moss (text only), Henrik, Vespera, Kovacs, Bank (text only), deckhand (unnamed) | as listed |

**Audio:** harbour ambience layer, engine idle, reverse beeper, hydraulic lock, fog horn (every 30 seconds in Scene 7), tug horn (Scene 5), message notification (Scenes 4 and 8).

---

## Acceptance checklist for Chapter I

- [ ] A new player reaches Scene 8 in 40 to 60 minutes.
- [ ] Every choice shows the ledger change within 1 second.
- [ ] The dark run can be completed with crew wellbeing above 0 by a careful player.
- [ ] The heavy knock is the only route to injury, and it is avoidable.
- [ ] No deaths, no blood, no drug references, no on-screen violence.
- [ ] Every action works by touch and by keyboard.
- [ ] John is never at a vessel's helm after Scene 3: captains steer, John gives orders.
- [ ] The save survives closing the game at any scene boundary.

---

## Decisions

**Confirmed**
1. **Shoal scrape chance:** 20% in Chapter I, rising to 35% from Chapter II.
2. **Currency:** defaults to the player's locale currency, changeable in Settings. Stored in minor units.
3. **Lamp:** kept as a visibility trade-off, starts on.
4. **Touch layout:** approved as written.

**Provisional (not yet confirmed)**
5. **Hearing:** Chapter I ends at a written warning and morning inspection. Seizure, suspension and the hearing start in Chapter II.

---

## Milestone 1 build notes

- Rules live in `captain.js` (meters, ledger, currency, save). Tests: `node tools/test-captain.js`.
- The preview screen is Settings > Captain's Ledger. Currency is Settings > Currency (default Auto, from the device's region).
- The save is its own key (`harbour-run-captain-v1`), checked and limited on every load, so a hand-edited save cannot break the meters.
