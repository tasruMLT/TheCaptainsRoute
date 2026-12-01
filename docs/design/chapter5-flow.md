# HARBOUR RUN: Chapter V, Two Ledgers: Flow

*Missions and decision points for Chapter V. British English. Rating 8+. Source: missions-and-branches.md and the approved mystery answers.*

```mermaid
flowchart TD
  I["From Chapter IV: the licence's fate"] --> M1["V.1 Anna sees the second set of books (at home)"]
  M1 --> D1{"DECISION: does John tell Anna the truth?"}
  D1 -->|"Tells the truth [Anna's trust up]"| M2
  D1 -->|"Does not tell her [Anna's trust down]"| M2
  M2["V.2 Vespera's debt (dark run for Vespera, the debt revealed)"] --> M3
  M3["V.3 The owner of the grey ship (harbour board)"] --> M4
  M4["V.4 Henrik's ultimatum (Pier 9)"] --> D2{"DECISION: the legal business"}
  D2 -->|"Keep the legal business clean [Henrik stays]"| CH6
  D2 -->|"Let him go [Henrik leaves]"| CH6
  CH6["Chapter VI: The Last Tide"]
```

**Decision points**

| # | Mission | Choice | What it sets |
|---|---|---|---|
| 1 | V.1 at home | Tell Anna the truth, or not | Anna's trust, which affects the ending |
| 2 | V.4 Henrik's ultimatum | Keep the legal business clean, or let Henrik go | Henrik's presence in Chapter VI, and the legal side of the endings |

**Revealed here.** Vespera's debt (she owes the buyer for a boat lost early in her career, which is why she takes the dark runs). The owner of the grey ship (the buyer's company, through Moss's family).

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  M2["V.2 Vespera's debt (dark run)"] -->|"Arrest: her debt comes out through court papers, not a visit"| M3
  M2 -->|"Capsize: rescued, cargo lost"| M3
```

If Vespera is arrested here, her debt is revealed through the court papers, which the player reads as a prop. No visit is made, in keeping with the threats rule.

**How it is shown.** If Vespera is arrested, the court papers are a prop the player reads. No separate 3D scene. See captain-failure-flow.md.
