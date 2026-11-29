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

## 4. Sourced figures (M2.1, web search, owner's permission)

These are the first real figures. Each is written with its source. They are checks for the test sheet, not yet values for the game's handling.

**IMO manoeuvring criteria (MSC.137(76); explanatory notes MSC/Circ.1053)**

| Test | Criterion | Source |
|---|---|---|
| Turning ability | Advance at most 4.5 ship lengths; tactical diameter at most 5 ship lengths (35° rudder, or the most available) | [Traficom copy of MSC/Circ.1053](https://www.traficom.fi/files/media/regulation/22701-MSC_1-Circ_1053_-_tulkinta_ship_manoeuvrability.pdf) |
| Initial turning | 2.5 ship lengths or less to turn 10° with 10° rudder | same |
| Stopping | Track reach in full-astern stop at most 15 ship lengths | same |
| Zig-zag (yaw checking) | First overshoot at most 25° in the 20°/20° test | same |
| Test speed | At least 90% of the speed at 85% of maximum engine output | same |

Note: these come from third-party copies of the IMO text. The official IMO text should be checked before relying on exact wording.

**Tug bollard pull (for the Tug class)**

- A 2,000 kW azimuth tug is listed at about 60 to 75 tonnes bollard pull, depending on thruster model and propeller size ([Kongsberg US azimuthing thruster](https://www.kongsberg.com/maritime/products/propulsors-and-propulsion-systems/thrusters/us-azimuthing-thruster); [Damen ASD 2111 specification](https://medialibrary.damen.com/m/7f85b4b54edd32ef/original/asd-tug-2111-damen-trading-07815-specification.pdf)).
- Caution: a Damen ASD 2609 with 2,610 kW total is listed at 40.6 t, much lower. The rating basis differs (static or steady; per thruster or total), so compare like with like ([Damen ASD 2609 ICE product sheet](https://media.damen.com/image/upload/v1655732128/catalogue/tugs/ice-class-tugs/asd-2609-ice/product-sheet-asd-tug-2609-ice.pdf)).
- Bollard pull is stated as a static (maximum) and a steady (10-minute average) value ([Wikipedia: bollard pull](https://en.wikipedia.org/wiki/Bollard_pull)).

**Coaster and fast craft**

- No published coaster trial figures were found in this search. The usual source is the vessel's own manoeuvring booklet, or the builder's or class society's trial records. The [ABS Vessel Maneuverability Guide (Feb 2017)](https://ww2.eagle.org/content/dam/eagle/rules-and-guides/current/conventional_ocean_service/145_vesselmaneuverability/Vessel_Maneuverability_Guide_e-Feb17.pdf) describes the tests and the format.
- A single stopping trial is a weak basis for general figures: stopping depends strongly on weather and other conditions ([AG Weser study, large tankers](https://trid.trb.org/View/60673)).
- Skiff (pirates and the dark-route boat): no figures found yet. To be searched next.

**What is still missing:** coaster and skiff figures (for M2.8 and the Skiff class), and the rudder and turn figures per hull class in the HELM table. The HELM table stays as it is, marked unsourced, until these are found.

**Skiff class (pirate and dark-route boats): what the search found (M2.1, owner's decision 12)**

No reliable specification for a pirate skiff was found: length, engine power and top speed are not published in the sources searched. The figures below are proxies from other small craft. They are not claimed as pirate skiff data.

| Figure | Value | Source | Status |
|---|---|---|---|
| Engine power used by pirate groups | About 60 hp on seized boats (reported, not an agency figure) | [Ambrey, reported by Hellenic Shipping News](https://www.hellenicshippingnews.com/suspected-somali-pirates-seize-boat-off-horn-of-africa/) | Reported news figure; weak source |
| Small 115 hp fibreglass boat, top speed | About 30 knots (dealer listing) | [Pirate Boats 21 listing](https://hamble.boatshed.com/pirate_boats_21-boat-271301.html) | Dealer listing; approximate |
| 115 hp outboard on a small patrol hull | About 30 knots, range up to 320 nm | [Swiftships S3-HP2](https://swiftships.com/wp-content/uploads/2025/12/SS_Slick_S3-HP2.pdf) | Manufacturer; not a pirate boat |
| Single 115 hp review, one hull | About 20 knots cruise, about 35 knots top | [Yamaha F115XB review](https://www.tradeaboat.com.au/news-reviews/8283-review-yamaha-f115xb-outboard) | One review; one hull |
| Emergency stop and turning-circle method | Method only, no numbers | [UK government trial forms](https://www.contractsfinder.service.gov.uk/Notice/Attachment/78afa3f8-db15-42a2-9aa9-321ccbbc5ce9) | Method; no figures |
| Skiff speed in one EU NAVFOR-reported approach | About 15 knots (shipping-industry source, not agency) | [Marine Link / shipping-industry report](https://www.marinelink.com/news/destroys-suspect-navfor333627) | Weak source |

**Recommended next step for the Skiff class:** the NATO Shipping Centre identification guide for dhows, skiffs and whalers, which may give dimensions. The search didn't reach its contents. Until then, the Skiff class values stay marked (T).

**Skiff class: shape reference (owner's fallback, M2 decision 12)**

- The NATO Shipping Centre identification guide could not be read: its archived host is blocked from this session. Its dimensions are therefore still unknown.
- The owner's reference photo of an open, white skiff with a raised bow and a low, flat sheer is used for the boat's shape only. No people from the photo are to be used in the game. The photo gives no measurable length or engine power, so the Skiff class figures stay (T).
