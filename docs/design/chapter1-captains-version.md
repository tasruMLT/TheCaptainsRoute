# HARBOUR RUN: Chapter I, Captains' Version (v2)

*Replaces the John-centred scripts for playable scenes. The earlier scripts (chapter1-scene-scripts.md) stay for reference. British English. Rating 8+ (CLAUDE.md). Story told in 3D: spoken lines in the world, letters and phones as props. The decision prompt is the only UI text.*

---

## Who the player is

- **Solo:** the player is HENRIK for the first tow, then VESPERA for the dark run. One player, both captains, in the order of the story.
- **Multiplayer:** Player 1 is HENRIK (the legal tug). Player 2 is VESPERA (the dark route). Both are captains of vessels.
- **John is in the background.** He is seen, heard, and makes decisions. His prompts (the bank, the licence, the House fund, the harbour office, the hiring of captains) appear on **Player 1's screen** in both modes. In solo, the same prompts appear for the one player.
- **Kovacs** stays on the quay with the paperwork. Kovacs is never a playable captain in Chapter I.

**Decision to confirm:** the white goods truck (old Scene 3) is not playable. It is a cold open that the player watches, because captains are the hook and the truck is John's own work.

---

## Scene 1: The Seawall (cold open, no control)

*Dusk. Two teenagers on a stone seawall. Container ships slide past the breakwater. A radio crackles. MARCO turns a handheld game in his hands. JOHN sits with his knees up, watching the horizon.*

**RADIO:** *(crackling)* ...fog clearing by morning, light winds from the south-west, visibility improving after six...

**MARCO:** Next year they'll have one that fits in your pocket and talks back.

**JOHN:** Ships don't talk. They go places.

**MARCO:** And where would you go?

**JOHN:** *(watching the horizon)* Wherever the curve of the sea ends.

*A long horn sounds. A ship slides behind the breakwater light. Fade to black.*

**TITLE:** HARBOUR RUN

---

## Scene 2: The Flat (cold open, no control)

*Before dawn. A small kitchen. A kettle cools. Study books on the table. On the fridge, a house brochure under a magnet: a terraced house with a green door.*

*ANNA comes in wearing JOHN's work jacket over her pyjamas. JOHN is pulling on his boots.*

**ANNA:** You were up at three.

**JOHN:** Four hours of reading and one of coffee. I'm fine.

**ANNA:** *(nodding at the brochure)* Eleven more payments and that green door is ours.

**JOHN:** Eleven more clean weeks. I'll be back by six.

*He kisses her forehead and goes out. Anna picks up the cold tea and puts it down.*

**ANNA:** *(quietly)* Eleven.

*(The house goal is shown in the 3D brochure, £24,000, and the House fund starts at zero. Anna's trust is set.)*

---

## Scene 3: The Wharf, Morning (cold open, no control)

*Fog over the wharf. JOHN's truck pulls up at Gate 4 and the straddle carrier lifts a forty-foot container onto the rig. DEV, the dispatcher, watches from his booth.*

**DEV:** Forty-foot box of white goods. Don't make me wait.

**JOHN:** I never make anyone wait.

*The rig pulls away. Through the windscreen, the black-hulled tug sits at Pier 9, its stack smoking.*

*(No control. John's delivery is decided by the message in Scene 4.)*

---

## Scene 4: The Message (John's decision, shown to Player 1)

*The cab. Engine idling. John's phone on the dashboard lights up. The message is a phone in the 3D cab, with the words read aloud.*

**MOSS** *(voice on the phone):* White goods clear at Gate 4. Buyer waiting at the south warehouse. Cash bonus if it arrives before noon.

**MOSS:** And if you're done hauling someone else's freight, Pier 9 has a tug ready for a new owner.

*John grips the wheel. The tug is reflected in the glass.*

**DECISION (John's, shown on Player 1's screen):** What does John do first?
1. **Deliver on time.** Take the bonus and keep the record clean. *(Bonus paid to the company; `bonus_taken`.)*
2. **Walk to Pier 9.** Give up the bonus to meet the tug sooner. *(Company coin smaller; `pier9_early`.)*
3. **Later.** Leave Pier 9 for another day. *(Reputation with the legal side; `pier9_later`.)*

*Option 1 is highlighted for the first session.*

---

## Scene 5: Pier 9 (the hire, shown to Player 1)

*Afternoon. Gulls, rope, wet timber. The black tug is moored at the end of the pier. CAPTAIN HENRIK stands on the deck, salt-white whiskers, a logbook in his hand. JOHN walks down the pier with a ledger under his arm. He does not step aboard.*

**HENRIK:** Are you the one who buys boats, or the one who lets someone else run them?

**JOHN:** The second. I keep the books honest. You'd be surprised how many captains forget that.

**HENRIK:** And why should I trust a man who won't come aboard?

**JOHN:** Because I don't need to be on the deck to know where the money goes.

*(If John steps towards the gangway)*
**HENRIK:** Not yet.

**DECISION (John's, shown on Player 1's screen):** How does John bring Henrik in?
1. **Fair share.** Henrik takes 30% of every run.
2. **Fixed wage.** Safer for Henrik, but he keeps his distance.
3. **Show him the ledger.** Honest numbers, no pressure.

*The choice sets Henrik's terms and loyalty, as in the spec. Henrik is now the captain the player takes the tug out with.*

---

## Scene 6: The First Tow (playable: Henrik, Player 1 / solo)

*The tug and a barge. The player is at the wheelhouse of the tug. Henrik is the captain; the player steers the vessel.*

**HENRIK:** Barge is on the tow line. Four hundred metres of channel, and the tide will try to set us onto the bank. Watch the fuel and keep an eye on the port launch. Go on.

*(Playable. The player steers the tug through a narrow channel, towing a barge. The tide pushes every 20 seconds. The port inspector's launch crosses at 90 seconds. Physics decides the result. The player steers; no radio orders in this scene, because the player is the captain.)*

**Clean tow:**
**HENRIK:** Clean through. Not many could do that first time.
*(Company coin +£200, the barge fee. `hull.tug` +5.)*

**Grounded:**
**HENRIK:** Bank took us. Happens to everyone once. Keep the tow line tight next time.
*(`hull.tug` −10; Henrik's loyalty −1; repair bill £30 from the company.)*

**Fuel runs out:**
**HENRIK:** Tank's dry. We drift until the engine's back.
*(No penalty beyond time.)*

*Fade to the café.*

---

## Scene 7: The Back Room (cold scene, John's decision on Player 1's screen)

*Night. A dockside café. Rain on the window. VESPERA, with a radar printout folded in her coat. KOVACS sits very upright. JOHN sits across from them.*

**VESPERA:** I know every blind spot in the coastal grid. The radar goes quiet for four minutes between sweeps. That's long enough for a small boat.

**KOVACS:** I don't ask what's in the crates. I ask whether the money clears on time.

**JOHN:** And if it doesn't?

**KOVACS:** Then we all have a bad month. Let's make sure it clears.

*(John takes the bank letter from his inside pocket. It is a paper in the 3D world, and the balance is £0.)*

**DECISION (John's, shown on Player 1's screen):** How does John take the work?
1. **Share the profit evenly.** Steady money, lower exposure. *(Heat +1.)*
2. **Pay Vespera for the route, Kovacs for the paperwork.** Best payout, most exposure. *(Heat +2; liability exposure +1.)*
3. **Not yet.** Vespera leaves a card on the table. *(`shadow_offered`.)*

**VESPERA:** *(if option 1 or 2)* Fine. My boat, my route. I'll take her out tonight.

---

## Scene 8: The First Dark Run (playable: Vespera, Player 2 / solo)

*Late. The boat leaves the harbour without a transponder. The player is at the helm of VESPERA's boat. LEE PRYCE, the deckhand, stands at the rail. The lamp is on. Fog reduces visibility to eighty metres.*

**VESPERA:** The shoal channel is quicker. The long channel is safer. The chart says the shoal is probably deep. Probably.

*(The fork: the player chooses the channel. Shoal: about one run in five scrapes; pays more. Long: safe; pays less.)*

**KOVACS:** *(on the radio)* The launch crosses at six hundred metres. Its lamp will be on. Don't let it see you.

*(The launch crossing: the player holds back, which costs time and risks nothing, or pushes on, with about even odds of being seen while the lamp is on.)*

**If seen:**
**LEE PRYCE:** *(from the rail, quietly)* They've seen us.
*(A written warning goes on the licence file, which is John's. Heat +2. This is shown on Player 1's screen as a prompt, and as a letter John later reads in the 3D office.)*

**If the shoal channel scrapes:**
*The hull grinds on sand. The boat shudders.*
**VESPERA:** Touched bottom. Hull's holding.
*(Crew wellbeing −1; repair £40 from the company.)*

**If the heavy knock happens (shoal channel, the steering and the timing go wrong together):**
*The boat strikes the bottom hard. LEE PRYCE is thrown against the rail and grips a shoulder. Vespera cuts the engine to idle.*
**VESPERA:** Lee's hurt. Easy now, Lee. Stay down.
**VESPERA:** Bad enough for a doctor. I can still bring her in.
*(Crew wellbeing −2; Lee is off work for 3 days; doctor's fee £60 from the company. John is not hurt.)*

**Landing:**
**VESPERA:** Good. Clean run. Don't do anything clever on the way back.

---

## Scene 9: Morning, Pier 9 (John's prompts on Player 1's screen)

*Dawn. Grey and quiet. The black tug and a grey-hulled vessel side by side. JOHN walks the quay with a ledger under his arm.*

*A letter is in the 3D office, on the dock office table. The bank has sent a reminder. Its balance is £0. If the launch saw the boat last night, a second letter from the harbour office lies beside it, asking for John to attend the quay office.*

**JOHN:** *(to himself)* Clean run or dirty one, the buyer wants to know my name.

*(Moss's voice comes through the phone, as in Scene 4.)*

**MOSS** *(voice on the phone):* Clean run or dirty one, the buyer wants to know your name.

**JOHN:** *(quietly)* I used to watch ships go past and wonder where they went.

*He looks at the horizon, the way he did as a boy on the seawall.*

**JOHN:** Now I decide.

*Fade to black.*

**TITLE:** CHAPTER II: THE LONG LEDGER

---

## What changed from the earlier scripts

- **Playable captains:** the player steers Henrik's tug and Vespera's boat. Before, the player gave orders from the quay.
- **John:** no longer driven or steered. His decisions are prompts on Player 1's screen, and his letters are props in the 3D office.
- **Lee Pryce:** hurt at sea, as before. John is never hurt.
- **Truck:** now a cold open the player watches, not a playable drive. Needs your confirmation.
- **Kovacs:** paperwork and the radio, never a playable captain in Chapter I.

## Open for your approval

1. **The truck** is a cold open in Chapter I, not a drive.
2. **The player captains:** Henrik for the first tow, Vespera for the first dark run, and in multiplayer Henrik is Player 1 and Vespera is Player 2.
3. **The first tow** is played with the captain's steering and no radio orders, because the player is the captain.
