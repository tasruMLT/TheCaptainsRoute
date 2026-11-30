// Free Play's donut sea, and the wind and waves that differ across it.
const { test, expect } = require("@playwright/test");

async function sail(page, mission = false) {
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.addInitScript(() => {
    localStorage.setItem("harbour-run-eula", "accepted");
    localStorage.setItem("harbour-run-settings-v1", JSON.stringify({ cameraView: "overview", graphicsMode: "2d", soundLevel: 0 }));
    const captain = (name) => ({
      name, points: 0, owned: { radar: true }, ownedShips: {}, selectedShip: "cruiseLiner", shopSpent: 0, shopEarned: 0,
      crew: { assign: { cruiseLiner: { navigator: "elena", helm: "henrik", engineer: "marco", lookout: "tomas", bosun: "piet", purser: "grace" } }, xp: {} }
    });
    localStorage.setItem("harbour-run-profiles-v1", JSON.stringify({ slots: { p1: captain("Captain Azure"), p2: captain("Captain Gold") }, leaderboard: {} }));
  });
  await page.goto("/index.html");
  await page.waitForFunction(() => typeof globalThis.eval("gameState") === "string");
  await page.evaluate(() => globalThis.eval("view3d.startupDone = true"));
  await page.waitForFunction(() => globalThis.eval("introReady"));
  if (!await page.locator("body").evaluate((body) => body.classList.contains("loaded"))) await page.keyboard.press("Enter");
  await page.keyboard.press("Digit1");
  if (mission) {
    await page.keyboard.press("ArrowRight");
    await page.keyboard.press("Enter");
    await page.keyboard.press("ArrowDown");
  }
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => globalThis.eval("gameState") === "playing");
  return errors;
}

const run = (page, code) => page.evaluate((code) => globalThis.eval(code), code);

test("a ship leaving one side comes back in from the other", async ({ page }) => {
  const errors = await sail(page);
  const out = await run(page, `(() => {
    const p = game.player1;
    const results = [];
    for (const [x, y] of [[WORLD_W + SEA_MARGIN + 5, 900], [-SEA_MARGIN - 5, 900], [900, WORLD_H + SEA_MARGIN + 5], [900, -SEA_MARGIN - 5]]) {
      p.x = x; p.y = y; wrapSea(); results.push([p.x, p.y]);
    }
    p.x = WORLD_W + SEA_MARGIN - 5; p.y = 900; wrapSea();
    return { results, inside: p.x, margin: SEA_MARGIN, w: WORLD_W, h: WORLD_H };
  })()`);
  const { margin, w, h } = out;
  expect(out.results).toEqual([[-margin + 5, 900], [w + margin - 5, 900], [900, -margin + 5], [900, h + margin - 5]]);
  expect(out.inside).toBe(w + margin - 5); // the old buoy line is no wall
  expect(errors).toEqual([]);
});

test("sailing over the seam keeps nearby ships, creatures and radar contacts beside you", async ({ page }) => {
  const errors = await sail(page);
  const out = await run(page, `(() => {
    const p = game.player1;
    p.anchored = false; p.ropes = 0; p.berth = null;
    p.x = WORLD_W + SEA_MARGIN - 4; p.y = 900; p.angle = 0; p.speed = 120;
    spawnSeaCreature();
    const c = game.seaCreatures[0];
    c.x = p.x + 300; c.y = 900; c.entering = false;
    game.ai.x = p.x - 250; game.ai.y = 960;
    const gaps = () => [dist(p, c), dist(p, game.ai)];
    const before = gaps();
    for (let i = 0; i < 20; i += 1) handleGameLogic(1 / 60);
    return { before, after: gaps(), x: p.x, names: nearbyDangers(p).map((d) => d.name) };
  })()`);
  expect(out.x).toBeLessThan(0);
  for (let i = 0; i < 2; i += 1) expect(Math.abs(out.after[i] - out.before[i])).toBeLessThan(80);
  expect(out.names).toContain("sea monster");
  expect(errors).toEqual([]);
});

test("wind and waves differ from place to place and join up across the seam", async ({ page }) => {
  const errors = await sail(page);
  const out = await run(page, `(() => {
    game.settings.windScale = 1;
    game.wind = { x: 20, y: 0 };
    sea.roughness = 0.4;
    dynamicDangers.length = 0;
    const winds = []; const rough = [];
    for (let x = 0; x < SEA_W; x += 200) for (let y = 0; y < SEA_H; y += 200) {
      winds.push(Math.hypot(windAt({ x, y }).x, windAt({ x, y }).y));
      rough.push(seaAt(x, y).rough);
    }
    let seamStep = 0;
    for (let k = -SEA_MARGIN; k < WORLD_H; k += 137) {
      seamStep = Math.max(seamStep, Math.abs(seaAt(-SEA_MARGIN, k).rough - seaAt(-SEA_MARGIN + SEA_W, k).rough),
        Math.abs(windAt({ x: k, y: -SEA_MARGIN }).x - windAt({ x: k, y: -SEA_MARGIN + SEA_H }).x));
    }
    // stronger wind, bigger sea
    const pairs = winds.map((w, i) => [w, rough[i]]).sort((a, b) => a[0] - b[0]);
    const rising = pairs.every((p, i) => !i || p[1] >= pairs[i - 1][1] - 1e-9);
    return { windLow: Math.min(...winds), windHigh: Math.max(...winds), seaLow: Math.min(...rough), seaHigh: Math.max(...rough), seamStep, rising };
  })()`);
  expect(out.windHigh - out.windLow).toBeGreaterThan(6);
  expect(out.seaHigh - out.seaLow).toBeGreaterThan(0.2);
  expect(out.seamStep).toBeLessThan(1e-6);
  expect(out.rising).toBe(true);
  expect(errors).toEqual([]);
});

test("a storm builds up and dies away gradually, and its seas stay local", async ({ page }) => {
  const errors = await sail(page);
  const out = await run(page, `(() => {
    game.settings.windScale = 1;
    game.wind = { x: 20, y: 0 };
    const dz = dynamicDangers[0];
    dynamicDangers.length = 1;
    sea.roughness = 0.2;
    dz.arriveIn = 0.01;
    updateDynamicDangers(0.05);
    let step = 0; let top = 0; let last = 0; let lastSea = null; let seaStep = 0; let t = 0;
    const spot = { x: dz.x + 600, y: dz.y };
    while (dz.arriveIn <= 0 && t < 200) {
      updateDynamicDangers(0.05);
      t += 0.05;
      if (dz.arriveIn > 0) break;
      step = Math.max(step, Math.abs(dz.strength - last)); last = dz.strength; top = Math.max(top, last);
      const here = seaAt(spot.x, spot.y).rough;
      if (lastSea !== null) seaStep = Math.max(seaStep, Math.abs(here - lastSea));
      lastSea = here;
    }
    return { step, top, last, seaStep, seconds: t, gone: dz.arriveIn > 0 };
  })()`);
  expect(out.top).toBe(1);
  expect(out.step).toBeLessThan(0.01);
  expect(out.last).toBeLessThan(0.05);
  expect(out.seaStep).toBeLessThan(0.02);
  expect(out.gone).toBe(true);
  expect(errors).toEqual([]);
});

test("a long voyage with every disaster forced runs cleanly", async ({ page }) => {
  test.setTimeout(240_000);
  const errors = await sail(page);
  const out = await run(page, `(() => {
    const p = game.player1;
    p.anchored = false; p.ropes = 0; p.berth = null;
    game.settings.windScale = 1;
    let crossings = 0; let tsunamis = 0; let pools = 0; let spouts = 0; let bad = 0; let farthest = 0; let overboard = 0; let moored = 0; let arrivals = 0;
    let was = { x: p.x, y: p.y }; let wave = "dormant"; let pool = "dormant"; let spout = "dormant";
    for (let i = 0; i < 60 * 360; i += 1) {
      p.hp = p.maxHull; p.capsized = false; p.nextDockAwardAt = Infinity; p.angle = Math.floor(i / 3600) % 2 ? -1.2 : 0.35; p.speed = 150; p.x += Math.cos(p.angle) * 2; p.y += Math.sin(p.angle) * 2;
      if (i % 3000 === 100) tsunami.timer = 0;
      if (i % 3000 === 1100) whirlpool.timer = 0;
      if (i % 3000 === 2100) waterSpout.timer = 0;
      handleGameLogic(1 / 60);
      if (gameState !== "playing") { gameState = "playing"; game.arrival = null; arrivals += 1; }
      // a seam crossing is a jump of the whole sea's width or height (arriving at Harbour B also moves her)
      if (Math.abs(Math.abs(p.x - was.x) - SEA_W) < 100 || Math.abs(Math.abs(p.y - was.y) - SEA_H) < 100) crossings += 1;
      if (Math.abs(p.x - WORLD_W / 2) > SEA_W / 2 + 1 || Math.abs(p.y - WORLD_H / 2) > SEA_H / 2 + 1) overboard += 1;
      if (p.anchored || p.berth || p.warping) { moored += 1; p.anchored = false; p.ropes = 0; p.berth = null; p.warping = false; }
      was = { x: p.x, y: p.y };
      if (tsunami.state === "active" && wave !== "active") tsunamis += 1;
      if (whirlpool.state === "active" && pool !== "active") pools += 1;
      if (waterSpout.state === "active" && spout !== "active") spouts += 1;
      wave = tsunami.state; pool = whirlpool.state; spout = waterSpout.state;
      for (const e of [p, game.ai, ...game.pirateRaiders, ...game.seaCreatures, ...game.underwaterEnemies, ...game.merchants, ...dynamicDangers]) {
        if (!e) continue;
        if (!Number.isFinite(e.x) || !Number.isFinite(e.y)) bad += 1;
        else if (e.x > -50000) farthest = Math.max(farthest, Math.abs(e.x - WORLD_W / 2) - SEA_W / 2, Math.abs(e.y - WORLD_H / 2) - SEA_H / 2);
      }
    }
    return { crossings, tsunamis, pools, spouts, bad, farthest, overboard, moored, arrivals, reach: SEA_REACH };
  })()`);
  console.log(JSON.stringify(out));
  expect(out.bad).toBe(0);
  expect(out.crossings).toBeGreaterThan(3);
  expect(out.overboard).toBe(0);
  expect(out.tsunamis).toBeGreaterThan(0);
  expect(out.pools).toBeGreaterThan(0);
  expect(out.farthest).toBeLessThan(out.reach + 200);
  expect(errors).toEqual([]);
});

test("missions keep their edges", async ({ page }) => {
  const errors = await sail(page, true);
  const out = await run(page, `(() => {
    const p = game.player1;
    p.anchored = false; p.ropes = 0; p.berth = null;
    p.x = WORLD_W + 400; p.y = WORLD_H / 2;
    applyMovement(p, {}, 1 / 60);
    const clamped = p.x;
    wrapSea();
    return { mission: !!game.mission, clamped, after: p.x, edge: WORLD_W - 10 };
  })()`);
  expect(out.mission).toBe(true);
  expect(out.clamped).toBeLessThanOrEqual(out.edge);
  expect(out.after).toBe(out.clamped);
  expect(errors).toEqual([]);
});
