// Tests for story.js (the Chapter I scene runner). Run: node tools/test-story.js
"use strict";
const assert = require("node:assert/strict");
const S = require("../story.js");

let passed = 0;
function test(name, fn) {
  try { fn(); passed += 1; console.log(`ok   ${name}`); }
  catch (error) { console.error(`FAIL ${name}\n     ${error.message}`); process.exitCode = 1; }
}
const run = (dt, steps) => { const story = S.createStory(); let s = story.state(); for (let i = 0; i < steps; i += 1) s = story.update(dt); return { story, s }; };

test("the opening has the seawall scene then the title card", () => {
  const scenes = S.CHAPTER_ONE_OPENING;
  assert.equal(scenes[0].id, "seawall");
  assert.equal(scenes[1].title, "HARBOUR RUN");
});

test("each line starts once, at its time, with its voice file", () => {
  const story = S.createStory();
  const heard = [];
  for (let i = 0; i < 60 * 60; i += 1) {
    const s = story.update(1 / 60);
    for (const v of s.voices) heard.push(v.file);
    if (s.sceneId === "title") break;
  }
  assert.deepEqual(heard, ["seawall-radio", "seawall-marco-1", "seawall-john-1", "seawall-marco-2", "seawall-john-2"]);
});

test("the camera moves smoothly between keys and cuts where two keys share a time", () => {
  const scene = S.CHAPTER_ONE_OPENING[0];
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
  const lines = S.CHAPTER_ONE_OPENING[0].lines;
  for (let i = 1; i < lines.length; i += 1) {
    const gap = lines[i].t - (lines[i - 1].t + lines[i - 1].seconds);
    assert.ok(gap >= 0.3 && gap <= 1.5, `${lines[i].file} answers ${gap.toFixed(2)} s after the line before`);
  }
  const last = lines[lines.length - 1];
  assert.ok(last.t + last.seconds < S.CHAPTER_ONE_OPENING[0].seconds, "the last line ends inside the scene");
});

test("the state says who is speaking and how far into the line", () => {
  const story = S.createStory();
  story.update(5.5);
  const now = story.state().speaking;
  assert.equal(now.length, 1);
  assert.equal(now[0].who, "Marco");
  assert.ok(Math.abs(now[0].at - 0.6) < 1e-9);
  story.update(3.2); // 8.7: Marco has finished, John has begun
  assert.deepEqual(story.state().speaking.map((s) => s.who), ["John"]);
  story.update(3.0); // 11.7: the pause before Marco's question
  assert.deepEqual(story.state().speaking, []);
});

test("the scene ends after its seconds and the title card follows", () => {
  const seconds = S.CHAPTER_ONE_OPENING[0].seconds;
  const { story, s } = run(0.5, Math.ceil(seconds / 0.5) + 1);
  assert.equal(s.sceneId, "title");
  assert.equal(s.title, "HARBOUR RUN");
  assert.equal(story.done, false);
  story.update(3.1);
  assert.equal(story.done, true);
  assert.equal(story.state().done, true);
});

test("skip jumps to the end of the scene and then to the next one", () => {
  const story = S.createStory();
  story.update(5);
  assert.equal(story.skip().sceneId, "title");
  assert.equal(story.skip().done, true);
  assert.equal(story.done, true);
});

test("a long frame cannot skip past a scene's end in one go and lose the next", () => {
  const story = S.createStory();
  story.update(S.CHAPTER_ONE_OPENING[0].seconds + 0.5); // the seawall ends; the title card gets the half second
  assert.equal(story.state().sceneId, "title");
  assert.ok(story.state().time < 1);
});

test("the horn cue fires once, at its time", () => {
  const story = S.createStory();
  let fired = 0;
  for (let i = 0; i < 60 * 60; i += 1) {
    const s = story.update(1 / 60);
    fired += s.cues.filter((c) => c === "horn").length;
    if (s.sceneId === "title") break;
  }
  assert.equal(fired, 1);
});

test("an empty list finishes at once", () => {
  assert.equal(S.createStory([]).done, true);
});

console.log(`\n${passed} passed${process.exitCode ? ", some FAILED" : ""}`);
