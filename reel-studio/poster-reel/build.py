import subprocess, json, glob, re, wave
import numpy as np

TEMPO = 1.06; GAP = 0.35; LEAD = 0.3; TAIL = 3.0; SR = 44100

CAP = [
 ["Kelajakdagi oilangiz bilan","kambagʻal boʻlishni xohlaysizmi","yoki boy?","Mana nima uchun bu muhim."],
 ["Aytaylik, toʻyga","50 million soʻm sarfladingiz.","Hammasi — bir kunda.","Lekin bundan yaxshiroq yoʻl bor edi."],
 ["10 millionga","eng yaqin doʻstlaringiz va","eng qadrli insonlaringiz uchun","dasturxon yozing.","Eng mazali taomlar.","Eng chiroyli xotiralar."],
 ["Qolgan 40 million esa —","investitsiya.","Oʻz biznesingiz,","oʻquv markazi","yoki startap.","Va siz shu yoʻlda davom etasiz."],
 ["Endi tasavvur qiling:","oʻn yildan keyingi ikki versiyangiz.","Biri — bir kunlik toʻyga 50 million sarflagan,","qoʻlida hech narsa qolmagan.","Ikkinchisi — oʻsha pulni investitsiya qilgan","va bugun oʻz biznes tarmogʻini boshqaradi."],
 ["Qaysi birini tanlaysiz?","Bu — sizning yoʻlingiz.","Obuna boʻling."],
]
# poster cuts: (scene, first phrase index)
POSTERS = [(0,0),(1,0),(1,3),(2,0),(3,0),(3,2),(4,0),(5,0),(5,1),(5,2)]

files = sorted(glob.glob("audio/s[0-9].mp3"))
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
def silences(f):
    out = subprocess.run(["ffmpeg","-v","info","-i",f,"-af","silencedetect=noise=-35dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return list(zip(st, en))

raw = [dur(f) for f in files]
durs = [d / TEMPO for d in raw]
starts = []; t = LEAD
for d in durs: starts.append(t); t += d + GAP
total = starts[-1] + durs[-1] + TAIL

# ---- caption timing: char-proportional, snapped to nearest real pause ----
cap = []
for i, f in enumerate(files):
    sil = silences(f); D = raw[i]
    s0 = 0.0
    e0 = sil[-1][0] if sil and sil[-1][1] >= D - 0.05 else D
    mids = [ (a + b) / 2 for a, b in sil if b < D - 0.05 ]
    ph = CAP[i]; lens = [len(p) + 4 for p in ph]; tot = sum(lens)
    bounds = [s0]; acc = 0
    for L in lens[:-1]:
        acc += L; est = s0 + (e0 - s0) * acc / tot
        near = min(mids, key=lambda m: abs(m - est)) if mids else est
        b = near if abs(near - est) < 0.7 and near > bounds[-1] + 0.25 else est
        bounds.append(b)
    bounds.append(e0)
    sc = []
    for k, p in enumerate(ph):
        t0 = starts[i] + bounds[k] / TEMPO
        t1 = starts[i] + bounds[k + 1] / TEMPO + 0.15
        sc.append({"s": p, "t0": round(t0, 3), "t1": round(t1, 3)})
    cap.append(sc)
for i in range(len(cap) - 1):            # bridge gaps: hold phrase until next scene starts
    cap[i][-1]["t1"] = round(starts[i + 1] - 0.3, 3)
cap[-1][-1]["t1"] = round(total, 3)

# ---- voice track ----
inp = []; flt = []
for i, f in enumerate(files):
    inp += ["-i", f]; ms = int(starts[i] * 1000)
    flt.append(f"[{i}:a]atempo={TEMPO},adelay={ms}|{ms}[a{i}]")
n = len(files)
mix = "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total:.3f}[out]"
subprocess.check_call(["ffmpeg","-y","-v","error",*inp,"-filter_complex",";".join(flt)+";"+mix,"-map","[out]","-t",f"{total:.3f}","-ar",str(SR),"-ac","1","audio/voice.wav"])

# ---- sound design (synthesized, royalty-free) ----
N = int(total * SR) + SR; sfx = np.zeros(N)
rng = np.random.default_rng(7)
def add(sig, at):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); sfx[i:j] += sig[: j - i]
def whoosh(L=0.55, amp=0.22):
    n = int(L * SR); x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
    for k in range(n):
        c = 0.02 + 0.35 * np.sin(np.pi * k / n) ** 2; a += c * (x[k] - a); y[k] = a
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return amp * y / (np.abs(y).max() + 1e-9) * env
def pop(f0=880, f1=420, L=0.11, amp=0.18):
    tt = np.linspace(0, L, int(L * SR), False); f = f0 * (f1 / f0) ** (tt / L)
    ph = 2 * np.pi * np.cumsum(f) / SR; return amp * np.sin(ph) * np.exp(-tt * 38)
def tick(amp=0.08):
    tt = np.linspace(0, .025, int(.025 * SR), False); return amp * np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 260)
def drop(L=0.55, amp=0.16):
    tt = np.linspace(0, L, int(L * SR), False); f = 620 * (110 / 620) ** (tt / L)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4) * (1 - np.exp(-tt * 60))

def hit(L=0.9, amp=0.30):
    tt = np.linspace(0, L, int(L * SR), False); f = 95 * (40 / 95) ** (tt / L)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * (1 - np.exp(-tt * 300))
cuts = []
for (si, pi) in POSTERS:
    c = 0.0 if (si, pi) == (0, 0) else cap[si][pi]["t0"] - 0.12
    cuts.append(round(c, 3))
for k, c in enumerate(cuts):
    if k > 0: add(whoosh(0.42, 0.10), c - 0.40)
    add(hit(amp=0.30 if k in (0, 3, 10) else 0.16), c)
sfx = np.clip(sfx, -1, 1)
with wave.open("audio/sfx.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx * 32767).astype(np.int16).tobytes())

subprocess.check_call(["ffmpeg","-y","-v","error","-i","audio/voice.wav","-i","audio/sfx.wav","-filter_complex",
    "[0:a][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.95[o]","-map","[o]","-t",f"{total:.3f}","-ar",str(SR),"-ac","2","audio/mix.wav"])

tl = {"total": round(total, 3), "scenes": [{"start": round(s, 3), "dur": round(d, 3)} for s, d in zip(starts, durs)], "cap": cap, "posters": [{"s": a, "p": b, "t": c} for (a, b), c in zip(POSTERS, cuts)], "contact": ""}
open("timeline.js", "w", encoding="utf8").write("window.TL=" + json.dumps(tl, ensure_ascii=False) + ";")
print("total", round(total, 2), "scenes", [round(s, 2) for s in starts])
