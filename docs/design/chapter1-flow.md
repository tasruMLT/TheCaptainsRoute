# HARBOUR RUN: Chapter I, White Goods: Flow

*Scenes and decision points for Chapter I, with the cold run. British English. Rating 8+. The full script is in chapter1-full-script.md.*

```mermaid
flowchart TD
  T["Title card: HARBOUR RUN"] --> S1["Scene 1: Seawall (cold open)"]
  S1 --> P["Phone insert: MOSS 'Early start?'"]
  P --> S2["Scene 2: Flat (cold open)"]
  S2 --> S3["Scene 3: Wharf, Gate 4 (cold open)"]
  S3 --> S4["Scene 4: Cab, Moss's offer"]
  S4 --> D1{"DECISION 1: first move"}
  D1 -->|"Deliver on time [bonus_taken]"| S5
  D1 -->|"Walk to Pier 9 [pier9_early]"| S5
  D1 -->|"Later [pier9_later]"| S5
  S5["Scene 5: Pier 9, Henrik"] --> D2{"DECISION 2: bring Henrik in"}
  D2 -->|"Fair share"| S6
  D2 -->|"Fixed wage"| S6
  D2 -->|"Show the ledger"| S6
  S6["Scene 6: First tow (Henrik steers)"] --> S7
  S7["Scene 7: Back room, Vespera and Kovacs"] --> D3{"DECISION 3: the dark work"}
  D3 -->|"Share evenly [heat +1]"| S8
  D3 -->|"Pay for route and paperwork [heat +2, exposure +1]"| S8
  D3 -->|"Not yet [shadow_offered]"| S9
  S8["Scene 8: First dark run (Vespera steers)"] --> D4{"DECISION 4: shoal or long channel"}
  D4 -->|"Shoal: about 20% scrape, more coin"| D5
  D4 -->|"Long: safe, less coin"| D5
  D5{"DECISION 5: the launch, hold back or push on"} -->|"Hold back: lose 90 s"| S9
  D5 -->|"Push on and seen: warning, licence -10"| S9
  D5 -->|"Push on, not seen"| S9
  S8 -. "heavy knock: Lee hurt, 3 days" .-> S9
  S9["Scene 9: Morning, Pier 9"] --> CH2["Chapter II: The Long Ledger"]
```

**Decision points**

| # | Where | Choice | What it sets |
|---|---|---|---|
| 1 | Scene 4, the cab | Deliver on time / Walk to Pier 9 / Later | Bonus, Pier 9 timing, legal reputation |
| 2 | Scene 5, Pier 9 | Fair share / Fixed wage / Show the ledger | Henrik's share and loyalty |
| 3 | Scene 7, back room | Share evenly / Pay for route and paperwork / Not yet | Heat, liability exposure, or a card left behind |
| 4 | Scene 8, the fork | Shoal channel / Long channel | Coin, and the scrape chance (about 20%) |
| 5 | Scene 8, the launch | Hold back / Push on | Heat and the licence if seen |

The first tow (Scene 6) and the dark run's outcomes (scrape, heavy knock, landing) don't change the route. They set hull damage, crew wellbeing and the ledger, and every branch reaches Scene 9.

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  S6["Scene 6: First tow (Henrik)"] -->|"Grounded: hull damage, Henrik's loyalty down"| S7
  S8["Scene 8: Dark run (Vespera)"] -->|"Heavy knock: Lee hurt, Vespera brings her in, run ends"| S9
  S8 -->|"Arrest: not reachable in Chapter I (decided)"| S9
  S8 -->|"Capsize: not reachable in Chapter I"| S9
```

The first tow and the first dark run can end badly without changing the route. See captain-failure-flow.md for the rules.
