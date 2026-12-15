#!/usr/bin/env python3
"""SRT/VTT 자막을 문장 덩어리로 묶어 시간과 함께 보여 준다(쇼츠 구간 고르기용).

사용법:
  python3 srt_blocks.py 자막.srt [--gap 1.0]

자막 사이가 --gap초 넘게 비거나 문장이 끝나면(요/다/까/?/!/.) 덩어리를 나눈다.
"""
import re
import sys

TS = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{3})|(\d{2}):(\d{2})[,.](\d{3})")
END = re.compile(r"(요|다|죠|까|네|[.?!…])\s*$")


def to_sec(m):
    if m.group(1) is not None:
        h, mi, s, ms = (int(m.group(i)) for i in range(1, 5))
    else:
        h, mi, s, ms = 0, int(m.group(5)), int(m.group(6)), int(m.group(7))
    return h * 3600 + mi * 60 + s + ms / 1000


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
                    body = " ".join(lines[i + 1:])
                    body = re.sub(r"<[^>]+>", "", body).strip()
                    if body:
                        cues.append((to_sec(ts[0]), to_sec(ts[1]), body))
                break
    return cues


def fmt(t):
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:04.1f}"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    gap = float(argv[argv.index("--gap") + 1]) if "--gap" in argv else 1.0
    cues = parse(argv[1])
    blocks, cur = [], []
    for c in cues:
        if cur and (c[0] - cur[-1][1] > gap):
            blocks.append(cur)
            cur = []
        cur.append(c)
        if END.search(c[2]):
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    for b in blocks:
        print(f"[{fmt(b[0][0])} ~ {fmt(b[-1][1])}] {' '.join(x[2] for x in b)}")
    print(f"\n자막 {len(cues)}개 → 문장 덩어리 {len(blocks)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
