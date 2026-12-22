"""'Pakistan vs X' 10-round quiz Reel renderer. Needs VERSUS_DIR (holds cfg.json, timing.json, mix.wav).
   python versus_render.py OUT.mp4 [--frames t1 t2 ...]"""
import json
import multiprocessing as mp
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
VDIR = os.environ["VERSUS_DIR"]
sys.path.insert(0, HERE)
import bar_race_smooth as R  # noqa
import mobile_stats_3d_en as T  # noqa
from common import FFMPEG  # noqa
from flags import flag  # noqa

VW, VH, FPS, CX = 1080, 1920, 60, 480
F, TXT, MUTED, GOLD, CARD = T.F, T.TXT, T.MUTED, T.GOLD, R.CARD
GREEN, RED = (60, 215, 125), (255, 105, 105)
CFG = json.load(open(os.path.join(VDIR, "cfg.json"), encoding="utf-8"))
A, B = "PAK", CFG["iso"]
AN, BN = "PAKISTAN", CFG["name"]
AC, BC = (36, 170, 96), (238, 70, 80)
DATA = CFG["data"]  # indicator -> {"year": y, "PAK": v, B: v}

pct = lambda v: f"{v:.1f}%"  # noqa
usd = lambda v: f"${v:,.0f}"  # noqa
FMT = {"pct": pct, "usd": usd, "mort": lambda v: f"{v:.1f}", "years": lambda v: f"{v:.1f} saal", "num": lambda v: f"{v:,.0f}",
       "km2": lambda v: f"{v:,.0f} km2", "per100": lambda v: f"{v:.0f}"}
# (indicator, question line 1, question line 2, small explanation, formatter, lower_wins)
ROUNDS = [(r["ind"], r["q1"], r["q2"], r["note"], FMT[r["fmt"]], r["low"]) for r in CFG["rounds"]]
WIN = []
for ind, *_, low in ROUNDS:
    a, b = DATA[ind][A], DATA[ind][B]
    WIN.append(0 if (a < b if low else a > b) else 1)

TM = json.load(open(os.path.join(VDIR, "timing.json")))  # written by voice.py: the picture follows the voice
INTRO, TOTAL, RS = TM["intro"], TM["total"], TM["rounds"]
END_AT = RS[-1]["start"] + RS[-1]["dur"]
assert 90 <= TOTAL <= 119.5
_FL = {}


def fl(iso, w):
    if (iso, w) not in _FL:
        im = flag(iso).convert("RGB")
        h = int(w * 2 / 3)
        im = im.resize((w, h), Image.LANCZOS)
        m = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=w * 4 // 12, fill=255)
        im.putalpha(m.resize((w, h), Image.LANCZOS))
        _FL[(iso, w)] = im
    return _FL[(iso, w)]


def fit(dr, text, name, size, width):
    while size > 20 and dr.textlength(text, font=F(name, size)) > width:
        size -= 2
    return size


def tx(dr, xy, text, name, size, color, width=800, stroke=0):
    T.TX(dr, xy, text, name, fit(dr, text, name, size, width), color, anchor="mm", stroke=stroke)


_CARDS = {}


def card(canvas, x, y, w, h, color, edge=None):
    k = (w, h, color, edge)
    if k not in _CARDS:  # drawing the soft shadow is slow: do it once per card style
        _CARDS[k] = R.soft_card(w, h, 34, color, edge=edge) if edge else R.soft_card(w, h, 34, color)
    R.paste_card(canvas, x, y, _CARDS[k])


def paste(canvas, im, x, y, a=1.0):
    R.paste_sub(canvas, im, x, y, a)


def scoreboard(canvas, score):
    card(canvas, 60, 300, 840, 190, (40, 34, 92), GOLD)
    paste(canvas, fl(A, 150), 90, 325)
    paste(canvas, fl(B, 150), 720, 325)
    dr = ImageDraw.Draw(canvas)
    tx(dr, (165, 455), AN, "labb", 30, TXT, 200)
    tx(dr, (795, 455), BN, "labb", 30, TXT, 200)
    tx(dr, (360, 395), str(score[0]), "num", 120, TXT, 160, 3)
    tx(dr, (CX, 390), "-", "num", 80, MUTED, 60)
    tx(dr, (600, 395), str(score[1]), "num", 120, TXT, 160, 3)


def dots(canvas, done, cur):
    dr = ImageDraw.Draw(canvas)
    for i in range(len(ROUNDS)):
        x = 111 + i * 82
        col = (AC if WIN[i] == 0 else BC) if i < done else (70, 80, 135)
        dr.ellipse([x - 22, 1546, x + 22, 1590], fill=col, outline=GOLD if i == cur else None, width=5)
        dr.text((x, 1569), str(i + 1), font=F("num", 24), fill=TXT, anchor="mm")


def team(canvas, y, iso, name, color, value, frac, state, t):
    """state: 0 hidden, 1 winner, 2 loser"""
    card(canvas, 60, y, 840, 250, (30, 36, 86), GREEN if state == 1 else None)
    paste(canvas, fl(iso, 130), 90, y + 34)
    dr = ImageDraw.Draw(canvas)
    tx(dr, (CX + 70, y + 62), name, "labb", 44, TXT, 480)
    tx(dr, (CX + 70, y + 145), value, "num", 76, GOLD if state == 0 else TXT, 560, 2)
    dr.rounded_rectangle([100, y + 205, 860, y + 225], radius=10, fill=(60, 68, 118))
    if frac > 0.01:
        dr.rounded_rectangle([100, y + 205, 100 + max(20, int(760 * frac)), y + 225], radius=10, fill=color)
    if state == 1:
        dr.rounded_rectangle([96, y + 138, 226, y + 190], radius=26, fill=GREEN)
        dr.text((161, y + 164), "+1", font=F("num", 40), fill=(8, 40, 24), anchor="mm")


def render_frame(k):
    t = k / FPS
    canvas = T.BGIMG.copy()
    R.particles(canvas, t)
    dr = ImageDraw.Draw(canvas)
    tx(dr, (CX, 205), f"{AN} vs {BN}", "title", 66, TXT, 830, 3)
    tx(dr, (CX, 262), "KAUN AAGE HAI?", "title", 46, GOLD, 800)
    if t < INTRO:
        a = R.ease(t / 0.6)
        paste(canvas, fl(A, 360), CX - 180, 380)
        paste(canvas, fl(B, 360), CX - 180, 880)
        dr = ImageDraw.Draw(canvas)
        T.TX(dr, (CX, 750), "VS", "num", int(110 + 30 * R.ease_back(min(1, t / 0.7))), GOLD, anchor="mm", stroke=4)
        tx(dr, (CX, 1220), "10 SAWAL. 1 WINNER.", "title", 64, T.mix(TXT, a), 800, 3)
        card(canvas, 100, 1320, 760, 170, (70, 52, 12), GOLD)
        dr = ImageDraw.Draw(canvas)
        tx(dr, (CX, 1375), "Aap ka andaza kya hai?", "labb", 44, TXT, 700)
        tx(dr, (CX, 1440), "Pehle comment karein, phir dekhein", "cap", 34, GOLD, 700)
    elif t < END_AT:
        i = max(j for j, r in enumerate(RS) if r["start"] <= t + 1e-6)
        u = t - RS[i]["start"]
        REVEAL, ASK = RS[i]["reveal"], RS[i]["ask"]
        ind, q1, q2, note, fmt, low = ROUNDS[i]
        d = DATA[ind]
        shown = u >= REVEAL
        done = i + (1 if shown else 0)
        score = [sum(1 for w in WIN[:done] if w == s) for s in (0, 1)]
        scoreboard(canvas, score)
        dr = ImageDraw.Draw(canvas)
        dr.rounded_rectangle([CX - 130, 522, CX + 130, 578], radius=28, fill=GOLD)
        dr.text((CX, 550), f"ROUND {i + 1} / 10", font=F("num", 32), fill=(50, 32, 0), anchor="mm")
        a = R.ease(u / 0.35)
        tx(dr, (CX, 640), q1, "title", 64, T.mix(TXT, a), 820, 3)
        tx(dr, (CX, 712), q2, "title", 64, T.mix(TXT, a), 820, 3)
        tx(dr, (CX, 776), f"{note} ({d['year']})", "cap", 28, MUTED, 820)
        g = R.ease(min(1.0, (u - REVEAL) / 1.1)) if shown else 0.0
        mx = max(d[A], d[B])
        for j, (iso, name, col, y) in enumerate(((A, AN, AC, 820), (B, BN, BC, 1095))):
            v = d[iso]
            state = 0 if not shown or g < 0.98 else (1 if WIN[i] == j else 2)
            val = fmt(v if g >= 0.98 else v * g) if shown else "? ? ?"
            team(canvas, y, iso, name, col, val, v / mx * g, state, t)
        dr = ImageDraw.Draw(canvas)
        if not shown:
            n = 3 - min(2, int(max(0.0, u - ASK) / max(0.1, (REVEAL - ASK) / 3)))
            card(canvas, 180, 1385, 600, 110, (40, 34, 92), GOLD)
            dr = ImageDraw.Draw(canvas)
            tx(dr, (CX, 1440), "Sochiye..." if u < ASK else f"Andaza lagayein...  {n}", "labb", 46, GOLD, 560)
        else:
            w = AN if WIN[i] == 0 else BN
            card(canvas, 120, 1385, 720, 110, (18, 70, 48) if WIN[i] == 0 else (92, 30, 44))
            dr = ImageDraw.Draw(canvas)
            tx(dr, (CX, 1440), f"{w} jeet gaya!", "labb", 48, TXT, 680)
        dots(canvas, done, i)
    else:
        u = t - END_AT
        score = [WIN.count(0), WIN.count(1)]
        scoreboard(canvas, score)
        dr = ImageDraw.Draw(canvas)
        w = AN if score[0] > score[1] else BN if score[1] > score[0] else None
        tx(dr, (CX, 610), "FINAL RESULT", "title", 56, GOLD, 800)
        tx(dr, (CX, 710), f"{w} JEET GAYA" if w else "MUQABLA BARABAR", "title", 80, TXT, 820, 4)
        if w:
            paste(canvas, fl(A if score[0] > score[1] else B, 360), CX - 180, 800)
        card(canvas, 80, 1100, 800, 200, (70, 52, 12), GOLD)
        dr = ImageDraw.Draw(canvas)
        if score[0] > score[1]:
            l1, l2 = "Mubarak ho Pakistan!", "Agla muqabla kis se ho?"
        elif score[0] < score[1]:
            l1, l2 = "Pakistan ko sab se pehle", "kya behtar karna chahiye?"
        else:
            l1, l2 = "Muqabla barabar raha!", "Agla muqabla kis se ho?"
        tx(dr, (CX, 1165), l1, "labb", 46, TXT, 740)
        tx(dr, (CX, 1235), l2, "labb", 46, TXT, 740)
        if u > 2.5:
            tx(dr, (CX, 1370), "Comment karein aur dost ko bhejein", "cap", 38, GOLD, 800)
            tx(dr, (CX, 1440), "Roz naya muqabla: follow @therankrace", "cap", 32, TXT, 800)
        dots(canvas, 10, -1)
    dr = ImageDraw.Draw(canvas)
    tx(dr, (CX, 1625), "Data: World Bank. Saal har sawal ke saath likha hai.", "small", 20, MUTED, 820)
    dr.rectangle([0, VH - 10, VW, VH], fill=CARD)
    dr.rectangle([0, VH - 10, int(VW * t / TOTAL), VH], fill=GOLD)
    return canvas.tobytes()


def render_z(i):  # compressed frame: small messages avoid the Windows multiprocessing pipe crash
    import zlib
    return zlib.compress(render_frame(i), 1)


def main():
    out = sys.argv[1]
    if "--frames" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1:]]
        sheet = Image.new("RGB", (len(ts) * 550 - 10, 960), (255, 255, 255))
        for i, s in enumerate(ts):
            sheet.paste(Image.frombytes("RGB", (VW, VH), render_frame(int(s * FPS))).resize((540, 960)), (i * 550, 0))
        sheet.save(out)
        return
    music = os.path.join(VDIR, "mix.wav")  # voice-over + suspense music
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
           "-i", music, "-af", "alimiter=limit=0.9", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(TOTAL * FPS))
    with mp.Pool(int(os.environ.get("RENDER_WORKERS", "3"))) as pool:
        for k, buf in enumerate(pool.imap(render_z, range(n), chunksize=4)):
            p.stdin.write(__import__('zlib').decompress(buf))
            if k % 600 == 0:
                print(k, "/", n, flush=True)
    p.stdin.close()
    assert p.wait() == 0
    print("done", out, round(TOTAL, 1), "s  score", WIN.count(0), "-", WIN.count(1))


if __name__ == "__main__":
    main()
