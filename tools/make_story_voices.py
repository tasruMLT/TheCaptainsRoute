"""Generates the spoken lines of the story as audio files (offline neural voices, Piper).

Setup (once):  pip install piper-tts
  Download the two British voices from https://huggingface.co/rhasspy/piper-voices into tools/voices/:
    en/en_GB/alan/medium/en_GB-alan-medium.onnx (+ .onnx.json)
    en/en_GB/northern_english_male/medium/en_GB-northern_english_male-medium.onnx (+ .onnx.json)
Run:   python tools/make_story_voices.py
Writes assets/audio/story/<file>.ogg (needs ffmpeg). The lines must match story.js.
"""
import subprocess
import wave
from pathlib import Path

from piper import PiperVoice

HERE = Path(__file__).resolve().parent
VOICES = {
    "Radio": "en_GB-alan-medium",
    "John": "en_GB-alan-medium",
    "Marco": "en_GB-northern_english_male-medium",
}
LINES = [
    ("Radio", "seawall-radio", "...fog clearing by morning, light winds from the south-west..."),
    ("Marco", "seawall-marco-1", "Those new handhelds fit in your pocket now. Talk back, even."),
    ("John", "seawall-john-1", "Ships don't talk, though. They just go."),
    ("Marco", "seawall-marco-2", "Go where?"),
    ("John", "seawall-john-2", "Anywhere past that light. Wherever the sea runs out."),
]


def main():
    out = HERE.parent / "assets" / "audio" / "story"
    out.mkdir(parents=True, exist_ok=True)
    loaded = {}
    for who, name, text in LINES:
        voice_name = VOICES[who]
        if voice_name not in loaded:
            loaded[voice_name] = PiperVoice.load(str(HERE / "voices" / f"{voice_name}.onnx"), str(HERE / "voices" / f"{voice_name}.onnx.json"))
        wav = out / f"{name}.wav"
        with wave.open(str(wav), "wb") as w:
            loaded[voice_name].synthesize_wav(text, w)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-b:a", "48k", str(out / f"{name}.ogg")], check=True)
        if who == "Radio":
            # the radio: a narrow band, compressed, with a little hiss, so it sounds like a set
            radio = out / f"{name}-radio.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-filter_complex",
                            "[0:a]highpass=f=380,lowpass=f=3000,acompressor=threshold=-20dB:ratio=6:attack=5:release=60,volume=1.6,aresample=22050[v];"
                            "anoisesrc=color=pink:amplitude=0.035:d=12[n];[v][n]amix=inputs=2:duration=first:weights=1 1,aformat=channel_layouts=mono",
                            "-ac", "1", "-b:a", "40k", str(out / f"{name}.ogg")], check=True)
            radio.unlink(missing_ok=True)
        else:
            wav_done = True
        print("wrote", name)


if __name__ == "__main__":
    main()
