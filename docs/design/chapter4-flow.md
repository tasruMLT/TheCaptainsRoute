# HARBOUR RUN: Chapter IV, The Fog Season: Flow

*Missions and decision points for Chapter IV. British English. Rating 8+. Source: missions-and-branches.md.*

```mermaid
flowchart TD
  I["From Chapter III: the crew's injury and the sanctions outcome"] --> M1["IV.1 The licence hearing"]
  M1 --> D1{"DECISION: witnesses and paperwork"}
  D1 -->|"Henrik testifies [legal reputation up]"| M2
  D1 -->|"Henrik does not testify [loyalty down]"| M2
  D1 -->|"Merchant's word, if the sanctions warning was given"| M2
  M2["IV.2 Settle, fight or go dark"] --> D2{"DECISION: the way out"}
  D2 -->|"Pay the settlement [bank debt, licence kept]"| M3
  D2 -->|"Fight it [more heat, licence at risk]"| M3
  D2 -->|"Go fully dark [legal business lost]"| M3
  M3["IV.3 The fog runs (the hardest dark runs)"] --> END
  END["End of Chapter IV: the hearing's result and the licence's fate"] --> CH5["Chapter V: Two Ledgers"]
```

**Decision points**

| # | Mission | Choice | What it sets |
|---|---|---|---|
| 1 | IV.1 hearing | Who speaks for John, and the paperwork | Licence outcome |
| 2 | IV.2 the way out | Settle, fight or go fully dark | Bank debt, heat, and the legal business |
| 3 | IV.3 fog runs | Clean run or caught | Licence and heat for Chapter V |

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  M3["IV.3 The fog runs (dark runs)"] -->|"Capsize: rescued, cargo lost"| CH5["Chapter V"]
  M3 -->|"Arrest: hearing hardens, the fight choice costs more"| CH5
```

An arrest in the fog runs makes the fight-or-settle choice more costly in the endings.

**How it is shown.** The licence hearing is a full 3D scene. Crew testimony and the paperwork trail are shown inside it, through spoken lines and props. An arrest in the fog runs is a phone call or letter, not a repeated scene. See captain-failure-flow.md.
