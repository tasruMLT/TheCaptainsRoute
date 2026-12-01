# HARBOUR RUN: Chapter III, Full Sea: Flow

*Missions and decision points for Chapter III. British English. Rating 8+. Source: missions-and-branches.md and the sanctions scene. The coaster is a Chapter III mission.*

```mermaid
flowchart TD
  I["From Chapter II: the first real debt"] --> M1["III.1 The coaster in winter seas (playable)"]
  M1 --> M2["III.2 Kovacs's past (dialogue on the quay)"]
  M2 --> M3["III.3 Winter accident (dark run in bad weather)"]
  M3 -->|"Lee Pryce hurt, off work"| M4
  M4["III.4 The sanctions cargo (legal contract, dangerous crates)"] --> D1{"DECISION: the sanctioned crates"}
  D1 -->|"Warn the merchant and turn back [reputation up, small heat]"| M5
  D1 -->|"Say nothing and carry on [caught at the quay]"| M5
  D1 -->|"Try to get the crates off before the quay [caught or not]"| M5
  M5["III.5 The grey ship, close up (from a second vessel)"] --> CH4["Chapter IV: The Fog Season"]
```

**Decision points**

| # | Mission | Choice | What it sets |
|---|---|---|---|
| 1 | III.1 the coaster | How the winter run is handled (physics and orders) | Cargo and crew results |
| 2 | III.2 Kovacs's past | Kovacs tells the truth about the navy (answer approved) | Kovacs's character and the later hearing |
| 3 | III.4 the sanctions cargo | Warn and turn back, say nothing, or try to unload before the quay | Whether John is caught, and the merchant's word at the hearing |

**Notes.** Lee's injury in III.3 is shown calmly and does not change the route. The sanctions cargo is not illicit for the merchant: the company is liable whoever was at the helm. The grey ship's owner is still hidden at the end of III.5.

## Failure branches (captain not completing the job)

```mermaid
flowchart TD
  M1["III.1 The coaster in winter seas (Henrik)"] -->|"Capsize: coaster lost, company debt"| M2
  M3["III.3 Winter accident (dark run)"] -->|"Capsize: rescued, cargo lost"| M4
  M4["III.4 The sanctions cargo"] -->|"Arrest at the quay: licence suspended"| EH["Early hearing: IV.1 with a suspended licence"]
  EH --> CH4["Chapter IV, fight or settle, with the licence already suspended"]
```

The sanctions cargo can end in arrest at the quay. The hearing comes forward only if the captain discloses that John assigned the cargo.

**How it is shown.** The sanctions cargo found at the quay is a full 3D scene, with the arrest if it happens. A capsize in winter seas is drawn as it happens. Later arrests and the merchant's complaint are letters or phone calls. See captain-failure-flow.md.
