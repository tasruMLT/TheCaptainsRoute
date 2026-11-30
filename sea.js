// The open sea: Free Play's donut-shaped world, and the wind and waves that
// differ from place to place on it.
//
// A classic script sharing game.js's globals. It is loaded before game.js and
// only declares things here; everything runs when game.js calls it. The sizes
// (SEA_MARGIN, SEA_W, SEA_H) are in game.js beside WORLD_W and WORLD_H.

// ---------------------------------------------------------------------------
// The donut: a ship leaving one side of the sea comes back in from the other.
// ---------------------------------------------------------------------------

// Moving things this close to a captain are kept on that captain's side of the
// seam, so sight, radar, steering and gunnery work across it with plain
// distances. Less than half the sea either way (2100), and further than the
// distance haze lets anything be seen (render3d.js DONUT_HAZE).
const SEA_REACH = 2000;

// Missions have shores and edges of their own.
function seaWraps() {
  return !game.mission;
}

// Holds v inside lo..hi only where the water has edges (missions).
function edgeClamp(v, lo, hi) {
  return seaWraps() ? v : clamp(v, lo, hi);
}

// What the map and the chart cover.
function seaSpan() {
  const m = seaWraps() ? SEA_MARGIN : 0;
  return { x: -m, y: -m, w: WORLD_W + 2 * m, h: WORLD_H + 2 * m };
}

// Where a point belongs on the sea itself (for the map and the ship's track).
function seaPoint(p) {
  if (!seaWraps()) return p;
  return {
    x: p.x - SEA_W * Math.floor((p.x + SEA_MARGIN) / SEA_W),
    y: p.y - SEA_H * Math.floor((p.y + SEA_MARGIN) / SEA_H)
  };
}

// The shift that brings p to its copy nearest to `ref`.
function seaImageShift(p, ref) {
  return {
    x: -SEA_W * Math.round((p.x - ref.x) / SEA_W),
    y: -SEA_H * Math.round((p.y - ref.y) / SEA_H)
  };
}

// Distance the shortest way round.
function seaDistance(a, b) {
  const s = seaImageShift(a, b);
  return Math.hypot(a.x + s.x - b.x, a.y + s.y - b.y);
}

function shiftBody(body, dx, dy) {
  if (!dx && !dy) return;
  body.x += dx;
  body.y += dy;
  if (body.jet) {
    body.jet.x += dx;
    body.jet.y += dy;
  }
  // Carried over to water the tsunami has already swept: it has not hit her.
  if (tsunami.state !== "dormant" && body.x * tsunami.dirX + body.y * tsunami.dirY <= tsunami.front) tsunami.passed.add(body);
  if (body.isHuman) body.courseAt = 0;
  if (view3d.seaShift) view3d.seaShift(body, dx, dy);
}

// Once a step, after everything has moved: ships and weather over the edge come
// back in on the other side.
function wrapSea() {
  if (!seaWraps()) return;
  const before = cameraFocus();
  const humans = humanShips();
  const [a, b] = humans;
  if (b && seaDistance(a, b) < SEA_REACH) {
    // Two captains together cross the seam together.
    const s = seaImageShift(b, a);
    shiftBody(b, s.x, s.y);
    const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    const to = seaPoint(mid);
    for (const ship of humans) shiftBody(ship, to.x - mid.x, to.y - mid.y);
  } else {
    for (const ship of humans) {
      const to = seaPoint(ship);
      shiftBody(ship, to.x - ship.x, to.y - ship.y);
    }
  }

  // The classic 2D camera jumps with its ship instead of sweeping across the map.
  const after = cameraFocus();
  if (Math.abs(after.x - before.x) > SEA_W / 3) view2d.x += after.x - before.x;
  if (Math.abs(after.y - before.y) > SEA_H / 3) view2d.y += after.y - before.y;

  const nearShift = (p) => {
    const ref = humans.find((h) => seaDistance(h, p) < SEA_REACH);
    if (ref) return seaImageShift(p, ref);
    const to = seaPoint(p);
    return { x: to.x - p.x, y: to.y - p.y };
  };
  const others = [
    game.ai, ...game.pirateRaiders, ...game.seaCreatures, ...game.underwaterEnemies, ...game.merchants, ...game.missiles,
    ...fogBanks, ...dynamicDangers.filter((dz) => dz.arriveIn <= 0)
  ];
  if (whirlpool.state !== "dormant") others.push(whirlpool);
  for (const body of others) {
    if (!body) continue;
    const s = nearShift(body);
    shiftBody(body, s.x, s.y);
  }
  // A fair-weather spout rides its own cloud (a strong one follows its storm).
  if (waterSpout.state !== "dormant" && waterSpout.cell) {
    const s = nearShift(waterSpout.cell);
    shiftBody(waterSpout.cell, s.x, s.y);
    waterSpout.x = waterSpout.cell.x;
    waterSpout.y = waterSpout.cell.y;
  }
}

// ---------------------------------------------------------------------------
// Wind and waves, place by place. game.wind and `sea` are the weather as a
// whole; the patches here (and any storm cell) make it stronger or weaker and
// swing it where you are. The patches are broad and drift slowly, and repeat
// exactly across the sea, so nothing jumps at the seam. render3d.js builds the
// same sums into the sea's shader.
// ---------------------------------------------------------------------------

// [cycles across the sea, cycles down it, drift in rad/s, phase, weight]
const WIND_PATCHES = [
  [1, 1, 0.019, 0, 0.5],
  [-1, 2, 0.015, 2.1, 0.3],
  [2, -1, 0.011, 4.2, 0.2]
];
const WIND_PATCH_SPREAD = 0.4; // the patches run up to 40% stronger or weaker
const WIND_PATCH_VEER = 0.3; // radians: and swing the wind up to ~17 degrees
const WIND_PATCH_SWELL = 0.5; // how much of that difference the swell height takes
const STORM_GUST = 0.5; // a storm cell blows up to 50% harder
const STORM_WAKE_TIME = 12; // s: its seas trail this far behind it, dying away

function seaPatch(x, y, t, turn = 0) {
  let sum = 0;
  for (const [nx, ny, drift, phase, weight] of WIND_PATCHES) {
    sum += weight * Math.sin(2 * Math.PI * ((nx * x) / SEA_W + (ny * y) / SEA_H) + drift * t + phase + turn);
  }
  return sum;
}

function windFactor(x, y) {
  return 1 + WIND_PATCH_SPREAD * seaPatch(x, y, game.elapsed || 0);
}

// 0..1: how close the nearest storm cell is, its trailing seas included.
function stormCellNearness(x, y) {
  let near = 0;
  for (const dz of dynamicDangers) {
    if (dz.kind !== "storm" || dz.arriveIn > 0) continue;
    const tx = -(dz.vx || 0) * STORM_WAKE_TIME;
    const ty = -(dz.vy || 0) * STORM_WAKE_TIME;
    const k = clamp(((x - dz.x) * tx + (y - dz.y) * ty) / (tx * tx + ty * ty || 1), 0, 1);
    const edge = clamp((Math.hypot(x - dz.x - tx * k, y - dz.y - ty * k) - dz.r) / STORM_SEA_REACH, 0, 1);
    near = Math.max(near, (1 - edge * edge * (3 - 2 * edge)) * (1 - 0.5 * k) * (dz.strength ?? 1));
  }
  return near;
}

// The wind at a point (anything with x and y).
function windAt(p) {
  const gain = windFactor(p.x, p.y) * (1 + STORM_GUST * stormCellNearness(p.x, p.y));
  const veer = WIND_PATCH_VEER * seaPatch(p.x, p.y, game.elapsed || 0, 2.5);
  const c = Math.cos(veer) * gain;
  const s = Math.sin(veer) * gain;
  return { x: game.wind.x * c - game.wind.y * s, y: game.wind.x * s + game.wind.y * c };
}

// The sea at a point: roughness 0..1 and how high the swell runs. Wave height
// follows the square of the wind speed.
function seaAt(x, y) {
  const f = windFactor(x, y);
  const near = stormCellNearness(x, y);
  const shelter = game.mission ? game.mission.calm : 1;
  return {
    rough: Math.max(clamp(sea.roughness * f * f, 0, 1), STORM_SEA * near * shelter),
    swell: sea.swell * (1 + WIND_PATCH_SWELL * (f - 1)) * (1 + STORM_SWELL_BOOST * near)
  };
}

// A wave train's direction and length, nudged so a whole number of waves fits
// the sea each way.
function seaWaveVector(angle, length) {
  return {
    x: (2 * Math.PI * Math.round((SEA_W * Math.cos(angle)) / length)) / SEA_W,
    y: (2 * Math.PI * Math.round((SEA_H * Math.sin(angle)) / length)) / SEA_H
  };
}
