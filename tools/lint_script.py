"""Review narration scripts in English or Mandarin and estimate runtime."""

import argparse
import math
import re
import statistics
from pathlib import Path
from drama import is_section, without_cues

SPOKEN_FORM = re.compile(r"\{([^}]*)=>[^}]*\}")
DISPLAY_FORM = re.compile(r"\{[^}]*=>([^}]*)\}")
ENGLISH_TOKEN = re.compile(
    r"(?:[A-Za-z]\.){2,}|[0-9]+(?:[,.][0-9]+)+|[^\W_]+(?:['’\-][^\W_]+)*|[,.?!;:…—–]"
)
ENGLISH_BREAKS = ",.?!;:…—–"
STOCK_PHRASES = re.compile(
    r"\b(?:in today['’]s (?:fast-paced|rapidly evolving) world"
    r"|it is (?:important to note|worth noting) that"
    r"|without further ado"
    r"|let['’]s dive (?:right )?in)\b",
    re.IGNORECASE,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("--lang", choices=["en", "zh"], default="en")
    parser.add_argument("--engine", choices=["qwen", "drama3"], default="qwen", help="Use drama3 to skip performance cues in spoken text")
    parser.add_argument("--wpm", type=float, default=155, help="English words per minute")
    parser.add_argument("--cps", type=float, default=5.0, help="Mandarin characters per second")
    parser.add_argument("--max-line", type=int, default=16, help="Mandarin subtitle width")
    parser.add_argument(
        "--max-breath", type=int,
        help="Words (English) or units (Mandarin) per unbroken phrase. Defaults to 24 or 22.",
    )
    parser.add_argument("--idioms", default="", help="Mandarin idiom list, one entry per line")
    parser.add_argument("--tics", help="Comma-separated words or phrases to count")
    args = parser.parse_args()
    rate = args.wpm if args.lang == "en" else args.cps
    if not math.isfinite(rate) or rate <= 0:
        parser.error("Speaking rate must be positive and finite.")
    if args.max_breath is not None and args.max_breath < 1:
        parser.error("--max-breath must be positive.")

    if args.lang == "en":
        args.max_breath = args.max_breath or 24
        lint_english(args)
    else:
        args.max_breath = args.max_breath or 22
        args.tics = "然后,的话,就是" if args.tics is None else args.tics
        lint_mandarin(args)


def seconds(value, line_number):
    try:
        duration = float(value)
    except ValueError:
        duration = -1
    if not math.isfinite(duration) or duration < 0:
        raise SystemExit(f"Line {line_number}: expected non-negative pause seconds.")
    return duration


def lint_english(args):
    timings = {}
    section = None
    findings = []
    section_header = is_section if args.engine == "drama3" else lambda line: line.startswith("[") and line.endswith("]")
    counts = dict.fromkeys(
        (phrase.strip() for phrase in (args.tics or "").split(",") if phrase.strip()), 0
    )
    patterns = {
        phrase: re.compile(r"(?<!\w)" + re.escape(phrase.replace("’", "'")) + r"(?!\w)", re.IGNORECASE)
        for phrase in counts
    }

    for line_number, raw in enumerate(args.script.read_text("utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if section_header(line):
            section = line[1:-1]
            continue
        if line.split(maxsplit=1)[0] == "@gap":
            parts = line.split(maxsplit=2)
            gap = seconds(parts[1] if len(parts) > 1 else "", line_number)
            timings[section] = timings.get(section, 0) + gap
            continue
        if line.startswith("@"):
            continue
        if "【" in line:
            findings.append(f"Line {line_number}: unfinished placeholder.")
            continue

        line_text, separator, pause = line.rpartition("|")
        spoken = SPOKEN_FORM.sub(r"\1", line_text if separator else line).replace("*", "").strip()
        if args.engine == "drama3":
            spoken = without_cues(spoken)
            if not spoken:
                findings.append(f"Line {line_number}: add spoken words alongside the performance cues.")
                continue
        pause = seconds(pause, line_number) if separator else 0.4
        word_count = 0
        words = []
        for token in [*ENGLISH_TOKEN.findall(spoken), "."]:
            if token not in ENGLISH_BREAKS:
                words.append(token)
                word_count += 1
                continue
            if len(words) > args.max_breath:
                findings.append(
                    f"Line {line_number}: long unbroken phrase ({len(words)} words). "
                    f"Read it aloud and check where you'd breathe. {' '.join(words)}"
                )
            words.clear()
        timings[section] = timings.get(section, 0) + word_count * 60 / args.wpm + pause

        for match in STOCK_PHRASES.finditer(spoken):
            findings.append(
                f'Line {line_number}: review the stock phrase "{match.group()}".'
            )
        normalized = spoken.replace("’", "'")
        for phrase, pattern in patterns.items():
            counts[phrase] += len(pattern.findall(normalized))

    print("\n".join(findings) if findings else "No script flags.")
    if counts:
        print("Expression counts:")
        for phrase, count in counts.items():
            print(f"  {phrase}: {count}")
    runtime_minutes = sum(timings.values()) / 60
    print(f"Estimated runtime: {runtime_minutes:.2f} min at {args.wpm:g} wpm, including pauses and gaps.")
    for name, duration in timings.items():
        print(f"  {name or '(opening)'}: {duration:.1f} s")


def lint_mandarin(a):
    """Run the original Mandarin editorial and subtitle checks."""
    said = []

    UNIT = re.compile(r"[A-Za-z0-9][A-Za-z0-9.\-']*|[㐀-鿿]")
    BREAK = "，。？！；：、,.?!;:"
    BANNED = ["最强", "颠覆", "一键", "零门槛", "总结一下", "赋能", "干货满满", "保姆级"]
    END_ONLY = ["最后", "总之"]  # 只允许出现在结尾段

    problems, total, sec_t, cur = [], 0.0, {}, None
    lines = a.script.read_text("utf-8").splitlines()
    section_header = is_section if a.engine == "drama3" else lambda line: line.startswith("[")
    sections = [l.strip()[1:-1] for l in lines if section_header(l.strip())]
    last_sec = sections[-1] if sections else None
    for n, raw in enumerate(lines, 1):
        l = raw.strip()
        if not l or l.startswith("#"):
            continue
        if l.startswith("@gap"):
            d = float(l.split()[1]); total += d; sec_t[cur] = sec_t.get(cur, 0) + d
            continue
        if section_header(l):
            cur = l[1:-1]
            continue
        pause = 0.4
        if "|" in l:
            l, p = l.rsplit("|", 1); pause = float(p); l = l.strip()
        if a.engine == "drama3":
            l = without_cues(l)
        say = SPOKEN_FORM.sub(r"\1", l).replace("*", "")
        show = DISPLAY_FORM.sub(r"\1", l)
        dur = len(UNIT.findall(say)) / a.cps + pause
        total += dur; sec_t[cur] = sec_t.get(cur, 0) + dur
        where = f"第 {n} 行 [{cur}]"
        if "【" in l:
            problems.append(f"{where} 占位句，还没定稿")
        if "—" in l or "——" in l:
            problems.append(f"{where} 有破折号")
        if re.search(r"不是[^，。？！]{0,14}[，,]?(而是|是)", say):
            problems.append(f"{where} 有\"不是……是……\"句式：{say[:30]}")
        for w in BANNED:
            if w in say:
                problems.append(f"{where} 禁用词「{w}」")
        for w in END_ONLY:
            if w in say and cur != last_sec:
                problems.append(f"{where} 「{w}」只该出现在结尾段")
        for ph in re.split(f"[{BREAK}]", say):
            if len(UNIT.findall(ph)) > a.max_breath:
                problems.append(f"{where} 一口气太长（{len(UNIT.findall(ph))} 字）：{ph}")
        # 模拟字幕切段：按标点切短语，再贪心拼成不超过 max-line 的小段
        plain, keys, on = [], [], False
        for ch in show:
            if ch == "*":
                on = not on; continue
            plain.append(ch); keys.append(on)
        phrases, buf = [], []
        for ch, k in zip(plain, keys):
            buf.append((ch, k))
            if ch in BREAK:
                phrases.append(buf); buf = []
        if buf:
            phrases.append(buf)
        width = lambda cs: sum(0.55 if re.match(r"[A-Za-z0-9 .\-']", c) else 0 if c in BREAK else 1 for c, _ in cs)
        chunks, acc = [], []
        for ph in phrases:
            if width(acc) + width(ph) <= a.max_line:
                acc += ph
            else:
                if acc: chunks.append(acc)
                acc = ph
        if acc: chunks.append(acc)
        for c in chunks:
            txt = "".join(ch for ch, _ in c)
            if width(c) > a.max_line:
                problems.append(f"{where} 字幕一行 {width(c):.0f} 字超过 {a.max_line}：{txt}")
            runs = sum(1 for i, (_, k) in enumerate(c) if k and (i == 0 or not c[i - 1][1]))
            if runs > 1:
                problems.append(f"{where} 一条字幕里有 {runs} 个关键词：{txt}")

        said.append((cur, say))

    # ---------- Mandarin narration checks ----------
    han = lambda s: len(re.findall(r"[㐀-鿿]", s))
    alltxt = "".join(s for _, s in said)
    N = max(1, han(alltxt))
    # AI 稿的高频写法：之前实测的 AI 初稿里，"有两个""只有一个"这类框架 2.52 次/千字，真人最多 0.43
    for pat, why in [(r"(有|分为|就)(两|三|四)(个|点|条|种)", "总结框架"), (r"只有一个", "总结框架"),
                     (r"在[^，。]{2,14}的今天", "套话"), (r"随着[^，。]{2,14}的(快速)?发展", "套话"), (r"日益|不断提升|至关重要|值得注意的是", "套话")]:
        for sec, s in said:
            for m in re.finditer(pat, s):
                problems.append(f"[{sec}] {why}「{m.group(0)}」：{s[:28]}")
    # 长短句：真人写的中文句子长短变化更大（朱君辉等 2023）。每段算句长的变异系数，太整齐就提醒
    by_sec = {}
    for sec, s in said:
        for sent in re.split(r"[。？！]", s):
            if han(sent) >= 2: by_sec.setdefault(sec, []).append(han(sent))
    for sec, ls in by_sec.items():
        if len(ls) >= 5:
            cv = statistics.pstdev(ls) / statistics.mean(ls)
            if cv < 0.3: problems.append(f"[{sec}] 句子长短太整齐（变异系数 {cv:.2f}，低于 0.3），穿插一两句短的")
    # 语气词、口头禅、成语、"这是克隆的声音"
    PART = re.findall(r"[吧呢嘛啊呀啦哈](?=[，。？！；]|$)", "".join(s + "。" for _, s in said))
    TICS = sum(alltxt.count(w) for w in a.tics.split(",") if w)
    CLONE = len(re.findall(r"(你|大家)(现在|刚才)?听到的(这个)?(声音|旁白)[^。]{0,4}(就是|是)?(克隆|AI)", alltxt))
    if CLONE > 1: problems.append(f"「这是克隆的声音」说了 {CLONE} 次，全片只说一次")
    if a.idioms and Path(a.idioms).exists():
        ids = [w.strip() for w in Path(a.idioms).read_text("utf-8").splitlines() if w.strip() and not w.startswith("#")]
        per = {}
        for sec, s in said:
            for w in ids:
                if w in s and w not in per.get(sec, []): per.setdefault(sec, []).append(w)
        for sec, ws in per.items():
            if len(ws) > 1: problems.append(f"[{sec}] 一段里用了 {len(ws)} 处成语俗语：{'、'.join(ws)}（一段最多一处）")
        print(f"成语俗语：全片 {sum(len(v) for v in per.values())} 处")

    # 双字词：口语的节奏是两个字一拍，书面的单字词（已、需、仅、均……）念出来短促，像在念公文。
    # 书面单字一律提醒；单字动词只数比例，大部分换成双字，故意留几个单字，别全换
    BOOK1 = [
        (r"(?<!而)已(?!经)", "已经"), (r"(?<![必急所无])需(?![要求])", "需要"), (r"仅(?!仅)", "只、只有"),
        (r"(?<!平)均(?![匀衡值])", "都"), (r"(?<![比计])较(?!量)", "比较"), (r"亦", "也"), (r"皆", "都"),
        (r"(?<![即大武])将(?![来近军领])", "要、把"), (r"(?<![尤极])其(?![他它实中次余宗])", "它的、他的"),
        (r"因此", "所以"), (r"此外", "另外"), (r"此时", "这时候"), (r"(?<![因如彼从由在为借据此])此(?![外后前刻时])", "这"),
        (r"该(?=[模方工功步项视文问版句段款套种])", "这个"), (r"(?<![将从尚])未(?![来知])", "没、没有"),
        (r"无(?=[需须法])", "不用、没办法"), (r"若(?!干)", "如果"), (r"(?<!原)因(?![为此素子])", "因为"),
        (r"(?<!缘)故(?![事意障乡])", "所以"), (r"虽(?!然)", "虽然"), (r"并[非未]", "并不是、并没有"),
        (r"即可", "就行、就可以"), (r"(?<![方顺随轻])便(?![宜利捷是于])", "就"),
        (r"(?<![对由关属等终至位基处在低高大小介善])于(?!是)", "在、对"), (r"(?<![参给赋])与(?!其)", "和、跟"),
        (r"(?<![规原否准法])则", "就"), (r"乃", "是"),
    ]
    VERB1 = [  # (单字, 不算单字的上下文, 双字说法)
        (r"(?<![实检预推观监探评自烟])测(?![试量评算验])", "测试"), (r"(?<![评预高低])估(?![计算值])", "估计、估算"),
        (r"(?<![检调审排])查(?![看找询验])", "检查、查看"), (r"(?<![保储生])存(?![在储档])", "保存"),
        (r"删(?![除掉])", "删掉"), (r"剪(?![辑掉切])", "剪掉、剪辑"), (r"(?<![记收纪目])录(?![音制像入])", "录音、录制"),
        (r"(?<![搭分支匹])配(?![音置合上套])", "配音"), (r"挑(?![选出战剔衅])", "挑选、挑出"), (r"(?<![挑精筛候])选(?![择项手题出])", "选择"),
    ]
    VERB2 = r"生成|删减|测试|估计|估算|检查|查看|保存|删掉|删除|剪掉|剪辑|录音|录制|配音|挑选|挑出|选择|选出"
    book_hits = 0
    unq = lambda s: re.sub(r"[\"“「『][^\"”」』]*[\"”」』]", lambda m: "□" * len(m.group(0)), s)  # 引号里是举例，不算
    for sec, s0 in said:
        s = unq(s0)
        for pat, sug in BOOK1:
            for m in re.finditer(pat, s):
                book_hits += 1
                problems.append(f"[{sec}] 书面单字「{m.group(0)}」，口语说「{sug}」：{s0[max(0, m.start() - 8):m.end() + 8]}")
    v1 = [(m.group(0), sug, s0, m.start()) for sec, s0 in said for pat, sug in VERB1 for m in re.finditer(pat, unq(s0))]
    v2 = len(re.findall(VERB2, unq(alltxt)))

    print("\n".join(problems) if problems else "没有发现问题")

    print(f"\n语气词 {len(PART)} 个，每千字 {len(PART) / N * 1000:.1f} 个（建议 3 到 5 个；放在问句和反应句的句尾）")
    print(f"口头禅（{a.tics}）{TICS} 次，每千字 {TICS / N * 1000:.1f} 次（自己平时说话的频率先量一下，稿子里留一小部分）")
    nv = len(v1) + v2
    if nv:
        r = v2 / nv
        tip = ("单字偏多，大部分换成双字" if r < 0.6 else "全是双字，故意留一两个单字，别太整齐" if r == 1 and nv >= 8 else "比例合适")
        print(f"双字动词 {v2} 个、单字动词 {len(v1)} 个，双字占 {r:.0%}（建议七到八成五：{tip}）")
        for w, sug, s, i in v1[:40]:
            print(f"  单字「{w}」→「{sug}」？ {s[max(0, i - 8):i + 9]}")
    print(f"书面单字 {book_hits} 处（应该是 0）")
    print(f"\n估算总长 {total / 60:.2f} 分钟（语速按每秒 {a.cps} 字，含停顿和空当）")
    for k, v in sec_t.items():
        print(f"  {k or '(开头)'}: {v:.0f} 秒")


if __name__ == "__main__":
    main()
