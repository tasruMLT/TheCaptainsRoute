# HARBOUR RUN: Captain Failure Flow

*What happens when a captain does not finish the job: the vessel capsizes, or the captain is arrested. The rules here apply to every chapter's flow. British English. Rating 8+: no deaths; crew are rescued; arrests are shown through the police, the hearing and the paperwork.*

## The rules

1. **Capsize.** A vessel can capsize only when hit (by a hazard such as ice or a heavy knock, or by a rocket or missile in a pirate attack). A capsize ends the job: the crew are rescued, the cargo is lost or recovered, the vessel is lost or raised for repair. Nobody dies.
2. **Arrest.** A captain is arrested when the launch or the harbour police catch the captain with illicit cargo. The arrest itself is random: it depends on the run, not on John's choices. Arrest ends the job and takes the captain out of the story for a time.
2a. **Disclosure.** An arrested captain may tell the police that John assigned the illicit job. Only then does John's licence take a hit and the hearing follow. If the captain keeps silent, the arrest does not touch John's licence directly, and the captain takes the consequences alone.
3. **John is liable only through disclosure.** After an arrest, John's licence is affected only if the captain discloses that John assigned the job. A capsize never touches John's licence directly; it hits the company's money.
4. **Replacement.** John chooses a replacement captain from those he has hired. If none is available, the mission is reassigned, or the company sails without that run.
5. **Story sequence.** An arrest can move a later story event forward. Such a move is recorded as a flag and shown in the chapter flow.

## What can hit John's licence

John's licence can be hit in several ways. Disclosure by an arrested captain is one of them, not the only one.

| Trigger | How it happens | Licence effect |
|---|---|---|
| **Seen by the launch** | The inspector sees the boat run dark (Chapter I, Scene 8; later runs) | Written warning, licence -10 |
| **Quay inspection** | Heat above the threshold brings an inspection; thin paperwork is found (II.1) | Warning, or a hit if the paperwork is false |
| **Customs seizure** | Illicit or sanctioned cargo is found at the quay (III.4) | Licence suspended, hearing called |
| **Wreck investigation** | A capsized vessel is raised and illicit cargo or manifests are found (any chapter) | Licence hit, hearing called |
| **Crew testimony** | A crew member, such as Lee Pryce, tells the investigators what John ordered, if the crew are questioned | Licence hit; depends on the crew's loyalty |
| **Paperwork trail** | Kovacs's false paperwork is traced during a hearing or an inspection (IV.1) | Licence hit; the hearing is harder |
| **Merchant complaint** | The merchant of the sanctions cargo reports the company, if they were not warned | Licence hit, hearing called |
| **Captain's disclosure** | An arrested captain says John assigned the job (2a above) | Licence hit, hearing called |

These triggers are checked in the order the story reaches them. The early hearing (Chapter II or III) happens when any trigger that calls a hearing fires.

## What is shown in 3D, and what is told another way

Not every failure or licence trigger is drawn as a 3D scene. Only the key moments get a full scene, so the story stays clear. The rest are told through a prop (a letter, the phone), a spoken line, or the ledger on John's screen. Nothing is shown as a text panel.

**Drawn in 3D (key scenes)**

| Moment | Why it is a scene |
|---|---|
| **A vessel capsizing** | It is a gameplay event: the physics and the rescue are the story. Crew are rescued, shown calmly. |
| **A captain's arrest at the quay** | The first arrest in the story is a 3D scene (decided by the owner). It is a turning point: the police wait on the quay and board calmly; nobody is hurt. |
| **The sanctions cargo found (III.4)** | The crates in the hold, the police on the quay: the most important discovery in the story. |
| **The licence hearing (IV.1)** | The hearing room, the witnesses and John's choice: the climax of the middle of the story. |
| **Seen by the launch** | Already part of the dark run: the launch crossing and its lamp, drawn as the player sails. |

**Told through props, voice or the ledger (no separate 3D scene)**

| Event | How it is shown |
|---|---|
| Quay inspection result (II.1) | A letter from the harbour office, picked up and read as a prop |
| Wreck investigation | A letter from the harbour board, a prop |
| Captain's disclosure | A voice message or a letter, with John's prompt on Player 1's screen |
| Crew testimony | Spoken in the hearing (IV.1), by the crew's own voices |
| Paperwork trail | Papers shown as props in the hearing, with Kovacs's spoken answer |
| Merchant complaint | A letter prop |
| Later arrests (after the first) | A phone call or letter, with the ledger line; not a repeated scene |

## The flow

```mermaid
flowchart TD
  J["Captain-run mission starts"] --> O{"Outcome"}
  O -->|"Completed"| NEXT["Next scene, as planned"]
  O -->|"Vessel capsizes (hit)"| C1["Crew rescued, no deaths; cargo lost or recovered"]
  C1 --> C2["Vessel lost or raised for repair; company debt or repair cost"]
  C2 --> R1{"DECISION: replacement captain"}
  R1 -->|"Hire a replacement"| RETRY["Mission reassigned to the new captain"]
  R1 -->|"No replacement"| SKIP["Run dropped; loyalty of the captains changes"]
  O -->|"Captain arrested"| A1["Harbour police take the captain; cargo seized"]
  A1 --> D{"DECISION: does the captain disclose John?"}
  D -->|"Silent: the captain takes the consequences alone"| QUIET["John's licence untouched; the captain is out of the story"]
  D -->|"Discloses John assigned the job"| A2["John's licence hit: hearing called"]
  A2 --> W{"Where in the story?"}
  W -->|"Chapter I"| NA["Not reachable: the worst is a warning (decided)"]
  W -->|"Chapter II or III"| EH["Early hearing: Chapter IV's hearing moves forward"]
  W -->|"Chapter IV to VI"| LATE["Ending flags: caught path"]
  EH --> R2{"DECISION: replacement captain"}
  LATE --> R2
  R2 --> NEXTSTORY["Story continues; the arrested captain's threads are handled by letter, not visit"]
```

## Which captain, which effect

| Captain | Role | If arrested | If the vessel capsizes |
|---|---|---|---|
| Henrik | Legal tug captain | His legal jobs (II.2, III.1) pass to a replacement; his ultimatum (V.4) changes | The tow or coaster is lost; company debt |
| Vespera | Dark-route captain | Her debt (V.2) comes out through court papers, not a visit; dark runs need a replacement | The dark run is lost; cargo and heat |
| Kovacs | Paperwork | The paperwork passes to John; the hearing (IV.1) loses a witness | Not a captain at sea; not affected |
| Lee Pryce | Deckhand | Not a captain; not affected | Rescued, shown calmly; off work if hurt |

## Notes for each chapter

- **Chapter I:** capsize is not reachable (no pirates, no hits that capsize), and arrest is not reachable (decided). The first dark run's failure is the heavy knock (see the flow).
- **Chapter II:** the second dark run can be ended by capsize (a hit) or arrest (seen and boarded). An arrest of Vespera brings the early hearing into Chapter III.
- **Chapter III:** the coaster in winter seas can capsize; the winter accident can capsize; the sanctions cargo can end in an arrest at the quay, which brings the early hearing in.
- **Chapter IV:** the fog runs can end in arrest, which hardens the fight-or-settle choice.
- **Chapter V:** Vespera's debt run (V.2) can end in arrest; her debt then comes out through court papers.
- **Chapter VI:** the big cargo can capsize (Lost Anchor path) or end in arrest (Quiet Hand path).
