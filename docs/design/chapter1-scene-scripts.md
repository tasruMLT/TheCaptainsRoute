# HARBOUR RUN: Chapter I Scene Scripts

*Full dialogue and on-screen text for Chapter I. Follows the Detailed Spec. British English. PEGI 8. No deaths.*

**Conventions**
- `NAME:` spoken line. `(action)` stage direction.
- `[TEXT]` on-screen text such as messages, toasts or the ledger.
- `[CHOICE]` a player decision. Button labels are shown in full.
- `[STATE]` values changed, as in the spec. Amounts are stored in minor units; £ shown for reference.
- `[LEDGER]` the ledger line shown after the action.

---

## Scene 1: The Seawall

*Dusk. A stone seawall above a grey harbour. Container ships slide past the breakwater. A pocket radio crackles on the wall between two teenagers. TEENAGE JOHN sits with his knees up. MARCO turns a handheld game over in his hands.*

**RADIO:** *(crackling)* ...fog clearing by morning, light winds from the south-west, visibility improving after six...

**MARCO:** Next year they'll have one that fits in your pocket and talks back.

**JOHN:** *(not looking up)* Ships don't talk. They go places.

**MARCO:** And where would you go?

**JOHN:** *(watching the horizon)* Wherever the curve of the sea ends.

*A long, low horn sounds across the water. Both boys turn.*

**MARCO:** That one's going somewhere, all right.

*The ship slides behind the breakwater light. Fade to black.*

**[TITLE CARD]** HARBOUR RUN

---

## Scene 2: The Flat

*Before dawn. A small kitchen. A kettle ticks as it cools. Study books are stacked on the table beside a cup of tea gone cold. On the fridge, a house brochure is held up by a magnet: a terraced house with a green door.*

*ANNA comes in wearing JOHN's work jacket over her pyjamas. JOHN is pulling on his boots by the door.*

**ANNA:** You were up at three.

**JOHN:** Four hours of reading and one of coffee. I'm fine.

**ANNA:** You said that last week.

**JOHN:** And I was fine last week.

*(Optional tap or click on the brochure.)*
**[TEXT]** *Brochure: Two-bed terrace, Harbour Street. Deposit required: £24,000.*
**[STATE]** `goal.deposit` = 2,400,000 (minor units).

**ANNA:** *(nodding at the brochure)* Eleven more payments and that green door is ours.

**JOHN:** Eleven more clean weeks. I'll be back by six.

**ANNA:** Be back by six and mind the wet roads.

**JOHN:** I always mind the roads.

**ANNA:** You always say that too.

*He kisses her forehead, takes his keys from the hook, and goes out. The door closes softly. Anna picks up the cold tea, looks at it, and puts it down.*

**ANNA:** *(quietly, to herself)* Eleven.

**[STATE]** `flags.anna_trust` = 1.

*Camera follows John to the driveway. Fade to the depot.*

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

**[GAMEPLAY: Tug Training]**
**HENRIK:** Barge is on the tow line. Four hundred metres of channel, and the tide will try to push us onto the bank. Watch the fuel and keep your eye on the port launch. Go on.

**[TEXT]** *Tug training: keep the barge off the banks.*

*(Player tows the barge through the channel. Tide pushes every 20 seconds. Port inspector's launch crosses at 90 seconds.)*

**Successful run:**
**HENRIK:** Clean through. Not many could do that first time.
**[STATE]** `coin` +20,000 (£200), `hull.tug` +5.
**[LEDGER]** Barge delivery: +£200. Tug repair fund: +5.

**Grounded:**
**HENRIK:** Bank took us. Happens to everyone once. Next time, keep the tow line tight.
**[STATE]** `hull.tug` -10, `loyalty.henrik` -1, repair bill £30.
**[LEDGER]** Repair bill: −£30.

**Fuel runs out:**
**HENRIK:** Tank's dry. Restart the engine when you're ready.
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

*Late. The boat's wheelhouse. A paper chart on the console with a route marked in pencil. Fog reduces visibility to eighty metres. The lamp is on. LEE PRYCE, the deckhand, stands at the rail.*

**VESPERA:** *(on the radio)* The shoal channel is quicker. The long channel is safer. The chart says the shoal is probably deep. Probably.

**KOVACS:** *(on the radio)* The launch crosses at six hundred metres. Its lamp will be on. Don't let it see you.

**[TEXT]** *Lamp is on. Visibility: 80 m.*

**[GAMEPLAY: Dark Run, Part 1: The Fork]**

**Choice A: Shoal channel**
**[TEXT]** *Shorter by 400 m. Depth unknown.*
*(20% scrape chance. Coin £320 on success.)*

**Choice B: Long channel**
**[TEXT]** *Safe. Depth known.*
*(No scrape chance. Coin £150.)*

**[GAMEPLAY: Dark Run, Part 2: The Launch]**

*At six hundred metres, a harbour inspector's launch crosses the route with its lamp on.*

**KOVACS:** *(on the radio)* Launch at two hundred metres. Hold back or push on.

**[CHOICE: The launch]**
1. **Hold back.** Lose 90 seconds. No risk.
2. **Push on.** Risk being seen.

**Push on, with lamp on:**
*(50% chance of being seen.)*
**[IF SEEN]**
**LEE PRYCE:** *(from the rail, quietly)* They've seen us.
**[TEXT]** *Written warning added to licence file.*
**[STATE]** `heat` +2, `licence` -10.
**[LEDGER]** Licence: −10. Heat: +2.

**Push on, with lamp off:**
*(15% chance of being seen.)*
**[IF SEEN]**
Same as above.

**[IF NOT SEEN]**
**KOVACS:** *(on the radio)* Clear. Keep going.
*(No change.)*

**[IF SCRAPE ON SHOAL CHANNEL]**
*The hull grinds on sand. The boat shudders.*
**[TEXT]** *Hull scrape. Repairs needed.*
**[STATE]** `wellbeing` -1, `coin` -4,000 (£40 repair).
**[LEDGER]** Repairs: −£40. Wellbeing: −1.

**[IF HEAVY KNOCK]** *(shoal channel, timing failure)*
*The boat strikes hard. John is thrown against the wheel and grips his shoulder. LEE PRYCE steadies him and helps him sit.*
**LEE PRYCE:** Easy. Easy now.
**JOHN:** *(breathing hard)* I'm fine. Keep her on course.
**[TEXT]** *John is injured. He is taken to hospital. Run paused for 3 days.*
**[STATE]** `wellbeing` -2, `injured` = 1, `coin` -6,000 (£60 doctor), Vespera covers the route.
**[LEDGER]** Doctor's fee: −£60. Wellbeing: −2.

**[ARRIVAL: South warehouse landing]**
*The boat reaches the landing. Crates are unloaded in the dark. Vespera's voice comes through the radio.*
**VESPERA:** *(on the radio)* Good. Clean run. Don't do anything clever on the way back.

**[LEDGER: RUN COMPLETE]**
- Payout: shown.
- Heat change: shown.
- Licence and Wellbeing changes: shown.
- Costs: shown.
- Net coin: shown.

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

1. **John's surname:** Hollin, used on the bank letter. Uncommon, and fictional as far as I know; check it against real names before release if that matters.
2. **Deckhand:** Lee Pryce. Named in Scene 7 and in the heavy-knock beat. The name is not gendered in the script, so the voice casting decides.
3. **Continuity fix:** the launch line in Scene 7 was marked as Dev, who is the depot dispatcher and not aboard the boat. It is now Lee Pryce.
3. **Hearing:** provisional. Chapter I ends at a written warning and morning inspection, as in the spec.
4. **Currency in text:** all amounts display in the player's currency using the formatter. The £ values here are for reference.
