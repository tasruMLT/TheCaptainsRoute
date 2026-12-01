# HARBOUR RUN: Chapter VI, The Last Tide: Flow

*Missions, decision points and endings for Chapter VI. British English. Rating 8+. Source: missions-and-branches.md and the endings in harbour-run-game-plan.md.*

```mermaid
flowchart TD
  I["From Chapter V: the flags built across the game"] --> M1["VI.1 The big cargo in a bad tide (largest run)"]
  M1 --> D1{"DECISION: the route and the orders"}
  D1 -->|"Good route and orders [clean outcome]"| M2
  D1 -->|"Poor route or orders [caught or damaged]"| M2
  M2["VI.2 The warehouse company's owner revealed (the shell company)"] --> END{"Endings, set by the flags"}
  END -->|"Licence clean, legal fleet grown, dark ties cut"| E1["The Clean Captain: the house is bought, a small honest company"]
  END -->|"Dark network grown, heat managed, licence lost"| E2["The Quiet Hand: the house is bought; John is caught and sentenced; Anna stays"]
  END -->|"Both ledgers kept, heat watched"| E3["The Balanced Keel: the house is bought, the business is precarious"]
  END -->|"Debt grown, crew lost, licence suspended"| E4["The Lost Anchor: the house is sold; John returns to the seawall"]
```

**Decision points**

| # | Mission | Choice | What it sets |
|---|---|---|---|
| 1 | VI.1 the big cargo | Route and orders in the bad tide | Whether the run is clean, caught or damaged |
| 2 | Endings | The flags built across Chapters I to VI | Which of the four endings is shown |

**Revealed here.** The warehouse company's owner: a local businessman who also sits on the harbour board, behind a shell company.

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  M1["VI.1 The big cargo in a bad tide"] -->|"Capsize: cargo lost, company ruined"| LA["Lost Anchor path"]
  M1 -->|"Arrest: caught with cargo"| QH["Quiet Hand path"]
  M1 -->|"Completed"| M2["VI.2 The warehouse company's owner"]
```

A capsize leads to the Lost Anchor; an arrest leads to the Quiet Hand. A clean run continues to the endings as planned.

**How it is shown.** A capsize in the final run is drawn in 3D. An arrest is a short 3D scene at the quay, leading to the ending. See captain-failure-flow.md.
