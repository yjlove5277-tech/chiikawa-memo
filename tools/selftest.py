"""
헤드리스 기능 점검 (윈도우 없이도 앱 로직 검증)
실행: QT_QPA_PLATFORM=offscreen python3 tools/selftest.py
"""
import json
import os
import sys
import tempfile
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
TMP = tempfile.mkdtemp(prefix="chiikawa-test-")
os.environ["APPDATA"] = TMP

import main as m  # noqa: E402

ok = []
fail = []


def check(name, cond, extra=""):
    (ok if cond else fail).append(name)
    print(("  ✓ " if cond else "  ✗ ") + name + ("  " + str(extra) if extra else ""))


app = m.App(["selftest"])
ctrl = app.notes[0]
check("앱 시작 · 메모 창 1개", len(app.notes) == 1)
check("기본 테마 = 세이지그린", ctrl.state["theme"] == "sage")
check("헤더 타이틀 = memo", ctrl.title.text() == "memo", ctrl.title.text())
check("서브 타이틀 = CHIIKAWA · ALL IN ONE", "CHIIKAWA" in ctrl.subtitle.text(), ctrl.subtitle.text())
check("기본 탭 = 메모", ctrl.stack.currentIndex() == 0)
check("탭 4개 (메모·할 일·캘린더·디데이)", len(ctrl.tab_buttons) == 4,
      [b.text() for b in ctrl.tab_buttons])
check("기본 창 크기 420x612", (ctrl.width(), ctrl.height()) == (420, 612), str(ctrl.size()))
check("기본 캐릭터 = 치이카와", ctrl.state.get("char") == "chiikawa")
check("캐릭터 3종 에셋 로드", all(not pm.isNull() for pm in ctrl.pm_chars.values()),
      list(ctrl.pm_chars))

# --- 메모 저장 ---
ctrl.memo.setPlainText("테스트 메모입니다.")
app.qapp.processEvents()
st = ctrl.to_state()
check("메모 텍스트 반영", st["memo"]["text"] == "테스트 메모입니다.")

# --- 글자 크기 ---
before = ctrl.memo.font().pointSizeF()
ctrl._change_font(+1)
check("글자 크기 +1", ctrl.memo.font().pointSizeF() == before + 1)
ctrl._change_font(-1)
check("글자 크기 -1 복귀", ctrl.memo.font().pointSizeF() == before)

# --- 테마 전환 ---
check("테마 3종 정의", len(m.THEME_ORDER) == 3, m.THEME_ORDER)
for key in m.THEME_ORDER:
    ctrl._set_theme(key)
    check(f"테마 전환 {key}", ctrl.state["theme"] == key and ctrl.container.theme is m.THEMES[key])
ctrl._set_theme("sage")

# --- 캐릭터 전환 ---
ctrl._cycle_char()
check("캐릭터 전환 → 하치와레", ctrl.state["char"] == "hachiware", ctrl.state["char"])
ctrl._cycle_char()
ctrl._cycle_char()
check("캐릭터 3종 순환 복귀", ctrl.state["char"] == "chiikawa", ctrl.state["char"])

# --- 할 일 ---
ctrl.add_todo("첫 번째 할 일")
ctrl.add_todo("두 번째 할 일")
check("할 일 2개 추가", len(ctrl.state["todos"]) == 2)
rows = ctrl.todo_holder.findChildren(m.TodoRow)
check("할 일 행 위젯 렌더", len(rows) == 2, f"rows={len(rows)}")
rows[0].check.setChecked(True)
app.qapp.processEvents()
check("체크 완료 반영", ctrl.state["todos"][0]["done"] is True)
check("진행률 문구", ctrl.todo_label.text() == "1 / 2 완료", ctrl.todo_label.text())
check("취소선 색상 적용", m.TEXT_MUTED in rows[0].edit.styleSheet(), rows[0].edit.styleSheet())
check("진행률 바 비율", abs(ctrl.todo_bar._ratio - 0.5) < 0.01, ctrl.todo_bar._ratio)
ctrl._remove_todo(ctrl.state["todos"][1]["id"])
check("할 일 삭제", len(ctrl.state["todos"]) == 1)

# --- 캘린더 ---
cal = ctrl.calendar_page
today = date.today()
check("캘린더 기본 표시 월 = 이번 달",
      (cal.year, cal.month) == (today.year, today.month), f"{cal.year}-{cal.month}")
check("캘린더 셀 42칸", len(cal.cells) == 42)
check("월 라벨", cal.month_label.text() == f"{today.year}년 {today.month}월", cal.month_label.text())
check("요일 머리 7칸", len(cal.weekday_labels) == 7)
check("오늘 칸 강조", any(c.is_today and c.day == today for c in cal.cells))

# 날짜 선택 + 메모 저장
target = today + timedelta(days=2)
cal.select_date(target)
app.qapp.processEvents()
check("날짜 선택 반영", cal.selected == target)
check("선택 날짜 라벨", f"{target.month}월 {target.day}일" in cal.day_label.text(), cal.day_label.text())
cal.note_input.setText("치과 예약 15:00")
cal._on_text("치과 예약 15:00")
app.qapp.processEvents()
iso = target.isoformat()
check("캘린더 메모 저장", ctrl.state["calendar_notes"].get(iso) == "치과 예약 15:00",
      ctrl.state["calendar_notes"])
check("메모 있는 날짜 표시", any(c.day == target and c.has_note for c in cal.cells))
check("지우기 버튼 활성", cal.btn_clear.isEnabled())

# 다른 날짜로 이동하면 입력창이 비워진다
cal.select_date(today)
app.qapp.processEvents()
check("다른 날짜 선택 시 입력창 초기화", cal.note_input.text() == "", cal.note_input.text())

# 다시 돌아오면 저장한 내용이 복원된다
cal.select_date(target)
check("날짜 재선택 시 내용 복원", cal.note_input.text() == "치과 예약 15:00", cal.note_input.text())

# 월 이동
cal.shift_month(1)
nxt = (today.replace(day=1) + timedelta(days=32))
check("다음 달 이동", (cal.year, cal.month) == (nxt.year, nxt.month), f"{cal.year}-{cal.month}")
cal.shift_month(-1)
check("이전 달 복귀", (cal.year, cal.month) == (today.year, today.month))
cal.goto_today()
check("오늘로 이동", cal.selected == today and (cal.year, cal.month) == (today.year, today.month))

# 지우기
cal.select_date(target)
cal.clear_note()
app.qapp.processEvents()
check("메모 지우기", iso not in ctrl.state["calendar_notes"])
check("지운 날짜 표시 해제", not any(c.day == target and c.has_note for c in cal.cells))

# 다시 하나 넣어 저장 검증에 사용
cal.select_date(target)
cal.note_input.setText("치과 예약 15:00")
cal._on_text("치과 예약 15:00")

# --- 디데이 ---
ctrl.state["ddays"].append(
    {"id": "d1", "label": "테스트 디데이", "date": today.strftime("%Y-%m-%d"),
     "alarm": "00:00", "notified": ""}
)
future = today + timedelta(days=34)
ctrl.state["ddays"].append({"id": "d2", "label": "미래", "date": future.isoformat(),
                            "alarm": "", "notified": ""})
ctrl._rebuild_ddays()
rows = ctrl.dday_holder.findChildren(m.DDayRow)
check("디데이 행 2개", len(rows) == 2, f"rows={len(rows)}")
toast = ctrl.check_alarms()
check("시간 알림 트리거", toast is not None)
check("알림 중복 방지", ctrl.check_alarms() is None)
labels = [lab.text() for lab in ctrl.dday_holder.findChildren(m.QLabel)]
check("D-DAY 표기", "D-DAY" in labels, str(labels))
check("D-34 표기", "D-34" in labels, str(labels))

# --- 투명도 / 핀 / 롤업 ---
ctrl.opacity.setValue(75)
app.qapp.processEvents()
check("투명도 75% 적용", abs(ctrl.windowOpacity() - 0.75) < 0.01, f"{ctrl.windowOpacity():.2f}")
check("투명도 상태 저장", ctrl.state["opacity"] == 75)
h = ctrl.height()
ctrl.toggle_roll()
app.qapp.processEvents()
check("롤업(접기)", ctrl.height() < h and ctrl.body.isVisible() is False)
ctrl.toggle_roll()
app.qapp.processEvents()
check("롤업 해제", ctrl.height() == h)
ctrl.btn_pin.setChecked(False)
app.qapp.processEvents()
check("항상 위 고정 해제", ctrl.state["always_on_top"] is False)
ctrl.btn_pin.setChecked(True)

# --- 탭 이동 ---
ctrl.tab_buttons[2].setChecked(True)
ctrl.stack.setCurrentIndex(2)
check("캘린더 탭 표시", ctrl.stack.currentIndex() == 2 and ctrl.to_state()["tab"] == "calendar")

# --- 저장 / 재시작 복원 ---
ctrl.add_todo("저장 확인용")
app.store.save_now()
data_path = m.DATA_FILE
saved = json.load(open(data_path, encoding="utf-8"))
check("data.json 생성", os.path.exists(data_path), data_path)
check("저장된 노트 1개", len(saved["notes"]) == 1)
check("저장된 할 일 2개", len(saved["notes"][0]["todos"]) == 2, str(len(saved["notes"][0]["todos"])))
check("저장된 테마", saved["notes"][0]["theme"] == "sage")
check("저장된 캘린더 메모", saved["notes"][0]["calendar_notes"].get(iso) == "치과 예약 15:00",
      str(saved["notes"][0].get("calendar_notes")))
check("저장된 캘린더 월", saved["notes"][0]["calendar_month"] == f"{today.year:04d}-{today.month:02d}",
      str(saved["notes"][0].get("calendar_month")))

ctrl2_store = m.Store(data_path)
notes = ctrl2_store.data()["notes"]
check("복원 가능한 상태", bool(notes) and notes[0]["memo"]["text"] == "테스트 메모입니다.")
check("복원된 캘린더 메모", notes[0]["calendar_notes"].get(iso) == "치과 예약 15:00")

# --- 새 메모 창 ---
n0 = len(app.notes)
app.create_note()
check("새 메모 창 추가", len(app.notes) == n0 + 1)
check("새 창 고유 id", app.notes[0].state["id"] != app.notes[1].state["id"])
app.hide_note(app.notes[1].state["id"])
check("트레이로 숨김", app.notes[1].isVisible() is False)
app.show_all()
check("다시 열기", app.notes[1].isVisible() is True)

print("  · 트레이 지원:", m.QSystemTrayIcon.isSystemTrayAvailable())

print()
print(f"통과 {len(ok)} · 실패 {len(fail)}")
if fail:
    print("실패 항목:", fail)
sys.exit(1 if fail else 0)
