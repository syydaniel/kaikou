"""Change the narration tempo and scale cached word timings."""
import argparse, json, shutil, subprocess
from pathlib import Path
from drama import clip_key

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--tempo", type=float, default=1.07)
a = ap.parse_args()
SRC, DST = Path(a.src), Path(a.dst)
for d in ("lines", "align", "cache"): (DST/d).mkdir(parents=True, exist_ok=True)
tag = f"at{a.tempo:.3f}"

n_new = 0
for meta in sorted((SRC/"lines").glob("L*.json")):
    d = json.loads(meta.read_text("utf-8"))
    wav = meta.with_suffix(".wav")
    k = clip_key(d, wav)
    c = DST/"cache"/f"{k}_{tag}.wav"
    if not c.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"atempo={a.tempo}", "-c:a", "pcm_s16le", str(c)], check=True)
        n_new += 1
    output = DST/"lines"/wav.name
    shutil.copy(c, output)
    d2 = {**d, "tempo": a.tempo}
    if "dur" in d2: d2["dur"] = round(d2["dur"]/a.tempo, 3)
    (DST/"lines"/meta.name).write_text(json.dumps(d2, ensure_ascii=False), "utf-8")
    al = SRC/"align"/f"{k}.json"
    if al.exists():
        segs = json.loads(al.read_text("utf-8"))
        (DST/"align"/f"{clip_key(d, output)}.json").write_text(json.dumps([{**s, "s": round(s["s"]/a.tempo, 3), "e": round(s["e"]/a.tempo, 3)} for s in segs],
                                                         ensure_ascii=False), "utf-8")
# 已经不在稿子里的旧句子（序号比现在多出来的）删掉，免得 timeline 误用
have = {m.name for m in (SRC/"lines").glob("L*.*")}
for m in (DST/"lines").glob("L*.*"):
    if m.name not in have: m.unlink()
print(f"Tempo {a.tempo}×. Processed {n_new} new clips.")
