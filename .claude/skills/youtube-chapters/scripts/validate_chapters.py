#!/usr/bin/env python3
"""유튜브 챕터(타임스탬프 목차) 규칙 검사.

사용법:
  python3 validate_chapters.py 챕터.txt [--length 12:34]

규칙: 첫 시간 00:00 / 3개 이상 / 각 10초 이상 / 오름차순.
--length(영상 길이)를 주면 마지막 챕터 길이와 영상 길이 초과도 검사한다.
"""
import re
import sys

LINE = re.compile(r"^\s*((?:\d+:)?\d{1,2}:\d{2})\s+(.+?)\s*$")


def to_sec(t):
    secs = 0
    for p in t.split(":"):
        secs = secs * 60 + int(p)
    return secs


def fmt(s):
    return f"{s // 60}분 {s % 60}초" if s >= 60 else f"{s}초"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    length = to_sec(argv[argv.index("--length") + 1]) if "--length" in argv else None
    with open(argv[1], encoding="utf-8-sig") as f:
        items = [(to_sec(m.group(1)), m.group(1), m.group(2)) for m in map(LINE.match, f) if m]
    errors, warns = [], []
    if not items:
        print("타임스탬프 줄을 찾지 못했어요. '00:00 제목' 형식으로 적어 주세요.")
        return 1
    if items[0][0] != 0:
        errors.append(f"첫 타임스탬프가 00:00이 아니에요({items[0][1]}).")
    if len(items) < 3:
        errors.append(f"챕터가 {len(items)}개예요. 3개 이상이어야 해요.")
    durations = []
    for (a, at, an), (b, bt, bn) in zip(items, items[1:]):
        if b <= a:
            errors.append(f"순서 오류: {at} 다음에 {bt}")
        elif b - a < 10:
            errors.append(f"'{an}'({at}) 챕터가 {b - a}초예요. 10초 이상이어야 해요.")
        durations.append(b - a)
    if length is not None:
        last = length - items[-1][0]
        if last <= 0:
            errors.append(f"마지막 챕터 {items[-1][1]}가 영상 길이를 넘어요.")
        elif last < 10:
            errors.append(f"마지막 챕터가 {last}초예요. 10초 이상이어야 해요.")
        else:
            durations.append(last)
    for _, t, name in items:
        if len(name) > 30:
            warns.append(f"{t} 제목이 {len(name)}자예요. 20자 안쪽이 보기 좋아요.")
    titles = [n for _, _, n in items]
    if len(set(titles)) != len(titles):
        warns.append("같은 챕터 제목이 있어요.")

    if errors:
        print("규칙 검사 실패:")
        for e in errors:
            print(f"  - {e}")
    else:
        shortest = min(durations) if durations else 0
        print(f"규칙 검사 통과 (챕터 {len(items)}개, 가장 짧은 챕터 {fmt(shortest)})")
    for w in warns:
        print(f"  참고: {w}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
