"""One-off: record every voice clip the daily Pakistan-vs-X Reel needs, with the free Edge voice ur-PK-AsadNeural, into assets/versus_voice/<key>.mp3.
Resumable (skips clips that exist).   python versus_lib_build.py [--list]"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import versus_daily as VD  # noqa
import versus_voice as VV  # noqa
from common import FFMPEG  # noqa

texts = {}
for iso, _, _, name_ur, _ in VD.OPP:
    texts[f"intro_{iso}"] = VV.t_intro(name_ur)
for iso, nm in [("PAK", VV.P_UR)] + [(o[0], o[3]) for o in VD.OPP]:
    for f in range(2):
        texts[f"ans_{iso}_{f}"] = VV.t_ans(nm, f)
    texts[f"head_{iso}"] = VV.t_head(nm)
for b in VD.BANK + [VD.LAST]:
    texts[f"q_{b[0]}"] = VV.t_q(b[0], b[6])
for k, t in VV.TAILS.items():
    texts[f"tail_{k}"] = t
if "--list" in sys.argv:
    print(len(texts))
    sys.exit()
os.makedirs(VV.LIBDIR, exist_ok=True)
work = os.path.join(HERE, "..", "work", "libbuild")
os.makedirs(work, exist_ok=True)
todo = [(k, t) for k, t in texts.items() if not os.path.exists(os.path.join(VV.LIBDIR, k + ".mp3"))]
print(len(todo), "clips to record of", len(texts), flush=True)
import shutil
for n, (k, t) in enumerate(todo):
    try:
        VV.edge_clip(work, k, t)  # leaves work/<k>.mp3
    except Exception as e:  # noqa
        print("FAILED", k, repr(e)[:120], flush=True)
        continue
    shutil.copyfile(os.path.join(work, k + ".mp3"), os.path.join(VV.LIBDIR, k + ".mp3"))
    print(n + 1, "/", len(todo), k, flush=True)
