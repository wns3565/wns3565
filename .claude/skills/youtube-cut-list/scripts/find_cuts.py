#!/usr/bin/env python3
"""촬영본 자막(SRT/VTT)에서 자를 곳을 찾는다: 한국어 군말, 다시 말한 부분, 긴 침묵.

사용법:
  python3 find_cuts.py 촬영본.srt [--silence 1.2] [--extra "말버릇1,말버릇2"] [--csv 편집표.csv]
"""
import csv
import re
import sys

FILLERS = {"음", "음음", "으음", "어", "어어", "아", "에", "엄", "흠", "뭐", "이제", "약간", "그니까",
           "뭐랄까", "뭐지", "막", "있잖아요", "있잖아", "그런거", "그러니까"}
# "그", "저", "좀", "이렇게"는 평소에도 쓰는 말이라, 끝을 끌거나(그…) 연달아 나올 때만 군말로 본다
SOFT = {"그", "저", "좀", "이렇게", "요렇게"}
TS = re.compile(r"(?:(\d+):)?(\d{2}):(\d{2})[,.](\d{3})")


def to_sec(m):
    h = int(m.group(1) or 0)
    return h * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000


def fmt(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def parse(path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.strip().splitlines() if l.strip()]
        for i, l in enumerate(lines):
            if "-->" in l:
                ts = list(TS.finditer(l))
                if len(ts) >= 2:
                    body = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
                    cues.append([to_sec(ts[0]), to_sec(ts[1]), body])
                break
    return cues


def tokens(s):
    """(정규화된 낱말, 끝을 끌었는지) 목록."""
    out = []
    for raw in s.split():
        dragged = bool(re.search(r"(…|\.\.+|~|,)$", raw))
        w = re.sub(r"[^가-힣A-Za-z0-9]", "", raw)
        if w:
            out.append((w, dragged))
    return out


def is_filler(tok, nxt, fillers):
    w, dragged = tok
    if w in fillers:
        return True
    if w in SOFT:
        return dragged or nxt is None or nxt[0] in fillers or nxt[0] in SOFT
    return False


def syl(s):
    return max(1, len(re.findall(r"[가-힣A-Za-z0-9]", s)))


def bigram_sim(a, b):
    a = re.sub(r"[^가-힣A-Za-z0-9]", "", a)
    b = re.sub(r"[^가-힣A-Za-z0-9]", "", b)
    A = {a[i:i + 2] for i in range(len(a) - 1)}
    B = {b[i:i + 2] for i in range(len(b) - 1)}
    if not A or not B:
        return 0.0
    return len(A & B) / min(len(A), len(B))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    silence = float(argv[argv.index("--silence") + 1]) if "--silence" in argv else 1.2
    fillers = set(FILLERS)
    if "--extra" in argv:
        fillers |= {x.strip() for x in argv[argv.index("--extra") + 1].split(",") if x.strip()}
    csv_out = argv[argv.index("--csv") + 1] if "--csv" in argv else None

    cues = parse(argv[1])
    cuts = []  # (start, end, kind, text, action)

    for idx, (s, e, body) in enumerate(cues):
        toks = tokens(body)
        if not toks:
            continue
        flags = [is_filler(t, toks[i + 1] if i + 1 < len(toks) else None, fillers) for i, t in enumerate(toks)]
        if all(flags):
            cuts.append((s, e, "군말", body, "자막 전체 삭제"))
            continue
        # 문장 앞 군말: 음절 비율로 시간 추정
        lead = 0
        while lead < len(flags) and flags[lead]:
            lead += 1
        if lead:
            lead_text = " ".join(w for w, _ in toks[:lead])
            share = syl(lead_text) / syl(body)
            cuts.append((s, s + (e - s) * share, "군말", lead_text, "앞부분 삭제(시간은 추정)"))
        # 한 자막 안에서 같은 말 연달아("그래서 그래서", "이게 이게")
        for i in range(len(toks) - 1):
            if toks[i][0] == toks[i + 1][0] and len(toks[i][0]) >= 2 and toks[i][0] not in fillers:
                cuts.append((s, e, "다시 말함", body, f"'{toks[i][0]}' 반복 하나 삭제"))
                break

    # 이어진 자막 사이: 말 고침(재시작)과 침묵
    for a, b in zip(cues, cues[1:]):
        gap = b[0] - a[1]
        ta, tb = tokens(a[2]), tokens(b[2])
        if ta and tb and gap < 3.0:
            same_start = len(ta) >= 1 and len(tb) >= 1 and ta[0][0] == tb[0][0] and len(ta[0][0]) >= 2 \
                and (len(ta) < 2 or len(tb) < 2 or ta[1][0] == tb[1][0] or len(ta) <= 3)
            a_unfinished = not re.search(r"(요|다|죠|까|네|[.?!])\s*$", a[2])
            sim = bigram_sim(a[2], b[2][: len(a[2]) + 4])
            if a_unfinished and (same_start or sim >= 0.6):
                cuts.append((a[0], b[0], "다시 말함", f"{a[2]} → {b[2]}", "앞 자막 삭제(실패한 말)"))
        if gap > silence:
            cuts.append((a[1] + 0.15, b[0] - 0.15, "침묵", f"{gap:.1f}초", "0.3초만 남기고 삭제"))

    cuts.sort(key=lambda x: x[0])
    saved = sum(max(0.0, e - s) for s, e, *_ in cuts)
    counts = {k: sum(1 for c in cuts if c[2] == k) for k in ("군말", "다시 말함", "침묵")}
    m, sec = divmod(round(saved), 60)
    print("## 요약")
    print(f"군말 {counts['군말']}곳 / 다시 말함 {counts['다시 말함']}곳 / 긴 침묵 {counts['침묵']}곳"
          f" → 예상 단축 약 {m}분 {sec}초")
    if counts["군말"] == 0:
        print("참고: 군말이 하나도 없어요. 자동 자막이 군말을 생략했을 수 있어요.")
    print("\n## 컷 편집표")
    print("| # | 시작 | 끝 | 종류 | 내용 | 처리 |")
    print("|---|------|----|------|------|------|")
    for i, (s, e, k, t, act) in enumerate(cuts, 1):
        print(f"| {i} | {fmt(s)} | {fmt(e)} | {k} | {t[:40]} | {act} |")
    if csv_out:
        with open(csv_out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["번호", "시작", "끝", "종류", "내용", "처리"])
            for i, (s, e, k, t, act) in enumerate(cuts, 1):
                w.writerow([i, fmt(s), fmt(e), k, t, act])
        print(f"\nCSV 저장: {csv_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
