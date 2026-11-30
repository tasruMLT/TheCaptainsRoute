// The story's scene runner (Chapter I, the opening). Pure logic: no drawing.
// The 3D view reads createStory(...).state() each frame and draws it. The story
// is told in the world: the lines are heard, never written on screen, and the
// only written words are the title card. Scenes 1 and 2 follow the director's
// script ("Cold Run").
(function (root) {
  "use strict";

  // The opening: a cold open on Harbour A's breakwater at sunset. No control. The
  // boys are seen from behind, dark against the low sun; while they talk the
  // camera stays behind their heads or rests on the things round them (the
  // radio, the game in Marco's hands, a ship far out). Times are in seconds from the
  // scene start. Camera keys are in metres in the scene's own frame: the origin
  // is the sea-side edge of the breakwater's walkway between the boys, x runs
  // along the wall away from the land, y is up from the walkway, z is out to sea.
  // Two keys at the same time make a cut; `fov` is the lens (vertical degrees).
  // Each line's `seconds` is the length of its clip (assets/audio/story), so the
  // next line can follow it the way people answer each other.
  // {sound: [times]} -> the scene's cues in the order they happen.
  function cueList(sounds) {
    return Object.entries(sounds)
      .flatMap(([sound, times]) => times.map((t) => ({ t, sound })))
      .sort((a, b) => a.t - b.t);
  }

  const CHAPTER_ONE_OPENING = [
    { id: "title", seconds: 3, title: "LEDGER AND TIDE", camera: null, lines: [], cues: [] },
    {
      id: "seawall",
      seconds: 22.5,
      camera: [
        // from the land end: the breakwater runs out to sea, two small figures on it
        { t: 0, pos: [-16, 5, -8], look: [2, 0.3, 5], fov: 38 },
        { t: 2.6, pos: [-13, 4.2, -6.6], look: [2, 0.3, 5], fov: 38 },
        // the radio on the wall, its aerial against the sun
        { t: 2.6, pos: [0.06, 0.045, -0.8], look: [0.04, 0.075, 0.3], fov: 30 },
        { t: 4.7, pos: [0.05, 0.045, -0.7], look: [0.04, 0.075, 0.3], fov: 30 },
        // Marco: "Those new handhelds..." (over his shoulder, the game in his hands)
        { t: 4.7, pos: [-0.8, 1.25, -0.42], look: [-0.38, 0.44, 0.22], fov: 30 },
        { t: 8.4, pos: [-0.77, 1.23, -0.38], look: [-0.34, 0.46, 0.22], fov: 30 },
        // John: "Ships don't talk, though." (behind the two of them, the sea ahead)
        { t: 8.4, pos: [0.06, 0.86, -1.6], look: [1.6, 0.6, 3], fov: 40 },
        { t: 11.8, pos: [0.06, 0.85, -1.35], look: [1.6, 0.6, 3], fov: 40 },
        // Marco: "Go where?" (behind Marco, John beyond him)
        { t: 11.8, pos: [-0.95, 0.95, -1.35], look: [0.45, 0.68, 0.6], fov: 30 },
        { t: 14.4, pos: [-0.9, 0.94, -1.28], look: [0.45, 0.68, 0.6], fov: 30 },
        // John: "Anywhere past that light..." (over his shoulder, his hand along the horizon)
        { t: 14.4, pos: [0.25, 0.62, -1.0], look: [0.9, 0.8, 4], fov: 40 },
        { t: 17.4, pos: [0.25, 0.63, -0.92], look: [0.8, 0.8, 4], fov: 40 },
        // the ship far out, and her horn
        { t: 17.4, pos: [0.1, 0.9, -1.2], look: [250, 4, 650], fov: 7 },
        { t: 19.8, pos: [0.1, 0.9, -1.2], look: [260, 4, 650], fov: 7 },
        // the two of them from behind, the camera rising, the ship going on
        { t: 19.8, pos: [-0.4, 1.0, -2.4], look: [1.2, 0.6, 3], fov: 40 },
        { t: 22.5, pos: [-0.6, 1.8, -4.4], look: [1.8, 0.7, 4], fov: 40 }
      ],
      lines: [
        { t: 0.6, seconds: 3.73, who: "Radio", file: "seawall-radio", text: "...fog clearing by morning, light winds from the south-west..." },
        { t: 4.9, seconds: 3.84, who: "Marco", file: "seawall-marco-1", text: "Those new handhelds fit in your pocket now. Talk back, even." },
        { t: 9.1, seconds: 2.73, who: "John", file: "seawall-john-1", text: "Ships don't talk, though. They just go." },
        { t: 12.3, seconds: 0.95, who: "Marco", file: "seawall-marco-2", text: "Go where?" },
        { t: 14.6, seconds: 3.89, who: "John", file: "seawall-john-2", text: "Anywhere past that light. Wherever the sea runs out." }
      ],
      // gulls, and the wash on the wall; the ship's horn
      cues: cueList({ wash: [0.1, 3.4, 7.0, 10.6, 14.0, 17.2, 20.6], gull: [0.4, 8.8, 20.2], horn: [18.6] })
    }
  ];

  // Scene 2, The Flat: a cold open in the kitchen, before dawn. Each line's
  // `seconds` is its clip length (assets/audio/story). The acting that goes with
  // these times is in render3d.js (poseKitchen). Camera keys are in metres in the
  // kitchen's own frame (tools/kitchen_export.py): x across the room, y up, z
  // towards the open front (the camera side).
  const FLAT_SCENE = {
    id: "flat",
    seconds: 32,
    camera: [
      // 0-4: from high up, panning from the cold tea to the door as John walks in to it
      { t: 0, pos: [0.4, 2.3, 1.9], look: [0.3, 0.9, -0.8], fov: 48 },
      { t: 4, pos: [0.05, 2.0, 1.65], look: [-0.85, 0.85, -0.7], fov: 48 },
      // 4-10: the doorway; Anna comes in, John bent over his boots
      { t: 4, pos: [-0.15, 1.45, 1.5], look: [-1.22, 0.8, -0.45], fov: 46 },
      { t: 10, pos: [-0.2, 1.45, 1.42], look: [-1.24, 0.84, -0.45], fov: 45 },
      // 10-16: the two-shot, the window behind them
      { t: 10, pos: [-1.62, 1.55, 1.3], look: [-0.95, 1.22, -0.65], fov: 42 },
      { t: 16, pos: [-1.58, 1.55, 1.24], look: [-0.95, 1.24, -0.65], fov: 42 },
      // 16-22: close on the brochure
      { t: 16, pos: [-0.55, 1.58, 0.55], look: [-1.52, 1.4, -0.9], fov: 27 },
      { t: 22, pos: [-0.62, 1.57, 0.45], look: [-1.55, 1.39, -0.9], fov: 25 },
      // 22-28: wide, the goodbye
      { t: 22, pos: [0.55, 1.75, 1.55], look: [-0.8, 1.0, -0.6], fov: 46 },
      { t: 28, pos: [0.55, 1.75, 1.55], look: [-0.8, 1.0, -0.6], fov: 46 },
      // 28-32: Anna alone, medium close
      { t: 28, pos: [-0.35, 1.45, 0.75], look: [0.82, 1.12, -0.43], fov: 42 },
      { t: 32, pos: [-0.22, 1.45, 0.62], look: [0.86, 1.18, -0.43], fov: 40 }
    ],
    lines: [
      { t: 4.5, seconds: 0.97, who: "Anna", file: "flat-anna-1", text: "You were up at three." },
      { t: 6.0, seconds: 3.66, who: "John", file: "flat-john-1", text: "Four hours of reading and one of coffee. I'm fine." },
      { t: 11.2, seconds: 3.03, who: "Anna", file: "flat-anna-2", text: "Eleven more payments and that green door is ours." },
      { t: 16.4, seconds: 3.63, who: "John", file: "flat-john-2", text: "Eleven more clean weeks. I'll be back by six." },
      { t: 30.1, seconds: 1.28, who: "Anna", file: "flat-anna-3", text: "Be careful out there!" }
    ],
    cues: cueList({
      // the kettle ticks further and further apart as it cools; a clock
      tick: [0.3, 1.0, 1.8, 2.7, 3.7, 5.2, 8.3, 10.3, 13.0, 14.9, 20.6, 22.9, 27.4, 28.6, 30.1, 31.6],
      clock: Array.from({ length: 31 }, (_, i) => i + 0.55),
      boots: [4.4, 5.4, 7.9, 8.9],
      keys: [25.35],
      doorOpen: [25.75],
      step: [1.1, 1.55, 2.0, 2.45, 2.9, 26.3, 26.75, 27.2], // in, and later out
      doorClose: [27.75]
    })
  };

  // The phone insert, between the two scenes: before dawn, a message lights adult
  // John's phone in a dark room. The picture stays on the phone and his hand, never
  // his face. Camera keys are in metres in John's own frame (he faces +z).
  const PHONE_SCENE = {
    id: "phone",
    seconds: 6,
    message: { from: "MOSS", text: "Early start? I may have something for you." },
    screen: { on: 0.5, off: 5 },
    camera: [
      { t: 0, pos: [-0.02, 1.48, 0.13], look: [-0.045, 1.2, 0.36], fov: 30 },
      { t: 6, pos: [-0.025, 1.455, 0.15], look: [-0.045, 1.2, 0.36], fov: 28 }
    ],
    lines: [],
    cues: cueList({ buzz: [0.5] })
  };
  CHAPTER_ONE_OPENING.push(PHONE_SCENE, FLAT_SCENE);

  // Interpolates the camera between its keys (eased in and out). Two keys at the
  // same time are a cut: the camera jumps from the first to the second.
  function cameraAt(scene, t) {
    const keys = scene.camera;
    if (!keys || keys.length === 0) return null;
    const pick = (k) => ({ pos: k.pos.slice(), look: k.look.slice(), fov: k.fov || 42 });
    if (t <= keys[0].t) return pick(keys[0]);
    const last = keys[keys.length - 1];
    if (t >= last.t) return pick(last);
    let i = 1;
    while (i < keys.length - 1 && t >= keys[i].t) i += 1;
    const a = keys[i - 1];
    const b = keys[i];
    const span = b.t - a.t;
    const u = span > 0 ? (t - a.t) / span : 1;
    const e = u * u * (3 - 2 * u); // ease in and out
    const mix = (p, q) => p.map((v, k) => v + (q[k] - v) * e);
    return { pos: mix(a.pos, b.pos), look: mix(a.look, b.look), fov: (a.fov || 42) + ((b.fov || 42) - (a.fov || 42)) * e };
  }

  // Mouth shapes (rest, AI, E, O, U, MBP, FV, L), read from a line's words and
  // spread over its clip: vowels are held longer, a stop or a comma rests.
  const LETTER_SHAPE = { a: "AI", i: "AI", e: "E", o: "O", u: "U", w: "U", m: "MBP", b: "MBP", p: "MBP", f: "FV", v: "FV", l: "L" };
  function visemeAt(text, at, seconds) {
    if (!(at >= 0 && at < seconds)) return "rest";
    const words = text.toLowerCase().replace(/th/g, "l").replace(/oo|ou/g, "u").replace(/ee|ea/g, "e")
      .match(/[a-z]+|[.,;:?!]+/g) || [];
    while (words.length && !/[a-z]/.test(words[words.length - 1])) words.pop();
    while (words.length && !/[a-z]/.test(words[0])) words.shift();
    const track = [];
    for (const word of words) {
      if (!/[a-z]/.test(word)) track.push(["rest", 2.5]);
      else for (const c of word.length > 2 ? word.replace(/([^aeiou])e$/, "$1") : word) track.push([LETTER_SHAPE[c] || "E", "aeiou".includes(c) ? 1.4 : 0.9]);
    }
    let left = (at / seconds) * track.reduce((sum, [, weight]) => sum + weight, 0);
    for (const [shape, weight] of track) {
      left -= weight;
      if (left < 0) return shape;
    }
    return "rest";
  }

  // The lines being spoken at time t: who, which clip, how far into it, and the mouth shape.
  function speakingAt(scene, t) {
    return scene.lines
      .filter((line) => t >= line.t && t < line.t + (line.seconds || 0))
      .map((line) => ({ who: line.who, file: line.file, at: t - line.t, seconds: line.seconds, viseme: visemeAt(line.text, t - line.t, line.seconds) }));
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
      if (!scene) return { done: true, scene: null, time, camera: null, cues: [], voices: [], speaking: [] };
      return {
        done: false,
        sceneId: scene.id,
        title: scene.title || null,
        time,
        seconds: scene.seconds,
        camera: cameraAt(scene, time),
        cues: cuesNow,
        voices: voicesNow,
        speaking: speakingAt(scene, time)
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

  const api = { CHAPTER_ONE_OPENING, PHONE_SCENE, FLAT_SCENE, cameraAt, speakingAt, visemeAt, createStory };
  root.HarbourStory = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
