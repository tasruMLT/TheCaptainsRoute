// Checks assets/models/kitchen.bin reads back in the TUG2 layout render3d.js uses.
// Run: node tools/test-kitchen-export.js
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const data = fs.readFileSync(path.join(__dirname, "..", "assets", "models", "kitchen.bin"));
const buf = data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength);

let at = 4;
assert.equal(data.toString("latin1", 0, 4), "TUG2");
const read = (Type, count) => {
  const values = new Type(buf, at, count);
  at += values.byteLength;
  return values;
};
const parts = read(Uint32Array, 1)[0];
assert.ok(parts > 0, "has parts");
let triangles = 0;
for (let p = 0; p < parts; p += 1) {
  const [vertices, corners] = read(Uint32Array, 2);
  assert.ok(vertices > 0 && corners > 0 && corners % 3 === 0, `part ${p} has whole triangles`);
  const pos = read(Float32Array, vertices * 3);
  assert.ok(pos.every(Number.isFinite), `part ${p} positions are numbers`);
  read(Int16Array, vertices * 3);
  read(Uint16Array, vertices * 2);
  at = Math.ceil(at / 4) * 4;
  const idx = read(Uint32Array, corners);
  assert.ok(idx.every((i) => i < vertices), `part ${p} indices stay inside its vertices`);
  triangles += corners / 3;
}
assert.equal(at, buf.byteLength, "the file has no unread bytes");
assert.ok(triangles > 1000, "the kitchen has a real number of triangles");
console.log(`ok   kitchen.bin reads back: ${parts} parts, ${triangles} triangles`);
