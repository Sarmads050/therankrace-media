"""'Pakistan vs X' daily quiz Reel: pick an opponent, fetch World Bank numbers, build 10 rounds, voice, render.
Used by daily.py when REEL_FORMAT=versus (the default)."""
import json
import os
import random
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flags as FL  # noqa
import versus_voice as VV  # noqa

UA = {"User-Agent": "dataviz-video-script/1.0"}
# iso3, iso2 (flag emoji), English name (on screen), Urdu name (voice), hashtag
OPP = [  # only opponents with a recorded voice library (assets/versus_voice); add more by recording their clips with versus_lib_build
    ("BGD", "BD", "BANGLADESH", "بنگلہ دیش", "bangladesh"),
    ("IND", "IN", "INDIA", "بھارت", "india"),
    ("IRN", "IR", "IRAN", "ایران", "iran"),
    ("AFG", "AF", "AFGHANISTAN", "افغانستان", "afghanistan"),
    ("LKA", "LK", "SRI LANKA", "سری لنکا", "srilanka"),
    ("TUR", "TR", "TURKEY", "ترکی", "turkey"),
    ("EGY", "EG", "EGYPT", "مصر", "egypt"),
    ("IDN", "ID", "INDONESIA", "انڈونیشیا", "indonesia"),
    ("MYS", "MY", "MALAYSIA", "ملائیشیا", "malaysia"),
    ("SAU", "SA", "SAUDI ARABIA", "سعودی عرب", "saudiarabia"),
    ("CHN", "CN", "CHINA", "چین", "china"),
    ("USA", "US", "USA", "امریکہ", "usa"),
]
BY = {o[0]: o for o in OPP}
# (indicator, roman line 1, roman line 2, small note, formatter, lower wins, Urdu question)
BANK = [
    ("IT.NET.USER.ZS", "Internet zyada log", "kahan chalate hain?", "Internet use karne wale log", "pct", False, "انٹرنیٹ، زیادہ لوگ کہاں چلاتے ہیں؟"),
    ("NY.GDP.PCAP.CD", "Aam aadmi ki aamdani", "kahan zyada hai?", "GDP per person, US dollars", "usd", False, "عام آدمی کی آمدنی، کہاں زیادہ ہے؟"),
    ("EG.ELC.ACCS.ZS", "Bijli zyada logon", "tak kahan hai?", "Jin logon ke paas bijli hai", "pct", False, "بجلی، زیادہ لوگوں تک کہاں پہنچی ہے؟"),
    ("BX.TRF.PWKR.CD.DT", "Bahar se zyada paisa", "kis mulk ko aata hai?", "Overseas logon ka bheja paisa", "usd", False, "بیرونِ ملک سے، زیادہ پیسہ کسے آتا ہے؟"),
    ("SE.ADT.LITR.ZS", "Parhe likhe log", "kahan zyada hain?", "15 saal se bare, jo parh likh sakte hain", "pct", False, "ذرا سوچیں، پڑھے لکھے لوگ کہاں زیادہ ہیں؟"),
    ("NE.EXP.GNFS.CD", "Duniya ko zyada", "saman kaun bechta hai?", "Saal bhar ki exports", "usd", False, "دنیا کو زیادہ سامان، کون بیچتا ہے؟"),
    ("SH.DYN.MORT", "Bachon ki maut", "kahan KAM hai?", "5 saal se pehle, har 1000 bachon mein se", "mort", True, "بہت اہم سوال۔ بچوں کی اموات کہاں کم ہیں؟"),
    ("FI.RES.TOTL.CD", "Khazane mein zyada", "dollar kis ke paas?", "Foreign reserves (sona shamil)", "usd", False, "خزانے میں زیادہ ڈالر، کس کے پاس ہیں؟"),
    ("SP.DYN.LE00.IN", "Log zyada umar", "kahan jeete hain?", "Average umar, saal", "years", False, "لوگ زیادہ لمبی عمر، کہاں جیتے ہیں؟"),
    ("SP.POP.TOTL", "Aabadi zyada", "kahan hai?", "Kul aabadi (log)", "num", False, "آبادی، کہاں زیادہ ہے؟"),
    ("AG.LND.TOTL.K2", "Raqba kis ka", "zyada bara hai?", "Kul raqba, square km", "km2", False, "رقبہ، کس کا زیادہ بڑا ہے؟"),
    ("IT.CEL.SETS.P2", "Mobile phone zyada", "kahan hain?", "Har 100 logon mein mobile connections", "per100", False, "موبائل فون، ہر سو آدمیوں میں کہاں زیادہ ہیں؟"),
    ("SL.UEM.TOTL.ZS", "Berozgari kahan", "KAM hai?", "Kaam na milne wale log, % workforce", "pct", True, "بے روزگاری، کہاں کم ہے؟"),
    ("SP.URB.TOTL.IN.ZS", "Shehron mein zyada", "log kahan rehte hain?", "Shehri aabadi, % of total", "pct", False, "شہروں میں زیادہ لوگ، کہاں رہتے ہیں؟"),
]
LAST = ("NY.GDP.MKTP.CD", "Aakhri sawal:", "kis ki economy bari?", "Total GDP, US dollars", "usd", False, "کس کی معیشت بڑی ہے؟")
MIN_YEAR = 2018


def log(*a):
    print("[versus]", *a, flush=True)


def get(u):
    last = None
    for i in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
        except Exception as e:  # noqa
            last = e
            time.sleep(4 + 4 * i)
    raise last


def _one(iso, ind):
    try:
        d = get(f"https://api.worldbank.org/v2/country/PAK;{iso}/indicator/{ind}?format=json&per_page=200&date=2012:2026")
    except Exception as e:  # noqa
        log("fetch failed", ind, repr(e)[:80])
        return ind, None
    if not d or len(d) < 2 or not d[1]:
        return ind, None
    r = {}
    for x in d[1]:
        if x["value"] is not None:
            r.setdefault(x["countryiso3code"], {})[int(x["date"])] = x["value"]
    com = sorted(set(r.get("PAK", {})) & set(r.get(iso, {})))
    if com and com[-1] >= MIN_YEAR:
        y = com[-1]
        return ind, {"year": y, "PAK": r["PAK"][y], iso: r[iso][y]}
    return ind, None


def fetch_pair(iso, inds):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda i: _one(iso, i), inds))
    return {ind: v for ind, v in res if v}


def order_opponents(recent_tags):
    """oldest-used first; recent_tags = release tags newest first ('versus-bgd-race-2026-12-23')"""
    last = {}
    for pos, t in enumerate(recent_tags):  # lower pos = more recent
        if t.startswith("versus-") and "-race-" in t:
            iso = t.split("-race-")[0][len("versus-"):].upper()
            last.setdefault(iso, pos)
    unused = [o[0] for o in OPP if o[0] not in last]
    used = sorted((i for i in last if i in BY), key=lambda i: -last[i])  # least recently used first
    return unused + used


def make(iso, date, work):
    """-> (slug, out_mp4, duration, caption, title). Raises if this opponent cannot make a good video."""
    _, iso2, name, name_ur, tag = BY[iso]
    os.makedirs(work, exist_ok=True)
    data = fetch_pair(iso, [b[0] for b in BANK] + [LAST[0]])
    if LAST[0] not in data:
        raise RuntimeError("no GDP data")
    pool = [b for b in BANK if b[0] in data]
    if len(pool) < 9:
        raise RuntimeError(f"only {len(pool)} usable indicators for {iso}")
    rnd = random.Random(f"{date}-{iso}")
    rnd.shuffle(pool)
    chosen = pool[:9] + [LAST]
    rounds = [dict(ind=b[0], q1=b[1], q2=b[2], note=b[3], fmt=b[4], low=b[5], q_ur=b[6]) for b in chosen]
    win = []
    for r in rounds:
        a, b = data[r["ind"]]["PAK"], data[r["ind"]][iso]
        win.append(0 if (a < b if r["low"] else a > b) else 1)
    cfg = dict(iso=iso, name=name, name_ur=name_ur, rounds=rounds, win=win, data={r["ind"]: data[r["ind"]] for r in rounds})
    json.dump(cfg, open(os.path.join(work, "cfg.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for code in ("PAK", iso):  # flags
        if not os.path.exists(os.path.join(FL.DIR, code + ".png")):
            log("flag", code, FL.fetch(code, name.title()))
        if not os.path.exists(os.path.join(FL.DIR, code + ".png")):
            raise RuntimeError("flag missing for " + code)
    VV.build(work, cfg)
    out = os.path.join("videos", f"versus-{iso.lower()}_{date}.mp4")
    os.makedirs("videos", exist_ok=True)
    env = dict(os.environ, VERSUS_DIR=os.path.abspath(work))
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "versus_render.py"), out], env=env, check=True)
    ps, os_ = win.count(0), win.count(1)
    flag_b = "".join(chr(0x1F1E6 + ord(c) - 65) for c in iso2)
    cap = (f"Pakistan vs {name.title()}: 10 sawal, kaun aage? 🇵🇰🆚{flag_b}\n\n"
           f"Pehle apna andaza comment karein: kaun jeetega? Phir poori video dekhein. Natija hairan kar sakta hai!\n\n"
           f"Aap ko kya lagta hai, agla muqabla Pakistan ka kis se ho? Comment mein batayein 👇\n\n"
           f"🔖 Save karein aur dost ko bhejein.\nFollow @therankrace: roz ek naya muqabla.\n\n"
           f"Data: World Bank\n\n#pakistan #{tag} #pakistanvs{tag} #quiz #comparison #worldbank #urdu")
    return f"versus-{iso.lower()}", out, cfg, cap, f"Pakistan vs {name.title()}: Kaun Aage Hai?", (ps, os_)
