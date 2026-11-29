# HARBOUR RUN: Missions and How Answers Lead On

*Mission map for the whole story. Each mission is a playable 3D scene or run. Flags (for example `bonus_taken`) are the answers the player has given. Rule: every mystery is answered by the end (see the plan). Rating: 8+ (see CLAUDE.md). British English.*

---

## How the map works

- A mission is a 3D scene or run. Story is told in the 3D world (characters speak, letters and phones are props).
- Each mission ends at a **node**. The node's answer (a choice, a result, or a flag) decides the next mission.
- Some missions are **shared**: they happen in every route, but the route shapes how they go.
- **Endings** are reached by the flags built up across the game (see Chapter VI).

---

## Chapter I: White Goods

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| I.1 | White goods run | Truck, learn the controls | Clean lock (`reputation.port` +1) or bumped corner | I.2 |
| I.2 | The message | Cab, Moss's phone | **Deliver on time** (`bonus_taken`) / **Walk to Pier 9** (`pier9_early`) / **Later** (`pier9_later`) | I.3 (Pier 9) |
| I.3 | Pier 9: Henrik | On the quay | **Fair share** / **Fixed wage** / **Show him the ledger** (sets Henrik's loyalty) | I.4 |
| I.4 | The first tow | Henrik steers, John gives orders | Success or grounded (`hull.tug`) | I.5 |
| I.5 | The back room | Café with Vespera and Kovacs | **Share evenly** / **Pay for route and paperwork** (`exposure` +1) / **Not yet** (`shadow_offered`) | I.6 (if not "Not yet") or I.7 |
| I.6 | The first dark run | Dark run, Vespera steers | Shoal or long channel; hold back or push on at the launch | I.7 |
| I.7 | Morning | Pier 9 at dawn | Warning on the licence (if seen), inspection due (if heat above 5) | Chapter II |

**Chapter I ends with:** a written warning at most. No hearing yet.

---

## Chapter II: The Long Ledger

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| II.1 | The quay inspection | Office at the harbour | Honest paperwork (`reputation.legit` +) or **thin paperwork** (`exposure` risk) | II.2 |
| II.2 | Northern yard contract | Legit tow of timber and machinery | Delivered on time (legit reputation) or late (loyalty, bank) | II.3 |
| II.3 | The first loan | Bank office, John in the flat | **Borrow for the boat** (debt) / **Wait** | II.4 |
| II.4 | The grey hull | Night sighting, from the quay | John sees the grey-hulled ship; Moss will not say who owns it | II.5 |
| II.5 | Second dark run | Dark run, shoal chance now higher | Clean or caught | Chapter III |

**Chapter II ends with:** the inspection's outcome and the first real debt.

---

## Chapter III: Full Sea

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| III.1 | The coaster | First bigger vessel, winter seas | Handled well or badly (physics and orders) | III.2 |
| III.2 | Kovacs's past | Dialogue on the quay | Kovacs tells the truth about the navy (sets the answer, see plan) | III.3 |
| III.3 | Winter accident | Dark run in bad weather | Lee Pryce hurt, off work; crew asks John who is responsible | III.4 |
| III.4 | The sanctions cargo | Legit merchant contract that turns dangerous | See the sanctions scene below | III.5 |
| III.5 | The grey ship, close | Sighting from a second vessel | Name of the owner still hidden | Chapter IV |

**Chapter III ends with:** a crew member hurt, and the sanctions cargo outcome.

### The sanctions scene (III.4)

**The situation.** John's company carries a merchant's legitimate cargo to a destination harbour. Unknown to the merchant and to John, a few crates of the cargo are sanctioned parts. The buyer's network put them in the manifest. Harbour police are waiting at the destination.

**How the player finds out.** Kovacs or Lee Pryce notices the markings in the hold during loading or at sea. The player sees the crates in the 3D hold.

**Choices (the answers lead on):**
1. **Warn the merchant and turn back.** The merchant is grateful and speaks for John later (`reputation.legit` +). The police still look at the paperwork (small heat).
2. **Say nothing and carry on.** The police are waiting at the quay. John is caught at the destination (licence suspended, hearing in Chapter IV).
3. **Carry on and try to get the crates off before the quay.** The chase or the hand-over is shown in 3D, with no violence. Caught or not, the answer changes Chapter IV's hearing.

**The rule behind it.** The company is liable whoever was at the helm (see the plan). The merchant is innocent. John's choice decides whether his licence survives.

---

## Chapter IV: The Fog Season

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| IV.1 | The licence hearing | Hearing room, witnesses | Henrik testifies or not; Kovacs's paperwork; merchant's word (if III.4 option 1) | IV.2 |
| IV.2 | Settlement or fight | Office, bank, lawyer's letter | **Pay the settlement** / **Fight it** / **Go fully dark** | IV.3 |
| IV.3 | The fog runs | Hardest dark runs | Clean or caught | Chapter V |

**Chapter IV ends with:** the hearing's result and the licence's fate.

---

## Chapter V: Two Ledgers

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| V.1 | Anna sees the second set of books | Home | John tells the truth or not | V.2 |
| V.2 | Vespera's debt | Dark run for Vespera | Her debt is revealed (answer, see plan) | V.3 |
| V.3 | The owner of the grey ship | Harbour board | Owner revealed (answer, see plan) | V.4 |
| V.4 | Henrik's ultimatum | Pier 9 | **Keep the legal business clean** / **Let him go** | Chapter VI |

---

## Chapter VI: The Last Tide

| # | Mission | Type | Answers and flags | Leads to |
|---|---|---|---|---|
| VI.1 | The big cargo | Largest run; a bad tide | Route and orders decide the outcome | VI.2 |
| VI.2 | The warehouse company | Final reveal | The shell company's owner revealed (answer, see plan) | Ending |

**Endings** are reached by the flags built up across the game (see the plan): The Clean Captain, The Quiet Hand, The Balanced Keel, The Lost Anchor.

---

## Multiplayer

The story is the same for one player or two. Multiplayer adds **mission variants**, not new story. Each shared mission has a solo version and a two-player version. Every answer in this document still applies.

**Roles (decided)**
- **Both players are captains of vessels.** This is the main hook: the captains steer, and the sea is where the game is played.
- **John is in the background.** He is the operator behind the captains. His prompts and decisions that affect him (the bank, the licence, the House fund, the harbour office, the hearing) appear on **Player 1's screen**.
- **Player 2's screen** shows the captain's world at sea and the orders the two captains share. John's personal prompts do not appear there.
- **Solo:** one player is a captain and receives John's prompts as they would on Player 1's screen.

**Two-player mission variants**
- **Tug pull (legit or dark):** Player 1's tug pulls a stranded ship out of the harbour; Player 2's captain guides the channel.
- **Chase at sea (illicit):** a dark run is chased by the harbour launch. Player 1 runs the cargo; Player 2 covers the route by radio and gives the timing. The chase is shown with no violence.
- **Assist (illicit, known to both):** one captain helps the other reach the goal, for example by shadowing the launch or taking the other's cargo, knowing it is illicit. Both captains share the exposure, and John's prompt about the liability appears on Player 1's screen.
- **Sanctions cargo (III.4):** Kovacs or Lee spots the crates; the captain who finds them decides what to tell the merchant, and John's prompt on the liability appears on Player 1's screen.

**Rule:** a multiplayer mission still answers its mysteries and still leads to the same next node. Only who does what changes.

---

## Open for approval

1. Confirm that John's prompts appear on Player 1's screen only (not Player 2's), and that a solo player sees them.
2. The proposed answers to the mysteries (approved in the plan, see the mystery table).
3. Whether III.4 (the sanctions cargo) sits in Chapter III as drawn here.
