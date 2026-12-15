#!/usr/bin/env python3
"""시청 지속 시간 CSV에서 급락·상승 구간을 찾는다.

사용법:
  python3 find_drops.py retention.csv [--length 8:30] [--drop 3] [--window 10]

CSV 형식은 유연하게 읽는다.
- 시간 열: 머리글에 '시간', 'time', 'position', '위치' 중 하나가 들어간 열.
  값은 초(75), 분:초(1:15), 또는 영상 위치 %(0~100). %라면 --length로 영상 길이를 준다.
- 잔존율 열: 머리글에 '잔존', '지속', 'retention', 'audience' 중 하나가 들어간 열.
  못 찾으면 첫 열을 시간, 둘째 열을 잔존율로 본다.
"""
import csv
import sys

TIME_KEYS = ("시간", "time", "position", "위치")
RET_KEYS = ("잔존", "지속", "retention", "audience", "시청자")


def parse_time(v: str):
    v = v.strip().replace("%", "")
    if ":" in v:
        parts = [float(p) for p in v.split(":")]
        secs = 0.0
        for p in parts:
            secs = secs * 60 + p
        return secs, False
    return float(v), True  # 숫자만 있으면 초 또는 %


def fmt(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    path = argv[1]
    length = None
    drop = 3.0
    window = 10.0
    if "--length" in argv:
        length, _ = parse_time(argv[argv.index("--length") + 1])
    if "--drop" in argv:
        drop = float(argv[argv.index("--drop") + 1])
    if "--window" in argv:
        window = float(argv[argv.index("--window") + 1])

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    header = [h.lower() for h in rows[0]]
    ti = next((i for i, h in enumerate(header) if any(k in h for k in TIME_KEYS)), 0)
    ri = next((i for i, h in enumerate(header) if any(k in h for k in RET_KEYS) and i != ti), 1)

    pts = []
    plain_numbers = []
    for r in rows[1:]:
        try:
            t, plain = parse_time(r[ti])
            ret = float(r[ri].replace("%", "").strip())
        except (ValueError, IndexError):
            continue
        pts.append([t, ret])
        plain_numbers.append(plain)
    if not pts:
        print("읽을 수 있는 행이 없어요. 열 이름을 확인해 주세요.")
        return 1

    # 시간이 0~100 숫자이고 'position/위치/%' 열이면 위치 %로 본다
    is_percent_pos = all(plain_numbers) and max(p[0] for p in pts) <= 100 and (
        "position" in header[ti] or "위치" in header[ti] or "%" in rows[0][ti])
    if is_percent_pos:
        if length is None:
            print("시간 열이 영상 위치 %예요. --length 8:30 처럼 영상 길이를 주세요.")
            return 1
        for p in pts:
            p[0] = p[0] / 100 * length
    # 잔존율이 0~1 비율이면 %로 바꾼다
    if max(p[1] for p in pts) <= 1.5:
        for p in pts:
            p[1] *= 100
    pts.sort()

    def at(sec):
        best = min(pts, key=lambda p: abs(p[0] - sec))
        return best[1]

    print(f"데이터 {len(pts)}개, 0:00 ~ {fmt(pts[-1][0])}")
    if pts[-1][0] >= 30:
        print(f"30초 잔존율: {at(30):.1f}%")
    end = pts[-1][0]

    drops, rises = [], []
    for i, (t, r) in enumerate(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1][0] - t <= window:
            j += 1
        if j == i:
            continue
        diff = pts[j][1] - r
        if diff <= -drop and t < end * 0.9:
            drops.append((t, pts[j][0], diff))
        elif diff >= 1.0:
            rises.append((t, pts[j][0], diff))

    def merge(items):
        out = []
        for s, e, d in items:
            if out and s <= out[-1][1]:
                ps, pe, pd = out[-1]
                out[-1] = (ps, max(pe, e), min(pd, d) if d < 0 else max(pd, d))
            else:
                out.append((s, e, d))
        return out

    drops, rises = merge(drops), merge(rises)
    print(f"\n급락 구간 ({window:.0f}초 안에 {drop:.0f}%p 넘게 하락, 끝 10% 제외):")
    for s, e, d in sorted(drops, key=lambda x: x[2])[:10]:
        print(f"  {fmt(s)} ~ {fmt(e)}  {d:+.1f}%p")
    if not drops:
        print("  없음")
    print("\n상승 구간 (다시 돌려 본 장면 후보):")
    for s, e, d in sorted(rises, key=lambda x: -x[2])[:5]:
        print(f"  {fmt(s)} ~ {fmt(e)}  {d:+.1f}%p")
    if not rises:
        print("  없음")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
