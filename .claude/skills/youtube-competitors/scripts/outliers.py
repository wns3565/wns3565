#!/usr/bin/env python3
"""채널 평소 조회수 대비 몇 배 터졌는지(아웃라이어 배수)를 계산한다.

사용법:
  python3 outliers.py videos.csv [--top 10] [--min 2]

CSV 머리글(한국어/영어 모두 가능):
  채널|channel, 제목|title, 조회수|views, 업로드일|date|published (YYYY-MM-DD)
조회수는 "1.2만", "35만", "1,234", "1.5M", "12K"도 읽는다.
"""
import csv
import statistics
import sys
from datetime import date, datetime

COLS = {
    "channel": ("채널", "channel"),
    "title": ("제목", "title"),
    "views": ("조회수", "views", "view"),
    "date": ("업로드", "날짜", "date", "published"),
}


def parse_views(v: str) -> float:
    s = v.strip().replace(",", "").replace("회", "").replace(" ", "")
    mult = 1
    for suf, m in (("억", 1e8), ("만", 1e4), ("천", 1e3), ("M", 1e6), ("m", 1e6), ("K", 1e3), ("k", 1e3), ("B", 1e9)):
        if s.endswith(suf):
            s, mult = s[: -len(suf)], m
            break
    return float(s) * mult


def parse_date(v: str):
    v = v.strip().replace(".", "-").rstrip("-")
    for f in ("%Y-%m-%d", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(v, f).date()
        except ValueError:
            pass
    return None


def fmt_views(n: float) -> str:
    if n >= 1e8:
        return f"{n / 1e8:.1f}억"
    if n >= 1e4:
        return f"{n / 1e4:.1f}만"
    return f"{int(n):,}"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 10
    min_x = float(argv[argv.index("--min") + 1]) if "--min" in argv else 2.0

    with open(argv[1], encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        heads = reader.fieldnames or []
        idx = {}
        for key, names in COLS.items():
            idx[key] = next((h for h in heads if any(n in h.lower() for n in names)), None)
        if not idx["channel"] or not idx["views"]:
            print("채널, 조회수 열을 찾지 못했어요. 머리글: " + ", ".join(heads))
            return 1
        rows = []
        for r in reader:
            try:
                v = parse_views(r[idx["views"]])
            except (ValueError, KeyError):
                continue
            d = parse_date(r[idx["date"]]) if idx["date"] and r.get(idx["date"]) else None
            rows.append({"channel": r[idx["channel"]].strip(),
                         "title": r.get(idx["title"], "") if idx["title"] else "",
                         "views": v, "date": d})

    today = date.today()
    by_ch = {}
    for r in rows:
        by_ch.setdefault(r["channel"], []).append(r)

    print("## 채널별 평소 수준")
    print("| 채널 | 분석 영상 수 | 조회수 중앙값 | 비고 |")
    print("|------|------|------|------|")
    for ch, vids in by_ch.items():
        settled = [x["views"] for x in vids if not (x["date"] and (today - x["date"]).days < 7)]
        base = statistics.median(settled or [x["views"] for x in vids])
        note = "영상 10개 미만: 기준 불안정" if len(vids) < 10 else ""
        print(f"| {ch} | {len(vids)} | {fmt_views(base)} | {note} |")
        for x in vids:
            x["x"] = x["views"] / base if base else 0
            x["new"] = bool(x["date"] and (today - x["date"]).days < 7)

    ranked = sorted(rows, key=lambda x: -x["x"])
    print(f"\n## 아웃라이어 TOP {top}")
    print("| 순위 | 채널 | 제목 | 조회수 | 배수 | 업로드 |")
    print("|------|------|------|------|------|------|")
    for i, x in enumerate(ranked[:top], 1):
        d = x["date"].isoformat() if x["date"] else "-"
        tag = " (신규)" if x["new"] else ""
        print(f"| {i} | {x['channel']} | {x['title']} | {fmt_views(x['views'])} | {x['x']:.1f}배{tag} | {d} |")
    hits = [x for x in rows if x["x"] >= min_x and not x["new"]]
    print(f"\n{min_x:.0f}배 이상 영상: {len(hits)}개 → 공통점 분석 대상")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
