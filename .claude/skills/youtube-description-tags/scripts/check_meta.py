#!/usr/bin/env python3
"""유튜브 설명란·태그 검사.

사용법:
  python3 check_meta.py 설명란.txt [태그.txt] [--keyword "핵심 검색어"]

- 설명란: 5,000자 한도, 꺾쇠(< >) 금지, 첫 100자 안에 검색어, 인사로 시작 여부
- 해시태그: 3~5개 권장, 15개 넘으면 경고(60개 넘으면 유튜브가 전부 무시)
- 태그: 합계 500자 한도(띄어쓰기 있는 태그는 따옴표 2자가 더해지는 것으로 계산), 중복
검색어 비교는 띄어쓰기를 무시한다("자취요리" = "자취 요리").
"""
import re
import sys


def nospace(s):
    return re.sub(r"\s", "", s).lower()


def main(argv):
    args = [a for a in argv[1:]]
    keyword = None
    if "--keyword" in args:
        i = args.index("--keyword")
        keyword = args[i + 1]
        del args[i:i + 2]
    if not args:
        print(__doc__)
        return 1
    errors, warns = [], []

    with open(args[0], encoding="utf-8-sig") as f:
        desc = f.read().strip()
    n = len(desc)
    print(f"설명란: {n}자")
    if n > 5000:
        errors.append(f"설명란이 5,000자를 넘어요({n}자).")
    if "<" in desc or ">" in desc:
        errors.append("설명란에 < 또는 > 기호가 있어요. 유튜브가 허용하지 않아요.")
    if re.match(r"\s*(안녕하세요|안녕|반갑습니다)", desc):
        warns.append("첫 줄이 인사예요. 첫 두 줄은 검색어와 내용 요약으로 쓰는 게 좋아요.")
    head = desc[:100]
    if keyword:
        if nospace(keyword) in nospace(head):
            print(f"첫 100자 안에 검색어 '{keyword}' 있음")
        else:
            warns.append(f"첫 100자 안에 검색어 '{keyword}'가 없어요.")
        cnt = nospace(desc).count(nospace(keyword))
        if cnt > 4:
            warns.append(f"검색어가 {cnt}번 나와요. 억지 반복으로 보일 수 있어요(2~3번 권장).")
    hashtags = re.findall(r"#[^\s#]+", desc)
    print(f"해시태그: {len(hashtags)}개 {' '.join(hashtags[:5])}{' …' if len(hashtags) > 5 else ''}")
    if len(hashtags) > 60:
        errors.append("해시태그가 60개를 넘으면 유튜브가 전부 무시해요.")
    elif len(hashtags) > 15:
        warns.append("해시태그가 15개를 넘어요. 3~5개가 적당해요.")

    if len(args) > 1:
        with open(args[1], encoding="utf-8-sig") as f:
            raw = f.read()
        tags = [t.strip() for t in re.split(r"[,\n]", raw) if t.strip()]
        total = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1)
        print(f"태그: {len(tags)}개, 합계 약 {total}자 (한도 500자)")
        if total > 500:
            errors.append(f"태그 합계가 500자를 넘어요(약 {total}자).")
        seen = {}
        for t in tags:
            k = t.lower()
            if k in seen:
                warns.append(f"태그 중복: '{t}'")
            seen[k] = True
        if len(tags) > 20:
            warns.append("태그가 20개를 넘어요. 10~15개면 충분해요.")

    print("\n판정: " + ("통과" if not errors else "고칠 것 있음"))
    for e in errors:
        print(f"  오류: {e}")
    for w in warns:
        print(f"  참고: {w}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
