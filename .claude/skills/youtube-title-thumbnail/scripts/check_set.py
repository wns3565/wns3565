#!/usr/bin/env python3
"""제목과 썸네일 문구 한 세트를 한국어 기준으로 검사한다.

사용법:
  python3 check_set.py "제목" "썸네일 문구"

- 길이: 제목 40자 권장(핵심어 앞 20자), 썸네일 2~12자
- 겹침: 조사를 뗀 어근 비교 + 글자 2개 묶음(바이그램) 겹침 비율
  띄어쓰기·조사가 달라도("자취요리" vs "자취 요리를") 겹침을 잡는다.
"""
import re
import sys

# 길이가 긴 것부터 떼야 "으로"가 "로"보다 먼저 맞는다
PARTICLES = sorted("""은 는 이 가 을 를 에 의 로 으로 와 과 도 만 에서 에게 까지 부터 한테 께 처럼 보다
랑 이랑 이나 나 요 이요 죠 다 니다 습니다 해요 했어요 해 했 하는 하기 한 할 이에요 예요 인데 인가""".split(),
                   key=len, reverse=True)


def stems(text):
    out = set()
    for tok in re.findall(r"[가-힣A-Za-z]+", text):
        t = tok
        for p in PARTICLES:
            if len(t) > len(p) + 1 and t.endswith(p):
                t = t[: -len(p)]
                break
        if len(t) >= 2:
            out.add(t.lower())
    return out


def bigrams(text):
    s = re.sub(r"[^가-힣A-Za-z]", "", text).lower()
    return {s[i:i + 2] for i in range(len(s) - 1)}


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    title, thumb = argv[1], argv[2]
    warn = []

    tl = len(title)
    print(f"제목: {title}  ({tl}자)")
    if tl > 100:
        warn.append("제목이 100자를 넘어요(유튜브 한도).")
    elif tl > 40:
        warn.append(f"제목 {tl}자 → 40자 안쪽 권장. 모바일에서 잘려요.")
    print(f"  모바일에서 먼저 보이는 부분(앞 25자): {title[:25]}")

    thumb_len = len(re.sub(r"\s", "", thumb))
    lines = thumb.count("/") + thumb.count("\\n") + 1
    print(f"썸네일: {thumb}  (공백 빼고 {thumb_len}자, {lines}줄)")
    if thumb_len > 12:
        warn.append(f"썸네일 문구 {thumb_len}자 → 12자 이하 권장.")
    if lines > 2:
        warn.append("썸네일 문구는 2줄 이하로.")

    common = set()
    ts, hs = stems(title), stems(thumb)
    for a in hs:
        for b in ts:
            if a == b or (len(a) >= 2 and a in b) or (len(b) >= 2 and b in a):
                common.add(a)
    hb, tb = bigrams(thumb), bigrams(title)
    ratio = len(hb & tb) / len(hb) if hb else 0.0
    print(f"겹치는 말: {', '.join(sorted(common)) or '없음'}")
    print(f"글자 묶음 겹침 비율: {ratio:.0%}")
    if ratio > 0.4 or len(common) >= 2:
        warn.append("제목과 썸네일이 같은 말을 반복해요. 썸네일은 감정·장면, 제목은 정보로 나눠 주세요.")

    print("\n판정: " + ("통과" if not warn else "고칠 것 있음"))
    for w in warn:
        print(f"  - {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
