# HARBOUR RUN: Chapter I Scene Scripts

*Full dialogue and on-screen text for Chapter I. Follows the Detailed Spec. British English. PEGI 8. No deaths.*

**Who does what**
- JOHN is the operator, never the captain. Apart from driving the haulage truck in Scene 3, he is ashore: at the depot, on the quay, in the dock office, in the café. The captains work for him and steer the vessels; he gives the orders and keeps the books.
- The money he needs for the house is his own: the **House fund**. The company earns, pays the crews and the costs, and John chooses how much to pay himself into the House fund.
- Crew are hurt at sea (Lee Pryce, the captains); John is never injured in Chapter I. His risks are his licence, the bank and the harbour office. If illicit cargo is caught, John is liable whoever was at the helm: a captain can be caught, and the consequences land on John's licence.

**Conventions**
- `NAME:` spoken line. `(action)` stage direction.
- `[TEXT]` on-screen text such as messages, toasts or the ledger.
- `[CHOICE]` a player decision. Button labels are shown in full.
- `[STATE]` values changed, as in the spec. Amounts are stored in minor units; £ shown for reference.
- `[LEDGER]` the ledger line shown after the action.

---

## Title card

**[TITLE CARD]** LEDGER AND TIDE (the name of the whole story, not the game), shown once at the very start for 3 seconds, fading in and out. It is not shown again before or after Scene 1.

---

## Scene 1: The Seawall

*Dusk, 22.5 seconds. A stone seawall above a grey harbour. Two teenagers sit on the wall, as silhouettes only, with no faces: MARCO turns a handheld game over in his hands, JOHN sits with his knees up. The camera moves in on the pocket radio, then over each boy's shoulder. Gulls and the wash on the wall run under it all.*

**RADIO:** *(crackling)* ...fog clearing by morning, light winds from the south-west...

**MARCO:** Those new handhelds fit in your pocket now. Talk back, even.

**JOHN:** Ships don't talk, though. They just go.

**MARCO:** Go where?

**JOHN:** Anywhere past that light. Wherever the sea runs out.

*A ship's horn, strong and deep like a real ship's, starts at 18.6 seconds and carries on past the end of the scene. It is lowered as the phone insert comes up. The scene fades to black over its last 1.2 seconds. No text box at any point.*

---

## Phone insert: Moss

*Between Scenes 1 and 2, 6 seconds. A dark room before dawn. Only the phone lights the scene. The camera is on John's hand and the phone, and never shows his face.*

*The phone buzzes (a short double rattle, as on silent) and the screen lights. The screen goes dark and the scene cuts to the flat.*

**[TEXT: MOSS]** Early start? I may have something for you.

*Moss is a go-between, not the main villain: a waterfront contact who brings offers, loyal to his family and helpful to John, and not fully honest. His family is tied to the buyer's company. He threatens nobody, with violence or otherwise. The message is an ordinary offer of work: nothing about cargo, buyers or money. The illicit side only becomes clear in Scene 4 and later.*

---

## Scene 2: The Flat

*Before dawn, 32 seconds. A small kitchen. The kettle is cooling: a faint tick now and then, never boiling. Study books are stacked on the table beside a cup of tea gone cold. On the fridge a house brochure is held by a magnet: a terraced house with a green door. The card carries no words.*

*0 to 4 s: the empty kitchen, the camera panning from the table to the door. JOHN walks in.*
*4 to 10 s: ANNA comes in. JOHN bends over his left boot and laces it. The lace is drawn tight and tied by 9 s, and he stands upright at 10 s.*

**ANNA:** You were up at three.

**JOHN:** Four hours of reading and one of coffee. I'm fine.

*10 to 16 s: the two-shot, with the window behind them.*

**ANNA:** Eleven more payments and that green door is ours.

**JOHN:** Eleven more clean weeks. I'll be back by six.

*16 to 22 s: close on the brochure. The keys hang on the hook.*

*22 to 28 s: wide, the goodbye. He kisses her, takes the keys and fob from the hook and goes out. The door closes softly.*

*28 to 32 s: Anna alone with the cold tea. She lifts it, looks at it, and puts it down.*

**ANNA:** Be careful out there!

*Fade to the depot.*

*Acting: eyes follow their targets and blink naturally, with no rolling. Anna's brows are concerned in shot 2, hopeful and lifting on "Eleven more payments", and quietly worried in shot 6. She has a small smile only at "green door". John is steady, then tired and determined over the brochure. Mouths follow the words.*

---

## Scene 3: Depot (driving tutorial)

*Fog at sixty metres. Diesel haze lies over the yard. A forty-foot container waits on the straddle carrier's cradle. JOHN's rig idles at the gate, and a DISPATCHER leans out of a booth with a clipboard.*

**DEV:** Forty-foot box of white goods, Gate 4 pickup. Don't make me wait.

**JOHN:** I never make anyone wait.

**DEV:** *(tapping the clipboard)* Then prove it.

**[TEXT]** *Tutorial prompt 1: Reverse slowly. Speed is not reward here.*

*(Player drives the rig to the carrier. Dev watches from the booth. No dialogue during driving unless the player stops for more than 20 seconds.)*

**[IF STOPPED FOR 20 SECONDS]**
**DEV:** *(through the open window)* Reversing isn't going to get any easier from there.

**[TEXT]** *Tutorial prompt 2: Line the trailer's corners up with the carrier's guides.*

**[TEXT]** *Tutorial prompt 3: Lock the container: stop, then hold the lock button for 2 seconds.*

**[CHOICE / OUTCOME: Lock]**

**Clean lock** (within 15 cm, under 3 km/h):
**DEV:** *(nodding, almost approving)* Gate 4 will notice that.
**[TEXT]** *Clean lock. Gate 4 notes it.*
**[STATE]** `coin` +4,000 (£40), `reputation.port` +1.
**[LEDGER]** Lock fee: +£40

**Bumped corner** (within 40 cm, over 3 km/h):
**DEV:** *(winces)* That'll do. Don't make it a habit.
**[TEXT]** *Container seated. Minor scrape.*
**[STATE]** `coin` +2,000 (£20).
**[LEDGER]** Lock fee: +£20

**Still outside 40 cm:**
**[TEXT]** *Reposition the trailer.*
*(Lock stays inactive. The player keeps trying. No dialogue.)*

*Once the lock holds, the phone on the dashboard lights up. Fade to the cab.*

---

## Scene 4: The Message

*The cab. Engine idling. The fog is thinning to pale grey. The dashboard phone glows with an incoming encrypted message panel.*

**[TEXT: MOSS]** *White goods clear at Gate 4. Buyer waiting at the south warehouse. Cash bonus if it arrives before noon.*

**[TEXT: MOSS]** *And if you're done hauling someone else's freight, Pier 9 has a tug ready for a new owner.*

*John grips the wheel. In the windscreen's reflection, the black-hulled tug sits at Pier 9, smoke curling from its stack.*

**JOHN:** *(under his breath)* Ready for a new owner.

**[CHOICE: How does John respond?]**
1. **Deliver on time.** Take the noon bonus and keep the record clean.
2. **Walk to Pier 9.** Give up the bonus to meet the tug sooner.
3. **Later.** Leave Pier 9 for another day.

*Option 1 is pre-highlighted for the first session.*

**If Deliver on time:**
**JOHN:** *(to the phone)* Clear run. The bonus is mine by noon.
**[TEXT: MOSS]** *Good. Buyer's name is on the warehouse door. Ask for the south entrance.*
**[STATE]** `bonus_taken` = 1, `reputation.legit` +2, `coin` +12,000 (£120) at delivery.
**[LEDGER]** Delivery bonus: +£120. Reputation (legit): +2.

**If Walk to Pier 9:**
**JOHN:** *(to the phone)* Let the buyer wait. I'll be there when the tug is.
**[TEXT: MOSS]** *Your choice. Don't keep Henrik waiting either.*
**[STATE]** `coin` +4,000 (£40) for the early delivery, `flags.pier9_early` = 1.
**[LEDGER]** Early delivery: +£40.

**If Later:**
**JOHN:** *(to the phone)* Not today. I've got a shift to finish.
**[TEXT: MOSS]** *Pier 9 won't wait forever.*
**[STATE]** `reputation.legit` +3, `flags.pier9_later` = 1.
**[LEDGER]** Reputation (legit): +3.

*Fade to the afternoon harbour.*

---

## Scene 5: Pier 9

*Afternoon. Gulls, rope and the smell of wet timber. JOHN walks the pier with a ledger under one arm. He does not step aboard. The black tug is moored at the end, its paint scarred and its name half-faded. CAPTAIN HENRIK stands on the deck, salt-white whiskers, a spotless logbook in his hands.*

**HENRIK:** Are you the one who buys boats, or the one who lets someone else run them?

**JOHN:** The second. I keep the books honest. You'd be surprised how many captains forget that.

**HENRIK:** And why should I trust a man who won't come aboard?

**JOHN:** Because I don't need to be on the deck to know where the money goes.

*(If John tries to step onto the gangway)*
**HENRIK:** Not yet.

**[CHOICE: How does John bring Henrik in?]**
1. **Fair share.** Henrik takes 30% of every run.
2. **Fixed wage.** Safer for Henrik, but he keeps his distance.
3. **Show him the ledger.** Honest numbers, no pressure.

**If Fair share:**
**JOHN:** Thirty per cent of every run you take. Paid on the day.
**HENRIK:** *(a long pause)* Thirty. And you'll not ask me to take a boat where I wouldn't go myself.
**JOHN:** Never.
**HENRIK:** Then I'm your captain. Lines off at first light.
**[STATE]** `captain.henrik` = hired, `share.henrik` = 0.3.

**If Fixed wage:**
**JOHN:** A wage every week, whatever the weather does.
**HENRIK:** A wage is a wage. A share is a stake.
**JOHN:** Then take the wage, and you'll never have to argue about the numbers.
**HENRIK:** *(shrugs)* Suit yourself. I'll take it.
**[STATE]** `captain.henrik` = hired, `share.henrik` = 0.1, `loyalty.henrik` = 1.

**If Show him the ledger:**
*John opens the ledger on the bollard and turns it so Henrik can read it. Henrik reads every line, slowly, as if he has been waiting for it.*
**HENRIK:** Your figures add up. That's rare on this quay.
**JOHN:** I'd rather you saw the bad months than heard about them later.
**HENRIK:** Then I'll captain for you. Same terms as anybody else.
**[STATE]** `captain.henrik` = hired, `loyalty.henrik` +2, `reputation.legit` +1.

**If pier9_later is set** (John returned later than planned):
**HENRIK:** You kept the tug waiting. I've had three other offers since.
**JOHN:** Then tell me what would make this one worth staying for.
**HENRIK:** *(a long look)* Show me the ledger.
*(Henrik's loyalty starts at 0. Only "Show him the ledger" gives a bonus.)*

**[GAMEPLAY: The First Tow]** *(John is on the quay. Henrik is at the helm. John gives the orders.)*
**HENRIK:** *(from the tug's wing, over the water)* Barge is on the tow line. Four hundred metres of channel, and the tide will try to set us onto the bank. I'll steer. You tell me how you want it run.

**[TEXT]** *The first tow: Henrik steers. You decide the speed, the line, and the tow rope.*

*(The player stands on the quay with a chart and a radio. The camera follows the tug and barge: chase view, or the bridge view from Henrik's wheelhouse. Orders: speed (Slow, Half, Full), channel line (Centre, or Keep to the south bank) and tow line (Pay out, Shorten). The tide pushes every 20 seconds and the port inspector's launch crosses at 90 seconds. All of it plays out in the physics; Henrik's skill decides how well he carries out the orders.)*

**Successful tow:**
**HENRIK:** Clean through. That was a sensible plan.
**[STATE]** `coin` +20,000 (£200, the barge fee, paid to the company), `hull.tug` +5.
**[LEDGER]** Barge fee: +£200. Tug repair fund: +5.

**Grounded:**
**HENRIK:** The bank took us. The tide was stronger than we planned for. Slower through the bend, next time.
**[STATE]** `hull.tug` -10, `loyalty.henrik` -1, repair bill £30 (paid by the company).
**[LEDGER]** Repair bill: −£30.

**Fuel runs out:**
**HENRIK:** Tank's dry. We drift until the engine's back.
*(No penalty beyond time.)*

*Fade to the café.*

---

## Scene 6: The Back Room

*Night. A dockside café. Rain runs down the window. Coffee rings sit on a wooden table. VESPERA, with a radar printout folded in her coat. KOVACS, grey crew cut, sits very upright. JOHN sits across from them.*

**VESPERA:** I know every blind spot in the coastal grid. The radar goes quiet for four minutes between sweeps. That's long enough for a small boat.

**KOVACS:** I don't ask what's in the crates. I ask whether the money clears on time.

**JOHN:** And if it doesn't?

**KOVACS:** Then we all have a bad month. Let's make sure it clears.

*(Optional: tap or click John's inside pocket to read the bank letter.)*
**[TEXT: BANK]** *Dear Mr Hollin. This letter confirms your mortgage deposit account. Current balance: £0. Please contact us if your circumstances change.*
*(Shows balance owed and the reminder date. No pressure line.)*

**[CHOICE: How does John take the work?]**
1. **Share the profit evenly.** Steady money, lower exposure.
2. **Pay Vespera for the route, Kovacs for the paperwork.** The best payout, and the most exposure.
3. **Not yet.** Leave a card with a number on it.

**If Share the profit evenly:**
**VESPERA:** Three ways, equal. Fair enough.
**KOVACS:** Fair. Then the paperwork's on me and the route's on her.
**JOHN:** Same boat, same night.
**[STATE]** `share.shadow` = 0.33 each, `heat` +1.

**If Pay Vespera for the route, Kovacs for the paperwork:**
**VESPERA:** The route's worth more than the boat.
**KOVACS:** And the paperwork's worth more than either of you. I keep it off the record. You keep your mouth shut.
**JOHN:** *(a pause)* Agreed.
**[STATE]** `share.shadow` split by role, `heat` +2, `licence.exposure` +1.

**If Not yet:**
**VESPERA:** *(leaves a card on the table)* When you're ready. Radar sweeps don't wait.
**KOVACS:** Consider the offer open. Not for long.
**[STATE]** `flags.shadow_offered` = 1.

*Fade to night, the harbour lights low.*

---

## Scene 7: The Dark Run

*Late. The dock office above Pier 9: a chart table, a radar plot, a radio, and a window onto black water. JOHN stands at the table. Out in the fog, VESPERA's boat idles at the harbour mouth with its lamp lit. LEE PRYCE, the deckhand, is at the rail. Fog reduces visibility to eighty metres.*

**VESPERA:** *(on the radio)* The shoal channel is quicker. The long channel is safer. The chart says the shoal is probably deep. Probably.

**KOVACS:** *(on the radio)* The launch crosses at six hundred metres. Its lamp will be on. Don't let it see you.

**[TEXT]** *Lamp is on. Visibility: 80 m.*

*(The player watches the run from the boat: chase camera by default, bridge camera on request, and the radar plot on the chart table. Vespera steers. John gives orders by radio. The order to switch the lamp on or off can be given at any time.)*

**[GAMEPLAY: Dark Run, Part 1: The Fork]**
**VESPERA:** *(on the radio)* Fork ahead. Shoal or long. Your call, John.

**[ORDER: The fork]**
1. **"Take the shoal channel."** Shorter by 400 m. Depth unknown. *(Target: about one run in five scrapes, for an average captain. The figure comes out of the physics; it is not a dice roll. Pays £320.)*
2. **"Take the long channel."** Safe. Depth known. *(No scrape risk. Pays £150.)*

**[GAMEPLAY: Dark Run, Part 2: The Launch]**

*At six hundred metres, a harbour inspector's launch crosses the route with its lamp on.*

**KOVACS:** *(on the radio)* Launch at two hundred metres. Hold back or push on.

**[ORDER: The launch]**
1. **"Hold back."** Lose 90 seconds. No risk.
2. **"Push on."** Risk being seen.

**Push on, with the lamp on:**
*(Target: about even odds of being seen. The figure comes out of the visibility and distance the physics gives.)*
**[IF SEEN]**
**VESPERA:** *(on the radio, quietly)* They've seen us.
**[TEXT]** *Written warning added to licence file.*
**[STATE]** `heat` +2, `licence` -10.
**[LEDGER]** Licence: −10. Heat: +2.

**Push on, with the lamp off:**
*(Target: about one in seven. Harder to see the water, so more risk of the knocks below.)*
**[IF SEEN]**
Same as above.

**[IF NOT SEEN]**
**KOVACS:** *(on the radio)* Clear. Keep going.
*(No change.)*

**[IF SCRAPE ON SHOAL CHANNEL]**
*The hull grinds on sand. The boat shudders.*
**VESPERA:** *(on the radio)* Touched bottom. Hull's holding.
**[TEXT]** *Hull scrape. Repairs needed.*
**[STATE]** `wellbeing` -1, `coin` -4,000 (£40 repair, paid by the company).
**[LEDGER]** Repairs: −£40. Crew wellbeing: −1.

**[IF HEAVY KNOCK]** *(shoal channel, and the physics and the orders go wrong together)*
*The boat strikes the bottom hard. On deck, LEE PRYCE is thrown against the rail and grips a shoulder. Vespera cuts the engine to idle.*
**VESPERA:** *(on the radio)* Lee's hurt. Easy now, Lee. Stay down.
**JOHN:** *(into the radio)* How bad?
**VESPERA:** Bad enough for a doctor. I can still bring her in.
**JOHN:** Bring her in slowly. There'll be a car waiting at the landing.
**[TEXT]** *Lee Pryce is injured and taken to hospital. Off work for 3 days.*
**[STATE]** `wellbeing` -2, `injured` = 1, `coin` -6,000 (£60 doctor, paid by the company).
**[LEDGER]** Doctor's fee: −£60. Crew wellbeing: −2.

**[ARRIVAL: South warehouse landing]**
*The boat reaches the landing. Crates are unloaded in the dark. Vespera's voice comes through the radio.*
**VESPERA:** *(on the radio)* Good. Clean run. Don't do anything clever on the way back.

**[LEDGER: RUN COMPLETE]**
- Payout to the company: shown.
- Crew shares paid: shown.
- Heat change: shown.
- Licence and crew wellbeing changes: shown.
- Costs: shown.
- Net coin to the company: shown. John's pay for himself is a separate choice at the dock office (Chapter I: the first time, the game shows how).

*Fade to dawn.*

---

## Scene 8: Morning Ledger

*Dawn. The harbour is grey and quiet. JOHN stands on Pier 9. The black tug is moored alongside a grey-hulled second vessel. He has the ledger under one arm and his phone in his hand.*

**[TEXT: MOSS]** *Clean run or dirty one, the buyer wants to know your name.*

*A second message arrives.*

**[TEXT: BANK]** *Payment reminder. Balance outstanding: £0. Please contact us if your circumstances change.*

*(If the player had an inspection, a second line appears.)*
**[TEXT: HARBOUR OFFICE]** *Inspection notice: licence file reviewed. Please attend the quay office at nine.*

**JOHN:** *(V.O.)* I used to watch ships go past and wonder where they went.

*He looks out at the horizon, the way he did as a boy on the seawall.*

**JOHN:** *(V.O.)* Now I decide.

*Fade to black.*

**[TITLE CARD]** CHAPTER II: THE LONG LEDGER

**END OF CHAPTER I**

---

## Open script points

0. **Cold run is the director's version:** Scenes 1 and 2 and the phone insert follow the director's corrected script and the audio in `assets/audio/story/`. The Scene 2 last line is "Be careful out there!" (approved wording pending delivery check). The brochure carries no price line. Scenes 3 and 4 are not yet built.
1. **John's surname:** Hollin, used on the bank letter. Uncommon, and fictional as far as I know; check it against real names before release if that matters.
2. **Deckhand:** Lee Pryce. Named in Scene 7 and in the heavy-knock beat. The name is not gendered in the script, so the voice casting decides.
3. **Continuity fix:** the launch line in Scene 7 was marked as Dev, who is the depot dispatcher and not aboard the boat. It is now Lee Pryce.
3. **Hearing:** provisional. Chapter I ends at a written warning and morning inspection, as in the spec.
4. **Currency in text:** all amounts display in the player's currency using the formatter. The £ values here are for reference.
