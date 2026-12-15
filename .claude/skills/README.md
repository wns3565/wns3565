# 유튜브 에이전트 스킬 11가지 (한국어판)

유튜브 작업을 돕는 클로드 스킬 모음입니다. 처음부터 한국어 기준으로 만들었습니다.
- 분량은 단어 수가 아니라 음절 수로 계산합니다(1분 약 330음절).
- 제목과 썸네일의 겹침은 조사를 떼고 비교합니다.
- 컷 편집표는 "음", "어", "그니까" 같은 군말과 다시 말한 부분을 찾습니다.

스킬은 글과 표만 만들어 줍니다. **영상 업로드, 제목 변경, 댓글 게시는 직접 하세요.**

## 스킬 목록

| 폴더 | 이름 | 이렇게 말하면 써요 | 도구 |
|------|------|-------------------|------|
| `youtube-script` | 🎬 대본 | "유튜브 대본 써 줘" | 길이 계산, 후킹 점수 |
| `youtube-retention` | 📉 이탈 분석 | "시청 지속 시간 그래프 봐 줘" | 급락 구간 찾기(CSV) |
| `youtube-competitors` | 🔥 경쟁 채널 | "경쟁 채널에서 잘 터진 영상 찾아 줘" | 아웃라이어 배수 계산 |
| `youtube-title-thumbnail` | 제목·썸네일 | "제목이랑 썸네일 문구 지어 줘" | 길이·겹침 검사 |
| `youtube-comments` | 댓글 | "댓글 정리하고 답글 써 줘" | — |
| `youtube-upload-plan` | 업로드 계획 | "이번 주 업로드 계획 짜 줘" | — |
| `youtube-shorts` | 쇼츠 | "이 영상에서 쇼츠 구간 뽑아 줘" | 자막 문장 묶기 |
| `youtube-cut-list` | 컷 편집표 | "자막 보고 자를 곳 찾아 줘" | 군말·말 고침·침묵 찾기 |
| `youtube-chapters` | 챕터 | "챕터 만들어 줘" | 유튜브 챕터 규칙 검사 |
| `youtube-description-tags` | 설명란·태그 | "설명란이랑 태그 써 줘" | 글자 수 한도 검사 |
| `youtube-channel-audit` | 채널 점검 | "내 채널 점검해 줘" | — |

도구는 파이썬 3 표준 라이브러리만 씁니다(따로 설치할 것 없음).

## 설치

### 클로드 코드 (Code 탭, 터미널)
이 저장소를 열면 `.claude/skills/` 안의 스킬이 자동으로 잡힙니다.
다른 프로젝트에서도 쓰려면 폴더 11개를 `~/.claude/skills/`에 복사하세요.

### 클로드 앱·웹 (claude.ai)
1. 스킬 폴더 하나를 통째로 zip으로 압축합니다(예: `youtube-script.zip`, 안에 `youtube-script/SKILL.md`가 있어야 함).
2. 설정 → 기능(Capabilities) → 스킬에서 업로드합니다.
3. 11개 모두 같은 방법으로 올립니다.

각 스킬은 다른 스킬 파일 없이 혼자 동작하도록 만들었습니다.

## 내 말투 파일
`youtube-script/voice-template.md`를 복사해 작업 폴더 맨 위에 `youtube-voice.md`로 저장하고 채우세요.
대본·제목·답글·설명란 스킬이 이 파일을 읽어 말투를 맞춥니다.

## 도구 직접 실행 예시
```bash
python3 .claude/skills/youtube-script/scripts/script_tools.py length 대본.txt
python3 .claude/skills/youtube-script/scripts/script_tools.py hook "한 달 식비 12만 원, 배달은 한 번도 안 했어요."
python3 .claude/skills/youtube-cut-list/scripts/find_cuts.py 촬영본.srt --csv 편집표.csv
python3 .claude/skills/youtube-chapters/scripts/validate_chapters.py 챕터.txt --length 12:34
python3 .claude/skills/youtube-competitors/scripts/outliers.py 영상목록.csv
```
