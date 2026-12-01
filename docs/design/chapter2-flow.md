# HARBOUR RUN: Chapter II, The Long Ledger: Flow

*Missions and decision points for Chapter II, in the same form as the Chapter I flow. British English. Rating 8+. Source: missions-and-branches.md.*

```mermaid
flowchart TD
  I["From Chapter I: a warning on the licence, possibly an inspection"] --> M1["II.1 The quay inspection"]
  M1 --> D1{"DECISION A: the paperwork"}
  D1 -->|"Honest paperwork [legit reputation up]"| M2
  D1 -->|"Thin paperwork [exposure up]"| M2
  M2["II.2 Northern yard contract (legal)"] --> D2{"DECISION B: the contract"}
  D2 -->|"Delivered on time [legit reputation up]"| M3
  D2 -->|"Delivered late [crew loyalty down, bank pressure]"| M3
  M3["II.3 The first loan"] --> D3{"DECISION C: borrow for the boat?"}
  D3 -->|"Borrow [bank debt]"| M4
  D3 -->|"Wait [no debt]"| M4
  M4["II.4 Grey hull sighting, at night from the quay"] --> DR["Dream: the Knights galley (playable), the night after the sighting"]
  DR -. "optional clue: a pencilled chart of the grey ship's channel" .-> M5
  M4 --> M5["II.5 Second dark run (shoal chance now higher)"]
  M5 --> D4{"DECISION D: the run"}
  D4 -->|"Clean arrival [coin up, heat up]"| END
  D4 -->|"Caught [licence hit, cargo at risk]"| END
  END["End of Chapter II: the inspection outcome and the first real debt"] --> CH3["Chapter III: Full Sea"]
```

**Decision points**

| # | Mission | Choice | What it sets |
|---|---|---|---|
| A | II.1 quay inspection | Honest or thin paperwork | Legal reputation, or exposure for later inspections |
| B | II.2 northern yard contract | On time or late | Legal reputation, or crew loyalty and bank pressure |
| C | II.3 first loan | Borrow for the boat or wait | Bank debt, which grows if left unpaid |
| D | II.5 second dark run | Run it through the fork and the launch (as in Chapter I) | Coin and heat, or the licence if caught |

**Dream (optional clue).** The Knights galley dream comes the night after the grey hull sighting. It is playable. Its clue, a pencilled chart of the grey ship's channel, makes the Chapter III grey ship mission easier and quicker. The mission can always be solved without it.

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  M5["II.5 Second dark run (Vespera)"] -->|"Hit: vessel capsizes, crew rescued, cargo lost"| R1{"DECISION: replacement captain"}
  M5 -->|"Seen and boarded: Vespera arrested"| EH["Early hearing: Chapter III opens with IV.1"]
  EH --> CH3["Chapter III, with the hearing first"]
  R1 -->|"Hire a replacement"| M5
  R1 -->|"No replacement"| CH3
```

An arrest here changes the sequence only if Vespera discloses that John assigned the run: then the hearing moves to the start of Chapter III, and the coaster follows it. If she keeps silent, the hearing stays in Chapter IV.

**How it is shown.** The capsize and the arrest on the second dark run are 3D scenes (the first arrest in the story is a key moment). The quay inspection's result is a letter prop. See captain-failure-flow.md.
