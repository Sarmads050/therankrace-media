"""Urdu voice-over + suspense music for the 'Pakistan vs X' Reel -> VERSUS_DIR/mix.wav and timing.json.
Voice: Gemini TTS (voice Kore) when GEMINI_API_KEY is set, else the free Edge voice ur-PK-AsadNeural. One line = one audio clip."""
import asyncio
import base64
import json
import os
import sys
import time
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import to_wav  # noqa
from music_suspense import SR, make_music  # noqa

EDGE_VOICE, EDGE_RATE, EDGE_PITCH = "ur-PK-AsadNeural", "+10%", "-3Hz"
GEMINI_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
GEMINI_STYLE = "Say this in a suspenseful, dramatic Pakistani Urdu quiz host voice: "
NUM = ["صفر", "ایک", "دو", "تین", "چار", "پانچ", "چھ", "سات", "آٹھ", "نو", "دس"]


def log(*a):
    print("[voice]", *a, flush=True)


P_UR = "پاکستان"
TAILS = {"win": "مبارک ہو پاکستان! اگلا مقابلہ کس سے ہو؟ کمنٹ کریں۔",
         "lose": "پاکستان کو پہلے کیا بہتر کرنا چاہیے؟ کمنٹ کریں۔",
         "tie": "مقابلہ برابر رہا! اگلا مقابلہ کس سے ہو؟ کمنٹ کریں۔"}
LAST_IND = "NY.GDP.MKTP.CD"
LIBDIR = os.path.join(os.path.dirname(HERE), "assets", "versus_voice")


def t_intro(name_ur):
    return f"{P_UR} یا {name_ur}، کون آگے ہے؟ دس سوال، اور ایک حیران کر دینے والا نتیجہ۔"


def t_q(ind, q_ur):
    return "اور اب آخری سوال۔ " + q_ur if ind == LAST_IND else q_ur


def t_ans(name_ur, form):
    return [f"جواب ہے، {name_ur}!", f"{name_ur}!", f"اس بار بھی {name_ur}!", f"{name_ur} آگے ہے۔"][form]


def t_head(name_ur):
    return f"{name_ur} جیت گیا!" if name_ur != P_UR else "پاکستان جیت گیا!"


def ans_form(i, same_as_prev):  # two recorded forms: "جواب ہے، X!" and "X!"
    return i % 2


def lines_for(cfg):
    """[(key, urdu text)] for intro, then (question, answer) x10, then the outro head (not for a tie) and tail"""
    iso, nm, win = cfg["iso"], cfg["name_ur"], cfg["win"]
    items = [(f"intro_{iso}", t_intro(nm))]
    prev = None
    for i, r in enumerate(cfg["rounds"]):
        who_iso, who = ("PAK", P_UR) if win[i] == 0 else (iso, nm)
        form = ans_form(i, prev == win[i])
        prev = win[i]
        items.append((f"q_{r['ind']}", t_q(r["ind"], r["q_ur"])))
        items.append((f"ans_{who_iso}_{form}", t_ans(who, form)))
    ps, os_ = win.count(0), win.count(1)
    if ps != os_:
        items.append((f"head_{'PAK' if ps > os_ else iso}", t_head(P_UR if ps > os_ else nm)))
    items.append((f"tail_{'win' if ps > os_ else 'lose' if ps < os_ else 'tie'}", TAILS["win" if ps > os_ else "lose" if ps < os_ else "tie"]))
    return items


def _trim(x):
    loud = np.where(np.abs(x) > 0.012)[0]  # cut the silence the voice service adds at both ends
    if len(loud) == 0:
        raise RuntimeError("silent clip")
    return x[max(0, loud[0] - 800): loud[-1] + 2500]


def _read(wav):
    with wave.open(wav) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def edge_clip(work, name, text):
    import edge_tts
    mp3, wav = os.path.join(work, name + ".mp3"), os.path.join(work, name + ".wav")

    async def go():
        await asyncio.wait_for(edge_tts.Communicate(text, EDGE_VOICE, rate=EDGE_RATE, pitch=EDGE_PITCH).save(mp3), 40)

    for attempt in range(10):  # the free voice service sometimes returns nothing or hangs: retry
        try:
            if os.path.exists(mp3):
                os.remove(mp3)
            asyncio.run(go())
            if os.path.getsize(mp3) > 2000:
                break
        except Exception as e:  # noqa
            log("edge retry", name, attempt, type(e).__name__)
        time.sleep(2 + 2 * attempt)
    else:
        raise RuntimeError("edge voice failed for " + name)
    to_wav(mp3, wav, 0)
    return _trim(_read(wav))


def gemini_clip(work, name, text):
    key = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": GEMINI_STYLE + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}}}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    last = None
    time.sleep(float(os.environ.get("GEMINI_GAP_S", "7")))  # free tier: about 10 requests a minute, so one clip every few seconds
    for attempt in range(8):
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
            pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            raw = os.path.join(work, name + "_g.wav")
            with wave.open(raw, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(24000)
                w.writeframes(pcm)
            wav = os.path.join(work, name + ".wav")
            to_wav(raw, wav, 0)
            return _trim(_read(wav))
        except Exception as e:  # noqa
            last = e
            log("gemini retry", name, attempt, repr(e)[:120])
            time.sleep(40 if "429" in repr(e) else 8 + 8 * attempt)
    raise RuntimeError(f"gemini voice failed: {last!r}")


def lib_clip(work, key, text):
    """pre-recorded clip (Kore voice) from assets/versus_voice; if it is missing, the live voice makes it"""
    mp3 = os.path.join(LIBDIR, key + ".mp3")
    if os.path.exists(mp3):
        wav = os.path.join(work, key + ".wav")
        to_wav(mp3, wav, 0)
        return _trim(_read(wav))
    log("clip missing in library, live voice:", key)
    if os.environ.get("VERSUS_GEMINI"):  # off by default: the free Gemini tier allows only 10 requests a day
        try:
            return gemini_clip(work, key, text)
        except Exception as e:  # noqa
            log("gemini failed:", repr(e)[:100])
    return edge_clip(work, key, text)


def clips(work, cfg):
    items = lines_for(cfg)
    got = [lib_clip(work, k, t) for k, t in items]
    intro, body, rest = got[0], got[1:21], got[21:]
    qa = [(body[2 * i], body[2 * i + 1]) for i in range(10)]
    gap = np.zeros(int(0.25 * SR))
    outro = np.concatenate([rest[0], gap, rest[1]]) if len(rest) == 2 else rest[0]
    return intro, qa, outro, "library"


def build(work, cfg):
    os.makedirs(work, exist_ok=True)
    intro, qa, outro, backend = clips(work, cfg)
    sec = lambda x: len(x) / SR  # noqa
    intro_d = sec(intro) + 0.7
    end_d = sec(outro) + 1.8
    spoken = sum(sec(q) + sec(a) for q, a in qa)
    # silent suspense gap after each question, as long as fits in ~110 s (never under 1.6 s, never over 3.4 s)
    think = min(3.4, max(1.6, (110 - intro_d - end_d - spoken - 10 * 0.9) / 10))
    rounds, t = [], intro_d
    for q, a in qa:
        reveal = 0.15 + sec(q) + think
        dur = reveal + max(sec(a) + 0.7, 2.6)
        rounds.append(dict(start=t, reveal=reveal, dur=dur, ask=0.15 + sec(q)))
        t += dur
    total = max(t + end_d, 92.0)
    log("intro", round(intro_d, 1), "think", round(think, 2), "end", round(end_d, 1), "TOTAL", round(total, 1), "backend", backend)
    if not 90 <= total <= 119.5:
        raise RuntimeError(f"video length {total:.1f}s is outside 90-119.5 s")
    json.dump(dict(intro=intro_d, rounds=rounds, total=total, backend=backend), open(os.path.join(work, "timing.json"), "w"))

    mw = os.path.join(work, "music_s.wav")
    make_music(total, [r["start"] + r["reveal"] for r in rounds], mw)
    with wave.open(mw) as w:
        music = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float).reshape(-1, 2) / 32768
    N = int(total * SR)
    music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))[:N]
    voice = np.zeros(N)

    def put(buf, at, sig):
        i = int(at * SR)
        j = min(len(buf), i + len(sig))
        buf[i:j] += sig[: j - i]

    put(voice, 0.25, intro)
    tt = np.arange(int(0.09 * SR)) / SR
    tick = (np.sin(2 * np.pi * 1500 * tt) + 0.5 * np.sin(2 * np.pi * 2300 * tt)) * np.exp(-tt * 55)
    ticks = np.zeros(N)
    for r, (q, a) in zip(rounds, qa):
        put(voice, r["start"] + 0.15, q)
        put(voice, r["start"] + r["reveal"] + 0.25, a)
        for n in range(3):
            put(ticks, r["start"] + r["ask"] + n * think / 3, tick * 0.22)
    put(voice, t + 0.3, outro)
    voice *= 0.92 / np.max(np.abs(voice))
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.02 * SR)), "same") > 0
    k = int(0.35 * SR)
    c = np.cumsum(np.insert(env.astype(float), 0, 0.0))
    smooth = np.pad((c[k:] - c[:-k]) / k, (k // 2, k), "edge")[:N]
    gain = 0.50 - 0.34 * np.clip(smooth * 1.4, 0, 1)
    mix = music * gain[:, None] + (voice + ticks)[:, None]
    mix = np.tanh(mix * 1.05) / 1.05
    with wave.open(os.path.join(work, "mix.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32000).astype("<i2").tobytes())
    return total
