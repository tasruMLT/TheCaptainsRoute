// The captain's core systems (Chapter I, milestone 1): the meters, the ledger,
// the currency and the save. Pure logic with no drawing, so the desktop game and
// the Android app run exactly the same code and tools/test-captain.js can test
// it in Node. See docs/design/chapter1-detailed-spec.md (section 0).
//
// Money is kept as whole minor units (pence: hundredths of the base unit) and is
// never converted. The currency setting only changes how an amount is written.
(function (root) {
  "use strict";

  const SAVE_KEY = "harbour-run-captain-v1";
  const SAVE_VERSION = 1;
  const MAX_MONEY = 1e12; // a sanity limit on anything read back from a save
  const LEDGER_KEEP = 200;

  // Starting points, to be tuned in playtests (marked (T) in the spec).
  const RULES = {
    licenceMax: 100,
    licenceWarned: 60, // below this the licence is "warned"
    wellbeingMax: 10,
    wellbeingRecovered: 6, // wellbeing after the hospital stay, at least
    heatMax: 10,
    heatInspection: 5, // above this the quay office inspects
    heatCoolEveryDays: 2,
    injuryDays: 3,
    doctorFee: 6000, // 60.00
    debtReminderDays: 3,
    debtWarningDays: 7,
    debtInterestPerWeek: 0.05,
    goalDeposit: 2400000 // 24,000.00 for the house
  };

  // ---------------------------------------------------------------- currency

  // What the player can pick in Settings. "auto" follows the device's region.
  const CURRENCY_CHOICES = [
    "auto", "GBP", "USD", "EUR", "CAD", "AUD", "NZD", "CHF", "SEK", "NOK", "DKK",
    "PLN", "CZK", "HUF", "JPY", "KRW", "CNY", "HKD", "SGD", "INR", "AED", "ZAR",
    "BRL", "MXN", "TRY"
  ];

  // The device's region -> its currency, for "auto". Anything not listed falls back to pounds.
  const REGION_CURRENCY = {
    GB: "GBP", IM: "GBP", JE: "GBP", GG: "GBP", GI: "GBP",
    US: "USD", PR: "USD", EC: "USD", SV: "USD", PA: "USD",
    CA: "CAD", AU: "AUD", NZ: "NZD", CH: "CHF", LI: "CHF",
    SE: "SEK", NO: "NOK", DK: "DKK", PL: "PLN", CZ: "CZK", HU: "HUF",
    JP: "JPY", KR: "KRW", CN: "CNY", HK: "HKD", SG: "SGD", IN: "INR",
    AE: "AED", ZA: "ZAR", BR: "BRL", MX: "MXN", TR: "TRY",
    IE: "EUR", DE: "EUR", FR: "EUR", ES: "EUR", IT: "EUR", NL: "EUR", BE: "EUR",
    AT: "EUR", PT: "EUR", FI: "EUR", GR: "EUR", LU: "EUR", MT: "EUR", CY: "EUR",
    SK: "EUR", SI: "EUR", EE: "EUR", LV: "EUR", LT: "EUR", HR: "EUR"
  };

  function defaultLocale() {
    try {
      if (typeof navigator !== "undefined" && navigator.language) return navigator.language;
    } catch (e) { /* no navigator: fall through */ }
    return "en-GB";
  }

  function regionOf(locale) {
    try {
      const region = new Intl.Locale(locale).maximize().region;
      if (region) return region;
    } catch (e) { /* older engine: read the tag by hand */ }
    const match = /[-_]([A-Za-z]{2})(?:[-_]|$)/.exec(locale || "");
    return match ? match[1].toUpperCase() : "";
  }

  // The currency of the player's own region, pounds when it isn't known.
  function currencyForLocale(locale) {
    return REGION_CURRENCY[regionOf(locale || defaultLocale())] || "GBP";
  }

  function isCurrencyChoice(value) {
    return CURRENCY_CHOICES.includes(value);
  }

  // "auto" (or anything unknown) means the player's own currency.
  function resolveCurrency(setting, locale) {
    return setting && setting !== "auto" && isCurrencyChoice(setting) ? setting : currencyForLocale(locale);
  }

  function formatter(code, locale, wholeUnits, display) {
    const options = { style: "currency", currency: code, currencyDisplay: display || "symbol" };
    if (wholeUnits) options.minimumFractionDigits = 0;
    return new Intl.NumberFormat(locale || defaultLocale(), options);
  }

  // The same amount in any currency: 12000 reads "£120", "$120" or "120 €".
  function formatMoney(minor, setting, locale) {
    const code = resolveCurrency(setting, locale);
    const value = (Number(minor) || 0) / 100;
    try {
      return formatter(code, locale, Number.isInteger(value)).format(value);
    } catch (e) {
      return `${code} ${value.toFixed(2)}`;
    }
  }

  function formatSignedMoney(minor, setting, locale) {
    const text = formatMoney(Math.abs(minor), setting, locale);
    return minor < 0 ? `-${text}` : `+${text}`;
  }

  function currencySymbol(setting, locale) {
    const code = resolveCurrency(setting, locale);
    try {
      const part = formatter(code, locale, true, "narrowSymbol").formatToParts(0).find((p) => p.type === "currency");
      return part ? part.value : code;
    } catch (e) {
      return code;
    }
  }

  // "Auto (GBP £)" or "USD $": for the Settings button.
  function currencyLabel(setting, locale) {
    const code = resolveCurrency(setting, locale);
    const text = `${code} ${currencySymbol(setting, locale)}`;
    return !setting || setting === "auto" || !isCurrencyChoice(setting) ? `Auto (${text})` : text;
  }

  // ------------------------------------------------------------------- state

  function createState() {
    return {
      day: 1,
      coin: 0, // minor units: the company's money (pays crews, fuel, repairs, fines)
      fund: 0, // minor units: John's own savings for the house, kept apart from the business
      licence: RULES.licenceMax,
      wellbeing: RULES.wellbeingMax,
      heat: 0,
      exposure: 0, // hidden: how likely a later inspection is to find the paperwork
      debt: 0, // minor units owed to the bank
      debtDays: 0, // days the debt has been unpaid
      heatDays: 0, // days since heat last cooled
      injuredDays: 0, // days left in hospital
      goal: RULES.goalDeposit,
      reputation: { port: 0, legit: 0 },
      flags: {},
      ledger: []
    };
  }

  function clamp(value, low, high) {
    return Math.min(high, Math.max(low, value));
  }

  function whole(value, low, high, fallback) {
    const n = Number(value);
    return Number.isFinite(n) ? clamp(Math.round(n), low, high) : fallback;
  }

  function licenceStatus(state) {
    if (state.licence <= 0) return "suspended";
    if (state.licence < RULES.licenceWarned) return "warned";
    return "clean";
  }

  const inspectionDue = (state) => state.heat > RULES.heatInspection;
  const isInjured = (state) => state.injuredDays > 0;

  // Moves a meter and records what really changed (after the limits).
  function moveMeter(state, key, delta, deltas) {
    const limits = {
      licence: [0, RULES.licenceMax],
      wellbeing: [0, RULES.wellbeingMax],
      heat: [0, RULES.heatMax]
    }[key];
    const before = state[key];
    state[key] = clamp(before + delta, limits[0], limits[1]);
    if (state[key] !== before) deltas.push({ k: key, d: state[key] - before });
  }

  // Money in is simply added. Money out comes from the coin first; whatever
  // the coin cannot pay is borrowed from the bank (and shown as bank debt).
  function moveCoin(state, delta, deltas) {
    if (delta >= 0) {
      state.coin = Math.min(MAX_MONEY, state.coin + delta);
      if (delta) deltas.push({ k: "coin", d: delta });
      return;
    }
    const cost = -delta;
    const paid = Math.min(state.coin, cost);
    const borrowed = cost - paid;
    state.coin -= paid;
    if (paid) deltas.push({ k: "coin", d: -paid });
    if (borrowed) {
      state.debt = Math.min(MAX_MONEY, state.debt + borrowed);
      deltas.push({ k: "debt", d: borrowed });
    }
  }

  function pushEntry(state, label, deltas) {
    const entry = { day: state.day, label, deltas };
    state.ledger.push(entry);
    if (state.ledger.length > LEDGER_KEEP) state.ledger.splice(0, state.ledger.length - LEDGER_KEEP);
    return entry;
  }

  // Hospital: days off work and the doctor's fee.
  function injure(state, deltas) {
    if (isInjured(state)) return false;
    state.injuredDays = RULES.injuryDays;
    moveCoin(state, -RULES.doctorFee, deltas);
    return true;
  }

  // Applies one outcome, e.g. { coin: 12000, reputation: { legit: 2 } } for a
  // delivery bonus. Returns the ledger entry (what really changed) and the
  // events the story may react to.
  function apply(state, effects, label) {
    const deltas = [];
    const events = [];
    const e = effects || {};
    const wasWarned = licenceStatus(state) !== "clean";
    const wasInspection = inspectionDue(state);

    if (e.coin) moveCoin(state, Math.round(e.coin), deltas);
    for (const key of ["licence", "wellbeing", "heat"]) {
      if (e[key]) moveMeter(state, key, Math.round(e[key]), deltas);
    }
    if (e.exposure) state.exposure = Math.max(0, state.exposure + Math.round(e.exposure));
    for (const [key, delta] of Object.entries(e.reputation || {})) {
      if (!(key in state.reputation) || !delta) continue;
      state.reputation[key] += Math.round(delta);
      deltas.push({ k: `reputation.${key}`, d: Math.round(delta) });
    }
    Object.assign(state.flags, e.flags || {});

    if ((e.injure || state.wellbeing <= 0) && injure(state, deltas)) events.push("injured");
    if (!wasWarned && licenceStatus(state) !== "clean") events.push(licenceStatus(state) === "suspended" ? "licenceSuspended" : "licenceWarned");
    if (!wasInspection && inspectionDue(state)) events.push("inspectionDue");
    if (deltas.some((d) => d.k === "debt")) events.push("debtTaken");

    return { entry: pushEntry(state, label || "Event", deltas), events };
  }

  // Pays the bank from the coin. Returns what was paid.
  function payDebt(state, amount) {
    const pay = Math.max(0, Math.min(Math.round(amount) || 0, state.coin, state.debt));
    if (!pay) return { paid: 0, entry: null, events: [] };
    state.coin -= pay;
    state.debt -= pay;
    if (state.debt === 0) state.debtDays = 0;
    const entry = pushEntry(state, "Bank payment", [{ k: "coin", d: -pay }, { k: "debt", d: -pay }]);
    return { paid: pay, entry, events: state.debt === 0 ? ["debtCleared"] : [] };
  }

  // John pays himself from the company's coin. That is the money he is saving
  // for the house, and it never goes back into the business.
  function draw(state, amount) {
    const pay = Math.max(0, Math.min(Math.round(amount) || 0, state.coin));
    if (!pay) return { paid: 0, entry: null, events: [] };
    const hadHouse = state.fund >= state.goal;
    state.coin -= pay;
    state.fund = Math.min(MAX_MONEY, state.fund + pay);
    const entry = pushEntry(state, "Paid myself", [{ k: "coin", d: -pay }, { k: "fund", d: pay }]);
    return { paid: pay, entry, events: !hadHouse && state.fund >= state.goal ? ["houseReady"] : [] };
  }

  // Time passes ashore: heat cools, the hospital stay ends, and unpaid debt
  // brings a reminder, then a warning, then interest each week.
  function advanceDays(state, days) {
    const events = [];
    for (let i = 0; i < Math.max(0, Math.round(days) || 0); i += 1) {
      state.day += 1;

      if (state.heat > 0 && (state.heatDays += 1) >= RULES.heatCoolEveryDays) {
        state.heat -= 1;
        state.heatDays = 0;
      } else if (state.heat === 0) {
        state.heatDays = 0;
      }

      if (state.injuredDays > 0 && (state.injuredDays -= 1) === 0) {
        state.wellbeing = Math.max(state.wellbeing, RULES.wellbeingRecovered);
        events.push("recovered");
      }

      if (state.debt > 0) {
        state.debtDays += 1;
        if (state.debtDays === RULES.debtReminderDays) events.push("bankReminder");
        if (state.debtDays === RULES.debtWarningDays) events.push("bankWarning");
        if (state.debtDays % 7 === 0) {
          const interest = Math.round(state.debt * RULES.debtInterestPerWeek);
          if (interest) {
            state.debt = Math.min(MAX_MONEY, state.debt + interest);
            pushEntry(state, "Bank interest", [{ k: "debt", d: interest }]);
          }
        }
      }
    }
    return events;
  }

  // ------------------------------------------------------------------ ledger

  const METER_NAMES = {
    coin: "Company coin",
    fund: "House fund",
    debt: "Bank debt",
    licence: "Licence",
    wellbeing: "Crew wellbeing",
    heat: "Heat",
    "reputation.port": "Reputation (port)",
    "reputation.legit": "Reputation (legit)"
  };

  // "Delivery bonus" with its parts: ["+£120", "Reputation (legit) +2"]. Money is
  // written in the player's currency each time it is drawn, so changing the
  // currency in Settings changes old lines too.
  function describeEntry(entry, setting, locale) {
    const parts = entry.deltas.map((d) => {
      if (d.k === "coin") return formatSignedMoney(d.d, setting, locale);
      if (d.k === "debt" || d.k === "fund") return `${METER_NAMES[d.k]} ${formatSignedMoney(d.d, setting, locale)}`;
      return `${METER_NAMES[d.k] || d.k} ${d.d > 0 ? "+" : "-"}${Math.abs(d.d)}`;
    });
    return { day: entry.day, title: entry.label, parts, text: `${entry.label}: ${parts.join(", ") || "no change"}` };
  }

  // Outcomes the preview screen can fire (taken from Chapter I's scenes).
  const PREVIEW_EVENTS = [
    { id: "lock", label: "Clean lock", ledger: "Lock fee", effects: { coin: 4000, reputation: { port: 1 } } },
    { id: "bonus", label: "Delivery bonus", ledger: "Delivery bonus", effects: { coin: 12000, reputation: { legit: 2 } } },
    { id: "launch", label: "Seen by launch", ledger: "Seen by the launch", effects: { heat: 2, licence: -10 } },
    { id: "scrape", label: "Hull scrape", ledger: "Hull scrape", effects: { wellbeing: -1, coin: -4000 } },
    { id: "knock", label: "Heavy knock", ledger: "Heavy knock", effects: { wellbeing: -2, injure: true } },
    { id: "bill", label: "Big bill", ledger: "Supplier bill", effects: { coin: -50000 } }
  ];

  // -------------------------------------------------------------------- save

  function sanitise(raw) {
    const state = createState();
    if (!raw || typeof raw !== "object") return state;
    state.day = whole(raw.day, 1, 100000, 1);
    state.coin = whole(raw.coin, 0, MAX_MONEY, 0);
    state.fund = whole(raw.fund, 0, MAX_MONEY, 0);
    state.licence = whole(raw.licence, 0, RULES.licenceMax, RULES.licenceMax);
    state.wellbeing = whole(raw.wellbeing, 0, RULES.wellbeingMax, RULES.wellbeingMax);
    state.heat = whole(raw.heat, 0, RULES.heatMax, 0);
    state.exposure = whole(raw.exposure, 0, 1000, 0);
    state.debt = whole(raw.debt, 0, MAX_MONEY, 0);
    state.debtDays = whole(raw.debtDays, 0, 100000, 0);
    state.heatDays = whole(raw.heatDays, 0, 100, 0);
    state.injuredDays = whole(raw.injuredDays, 0, RULES.injuryDays, 0);
    const rep = raw.reputation && typeof raw.reputation === "object" ? raw.reputation : {};
    state.reputation = { port: whole(rep.port, -1000, 1000, 0), legit: whole(rep.legit, -1000, 1000, 0) };
    if (raw.flags && typeof raw.flags === "object" && !Array.isArray(raw.flags)) {
      for (const [key, value] of Object.entries(raw.flags).slice(0, 200)) {
        if (/^[A-Za-z0-9_.]{1,60}$/.test(key) && ["boolean", "number", "string"].includes(typeof value)) state.flags[key] = value;
      }
    }
    if (Array.isArray(raw.ledger)) {
      for (const item of raw.ledger.slice(-LEDGER_KEEP)) {
        if (!item || typeof item.label !== "string" || !Array.isArray(item.deltas)) continue;
        const deltas = item.deltas
          .filter((d) => d && typeof d.k === "string" && Object.prototype.hasOwnProperty.call(METER_NAMES, d.k) && Number.isFinite(d.d))
          .map((d) => ({ k: d.k, d: Math.round(d.d) }));
        state.ledger.push({ day: whole(item.day, 1, 100000, 1), label: item.label.slice(0, 60), deltas });
      }
    }
    return state;
  }

  function defaultStorage() {
    try {
      return root.localStorage || null;
    } catch (e) {
      return null; // storage blocked by the browser
    }
  }

  function save(state, storage) {
    const store = storage || defaultStorage();
    if (!store) return false;
    try {
      store.setItem(SAVE_KEY, JSON.stringify({ v: SAVE_VERSION, state }));
      return true;
    } catch (e) {
      return false; // full or blocked: the game goes on, the save is skipped
    }
  }

  // The saved captain, or a new one when there is no save or it is damaged.
  function load(storage) {
    const store = storage || defaultStorage();
    if (!store) return createState();
    try {
      const raw = store.getItem(SAVE_KEY);
      if (!raw) return createState();
      const parsed = JSON.parse(raw);
      if (!parsed || parsed.v !== SAVE_VERSION) return createState();
      return sanitise(parsed.state);
    } catch (e) {
      return createState();
    }
  }

  function hasSave(storage) {
    const store = storage || defaultStorage();
    try {
      return !!(store && store.getItem(SAVE_KEY));
    } catch (e) {
      return false;
    }
  }

  const api = {
    RULES, CURRENCY_CHOICES, PREVIEW_EVENTS, SAVE_KEY,
    currencyForLocale, resolveCurrency, isCurrencyChoice, formatMoney, formatSignedMoney, currencySymbol, currencyLabel,
    createState, licenceStatus, inspectionDue, isInjured,
    apply, payDebt, draw, advanceDays, describeEntry,
    sanitise, save, load, hasSave
  };
  root.HarbourCaptain = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
