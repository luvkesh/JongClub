"""Records what Mei says on the website (website/src/tour.json) into website/tour/mei-<part>.mp3.

  pip install kokoro-onnx soundfile      and into WORK, from github.com/thewh1teagle/kokoro-onnx (release model-files-v1.0):
                                         kokoro-v1.0.onnx, voices-v1.0.bin
  python3 website/tools/voice.py WORK [PART ...]

Her voice is the same as in the game (scripts/record-narration.py): two of Kokoro's voices, half and half.
Then python3 website/src/build.py. The line is also her caption, so it needs its translations (src/i18n).
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(SITE, "..", "scripts"))
from pronounce import has_special, phonemes  # noqa: E402

SAY = [(r"Mah ?Jongg?", "Mahjong"), (r"JongClub", "Jong Club"), (r"\briichi\b", "ree chee"), (r"\bRiichi\b", "Ree chee"), (r"’", "'")]
WORK, only = sys.argv[1], sys.argv[2:]
lines = json.load(open(os.path.join(SITE, "src", "tour.json"), encoding="utf-8"))
k = Kokoro(os.path.join(WORK, "kokoro-v1.0.onnx"), os.path.join(WORK, "voices-v1.0.bin"))
style = k.get_voice_style("af_heart") * 0.5 + k.get_voice_style("zf_xiaoxiao") * 0.5


def speakable(t):
    for a, b in SAY: t = re.sub(a, b, t)
    return t


os.makedirs(os.path.join(SITE, "tour"), exist_ok=True)
for part, text in lines.items():
    if only and part not in only: continue
    sr = 24000; track = [np.zeros(int(sr * 0.08), dtype=np.float32)]
    sentences = [s.strip() for s in re.findall(r"[^.!?…]+[.!?…]+", text)]
    for i, s in enumerate(sentences):
        lively = s.endswith(("!", "?"))
        if has_special(s): audio, sr = k.create(phonemes(s, lambda x: k.tokenizer.phonemize(speakable(x), "en-us")), voice=style, speed=1.0 if lively else 0.95, is_phonemes=True)
        else: audio, sr = k.create(speakable(s), voice=style, speed=1.0 if lively else 0.95, lang="en-us")
        track += [audio.astype(np.float32), np.zeros(int(sr * (0.32 if i < len(sentences) - 1 else 0.1)), dtype=np.float32)]
    wav = os.path.join(WORK, f"{part}.wav"); sf.write(wav, np.concatenate(track), sr)
    out = os.path.join(SITE, "tour", f"mei-{part}.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-18:TP=-2", "-ac", "1", "-ar", "24000", "-b:a", "64k", out], check=True)
    print(part, f"{sum(map(len, track)) / sr:.1f} s", os.path.getsize(out) // 1024, "KB", text, flush=True)
