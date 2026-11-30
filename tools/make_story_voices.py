"""Generates the spoken lines of the story as audio files (offline neural voices, Piper).

Setup (once):  pip install piper-tts
  Download the two British voices from https://huggingface.co/rhasspy/piper-voices into tools/voices/:
    en/en_GB/alan/medium/en_GB-alan-medium.onnx (+ .onnx.json)
    en/en_GB/northern_english_male/medium/en_GB-northern_english_male-medium.onnx (+ .onnx.json)
Run:   python tools/make_story_voices.py
Writes assets/audio/story/<file>.ogg (needs ffmpeg) and <file>.visemes.json: the mouth
shapes timed from Piper's phoneme alignment (needs the onnx package). The lines must match story.js.
"""
import json
import subprocess
import wave
from pathlib import Path

from piper import PiperVoice, SynthesisConfig

HERE = Path(__file__).resolve().parent
VOICES = {
    "Radio": "en_GB-alan-medium",
    "John": "en_GB-alan-medium",
    "Marco": "en_GB-northern_english_male-medium",
    "Anna": "en_GB-jenny_dioco-medium",
}
LINES = [
    ("Radio", "seawall-radio", "...fog clearing by morning, light winds from the south-west..."),
    ("Marco", "seawall-marco-1", "Those new handhelds fit in your pocket now. Talk back, even."),
    ("John", "seawall-john-1", "Ships don't talk, though. They just go."),
    ("Marco", "seawall-marco-2", "Go where?"),
    ("John", "seawall-john-2", "Anywhere past that light. Wherever the sea runs out."),
    ("Anna", "flat-anna-1", "You were up at three."),
    ("John", "flat-john-1", "Four hours of reading and one of coffee. I'm fine."),
    ("Anna", "flat-anna-2", "Eleven more payments and that green door is ours."),
    ("John", "flat-john-2", "Eleven more clean weeks. I'll be back by six."),
    ("Anna", "flat-anna-3", "Be careful out there!"),
]
# Piper has no moods; a slower, less even delivery is what makes a line sound felt.
EXPRESSION = {"flat-anna-3": SynthesisConfig(length_scale=1.2, noise_scale=0.75, noise_w_scale=0.7)}

# The eight mouth shapes (render3d.js MOUTH_SHAPES) for IPA phonemes. Anything not listed
# (t, d, k, s, n ...) keeps the lips at rest.
SHAPE_OF = {
    **{c: "AI" for c in "aæɑʌɐä"},
    **{c: "E" for c in "eɛɪiɜəɚj"},
    **{c: "O" for c in "oɔɒ"},
    **{c: "U" for c in "uʊw"},
    **{c: "MBP" for c in "pbm"},
    **{c: "FV" for c in "fv"},
    **{c: "L" for c in "lɫ"},
}


def timeline(alignments, rate):
    """[start, end, shape] in seconds from the phoneme sample counts; equal neighbours merged."""
    shapes, at = [], 0
    for a in alignments:
        end = at + a.num_samples
        symbol = a.phoneme.replace("ː", "").replace("ˈ", "").replace("ˌ", "")
        shape = SHAPE_OF.get(symbol[:1], "rest")
        if shapes and shapes[-1][2] == shape:
            shapes[-1][1] = end / rate
        else:
            shapes.append([at / rate, end / rate, shape])
        at = end
    return shapes, at / rate


def main():
    out = HERE.parent / "assets" / "audio" / "story"
    out.mkdir(parents=True, exist_ok=True)
    loaded = {}
    for who, name, text in LINES:
        if (out / f"{name}.ogg").exists():
            continue
        voice_name = VOICES[who]
        if voice_name not in loaded:
            loaded[voice_name] = PiperVoice.load(str(HERE / "voices" / f"{voice_name}.onnx"), str(HERE / "voices" / f"{voice_name}.onnx.json"), include_alignments=True)
        voice = loaded[voice_name]
        wav = out / f"{name}.wav"
        with wave.open(str(wav), "wb") as w:
            alignments = voice.synthesize_wav(text, w, syn_config=EXPRESSION.get(name), include_alignments=True)
        shapes, seconds = timeline(alignments, voice.config.sample_rate)
        (out / f"{name}.visemes.json").write_text(json.dumps({"seconds": round(seconds, 3), "shapes": [[round(a, 3), round(b, 3), c] for a, b, c in shapes]}), encoding="utf-8")
        if who == "Radio":
            # the radio: a narrow band, compressed, with a little hiss, so it sounds like a set
            filters = ("[0:a]highpass=f=380,lowpass=f=3000,acompressor=threshold=-20dB:ratio=6:attack=5:release=60,volume=1.6,aresample=22050[v];"
                       "anoisesrc=color=pink:amplitude=0.035:d=12[n];[v][n]amix=inputs=2:duration=first:weights=1 1,aformat=channel_layouts=mono")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-filter_complex", filters,
                            "-ac", "1", "-b:a", "40k", str(out / f"{name}.ogg")], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-b:a", "48k", str(out / f"{name}.ogg")], check=True)
        wav.unlink()
        print("wrote", name)


if __name__ == "__main__":
    main()
