const { test, expect } = require("@playwright/test");

const profiles = {
  slots: {
    p1: {
      name: "Captain Azure",
      points: 0,
      owned: {},
      ownedShips: {},
      selectedShip: "cruiseLiner",
      shopSpent: 0,
      shopEarned: 0,
      crew: {
        assign: {
          cruiseLiner: {
            navigator: "elena",
            helm: "henrik",
            engineer: "marco",
            lookout: "tomas",
            bosun: "piet",
            purser: "grace"
          }
        },
        xp: {}
      }
    },
    p2: {
      name: "Captain Gold",
      points: 0,
      owned: {},
      ownedShips: {},
      selectedShip: "cargoFreighter",
      shopSpent: 0,
      shopEarned: 0,
      crew: {
        assign: {
          cargoFreighter: {
            navigator: "elena",
            helm: "henrik",
            engineer: "marco",
            bosun: "piet",
            cargo: "rajan"
          }
        },
        xp: {}
      }
    }
  },
  leaderboard: {}
};

async function prepareGame(page, owned = {}) {
  const savedProfiles = JSON.parse(JSON.stringify(profiles));
  savedProfiles.slots.p1.owned = owned;
  await page.addInitScript(({ savedProfiles }) => {
    localStorage.setItem("harbour-run-eula", "accepted");
    localStorage.setItem("harbour-run-profiles-v1", JSON.stringify(savedProfiles));
    localStorage.setItem("harbour-run-settings-v1", JSON.stringify({
      gameplayPreset: "calm",
      windScale: 0,
      hazardScale: 0,
      cameraView: "overview",
      graphicsMode: "2d",
      soundLevel: 0,
      nightMode: false
    }));
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.getRegistrations().then((registrations) => {
        registrations.forEach((registration) => registration.unregister());
      });
    }
  }, { savedProfiles });

  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });

  await page.goto("/index.html");
  await page.waitForFunction(() => typeof globalThis.eval("gameState") === "string");
  await page.evaluate(() => {
    globalThis.eval("view3d.startupDone = true");
  });
  await page.waitForFunction(() => globalThis.eval("introReady"));
  if (!await page.locator("body").evaluate((body) => body.classList.contains("loaded"))) {
    await page.keyboard.press("Enter");
  }
  await expect(page.locator("body")).toHaveClass(/loaded/);
  return errors;
}

async function state(page) {
  return page.evaluate(() => globalThis.eval(`({
    state: gameState,
    mode,
    mission: game.mission?.id || null,
    shipSlot: game.shipSelectSlot,
    anchored: game.player1?.anchored ?? null,
    player2: !!game.player2,
    exitConfirm: !!game.exitConfirm
  })`));
}

test("loads and opens the primary menu screens", async ({ page }) => {
  const errors = await prepareGame(page);

  await expect(page.locator("#gameCanvas")).toBeVisible();
  expect(await state(page)).toMatchObject({ state: "menu", mode: "single" });

  await page.keyboard.press("KeyK");
  expect((await state(page)).state).toBe("settings");
  await page.keyboard.press("Escape");

  await page.keyboard.press("KeyL");
  expect((await state(page)).state).toBe("leaderboard");
  await page.keyboard.press("Escape");

  await page.keyboard.press("KeyM");
  expect((await state(page)).state).toBe("crew");
  await page.keyboard.press("Escape");
  expect((await state(page)).state).toBe("menu");
  expect(errors).toEqual([]);
});

test("starts free play and pauses without leaving the voyage", async ({ page }) => {
  const errors = await prepareGame(page);

  await page.keyboard.press("Digit1");
  expect((await state(page)).state).toBe("voyage");
  await page.keyboard.press("Enter");
  expect((await state(page)).state).toBe("shipSelect");
  await page.keyboard.press("Enter");

  expect(await state(page)).toMatchObject({
    state: "playing",
    mode: "single",
    mission: null,
    anchored: true
  });

  await page.keyboard.press("KeyR");
  expect((await state(page)).anchored).toBe(false);
  await page.keyboard.press("Escape");
  expect((await state(page)).exitConfirm).toBe(true);
  await page.keyboard.press("KeyN");
  expect(await state(page)).toMatchObject({ state: "playing", exitConfirm: false });
  expect(errors).toEqual([]);
});

test("selects and starts a mission", async ({ page }) => {
  const errors = await prepareGame(page);

  await page.keyboard.press("Digit1");
  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("Enter");
  expect((await state(page)).state).toBe("missions");

  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  expect((await state(page)).state).toBe("shipSelect");
  await page.keyboard.press("Enter");

  expect(await state(page)).toMatchObject({
    state: "playing",
    mode: "single",
    mission: "whitePassage"
  });
  // Merchant ships work between the harbours on missions too, up to the mission's cap.
  expect(await page.evaluate(() => globalThis.eval("game.merchants.length === voyageThreats().vesselCap && game.merchants.length > 0"))).toBe(true);
  expect(errors).toEqual([]);
});

test("selects two captains and starts both ships", async ({ page }) => {
  const errors = await prepareGame(page);

  await page.keyboard.press("Digit2");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  expect(await state(page)).toMatchObject({
    state: "shipSelect",
    mode: "local",
    shipSlot: "p2"
  });
  await page.keyboard.press("Enter");

  expect(await state(page)).toMatchObject({
    state: "playing",
    mode: "local",
    player2: true
  });
  expect(errors).toEqual([]);
});

test("provides working touch controls on a mobile viewport", async ({ browser }) => {
  const context = await browser.newContext({
    viewport: { width: 844, height: 390 },
    isMobile: true,
    hasTouch: true
  });
  const page = await context.newPage();
  const errors = await prepareGame(page);

  await expect(page.locator("body")).toHaveClass(/touch-ui/);
  await page.keyboard.press("Digit1");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");

  await page.locator('[data-action="p1Anchor"]').click();
  expect((await state(page)).anchored).toBe(false);
  await page.locator('.tc-play .tc-corner[data-code="Escape"]').click();
  expect((await state(page)).exitConfirm).toBe(true);
  expect(errors).toEqual([]);
  await context.close();
});

test("merchant vessels fill the sea up to the cap, keep off edges and hazards, and a bump scrapes the player", async ({ page }) => {
  const errors = await prepareGame(page);

  await page.keyboard.press("Digit1");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  expect(await state(page)).toMatchObject({ state: "playing", mission: null });

  const cap = await page.evaluate(() => globalThis.eval("voyageThreats().vesselCap"));
  expect(cap).toBeGreaterThan(0);
  expect(cap).toBeLessThanOrEqual(5);
  expect(await page.evaluate(() => globalThis.eval("game.merchants.length"))).toBe(cap);

  // Let the sea run: no merchant leaves the map or sails into a hazard.
  await page.waitForTimeout(8000);
  const sea = await page.evaluate(() => globalThis.eval(`game.merchants.map((v) => ({
    x: v.x,
    y: v.y,
    inside: v.x > 0 && v.x < WORLD_W && v.y > 0 && v.y < WORLD_H,
    clearOfHazards: hazards.every((hz) => dist(v, hz) > hz.r)
  }))`));
  expect(sea.length).toBe(cap);
  for (const v of sea) {
    expect(v.inside).toBe(true);
    expect(v.clearOfHazards).toBe(true);
  }

  // A bump: put the player's ship on a merchant. The player's hull takes a scrape.
  const hullBefore = await page.evaluate(() => globalThis.eval(`(() => {
    const v = game.merchants[0];
    game.player1.x = v.x;
    game.player1.y = v.y;
    return game.player1.hp;
  })()`));
  await page.waitForFunction((before) => globalThis.eval("game.player1.hp") < before, hullBefore, { timeout: 5000 });

  expect(errors).toEqual([]);
});

test("binoculars: a key raises them, again for night vision, again to lower; the wheel magnifies", async ({ page }) => {
  const errors = await prepareGame(page, { binoculars: true });

  await page.keyboard.press("Digit1");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  expect((await state(page)).state).toBe("playing");

  const glass = () => page.evaluate(() => globalThis.eval("game.player1.binoculars || null"));
  expect(await glass()).toBeNull();
  await page.keyboard.press("KeyZ");
  expect(await glass()).toMatchObject({ stage: 1, zoom: 8 });
  await page.keyboard.press("KeyZ");
  expect((await glass()).stage).toBe(2);
  await page.keyboard.press("KeyZ");
  expect((await glass()).stage).toBe(0);

  // Up again: the wheel zooms in (magnifies) and out, within the limits.
  await page.keyboard.press("KeyZ");
  await page.mouse.move(600, 350);
  await page.mouse.wheel(0, -300);
  expect((await glass()).zoom).toBeGreaterThan(8);
  for (let i = 0; i < 40; i += 1) await page.mouse.wheel(0, 300);
  expect((await glass()).zoom).toBe(2);
  expect(errors).toEqual([]);
});

test("binoculars: without them on board the key only says so", async ({ page }) => {
  const errors = await prepareGame(page);

  await page.keyboard.press("Digit1");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  await page.keyboard.press("KeyZ");
  expect(await page.evaluate(() => globalThis.eval("game.player1.binoculars || null"))).toBeNull();
  expect(await page.evaluate(() => globalThis.eval("game.uiMessage"))).toContain("No binoculars on board");
  expect(errors).toEqual([]);
});
