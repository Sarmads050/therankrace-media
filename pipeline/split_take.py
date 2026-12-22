"""split one long Kore take (clips separated by <long pause>) into the clips of a take json; checks each with whisper.
python split_take.py take.wav ../work/takes/X.json OUTDIR"""
import difflib, json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FFMPEG, to_wav  # noqa

wavp, jp, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
items = json.load(open(jp, encoding="utf-8"))
n = len(items)
tmp = os.path.join(outdir, "_full.wav")
os.makedirs(outdir, exist_ok=True)
to_wav(wavp, tmp, 0)
with wave.open(tmp) as w:
    sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
hop = sr // 100
rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
quiet = rms < max(0.006, 0.04 * np.percentile(rms, 95))
sil, i = [], 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if i > 0 and j < len(quiet) and j - i >= 25: sil.append((i, j))
        i = j
    else: i += 1
first = int(np.argmax(~quiet)); last = len(quiet) - int(np.argmax(~quiet[::-1]))
chars = np.array([len(t) for _, t in items], float)
speech = (last - first) / 100 - sum((b - a) / 100 for a, b in sil) * 0.0
# DP: choose n-1 cuts among silences; segment k expected length ~ chars[k]
m = len(sil)
exp = chars / chars.sum() * ((last - first) / 100 - (n - 1) * 1.0)
INF = 1e18
dp = [[INF] * m for _ in range(n)]; par = [[-1] * m for _ in range(n)]
def seglen(a_end, b_start): return (b_start - a_end) / 100
# dp[k][j]: first k+1 segments ended with cut j (segment k ends at start of sil j)
for j in range(m):
    L = (sil[j][0] - first) / 100
    dp[0][j] = ((L - exp[0]) / exp[0]) ** 2 * 4 - (sil[j][1] - sil[j][0]) / 100
for k in range(1, n - 1):
    for j in range(m):
        for p in range(j):
            if dp[k - 1][p] >= INF: continue
            L = (sil[j][0] - sil[p][1]) / 100
            c = dp[k - 1][p] + ((L - exp[k]) / exp[k]) ** 2 * 4 - (sil[j][1] - sil[j][0]) / 100
            if c < dp[k][j]: dp[k][j] = c; par[k][j] = p
best, bj = INF, -1
for j in range(m):
    if dp[n - 2][j] >= INF: continue
    L = (last - sil[j][1]) / 100
    c = dp[n - 2][j] + ((L - exp[n - 1]) / exp[n - 1]) ** 2 * 4
    if c < best: best, bj = c, j
cuts = []
j = bj
for k in range(n - 2, -1, -1):
    cuts.append(j); j = par[k][j]
cuts = cuts[::-1]
edges = [first] + [v for j in cuts for v in sil[j]] + [last]
import whisper
model = whisper.load_model("base")
y = whisper.load_audio(tmp)
bad = 0
for k, (key, text) in enumerate(items):
    a, b = max(0, edges[2 * k] - 20), edges[2 * k + 1] + 20
    seg = x[a * hop:b * hop]
    sp = os.path.join(outdir, key + ".wav")
    with wave.open(sp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(seg, -1, 1) * 32000).astype("<i2").tobytes())
    mp3 = os.path.join(outdir, key + ".mp3")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", sp, "-ac", "1", "-b:a", "80k", mp3], check=True)
    os.remove(sp)
    r = model.transcribe(y[int(a * hop / sr * 16000):int(b * hop / sr * 16000)], language="ur", fp16=False, condition_on_previous_text=False)
    sim = difflib.SequenceMatcher(None, r["text"].replace(" ", ""), text.replace(" ", "")).ratio()
    flag = "  <-- CHECK" if sim < 0.4 else ""
    bad += bool(flag)
    print(f"{key:28s} {(b - a) / 100:5.1f}s sim {sim:.2f}{flag}", flush=True)
os.remove(tmp)
print("segments", n, "flagged", bad)
