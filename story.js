// The story's scene runner (Chapter I, the opening). Pure logic: no drawing.
// The 3D view reads createStory(...).state() each frame and draws it; the
// lines are shown as subtitles under the scene, and the story is told in the
// world, never in text panels. See docs/design/chapter1-scene-scripts.md and
// docs/design/chapter1-captains-version.md (Scenes 1 and 2).
(function (root) {
  "use strict";

  // The opening: a cold open on the seawall. No control; the camera moves along
  // the wall and the voices are heard. Times are in seconds from the scene start.
  const CHAPTER_ONE_OPENING = [
    {
      id: "seawall",
      seconds: 60,
      // camera: positions in model units, looking at a point on the wall
      camera: [
        { t: 0, pos: [-22, 9, -40], look: [0, 3, 0] },
        { t: 60, pos: [22, 9, -40], look: [0, 3, 0] }
      ],
      lines: [
        { t: 4, who: "Radio", file: "seawall-radio", text: "...fog clearing by morning, light winds from the south-west..." },
        { t: 14, who: "Marco", file: "seawall-marco-1", text: "Those new handhelds fit in your pocket now. Talk back, even." },
        { t: 22, who: "John", file: "seawall-john-1", text: "Ships don't talk, though. They just go." },
        { t: 28, who: "Marco", file: "seawall-marco-2", text: "Go where?" },
        { t: 36, who: "John", file: "seawall-john-2", text: "Anywhere past that light. Wherever the sea runs out." }
      ],
      cues: [{ t: 45, sound: "horn" }]
    },
    { id: "title", seconds: 3, title: "HARBOUR RUN", camera: null, lines: [], cues: [] }
  ];

  // Interpolates the camera between its keys (a straight move, eased in and out).
  function cameraAt(scene, t) {
    const keys = scene.camera;
    if (!keys || keys.length === 0) return null;
    if (t <= keys[0].t) return { pos: keys[0].pos.slice(), look: keys[0].look.slice() };
    const last = keys[keys.length - 1];
    if (t >= last.t) return { pos: last.pos.slice(), look: last.look.slice() };
    let a = keys[0];
    let b = keys[1];
    for (let i = 1; i < keys.length; i += 1) {
      if (t <= keys[i].t) {
        a = keys[i - 1];
        b = keys[i];
        break;
      }
    }
    const span = b.t - a.t || 1;
    const u = (t - a.t) / span;
    const e = u * u * (3 - 2 * u); // ease in and out
    const mix = (p, q) => p.map((v, i) => v + (q[i] - v) * e);
    return { pos: mix(a.pos, b.pos), look: mix(a.look, b.look) };
  }

  // The runner. `scenes` is a list of scenes played in order.
  function createStory(scenes) {
    const list = Array.isArray(scenes) ? scenes : CHAPTER_ONE_OPENING;
    let index = 0;
    let time = 0;
    let finished = list.length === 0;
    let cuesNow = []; // the cues crossed by the last update
    let voicesNow = []; // the spoken lines started by the last update

    function current() {
      return list[index] || null;
    }

    function state() {
      const scene = current();
      if (!scene) return { done: true, scene: null, time, camera: null, cues: [], voices: [] };
      return {
        done: false,
        sceneId: scene.id,
        title: scene.title || null,
        time,
        seconds: scene.seconds,
        camera: cameraAt(scene, time),
        cues: cuesNow,
        voices: voicesNow
      };
    }

    // Moves the story on by `dt` seconds. A scene ends when its time runs out.
    function update(dt) {
      cuesNow = [];
      voicesNow = [];
      if (finished) return state();
      const step = Math.max(0, Number(dt) || 0);
      let from = time;
      let left = step;
      while (!finished) {
        const scene = current();
        const to = Math.min(scene.seconds, from + left);
        for (const cue of scene.cues) {
          if (cue.t > from && cue.t <= to) cuesNow.push(cue.sound);
        }
        for (const line of scene.lines) {
          if (line.t > from && line.t <= to) voicesNow.push({ who: line.who, file: line.file });
        }
        if (from + left < scene.seconds) {
          time = from + left;
          break;
        }
        left -= scene.seconds - from;
        index += 1;
        from = 0;
        time = 0;
        if (index >= list.length) {
          finished = true;
          break;
        }
      }
      return state();
    }

    // Skips to the end of the current scene (the player taps or presses a key).
    function skip() {
      cuesNow = [];
      voicesNow = [];
      if (finished) return state();
      index += 1;
      time = 0;
      if (index >= list.length) finished = true;
      return state();
    }

    return {
      update,
      skip,
      state,
      get done() { return finished; },
      get sceneIndex() { return index; }
    };
  }

  const api = { CHAPTER_ONE_OPENING, cameraAt, createStory };
  root.HarbourStory = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
