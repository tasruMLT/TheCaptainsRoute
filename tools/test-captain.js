// Tests for captain.js (the meters, ledger, currency and save).
// Run:  node tools/test-captain.js
"use strict";
const assert = require("node:assert/strict");
const C = require("../captain.js");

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

// A stand-in for localStorage.
function memoryStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
    data
  };
}

test("auto currency follows the player's region", () => {
  assert.equal(C.currencyForLocale("en-GB"), "GBP");
  assert.equal(C.currencyForLocale("en-US"), "USD");
  assert.equal(C.currencyForLocale("de-DE"), "EUR");
  assert.equal(C.currencyForLocale("fr-CH"), "CHF");
  assert.equal(C.currencyForLocale("ja-JP"), "JPY");
  assert.equal(C.currencyForLocale("pt-BR"), "BRL");
  assert.equal(C.currencyForLocale("xx"), "GBP", "unknown falls back to pounds");
});

test("a chosen currency beats auto; an unknown one is ignored", () => {
  assert.equal(C.resolveCurrency("USD", "en-GB"), "USD");
  assert.equal(C.resolveCurrency("auto", "en-US"), "USD");
  assert.equal(C.resolveCurrency("NOPE", "en-GB"), "GBP");
  assert.equal(C.resolveCurrency(undefined, "de-DE"), "EUR");
});

test("the same stored amount is shown in each currency without being changed", () => {
  assert.equal(C.formatMoney(12000, "GBP", "en-GB"), "£120");
  assert.equal(C.formatMoney(12000, "USD", "en-US"), "$120");
  assert.ok(C.formatMoney(12000, "EUR", "de-DE").includes("120"));
  assert.ok(C.formatMoney(12000, "EUR", "de-DE").includes("€"));
  assert.equal(C.formatMoney(12050, "GBP", "en-GB"), "£120.50");
  assert.equal(C.formatSignedMoney(4000, "GBP", "en-GB"), "+£40");
  assert.equal(C.formatSignedMoney(-4000, "GBP", "en-GB"), "-£40");
  const state = C.createState();
  C.apply(state, { coin: 12000 }, "Bonus");
  C.formatMoney(state.coin, "USD", "en-US");
  assert.equal(state.coin, 12000, "formatting never changes the value");
});

test("currency label and symbol for Settings", () => {
  assert.equal(C.currencyLabel("auto", "en-GB"), "Auto (GBP £)");
  assert.equal(C.currencyLabel("USD", "en-GB"), "USD $");
  assert.equal(C.currencySymbol("EUR", "en-GB"), "€");
});

test("every choice in the Settings list can be formatted", () => {
  for (const code of C.CURRENCY_CHOICES) {
    const text = C.formatMoney(12345, code, "en-GB");
    assert.ok(text.length > 0 && !text.includes("NaN"), `${code}: ${text}`);
  }
});

test("a new captain starts as the spec says", () => {
  const s = C.createState();
  assert.equal(s.coin, 0);
  assert.equal(s.licence, 100);
  assert.equal(s.wellbeing, 10);
  assert.equal(s.heat, 0);
  assert.equal(s.debt, 0);
  assert.equal(s.goal, 2400000);
  assert.equal(C.licenceStatus(s), "clean");
});

test("income and costs; the ledger records what really changed", () => {
  const s = C.createState();
  const { entry } = C.apply(s, C.PREVIEW_EVENTS.find((e) => e.id === "bonus").effects, "Delivery bonus");
  assert.equal(s.coin, 12000);
  assert.equal(s.reputation.legit, 2);
  assert.deepEqual(entry.deltas, [{ k: "coin", d: 12000 }, { k: "reputation.legit", d: 2 }]);
  assert.equal(C.describeEntry(entry, "GBP", "en-GB").text, "Delivery bonus: +£120, Reputation (legit) +2");
});

test("meters stop at their limits and the ledger shows the real change", () => {
  const s = C.createState();
  const { entry } = C.apply(s, { licence: +20, heat: 99 }, "Test");
  assert.equal(s.licence, 100);
  assert.equal(s.heat, 10);
  assert.deepEqual(entry.deltas, [{ k: "heat", d: 10 }]);
  C.apply(s, { licence: -500 }, "Test");
  assert.equal(s.licence, 0);
  assert.equal(C.licenceStatus(s), "suspended");
});

test("licence is 'warned' below 60 and an event says so once", () => {
  const s = C.createState();
  assert.deepEqual(C.apply(s, { licence: -30 }, "a").events, []);
  assert.equal(C.apply(s, { licence: -10 }, "b").events.length, 0, "exactly 60 is still clean");
  assert.equal(C.licenceStatus(s), "clean");
  const third = C.apply(s, { licence: -5 }, "c");
  assert.equal(C.licenceStatus(s), "warned");
  assert.deepEqual(third.events, ["licenceWarned"]);
  assert.deepEqual(C.apply(s, { licence: -5 }, "d").events, []);
});

test("heat above 5 means an inspection is due; heat cools over time", () => {
  const s = C.createState();
  C.apply(s, { heat: 5 }, "a");
  assert.equal(C.inspectionDue(s), false);
  assert.deepEqual(C.apply(s, { heat: 1 }, "b").events, ["inspectionDue"]);
  assert.equal(C.inspectionDue(s), true);
  C.advanceDays(s, 2);
  assert.equal(s.heat, 5);
  assert.equal(C.inspectionDue(s), false);
  C.advanceDays(s, 20);
  assert.equal(s.heat, 0);
});

test("a cost the coin cannot pay is borrowed from the bank", () => {
  const s = C.createState();
  C.apply(s, { coin: 10000 }, "Bonus");
  const { entry, events } = C.apply(s, { coin: -50000 }, "Supplier bill");
  assert.equal(s.coin, 0);
  assert.equal(s.debt, 40000);
  assert.deepEqual(entry.deltas, [{ k: "coin", d: -10000 }, { k: "debt", d: 40000 }]);
  assert.deepEqual(events, ["debtTaken"]);
});

test("debt: reminder on day 3, warning on day 7, then weekly interest", () => {
  const s = C.createState();
  C.apply(s, { coin: -100000 }, "Loan");
  assert.equal(s.debt, 100000);
  assert.deepEqual(C.advanceDays(s, 2), []);
  assert.deepEqual(C.advanceDays(s, 1), ["bankReminder"]);
  assert.deepEqual(C.advanceDays(s, 4), ["bankWarning"]);
  assert.equal(s.debt, 105000, "5% after the first full week");
  assert.equal(s.ledger.at(-1).label, "Bank interest");
});

test("paying the bank clears debt and stops the clock", () => {
  const s = C.createState();
  C.apply(s, { coin: -20000 }, "Loan");
  C.advanceDays(s, 3);
  C.apply(s, { coin: 50000 }, "Bonus");
  assert.equal(C.payDebt(s, 5000).paid, 5000);
  assert.equal(s.debt, 15000);
  const done = C.payDebt(s, 999999);
  assert.equal(done.paid, 15000);
  assert.deepEqual(done.events, ["debtCleared"]);
  assert.equal(s.debt, 0);
  assert.equal(s.debtDays, 0);
  assert.equal(s.coin, 30000);
  assert.equal(C.payDebt(s, 100).paid, 0, "nothing owed, nothing paid");
});

test("John pays himself from the company coin into the house fund", () => {
  const s = C.createState();
  C.apply(s, { coin: 50000 }, "Run");
  const first = C.draw(s, 20000);
  assert.equal(first.paid, 20000);
  assert.equal(s.coin, 30000);
  assert.equal(s.fund, 20000);
  assert.deepEqual(first.entry.deltas, [{ k: "coin", d: -20000 }, { k: "fund", d: 20000 }]);
  assert.equal(C.describeEntry(first.entry, "GBP", "en-GB").text, "Paid myself: -£200, House fund +£200");
  assert.equal(C.draw(s, 999999).paid, 30000, "he can only take what the company has");
  assert.equal(C.draw(s, 100).paid, 0, "nothing left to take");
});

test("the house fund is kept apart: business costs never touch it", () => {
  const s = C.createState();
  C.apply(s, { coin: 10000 }, "Run");
  C.draw(s, 10000);
  C.apply(s, { coin: -50000 }, "Repairs");
  assert.equal(s.fund, 10000, "the house money is untouched");
  assert.equal(s.debt, 50000, "the company borrows instead");
});

test("reaching the deposit says the house is ready, once", () => {
  const s = C.createState();
  C.apply(s, { coin: s.goal + 5000 }, "Big year");
  assert.deepEqual(C.draw(s, s.goal - 1).events, []);
  assert.deepEqual(C.draw(s, 1).events, ["houseReady"]);
  assert.deepEqual(C.draw(s, 5000).events, []);
});

test("a heavy knock hurts the crew: doctor's fee, three days, then recovery", () => {
  const s = C.createState();
  C.apply(s, { coin: 20000 }, "Pay");
  const { events } = C.apply(s, C.PREVIEW_EVENTS.find((e) => e.id === "knock").effects, "Heavy knock");
  assert.deepEqual(events, ["injured"]);
  assert.equal(C.isInjured(s), true);
  assert.equal(s.wellbeing, 8);
  assert.equal(s.coin, 14000, "doctor's fee 60.00");
  assert.deepEqual(C.advanceDays(s, 2), []);
  assert.deepEqual(C.advanceDays(s, 1), ["recovered"]);
  assert.equal(C.isInjured(s), false);
});

test("wellbeing reaching zero is also an injury, and nobody dies", () => {
  const s = C.createState();
  const { events } = C.apply(s, { wellbeing: -50 }, "Bad night");
  assert.equal(s.wellbeing, 0);
  assert.ok(events.includes("injured"));
  assert.equal(s.debt, C.RULES.doctorFee, "no coin in hand: the doctor's fee is borrowed");
  C.advanceDays(s, 3);
  assert.equal(s.wellbeing, C.RULES.wellbeingRecovered);
  assert.equal(C.isInjured(s), false);
  assert.ok(s.wellbeing > 0);
});

test("a second knock while in hospital does not charge the fee twice", () => {
  const s = C.createState();
  C.apply(s, { injure: true }, "One");
  const debtAfterFirst = s.debt;
  C.apply(s, { injure: true }, "Two");
  assert.equal(s.debt, debtAfterFirst);
});

test("every preview event applies cleanly", () => {
  for (const event of C.PREVIEW_EVENTS) {
    const s = C.createState();
    const result = C.apply(s, event.effects, event.ledger);
    assert.ok(result.entry.deltas.length > 0, event.id);
  }
});

test("save and load round-trip the whole captain", () => {
  const store = memoryStorage();
  const s = C.createState();
  C.apply(s, { coin: 12000, heat: 3, reputation: { port: 1 }, flags: { bonus_taken: true } }, "Bonus");
  C.advanceDays(s, 2);
  assert.equal(C.save(s, store), true);
  assert.equal(C.hasSave(store), true);
  assert.deepEqual(C.load(store), s);
});

test("no save, a damaged save or another version gives a new captain", () => {
  const empty = memoryStorage();
  assert.deepEqual(C.load(empty), C.createState());
  const broken = memoryStorage();
  broken.setItem(C.SAVE_KEY, "{not json");
  assert.deepEqual(C.load(broken), C.createState());
  const other = memoryStorage();
  other.setItem(C.SAVE_KEY, JSON.stringify({ v: 99, state: { coin: 5 } }));
  assert.deepEqual(C.load(other), C.createState());
  assert.deepEqual(C.load(null), C.createState());
});

test("a save edited by hand cannot break the limits", () => {
  const store = memoryStorage();
  store.setItem(C.SAVE_KEY, JSON.stringify({
    v: 1,
    state: {
      coin: 1e30, fund: -5, licence: 5000, wellbeing: -4, heat: 77, debt: "lots", injuredDays: 400,
      reputation: { port: "x", legit: 99999 },
      flags: { ok: true, "bad key!": 1, nested: { a: 1 } },
      ledger: [{ label: "x", deltas: [{ k: "coin", d: 5 }, { k: "__proto__", d: 1 }] }, "junk"]
    }
  }));
  const s = C.load(store);
  assert.equal(s.coin, 1e12);
  assert.equal(s.fund, 0);
  assert.equal(s.licence, 100);
  assert.equal(s.wellbeing, 0);
  assert.equal(s.heat, 10);
  assert.equal(s.debt, 0);
  assert.equal(s.injuredDays, 3);
  assert.deepEqual(s.reputation, { port: 0, legit: 1000 });
  assert.deepEqual(s.flags, { ok: true });
  assert.equal(s.ledger.length, 1);
  assert.deepEqual(s.ledger[0].deltas, [{ k: "coin", d: 5 }]);
});

test("a blocked or full browser store never throws", () => {
  const blocked = { getItem() { throw new Error("blocked"); }, setItem() { throw new Error("full"); } };
  assert.equal(C.save(C.createState(), blocked), false);
  assert.deepEqual(C.load(blocked), C.createState());
  assert.equal(C.hasSave(blocked), false);
});

test("the ledger keeps only the latest 200 lines", () => {
  const s = C.createState();
  for (let i = 0; i < 250; i += 1) C.apply(s, { coin: 1 }, `Run ${i}`);
  assert.equal(s.ledger.length, 200);
  assert.equal(s.ledger.at(-1).label, "Run 249");
});

console.log(`\n${passed} passed${process.exitCode ? ", some FAILED" : ""}`);
