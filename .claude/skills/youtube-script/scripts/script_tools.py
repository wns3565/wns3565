#!/usr/bin/env python3
"""한국어 대본 도구.

사용법:
  python3 script_tools.py length 대본.txt [--rate 330]
      공백·문장부호를 뺀 음절 수로 읽는 시간을 계산한다.
  python3 script_tools.py hook "첫 문장"
      첫 문장(후킹)을 10점 만점으로 점검한다.

영어 도구처럼 '단어 수'를 세지 않는다. 한국어 문장을 0단어로 읽는 문제를 피하려고
한글 음절을 직접 센다. 숫자와 영어는 읽는 소리 길이로 대략 바꿔 센다.
"""
import re
import sys

HANGUL = re.compile(r"[가-힣]")
DIGITS = re.compile(r"\d+")
LATIN = re.compile(r"[A-Za-z]+")


def syllables(text: str) -> int:
    """읽을 때의 음절 수 추정."""
    n = len(HANGUL.findall(text))
    # 숫자: 자릿수마다 약 1.5음절 ("12" → 십이 = 2, "2026" → 이천이십육 = 5)
    for d in DIGITS.findall(text):
        n += max(1, round(len(d) * 1.5))
    # 영어: 글자 2개당 약 1음절, 최소 1 (대략값)
    for w in LATIN.findall(text):
        n += max(1, round(len(w) / 2))
    return n


def strip_stage_notes(text: str) -> str:
    """[화면] 메모, 마크다운 제목, 타임코드 줄은 읽지 않으므로 뺀다."""
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("[화면]") or s.startswith("[가정]"):
            continue
        s = re.sub(r"\[[^\]]*\]", "", s)  # 줄 안의 [메모]
        s = re.sub(r"^대사\s*[:：]\s*", "", s)
        out.append(s)
    return "\n".join(out)


def cmd_length(path: str, rate: int) -> None:
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    spoken = strip_stage_notes(raw)
    n = syllables(spoken)
    secs = n / rate * 60
    m, s = divmod(round(secs), 60)
    sentences = [x for x in re.split(r"[.!?。…\n]+", spoken) if x.strip()]
    long_ones = [x.strip() for x in sentences if syllables(x) > 50]
    print(f"읽는 음절 수: {n}")
    print(f"속도: 1분 {rate}음절")
    print(f"예상 길이: {m}분 {s}초")
    print(f"문장 수: {len(sentences)}")
    if long_ones:
        print(f"50음절 넘는 문장 {len(long_ones)}개 (나누기 권장):")
        for x in long_ones[:10]:
            print(f"  - {x[:60]}{'…' if len(x) > 60 else ''}")


NUM_WORDS = re.compile(r"\d|한 |두 |세 |네 |다섯|열 |백|천|만 |억|퍼센트|배")
QUESTION = re.compile(r"\?|까요|나요|세요\?|ㄹ까")
CONTRAST = re.compile(r"사실|그런데|근데|하지만|아니라|vs|대신|반대로|오히려|의외")
STAKES = re.compile(r"절대|하지 마|손해|버리|위험|망|실수|후회|놓치")
YOU = re.compile(r"여러분|당신|세요|지금|아직도|혹시")
GREETING = re.compile(r"^\s*(안녕하세요|안녕|반갑습니다|여러분 안녕)")


def cmd_hook(text: str) -> None:
    n = syllables(text)
    score = 0
    notes = []
    if n <= 25:
        score += 4
        notes.append(f"길이 좋음({n}음절)")
    elif n <= 40:
        score += 3
        notes.append(f"길이 괜찮음({n}음절)")
    else:
        notes.append(f"너무 김({n}음절, 40 이하로)")
    for pat, pts, label in [
        (NUM_WORDS, 2, "숫자"),
        (QUESTION, 1, "질문"),
        (CONTRAST, 1, "대비·반전"),
        (STAKES, 1, "손해·경고"),
        (YOU, 1, "시청자 지목"),
    ]:
        if pat.search(text):
            score += pts
            notes.append(f"+{label}")
    if GREETING.search(text):
        score -= 3
        notes.append("인사로 시작(-3): 인사는 후킹 뒤로")
    score = max(0, min(10, score))
    print(f"점수: {score}/10")
    print("근거: " + ", ".join(notes))


def main(argv):
    if len(argv) < 3 or argv[1] not in ("length", "hook"):
        print(__doc__)
        return 1
    if argv[1] == "length":
        rate = 330
        if "--rate" in argv:
            rate = int(argv[argv.index("--rate") + 1])
        cmd_length(argv[2], rate)
    else:
        cmd_hook(" ".join(argv[2:]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
