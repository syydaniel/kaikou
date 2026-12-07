#!/usr/bin/env python3
"""Prepare a blind audition from generated WAV files or voice.py outputs."""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
from server import METHOD, level_target, loudness, peak_db, read_mono, soft_limit, trim  # noqa: E402

BAD = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def read_any(p):
    """soundfile 读得了就直接读（wav、flac、aiff）；读不了的（比如 m4a）先用 ffmpeg 转成 wav"""
    try:
        return read_mono(p)
    except Exception:
        if not shutil.which("ffmpeg"):
            sys.exit(f"Could not read {p}. Convert it to WAV or install FFmpeg.")
        with tempfile.TemporaryDirectory() as t:
            w = Path(t) / "a.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vn", "-c:a", "pcm_f32le", str(w)],
                           check=True, capture_output=True, timeout=120)
            return read_mono(w)


def load_source(src):
    """返回 (音频, 采样率, 来源说明)。voice.py 的输出文件夹：lines/ 里的句子按每句 .json 里的停顿接起来"""
    p = Path(src).expanduser()
    if p.is_dir():
        lines = sorted((p / "lines").glob("L*.wav"))
        if not lines:
            sys.exit(f"No lines/L*.wav files in {p}.")
        parts, sr = [], None
        for i, w in enumerate(lines):
            y, s = read_mono(w)
            if sr is None:
                sr = s
            elif s != sr:
                sys.exit(f"{w} has a different sample rate from the previous clips.")
            parts.append(y)
            if i < len(lines) - 1:
                try:
                    pause = float(json.loads(w.with_suffix(".json").read_text("utf-8")).get("pause", 0.4))
                except Exception:
                    pause = 0.4
                parts.append(np.zeros(int(pause * sr), np.float32))
        return np.concatenate(parts), sr, f"{p.resolve()} ({len(lines)} lines from voice.py)"
    if not p.is_file():
        sys.exit(f"Source not found: {p}")
    y, sr = read_any(p)
    return y, sr, str(p.resolve())


def parse_item(item):
    """「名字=来源」或者只写来源。名字里不能有路径符号，所以第一个 = 前面带 / 的就整个当来源"""
    if "=" in item:
        name, src = item.split("=", 1)
        if name and not BAD.search(name):
            name = name.strip()
            return (name[:-4] if name.lower().endswith(".wav") else name), src
    return Path(item).stem, item


def main():
    ap = argparse.ArgumentParser(description="Prepare a blind audition")
    ap.add_argument("round_dir", help="Output directory for this round")
    ap.add_argument("items", nargs="+", help="[name=]source, where source is a WAV file or voice.py output directory")
    ap.add_argument("--text", default="", help="Audition script file or literal text")
    ap.add_argument("--real", default="", help="Real comparison recording, copied to _real.wav")
    ap.add_argument("--lufs", type=float, default=-23.0)
    ap.add_argument("--no-trim", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    d = Path(a.round_dir).expanduser().resolve()
    d.mkdir(parents=True, exist_ok=True)
    jobs, seen = [], set()
    for item in a.items:
        name, src = parse_item(item)
        if not name or name.startswith((".", "_")) or BAD.search(name) or len(name) > 100:
            sys.exit(f"Invalid candidate name: {name!r}")
        if name in seen:
            sys.exit(f"Duplicate candidate name: {name}")
        seen.add(name)
        if (d / f"{name}.wav").exists() and not a.force:
            sys.exit(f"{d / (name + '.wav')} exists. Pick a new name or use --force.")
        jobs.append((name, src))

    # 先全部读进来量好，再定一个大家都够得着的响度
    got = []
    for name, src in jobs:
        y, sr, desc = load_source(src)
        if not a.no_trim:
            y = trim(y, sr)
        got.append({"name": name, "y": y, "sr": sr, "from": desc, "loud": loudness(y, sr), "peak": peak_db(y)})
    real = None
    if a.real:
        y, sr, desc = load_source(a.real)
        if not a.no_trim:
            y = trim(y, sr)
        real = {"name": "_real", "y": y, "sr": sr, "from": desc, "loud": loudness(y, sr), "peak": peak_db(y)}
    target = level_target(got + ([real] if real else []), a.lufs)

    src_file = d / "sources.json"
    try:
        sources = json.loads(src_file.read_text("utf-8"))
    except Exception:
        sources = {}
    for c in got + ([real] if real else []):
        g = target - c["loud"]
        out = soft_limit(c["y"] * np.float32(10 ** (g / 20)))
        sf.write(str(d / f"{c['name']}.wav"), out, c["sr"], subtype="PCM_24")
        sources[c["name"]] = {"from": c["from"], "loudness_before": round(c["loud"], 1), "gain_db": round(g, 2) + 0.0,
                              "peak_after": round(peak_db(out), 1), "seconds": round(len(out) / c["sr"], 2),
                              "trim": not a.no_trim, "made": time.strftime("%Y-%m-%d %H:%M:%S")}
        print(f"  {c['name']}.wav  {len(out) / c['sr']:.1f} s, {g:+.1f} dB", flush=True)
    sources["_level"] = {"method": METHOD, "target": target}
    src_file.write_text(json.dumps(sources, ensure_ascii=False, indent=1), "utf-8")

    if a.text:
        t = Path(a.text).expanduser()
        text = t.read_text("utf-8") if t.is_file() else a.text
        (d / "text.txt").write_text(text.strip() + "\n", "utf-8")
    elif not (d / "text.txt").exists():
        print("Pass --text to show the audition script.", file=sys.stderr, flush=True)

    others = sorted(p.name for p in d.glob("*.wav") if not p.name.startswith((".", "_")) and p.stem not in seen)
    if others:
        print(f"The round also includes {len(others)} existing candidates: {', '.join(others)}", flush=True)
    print(f"Matched playback at {target} {METHOD}. Round saved to {d}", flush=True)
    print(f"Next command: python {shlex.quote(str(HERE / 'server.py'))} {shlex.quote(str(d))}", flush=True)


if __name__ == "__main__":
    main()
