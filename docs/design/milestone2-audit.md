# HARBOUR RUN: Milestone 2.1, Audit of the Existing Steering

*Generated from physics.js and game.js (commit of this audit). Every value is unsourced until decision 4 in milestone2-physics-plan.md is answered: the owner has not yet approved web searches for published manoeuvring data. Nothing here is claimed as accurate.*

## 1. Hull classes (physics.js, HELM)

Rudder = seconds from amidships to hard over. Lag = seconds for a turn to build up. Wash = steering from propeller wash at rest, engine ahead.

| Class | Rudder (s) | Lag (s) | Wash | Source |
|---|---|---|---|---|
| Sailing | 0.24 | 0.24 | 0.08 | Not yet sourced (T) |
| Catamaran | 0.3 | 0.3 | 0.08 | Not yet sourced (T) |
| Futuristic | 0.15 | 0.18 | 0.3 | Not yet sourced (T) |
| Hydrofoil | 0.3 | 0.36 | 0.07 | Not yet sourced (T) |
| Pirate | 0.48 | 0.48 | 0.07 | Not yet sourced (T) |
| Carrack | 0.55 | 0.68 | 0.25 | Not yet sourced (T) |
| Galley | 0.3 | 0.4 | 0.6 | Not yet sourced (T) |
| Assault | 0.42 | 0.54 | 0.06 | Not yet sourced (T) |
| Cruise | 0.6 | 0.78 | 0.08 | Not yet sourced (T) |
| Cargo | 0.78 | 0.96 | 0.05 | Not yet sourced (T) |
| Carrier | 0.9 | 1.2 | 0.04 | Not yet sourced (T) |
| Tug | 0.22 | 0.3 | 0.4 | Not yet sourced (T) |
| Icebreaker | 0.6 | 0.8 | 0.06 | Not yet sourced (T) |
| Tanker | 0.9 | 1.25 | 0.04 | Not yet sourced (T) |
| GasTanker | 0.85 | 1.2 | 0.04 | Not yet sourced (T) |
| WarTanker | 0.82 | 1.15 | 0.05 | Not yet sourced (T) |

## 2. Ships in the game that use these classes (game.js, SHIP_CATALOG)

Max speed and turn rate are in the game's units (turn rate in rad/s at full rudder and top speed).

| Ship | Max speed | Accel | Turn rate (rad/s) | Wind resistance | Source |
|---|---|---|---|---|---|
| Cargo Freighter (Cargo) | 205 | 142 | 1.0 | 0.18 | Not yet sourced (T) |
| Tug Boat (Tug) | 190 | 230 | 1.9 | 0.1 | Not yet sourced (T) |

## 3. Notes for sourcing

- The Tug class (azimuth thrusters) is the tug in Chapter I. The Cargo class is the coaster that M2.8 may add.
- The Pirate class is the nearest existing match for the dark-route boat (decision 1, not yet answered).
- A real figure is needed for each of: rudder time, turn build-up time, turning circle, stopping distance, and tow pull. None is in the repo yet.
