// The story's scene runner (Chapter I, the opening). Pure logic: no drawing.
// The 3D view reads createStory(...).state() each frame and draws it; the
// lines are shown as subtitles under the scene, and the story is told in the
// world, never in text panels. See docs/design/chapter1-scene-scripts.md and
// docs/design/chapter1-captains-version.md (Scenes 1 and 2).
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
  const CHAPTER_ONE_OPENING = [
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
        // Marco: "Next year..." (over his shoulder, the game in his hands)
        { t: 4.7, pos: [-0.8, 1.25, -0.42], look: [-0.38, 0.44, 0.22], fov: 30 },
        { t: 8.4, pos: [-0.77, 1.23, -0.38], look: [-0.34, 0.46, 0.22], fov: 30 },
        // John: "Ships don't talk. They go places." (behind the two of them, the sea ahead)
        { t: 8.4, pos: [0.06, 0.86, -1.6], look: [1.6, 0.6, 3], fov: 40 },
        { t: 11.8, pos: [0.06, 0.85, -1.35], look: [1.6, 0.6, 3], fov: 40 },
        // Marco: "And where would you go?" (behind Marco, John beyond him)
        { t: 11.8, pos: [-0.95, 0.95, -1.35], look: [0.45, 0.68, 0.6], fov: 30 },
        { t: 14.4, pos: [-0.9, 0.94, -1.28], look: [0.45, 0.68, 0.6], fov: 30 },
        // John: "Wherever the curve of the sea ends." (over his shoulder, his hand along the horizon)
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
        { t: 0.6, seconds: 3.72, who: "Radio", file: "seawall-radio", text: "...fog clearing by morning, light winds from the south-west..." },
        { t: 4.9, seconds: 3.84, who: "Marco", file: "seawall-marco-1", text: "Those new handhelds fit in your pocket now. Talk back, even." },
        { t: 9.1, seconds: 2.73, who: "John", file: "seawall-john-1", text: "Ships don't talk, though. They just go." },
        { t: 12.3, seconds: 0.95, who: "Marco", file: "seawall-marco-2", text: "Go where?" },
        { t: 14.6, seconds: 3.89, who: "John", file: "seawall-john-2", text: "Anywhere past that light. Wherever the sea runs out." }
      ],
      cues: [{ t: 18.6, sound: "horn" }]
    },
    { id: "title", seconds: 3, title: "HARBOUR RUN", camera: null, lines: [], cues: [] }
  ];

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

  // The lines being spoken at time t: who, which clip, and how far into it.
  function speakingAt(scene, t) {
    return scene.lines
      .filter((line) => t >= line.t && t < line.t + (line.seconds || 0))
      .map((line) => ({ who: line.who, file: line.file, at: t - line.t, seconds: line.seconds }));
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

  const api = { CHAPTER_ONE_OPENING, cameraAt, speakingAt, createStory };
  root.HarbourStory = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
