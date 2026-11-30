"""Edit the instrumental to the story and snap poster cuts to its beats.
seg1 (full energy) -> hook; seg2 (quiet breakdown -> drop at 88.10s) so the
beat returns exactly on the turning point poster ("Endi boshqacha")."""
import json, subprocess, wave
import numpy as np

MUS = "../music/silo.wav"
BEATS = json.load(open("../music/beats.json"))["beats"]
SR = 44100
src = open("timeline.js", encoding="utf8").read()
TL = json.loads(src[src.index("=") + 1: src.rstrip().rindex(";")])
P = TL["posters"]; total = TL["total"]

START = 3.09                              # music plays continuously from this beat
vbeats = sorted(b - START for b in BEATS if START <= b <= START + total)
for k in range(1, len(P)):
    c = P[k]["t"]; cand = [b for b in vbeats if b <= c + 0.08]
    if cand: P[k]["t"] = round(cand[-1], 3)
TL["posters"] = P; TL["beats"] = [round(b, 3) for b in vbeats]; TL["mstart"] = START
open("timeline.js", "w", encoding="utf8").write("window.TL=" + json.dumps(TL, ensure_ascii=False) + ";")
fc = (f"[0:a]atrim={START:.3f}:{START + total + 0.1:.3f},asetpts=PTS-STARTPTS,atrim=0:{total:.3f},"
      f"afade=t=in:d=0.08,afade=t=out:st={total - 2.8:.3f}:d=2.8,volume=0.36[m]")
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", MUS, "-filter_complex", fc, "-map", "[m]", "-ar", str(SR), "-ac", "2", "audio/music.wav"])

# soft whooshes into each cut
N = int(total * SR) + SR; sfx = np.zeros(N); rng = np.random.default_rng(3)
def whoosh(L=0.38, amp=0.07):
    n = int(L * SR); x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
    for k in range(n):
        c = 0.02 + 0.3 * np.sin(np.pi * k / n) ** 2; a += c * (x[k] - a); y[k] = a
    return amp * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
for p in P[1:]:
    w = whoosh(); i = int((p["t"] - 0.34) * SR); sfx[i:i + len(w)] += w[: N - i]
with wave.open("audio/sfx.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())

subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", "audio/voice.wav", "-i", "audio/music.wav", "-i", "audio/sfx.wav", "-filter_complex",
    "[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc];"
    "[1:a][sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350:makeup=1[md];"
    "[2:a]aformat=channel_layouts=stereo[s];"
    "[v][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[o]",
    "-map", "[o]", "-t", f"{total:.3f}", "-ar", str(SR), "-ac", "2", "audio/mix.wav"])
print("music start", START)
print("cuts", [p["t"] for p in P])
