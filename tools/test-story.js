// Tests for story.js (the Chapter I scene runner). Run: node tools/test-story.js
"use strict";
const assert = require("node:assert/strict");
const S = require("../story.js");

const SEAWALL = S.CHAPTER_ONE_OPENING.find((s) => s.id === "seawall");
let passed = 0;
function test(name, fn) {
  try { fn(); passed += 1; console.log(`ok   ${name}`); }
  catch (error) { console.error(`FAIL ${name}\n     ${error.message}`); process.exitCode = 1; }
}
const run = (dt, steps) => { const story = S.createStory(); let s = story.state(); for (let i = 0; i < steps; i += 1) s = story.update(dt); return { story, s }; };

test("the opening starts with the title card, then the seawall, and shows no card again", () => {
  const scenes = S.CHAPTER_ONE_OPENING;
  assert.deepEqual(scenes.map((s) => s.id), ["title", "seawall", "phone", "flat"]);
  assert.equal(scenes[0].title, "LEDGER AND TIDE");
  assert.equal(scenes.filter((s) => s.title).length, 1);
});

test("each line starts once, at its time, with its voice file", () => {
  const story = S.createStory();
  const heard = [];
  for (let i = 0; i < 60 * 120; i += 1) {
    const s = story.update(1 / 60);
    for (const v of s.voices) heard.push(v.file);
    if (s.done) break;
  }
  assert.deepEqual(heard, [
    "seawall-radio", "seawall-marco-1", "seawall-john-1", "seawall-marco-2", "seawall-john-2",
    "flat-anna-1", "flat-john-1", "flat-anna-2", "flat-john-2", "flat-anna-3"
  ]);
});

test("Scene 2 comes last and has camera shots through its whole length", () => {
  const scenes = S.CHAPTER_ONE_OPENING;
  assert.equal(scenes[scenes.length - 1].id, "flat");
  const flat = S.FLAT_SCENE;
  assert.equal(flat.camera[0].t, 0);
  assert.equal(flat.camera[flat.camera.length - 1].t, flat.seconds);
  for (let t = 0; t <= flat.seconds; t += 0.5) {
    const c = S.cameraAt(flat, t);
    assert.ok([...c.pos, ...c.look, c.fov].every(Number.isFinite), `camera is a number at ${t}`);
  }
});

test("the camera moves smoothly between keys and cuts where two keys share a time", () => {
  const scene = SEAWALL;
  const keys = scene.camera;
  assert.deepEqual(S.cameraAt(scene, 0).pos, keys[0].pos);
  assert.deepEqual(S.cameraAt(scene, scene.seconds).pos, keys[keys.length - 1].pos);
  const mid = S.cameraAt(scene, keys[1].t / 2);
  const [lo, hi] = [keys[0].pos[0], keys[1].pos[0]].sort((p, q) => p - q);
  assert.ok(mid.pos[0] > lo && mid.pos[0] < hi, "the opening shot glides in");
  const cut = keys.findIndex((k, i) => i > 0 && k.t === keys[i - 1].t);
  assert.ok(cut > 0, "the scene has cuts");
  const before = S.cameraAt(scene, keys[cut].t - 0.001).pos;
  const after = S.cameraAt(scene, keys[cut].t).pos;
  for (let k = 0; k < 3; k += 1) {
    assert.ok(Math.abs(before[k] - keys[cut - 1].pos[k]) < 0.01, "just before the cut: the old shot");
    assert.ok(Math.abs(after[k] - keys[cut].pos[k]) < 1e-9, "at the cut: the new shot");
  }
  for (let t = 0; t <= scene.seconds; t += 0.1) {
    const c = S.cameraAt(scene, t);
    assert.ok([...c.pos, ...c.look, c.fov].every(Number.isFinite), `camera is a number at ${t.toFixed(1)}`);
  }
});

test("the lines follow each other like a conversation, never on top of each other", () => {
  const lines = SEAWALL.lines;
  for (let i = 1; i < lines.length; i += 1) {
    const gap = lines[i].t - (lines[i - 1].t + lines[i - 1].seconds);
    assert.ok(gap >= 0.3 && gap <= 1.5, `${lines[i].file} answers ${gap.toFixed(2)} s after the line before`);
  }
  const last = lines[lines.length - 1];
  assert.ok(last.t + last.seconds < SEAWALL.seconds, "the last line ends inside the scene");
});

test("the state says who is speaking and how far into the line", () => {
  const story = S.createStory();
  story.update(8.5);
  const now = story.state().speaking;
  assert.equal(now.length, 1);
  assert.equal(now[0].who, "Marco");
  assert.ok(Math.abs(now[0].at - 0.6) < 1e-9);
  story.update(4.0); // 9.5: Marco has finished, John has begun
  assert.deepEqual(story.state().speaking.map((s) => s.who), ["John"]);
  story.update(2.5); // 12.0: the pause before Marco's question
  assert.deepEqual(story.state().speaking, []);
});

test("the seawall subtitles are the lines the audio says", () => {
  const texts = SEAWALL.lines.map((l) => l.text);
  assert.deepEqual(texts, [
    "...fog clearing by morning, light winds from the south-west...",
    "Those new handhelds fit in your pocket now. Talk back, even.",
    "Ships don't talk, though. They just go.",
    "Go where?",
    "Anywhere past that light. Wherever the sea runs out."
  ]);
});

test("Scene 2 lines answer each other in order, inside the scene, with their clips on disk", () => {
  const fs = require("node:fs");
  const path = require("node:path");
  const lines = S.FLAT_SCENE.lines;
  assert.deepEqual(lines.map((l) => l.who), ["Anna", "John", "Anna", "John", "Anna"]);
  for (let i = 1; i < lines.length - 1; i += 1) {
    const gap = lines[i].t - (lines[i - 1].t + lines[i - 1].seconds);
    assert.ok(gap >= 0.3 && gap <= 2.5, `${lines[i].file} answers ${gap.toFixed(2)} s after the line before`);
  }
  const last = lines[lines.length - 1];
  assert.ok(last.t + last.seconds < S.FLAT_SCENE.seconds, "the last line ends inside the scene");
  for (const line of lines) {
    const clip = path.join(__dirname, "..", "assets", "audio", "story", `${line.file}.ogg`);
    assert.ok(fs.existsSync(clip), `${line.file}.ogg is on disk`);
  }
});


test("each scene ends after its seconds and the next follows", () => {
  const { story, s } = run(0.5, 7);
  assert.equal(s.sceneId, "seawall");
  assert.equal(s.title, null);
  assert.equal(story.done, false);
  story.update(SEAWALL.seconds);
  assert.equal(story.state().sceneId, "phone");
  story.update(S.PHONE_SCENE.seconds);
  assert.equal(story.state().sceneId, "flat");
  story.update(1000);
  assert.equal(story.done, true);
  assert.equal(story.state().done, true);
});

test("skip jumps to the end of the scene and then to the next one", () => {
  const story = S.createStory();
  story.update(1);
  assert.equal(story.skip().sceneId, "seawall");
  assert.equal(story.skip().sceneId, "phone");
  assert.equal(story.skip().sceneId, "flat");
  assert.equal(story.skip().done, true);
  assert.equal(story.done, true);
});

test("a long frame cannot skip past a scene's end in one go and lose the next", () => {
  const story = S.createStory();
  story.update(3.5); // the title card ends; the seawall gets the half second
  assert.equal(story.state().sceneId, "seawall");
  assert.ok(story.state().time < 1);
});

test("the horn cue fires once, at its time", () => {
  const story = S.createStory();
  let fired = 0;
  for (let i = 0; i < 60 * 60; i += 1) {
    const s = story.update(1 / 60);
    fired += s.cues.filter((c) => c === "horn").length;
    if (s.sceneId === "flat") break;
  }
  assert.equal(fired, 1);
});

test("mouth shapes follow the words: all from the eight, rest outside the clip", () => {
  const shapes = ["rest", "AI", "E", "O", "U", "MBP", "FV", "L"];
  const line = S.FLAT_SCENE.lines[2];
  const seen = [];
  for (let at = 0; at < line.seconds; at += 0.02) {
    const shape = S.visemeAt(line.text, at, line.seconds);
    assert.ok(shapes.includes(shape), shape);
    if (seen[seen.length - 1] !== shape) seen.push(shape);
  }
  assert.deepEqual(seen.slice(0, 4), ["E", "L", "E", "FV"], "Eleven opens E, L, E, V");
  assert.ok(seen.includes("MBP") && seen.includes("O"));
  assert.equal(S.visemeAt(line.text, -0.1, line.seconds), "rest");
  assert.equal(S.visemeAt(line.text, line.seconds, line.seconds), "rest");
  assert.equal(S.speakingAt(S.FLAT_SCENE, line.t + 0.01)[0].viseme, "E");
});

test("the kitchen's mouth timelines match their clips: the eight shapes, the clip's length", () => {
  const fs = require("node:fs");
  const path = require("node:path");
  const shapes = ["rest", "AI", "E", "O", "U", "MBP", "FV", "L"];
  for (const line of S.FLAT_SCENE.lines) {
    const file = path.join(__dirname, "..", "assets", "audio", "story", `${line.file}.visemes.json`);
    const timeline = JSON.parse(fs.readFileSync(file, "utf8"));
    assert.ok(Math.abs(timeline.seconds - line.seconds) < 0.02, `${line.file} is ${timeline.seconds}s, the scene says ${line.seconds}s`);
    let at = 0;
    for (const [from, to, shape] of timeline.shapes) {
      assert.ok(shapes.includes(shape), `${line.file}: ${shape}`);
      assert.ok(Math.abs(from - at) < 0.002 && to > from, `${line.file} timeline is unbroken at ${from}`);
      at = to;
    }
    assert.ok(Math.abs(at - timeline.seconds) < 0.002, `${line.file} timeline runs the whole clip`);
  }
});

test("the phone insert: six seconds, Moss's approved words, one buzz, read before the screen goes dark", () => {
  const phone = S.PHONE_SCENE;
  assert.equal(phone.seconds, 6);
  assert.deepEqual(phone.message, { from: "MOSS", text: "Early start? I may have something for you." });
  assert.deepEqual(phone.cues, [{ t: phone.screen.on, sound: "buzz" }]);
  assert.ok(phone.screen.off - phone.screen.on >= 4 && phone.screen.off < phone.seconds);
  assert.deepEqual(phone.lines, []);
});

test("an empty list finishes at once", () => {
  assert.equal(S.createStory([]).done, true);
});

test("both scenes are cut and spoken at the director's times", () => {
  const [title, seawall, , flat] = S.CHAPTER_ONE_OPENING;
  const cuts = (scene) => scene.camera.filter((k, i) => i > 0 && k.t === scene.camera[i - 1].t).map((k) => k.t);
  assert.deepEqual(cuts(seawall), [2.6, 4.7, 8.4, 11.8, 14.4, 17.4, 19.8]);
  assert.deepEqual(seawall.lines.map((l) => l.t), [0.6, 4.9, 9.1, 12.3, 14.6]);
  assert.equal(seawall.cues.find((c) => c.sound === "horn").t, 18.6);
  assert.equal(title.seconds, 3);
  assert.deepEqual(cuts(flat), [4, 10, 16, 22, 28]);
  // each line is spoken inside its own shot
  const shots = [[4, 10], [4, 10], [10, 16], [16, 22], [28, 32]];
  flat.lines.forEach((l, i) => assert.ok(l.t >= shots[i][0] && l.t + l.seconds <= shots[i][1] + 0.1, `${l.file} is in its shot`));
});

test("the flat has its sounds: the kettle, the clock, and John leaving", () => {
  const cues = S.FLAT_SCENE.cues;
  const times = (sound) => cues.filter((c) => c.sound === sound).map((c) => c.t);
  assert.ok(times("tick").length > 10 && times("clock").length > 25);
  const [keys, open, close] = [times("keys")[0], times("doorOpen")[0], times("doorClose")[0]];
  assert.ok(times("step").filter((t) => t < 4).length >= 4, "his footsteps as he comes in");
  assert.equal(S.FLAT_SCENE.lines.at(-1).text, "Be careful out there!");
  assert.ok(22 < keys && keys < open && open < close && close < 28, "keys, door open, door closed, in the goodbye");
  assert.deepEqual(cues.map((c) => c.t), cues.map((c) => c.t).slice().sort((a, b) => a - b));
});

console.log(`\n${passed} passed${process.exitCode ? ", some FAILED" : ""}`);
