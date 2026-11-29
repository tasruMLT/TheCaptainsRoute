// The ship's steering in pure form (milestone 2): no drawing, no game state,
// so it can be tested in Node (tools/test-physics.js) and shared by the
// desktop game and the Android app. game.js passes in each ship's own figures.
// See docs/design/milestone2-physics-plan.md.
(function (root) {
  "use strict";

  // Per hull class: rudder = seconds from amidships to hard over; lag = seconds
  // for a turn to build up (bigger, heavier hulls are slower); wash = steering
  // from propeller wash at a standstill, engine ahead (share of full).
  // Sources for each class are listed in docs/design/milestone2-audit.md.
const HELM = {
  Sailing: { rudder: 0.24, lag: 0.24, wash: 0.08 },
  Catamaran: { rudder: 0.3, lag: 0.3, wash: 0.08 },
  Futuristic: { rudder: 0.15, lag: 0.18, wash: 0.3 }, // vectored thrust
  Hydrofoil: { rudder: 0.3, lag: 0.36, wash: 0.07 },
  Pirate: { rudder: 0.48, lag: 0.48, wash: 0.07 },
  Carrack: { rudder: 0.55, lag: 0.68, wash: 0.25 }, // backed headsails help her round, even with no way on
  Galley: { rudder: 0.3, lag: 0.4, wash: 0.6 }, // oars: turns almost on the spot
  Assault: { rudder: 0.42, lag: 0.54, wash: 0.06 },
  Cruise: { rudder: 0.6, lag: 0.78, wash: 0.08 }, // pod drives and bow thrusters
  Cargo: { rudder: 0.78, lag: 0.96, wash: 0.05 },
  Carrier: { rudder: 0.9, lag: 1.2, wash: 0.04 },
  Tug: { rudder: 0.22, lag: 0.3, wash: 0.4 }, // azimuth thrusters: turns on the spot
  Icebreaker: { rudder: 0.6, lag: 0.8, wash: 0.06 },
  Tanker: { rudder: 0.9, lag: 1.25, wash: 0.04 },
  GasTanker: { rudder: 0.85, lag: 1.2, wash: 0.04 },
  WarTanker: { rudder: 0.82, lag: 1.15, wash: 0.05 }
};

const ASTERN_STEERING = 0.5; // a rudder steers poorly going astern
const TURN_SPEED_LOSS = 0.35; // share of speed lost per second in a full-rate turn

function clampValue(value, low, high) {
  return Math.min(high, Math.max(low, value));
}

// One step of the helm. `h` holds the rudder (-1 port .. 1 starboard) and the
// turn rate (yaw, rad/s); `helm` is the hull class's figures; `skill` is the
// helmsman's skill from 0 (novice) to 1 (best). Returns the new turn rate.
function helmStep(h, helm, turnRate, maxSpeed, steer, throttle, speed, dt, skill) {
  const quick = 1 - 0.3 * skill; // a good helmsman answers sooner
  h.rudder += clampValue(steer - h.rudder, -dt / (helm.rudder * quick), dt / (helm.rudder * quick));
  const flow = speed < 0
    ? (speed / maxSpeed) * ASTERN_STEERING
    : Math.max(speed / maxSpeed, helm.wash * Math.max(0, throttle));
  h.yaw += (h.rudder * turnRate * flow - h.yaw) * (1 - Math.exp(-dt / (helm.lag * quick)));
  return h.yaw;
}

// Share of speed kept after a step of turning at `yaw`.
function turnSpeedKeep(turnRate, yaw, dt) {
  return 1 - TURN_SPEED_LOSS * Math.min(1, Math.abs(yaw) / turnRate) * dt;
}

const api = { HELM, ASTERN_STEERING, TURN_SPEED_LOSS, helmStep, turnSpeedKeep };
root.HarbourPhysics = api;
if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
