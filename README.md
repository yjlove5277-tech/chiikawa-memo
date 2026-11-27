# 🌱 치이카와 올인원 메모지 (memo)

치이카와 · 하치와레 · 우사기가 풀밭에 모인 일러스트를 그대로 누끼 떠서 만든
**윈도우 데스크톱 메모 위젯**입니다. 메모 · 할 일 · 캘린더 · 디데이를 한 창에서 쓰고,
바탕화면 어디에나 띄워 둘 수 있어요.

![메모 모드](preview_memo_mode.png)

## ✨ 기능

| 구분 | 내용 |
| --- | --- |
| 창 | 프레임리스 · 둥근 모서리 · 반투명, 헤더 드래그 이동, 우하단 그립으로 크기 조절, 접기(롤업) |
| 헤더 | 치이카와 얼굴 아이콘 · `memo` · 📌 항상 위 고정 · 투명도 슬라이더(60~100%) · 새 메모(+) · 접기 · 닫기(트레이로) |
| 메모 | 자유 입력, 글자 크기 조절(A-/A+), 테마 3종(세이지그린 / 스노우화이트 / 코랄가든), 복사·붙여넣기 |
| 할 일 | 항목 추가·삭제, 체크하면 취소선, 상단에 `3 / 5 완료` 진행률 바 |
| 캘린더 | 월간 달력(이전/다음 달, 오늘 강조, 토·일 색 구분), 날짜를 누르면 그날의 한 줄 메모 입력·수정·삭제, 메모가 있는 날짜엔 작은 꽃 표시 |
| 디데이 | D-Day 자동 계산(D-12 / D-DAY / D+3), 날짜·시간 알림, 시간이 되면 치이카와 알림 팝업 |
| 캐릭터 | 우하단 캐릭터를 누르면 치이카와 → 하치와레 → 우사기 순서로 바뀜 |
| 저장 | `%APPDATA%\ChiikawaMemo\data.json` — 입력은 750ms 디바운스, 구조 변경·드래그·테마 변경은 즉시 저장 |
| 트레이 | 아이콘 더블클릭으로 복원, 우클릭 메뉴(열기 / 새 메모 / 종료), 닫아도 트레이에 남음 |
| 다중 창 | `+` 버튼으로 메모 창을 여러 개 띄우고 각각 따로 저장 |

### 색상
- 세이지그린 `#D9E7C4` · `#DFEBCB` (풀밭 프레임)
- 순백 `#FFFFFF` (에디터 영역)
- 코랄 핑크 `#EE7A6A` · `#F69EA0` (포인트)
- 딥 포레스트브라운 `#3C4231` (본문 글자)

> 누런 버터·아이보리 톤은 쓰지 않았습니다.

## 🖼 미리보기

| | |
| --- | --- |
| 기본 메모 모드 | `preview_memo_mode.png` |
| 할 일 + 캘린더 | `preview_checklist_mode.png` |
| 노트북 바탕화면에 띄운 모습 | `preview_desktop_feel.png` |
| 블로그 썸네일 (1000×1000) | `blog_thumb_chiikawa_memo.png` |
| 설치·실행 가이드 (1200×900) | `blog_guide_chiikawa_memo.png` |

## 🚀 실행 (개발)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 📦 윈도우 .exe 빌드

### 1) GitHub Actions (권장)
이 저장소를 GitHub에 올리면 `.github/workflows/build-exe.yml` 이 자동으로 빌드합니다.

- **main 브랜치에 push** → Actions Artifact `ChiikawaMemo-windows-x64` 에서 내려받기
- **`v1.0.0` 태그 push** 또는 **Actions 탭에서 Run workflow** → GitHub Release 에 `.exe` 첨부
- 아티팩트·릴리스 파일명은 처음부터 `ChiikawaMemo-windows-x64.exe` 로 만듭니다.
  (한글 파일명으로 올리면 Release 첨부에서 `_._.exe` 처럼 깨지는 경우가 있어 영문 이름을 씁니다.)

### 2) 내 PC에서 직접 빌드

```bat
pyinstaller --noconfirm --clean --onefile --windowed ^
  --icon=assets/app_icon.ico ^
  --add-data "assets;assets" ^
  --name "ChiikawaMemo" main.py
ren dist\ChiikawaMemo.exe ChiikawaMemo-windows-x64.exe
```

## 🧪 검증

```bash
python -m py_compile main.py
QT_QPA_PLATFORM=offscreen python3 tools/selftest.py     # 기능 65개 항목
QT_QPA_PLATFORM=offscreen python3 tools/render_previews.py  # 미리보기 3장
QT_QPA_PLATFORM=offscreen python3 tools/make_blog_images.py # 블로그 이미지 2장
```

`tools/` 구성

| 파일 | 역할 |
| --- | --- |
| `cutout_characters.py` | 원본 사진에서 치이카와·하치와레·우사기·꽃·나비 누끼 추출 + `app_icon.ico` 생성 |
| `draw_patterns.py` | 배경 패턴(꽃·데이지·클로버·잎·반짝이) 생성 |
| `selftest.py` | 헤드리스 기능 점검(메모·할 일·캘린더·디데이·저장·복원) |
| `render_previews.py` | 실제 위젯을 offscreen 렌더해 미리보기 3장 합성 |
| `make_blog_images.py` | 블로그 썸네일·가이드 이미지 생성(글자 잘림 자동 확인) |

## 📁 데이터

- 저장 위치: `%APPDATA%\ChiikawaMemo\data.json`
- 메모·할 일·캘린더 메모·디데이·테마·투명도·창 위치가 함께 저장됩니다.
- 파일을 지우면 다음 실행 때 기본값으로 시작합니다.

## ⚠️ 참고

- 인터넷 연결 없이 동작합니다(알림·저장 모두 로컬).
- SmartScreen 경고가 뜨면 **추가 정보 → 실행**을 누르면 됩니다(서명 없는 실행 파일).
