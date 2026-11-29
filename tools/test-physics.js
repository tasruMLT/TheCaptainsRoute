// Tests for physics.js (milestone 2, step M2.2: the steering moved unchanged).
// Run:  node tools/test-physics.js
"use strict";
const assert = require("node:assert/strict");
const P = require("../physics.js");

let passed = 0;
function test(name, fn) {
  try {
    fn();
    passed += 1;
    console.log(`ok   ${name}`);
  } catch (error) {
    console.error(`FAIL ${name}\n     ${error.message}`);
    process.exitCode = 1;
  }
}

// The steering as it was in game.js before the move, copied verbatim, with the
// game's own ship and crew functions replaced by plain arguments. The move is
// correct if the new functions give exactly the same numbers.
const ASTERN_STEERING = 0.5;
const TURN_SPEED_LOSS = 0.35;
function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }
function oldHelmStep(h, ship, helm, skill, steer, throttle, speed, dt) {
  const quick = 1 - 0.3 * skill;
  h.rudder += clamp(steer - h.rudder, -dt / (helm.rudder * quick), dt / (helm.rudder * quick));
  const flow = speed < 0
    ? (speed / ship.maxSpeed) * ASTERN_STEERING
    : Math.max(speed / ship.maxSpeed, helm.wash * Math.max(0, throttle));
  h.yaw += (h.rudder * ship.turnRate * flow - h.yaw) * (1 - Math.exp(-dt / (helm.lag * quick)));
  return h.yaw;
}
function oldTurnSpeedKeep(ship, yaw, dt) {
  return 1 - TURN_SPEED_LOSS * Math.min(1, Math.abs(yaw) / ship.turnRate) * dt;
}

// A repeatable random number source, so failures can be reproduced.
let seed = 12345;
function rand() {
  seed = (seed * 1103515245 + 12345) & 0x7fffffff;
  return seed / 0x7fffffff;
}
const range = (lo, hi) => lo + (hi - lo) * rand();

test("every hull class is in the table", () => {
  const names = ["Sailing", "Catamaran", "Futuristic", "Hydrofoil", "Pirate", "Carrack", "Galley", "Assault", "Cruise", "Cargo", "Carrier", "Tug", "Icebreaker", "Tanker", "GasTanker", "WarTanker"];
  for (const n of names) assert.ok(P.HELM[n], n);
  assert.equal(Object.keys(P.HELM).length, names.length);
});

test("helmStep matches the old steering exactly over 20,000 random cases", () => {
  for (let i = 0; i < 20000; i += 1) {
    const classes = Object.values(P.HELM);
    const helm = classes[Math.floor(rand() * classes.length)];
    const ship = { maxSpeed: range(40, 320), turnRate: range(0.5, 2.2) };
    const skill = Math.floor(rand() * 5) / 4; // the five crew ranks: 0.2 .. 1 (and 0)
    const steer = [-1, -0.5, 0, 0.5, 1][Math.floor(rand() * 5)];
    const throttle = range(-1, 1);
    const speed = range(-80, ship.maxSpeed);
    const dt = range(0.005, 0.05);
    const a = { rudder: range(-1, 1), yaw: range(-1, 1) };
    const b = { ...a };
    const oldYaw = oldHelmStep(a, ship, helm, skill, steer, throttle, speed, dt);
    const newYaw = P.helmStep(b, helm, ship.turnRate, ship.maxSpeed, steer, throttle, speed, dt, skill);
    assert.equal(newYaw, oldYaw, `yaw, case ${i}`);
    assert.equal(b.rudder, a.rudder, `rudder, case ${i}`);
  }
});

test("turnSpeedKeep matches the old formula over random turns", () => {
  for (let i = 0; i < 5000; i += 1) {
    const ship = { turnRate: range(0.5, 2.2) };
    const yaw = range(-3, 3);
    const dt = range(0.005, 0.05);
    assert.equal(P.turnSpeedKeep(ship.turnRate, yaw, dt), oldTurnSpeedKeep(ship, yaw, dt));
  }
});

test("a tug turns on the spot; a sailing boat does not turn from rest", () => {
  const ship = { maxSpeed: 190, turnRate: 1.9 };
  const dt = 0.02;
  const tug = { rudder: 0, yaw: 0 };
  for (let t = 0; t < 200; t += 1) P.helmStep(tug, P.HELM.Tug, ship.turnRate, ship.maxSpeed, 1, 1, 0, dt, 0.5);
  assert.ok(tug.yaw > 0.5, `tug yaw ${tug.yaw.toFixed(3)} rad/s`);
  const sail = { rudder: 0, yaw: 0 };
  for (let t = 0; t < 200; t += 1) P.helmStep(sail, P.HELM.Sailing, ship.turnRate, ship.maxSpeed, 1, 0, 0, dt, 0.5);
  assert.equal(sail.yaw, 0, "no way on, no wash: no turn");
});

test("steering astern is weaker than ahead at the same speed", () => {
  const ship = { maxSpeed: 200, turnRate: 1.5 };
  const ahead = { rudder: 0, yaw: 0 };
  const astern = { rudder: 0, yaw: 0 };
  for (let t = 0; t < 300; t += 1) {
    P.helmStep(ahead, P.HELM.Cargo, ship.turnRate, ship.maxSpeed, 1, 1, 100, 0.02, 0.5);
    P.helmStep(astern, P.HELM.Cargo, ship.turnRate, ship.maxSpeed, 1, -1, -100, 0.02, 0.5);
  }
  assert.ok(Math.abs(astern.yaw) < Math.abs(ahead.yaw) * 0.6, `astern ${astern.yaw} vs ahead ${ahead.yaw}`);
});

test("a better helmsman answers sooner", () => {
  const ship = { maxSpeed: 200, turnRate: 1.5 };
  const novice = { rudder: 0, yaw: 0 };
  const expert = { rudder: 0, yaw: 0 };
  for (let t = 0; t < 10; t += 1) {
    P.helmStep(novice, P.HELM.Cargo, ship.turnRate, ship.maxSpeed, 1, 1, 100, 0.02, 0);
    P.helmStep(expert, P.HELM.Cargo, ship.turnRate, ship.maxSpeed, 1, 1, 100, 0.02, 1);
  }
  assert.ok(expert.rudder > novice.rudder, "the expert's rudder moves further in the same time");
});

test("speed is lost in a turn, never gained, and by more the harder the turn", () => {
  const dt = 0.02;
  const gentle = P.turnSpeedKeep(1.5, 0.2, dt);
  const hard = P.turnSpeedKeep(1.5, 1.5, dt);
  assert.ok(gentle <= 1 && hard <= 1 && hard < gentle && hard > 0.9, `${gentle} ${hard}`);
  assert.equal(P.turnSpeedKeep(1.5, 0, dt), 1, "no turn, no loss");
});

test("a loaded hull answers the rudder and builds a turn more slowly", () => {
  const empty = P.loadedHelm(P.HELM.Cargo, 0);
  const full = P.loadedHelm(P.HELM.Cargo, 1);
  assert.deepEqual(empty, P.HELM.Cargo, "empty: unchanged");
  assert.ok(full.rudder > empty.rudder && full.lag > empty.lag, "full: slower");
  assert.equal(full.wash, P.HELM.Cargo.wash);
});

test("a loaded hull turns less sharply at full rudder", () => {
  assert.equal(P.loadedTurnRate(1.5, 0), 1.5);
  assert.ok(P.loadedTurnRate(1.5, 1) < 1.5);
  assert.ok(P.loadedTurnRate(1.5, 0.5) < P.loadedTurnRate(1.5, 0.2), "more load, less turn");
});

test("load is clamped to 0..1", () => {
  assert.deepEqual(P.loadedHelm(P.HELM.Tug, -5), P.HELM.Tug);
  assert.deepEqual(P.loadedHelm(P.HELM.Tug, 9), P.loadedHelm(P.HELM.Tug, 1));
  assert.equal(P.loadedTurnRate(2, 9), P.loadedTurnRate(2, 1));
});

test("the tow speed limit grows with the square root of the pull, falls with drag", () => {
  const base = P.towSpeedLimit(4, 0.01);
  assert.ok(Math.abs(P.towSpeedLimit(16, 0.01) - 2 * base) < 1e-9, "four times the pull, twice the speed");
  assert.ok(P.towSpeedLimit(4, 0.04) < base, "more drag, slower");
  assert.equal(P.towSpeedLimit(0, 0.01), 0, "no pull, no tow");
  assert.equal(P.towSpeedLimit(4, 0), 0, "no drag figure, no answer");
});

test("the tug holds the tow exactly up to its limit", () => {
  const limit = P.towSpeedLimit(4, 0.01);
  assert.equal(P.towHolds(4, 0.01, limit * 0.99), true);
  assert.equal(P.towHolds(4, 0.01, limit * 1.01), false);
});

console.log(`\n${passed} passed${process.exitCode ? ", some FAILED" : ""}`);
