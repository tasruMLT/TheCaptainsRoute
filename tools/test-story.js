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

test("lines appear at their times, in order, and the latest three show", () => {
  const story = S.createStory();
  assert.deepEqual(story.state().subtitles, []);
  story.update(4.5);
  assert.equal(story.state().subtitles.at(-1).who, "Radio");
  story.update(10); // at about 14.5
  assert.equal(story.state().subtitles.length, 2);
  story.update(20); // at about 34.5: four lines heard, the latest three shown
  const shown = story.state().subtitles;
  assert.equal(shown.length, 3);
  assert.equal(shown.at(-1).text, "And where would you go?");
  story.update(3); // at about 37.5: the last line is heard
  assert.equal(story.state().subtitles.at(-1).text, "Wherever the curve of the sea ends.");
});

test("the camera moves smoothly from its start to its end", () => {
  const scene = S.CHAPTER_ONE_OPENING[0];
  const start = S.cameraAt(scene, 0);
  const end = S.cameraAt(scene, 60);
  const mid = S.cameraAt(scene, 30);
  assert.deepEqual(start.pos, [-22, 9, -40]);
  assert.deepEqual(end.pos, [22, 9, -40]);
  assert.ok(Math.abs(mid.pos[0]) < 1e-9, "halfway, the eased camera is midway along the wall");
  assert.ok(S.cameraAt(scene, 10).pos[0] < S.cameraAt(scene, 20).pos[0], "it keeps moving");
});

test("the scene ends after its seconds and the title card follows", () => {
  const { story, s } = run(1, 61);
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
  story.update(60.5); // the seawall ends; the title card gets the half second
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
