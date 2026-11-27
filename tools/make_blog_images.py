"""
블로그 공유용 이미지 2장 생성
  blog_thumb_chiikawa_memo.png  1000x1000  썸네일
  blog_guide_chiikawa_memo.png  1200x900   설치·실행 가이드

· 배경은 파스텔 세이지그린·화이트만 사용 (글자 뒤에 다른 그림이 비치지 않게 여백 확보)
· 모든 문구는 실제 폰트로 측정해 잘림이 없는지 확인한다
실행: LD_LIBRARY_PATH=<syslibs> QT_QPA_PLATFORM=offscreen python3 tools/make_blog_images.py
"""
import json
import os
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("APPDATA", os.path.join(ROOT, ".preview_appdata"))
os.makedirs(os.environ["APPDATA"], exist_ok=True)

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QPixmap  # noqa: E402

import main as app_main  # noqa: E402

FONT_PATH = next((p for p in (
    "/workspace/assets/fonts/NotoSansKR-VF.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
) if os.path.exists(p)), None)
OUT = ROOT
WARN = []

INK = (60, 66, 49, 255)
CORAL = (238, 122, 106, 255)
MUTED = (118, 128, 95, 255)
SAGE_DEEP = (94, 112, 71, 255)
PALE = (156, 173, 133, 255)


def font(size, weight="Regular"):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:  # noqa: BLE001
        pass
    return f


def rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def text_in(d, xy, text, f, fill, max_right=None, name=""):
    """글자를 그리고, 오른쪽으로 넘치면 기록해 둔다(잘림 확인용)"""
    d.text(xy, text, font=f, fill=fill)
    box = d.textbbox(xy, text, font=f)
    if max_right is not None and box[2] > max_right:
        WARN.append(f"{name or text[:12]}: {box[2]} > {max_right}")
    return box


def wrap(d, text, f, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textbbox((0, 0), t, font=f)[2] <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------
# 위젯 렌더
# --------------------------------------------------------------------------
TODAY = date.today()
MEMO_TEXT = """12월 일정 정리

· 다이어리 꾸미기 소품 사기
· 주간 할 일 3개만 골라 두기
· 겨울 산책 코스 정해 보기

오늘도 포근하게, 하나씩 :)"""
TODOS = [("12월 일정 정리", True), ("다이어리 꾸미기", True),
         ("주간 할 일 정리", True), ("겨울 산책 다녀오기", False)]
CAL = {
    (TODAY - timedelta(days=2)).isoformat(): "다이어리 표지 시안",
    (TODAY + timedelta(days=1)).isoformat(): "친구랑 브런치 11시",
    (TODAY + timedelta(days=5)).isoformat(): "12월 다이어리 시작",
    (TODAY + timedelta(days=11)).isoformat(): "겨울 산책 코스 정하기",
}


def seed(tab="memo", theme="sage", char="chiikawa", size=(420, 612), opacity=100):
    return {
        "id": f"blog-{tab}-{theme}",
        "title": "memo",
        "geometry": None,
        "opacity": opacity,
        "always_on_top": True,
        "rolled": False,
        "theme": theme,
        "tab": tab,
        "char": char,
        "memo": {"text": MEMO_TEXT, "font_size": 12},
        "todos": [{"id": f"t{i}", "text": t, "done": d} for i, (t, d) in enumerate(TODOS)],
        "ddays": [],
        "calendar_notes": dict(CAL),
        "calendar_month": f"{TODAY.year:04d}-{TODAY.month:02d}",
    }


TMPDATA = os.path.join(os.environ["APPDATA"], "ChiikawaMemo")
os.makedirs(TMPDATA, exist_ok=True)
with open(os.path.join(TMPDATA, "data.json"), "w", encoding="utf-8") as f:
    json.dump({"version": 1, "notes": [seed()]}, f, ensure_ascii=False)

app = app_main.App(["shots"])
_ctrl = app.notes[0]


def shot(state, size=(420, 612), scale=1.0, dpr=2):
    w = app_main.NoteWidget(state, app.store, app)
    w.resize(*size)
    w.setWindowOpacity(state.get("opacity", 100) / 100)
    w.show()
    app.qapp.processEvents()
    app.qapp.processEvents()
    pm = QPixmap(w.size() * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.transparent)
    w.render(pm)
    path = os.path.join(ROOT, ".preview_cache", f"_blog_{state['theme']}_{state['tab']}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pm.save(path)
    im = Image.open(path).convert("RGBA").resize((size[0], size[1]), Image.LANCZOS)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    w.hide()
    return im


# --------------------------------------------------------------------------
# 배경·장식
# --------------------------------------------------------------------------
def pastel_bg(W, H, top="F8FCEF", bottom="CFE1B2", tile_alpha=0.22, tile_scale=0.8):
    base = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(base)
    c1, c2 = rgba(top)[:3], rgba(bottom)[:3]
    for y in range(H):
        t = (y / H) ** 1.04
        d.line([(0, y), (W, y)], fill=tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    # 위쪽이 살짝 밝아지는 세로 방향 광 (원형 광은 경계가 보여 얼룩처럼 보인다)
    veil = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, 1.0 - (y / (0.62 * H)))
        veil.putpixel((0, y), int(74 * (t ** 1.5)))
    white = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    white.putalpha(veil.resize((W, H)))
    base = Image.alpha_composite(base.convert("RGBA"), white)
    tile_path = os.path.join(ROOT, "assets", "pattern", "tile_soft.png")
    if os.path.exists(tile_path):
        tile = Image.open(tile_path).convert("RGBA")
        tile = tile.resize((int(tile.width * tile_scale), int(tile.height * tile_scale)),
                           Image.LANCZOS)
        tile.putalpha(tile.split()[3].point(lambda v: int(v * tile_alpha)))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for y in range(-tile.height, H + tile.height, tile.height):
            for x in range(-tile.width, W + tile.width, tile.width):
                layer.alpha_composite(tile, (x, y))
        base = Image.alpha_composite(base, layer)
    return base


def soft_shadow(size, radius=26, blur=26, alpha=70, offset=(0, 14), color=(96, 120, 72)):
    w, h = size
    pad = blur * 3
    sh = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius,
                                         fill=color + (alpha,))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return sh, (offset[0] - pad, offset[1] - pad)


def paste_shot(base, img, pos, radius=28, blur=26, alpha=70, offset=(0, 16)):
    sh, off = soft_shadow(img.size, radius=radius, blur=blur, alpha=alpha, offset=offset)
    base.alpha_composite(sh, (pos[0] + off[0], pos[1] + off[1]))
    base.alpha_composite(img, pos)


def sticker(base, name, xy, height, alpha=1.0):
    p = os.path.join(ROOT, "assets", name)
    if not os.path.exists(p):
        return
    im = Image.open(p).convert("RGBA")
    r = height / im.height
    im = im.resize((max(1, int(im.width * r)), height), Image.LANCZOS)
    if alpha < 1.0:
        im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    base.alpha_composite(im, xy)


def chip(d, xy, label, f, fg=(255, 255, 255, 255), bg=CORAL, pad=(16, 8), radius=None):
    box = d.textbbox((0, 0), label, font=f)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = xy
    r = radius if radius is not None else (h + pad[1] * 2) // 2 + 2
    d.rounded_rectangle([x, y, x + w + pad[0] * 2, y + h + pad[1] * 2], radius=r, fill=bg)
    d.text((x + pad[0] - box[0], y + pad[1] - box[1]), label, font=f, fill=fg)
    return w + pad[0] * 2


# --------------------------------------------------------------------------
# 1. 썸네일 1000x1000
# --------------------------------------------------------------------------
def make_thumb():
    W = H = 1000
    bg = pastel_bg(W, H)

    sticker(bg, "butterfly.png", (846, 54), 74, 0.95)
    sticker(bg, "bloom_pink.png", (74, 906), 62, 0.9)
    sticker(bg, "bloom_white.png", (886, 902), 50, 0.9)
    sticker(bg, "bloom_tiny.png", (930, 322), 26, 0.7)

    d = ImageDraw.Draw(bg)
    text_in(d, (64, 58), "CHIIKAWA  ·  ALL IN ONE  MEMO", font(17, "Bold"), PALE, 940, "kicker")
    text_in(d, (62, 84), "치이카와 올인원 메모지", font(58, "Bold"), INK, 900, "title")
    text_in(d, (66, 168), "메모 · 할 일 · 캘린더 · 디데이를 한 창에", font(23, "Medium"), MUTED, 940,
            "sub")
    text_in(d, (66, 206), "윈도우 데스크톱 위젯 · 자동 저장 · 3가지 테마", font(18), PALE, 940,
            "sub2")

    # 캐릭터 3총사
    trio = Image.open(os.path.join(ROOT, "assets", "trio.png")).convert("RGBA")
    th = 180
    trio = trio.resize((int(trio.width * th / trio.height), th), Image.LANCZOS)
    bg.alpha_composite(trio, ((W - trio.width) // 2 + 18, 224))

    # 앱 화면
    memo = shot(seed(tab="memo"), scale=0.72)
    paste_shot(bg, memo, ((W - memo.width) // 2 + 6, 432), radius=30, blur=30, alpha=70,
               offset=(0, 18))

    # 기능 칩
    d = ImageDraw.Draw(bg)
    f = font(19, "Bold")
    labels = ["메모", "할 일", "캘린더", "디데이"]
    widths = [d.textbbox((0, 0), t, font=f)[2] + 34 for t in labels]
    total = sum(widths) + 10 * (len(labels) - 1)
    x = (W - total) // 2
    y = 878
    for i, t in enumerate(labels):
        chip(d, (x, y), t, f, fg=(255, 255, 255, 255), bg=CORAL if i % 2 == 0 else SAGE_DEEP,
             pad=(17, 8))
        x += widths[i] + 10

    # 무료 배포 배지
    fb = font(17, "Bold")
    label = "윈도우 무료 배포"
    bw = d.textbbox((0, 0), label, font=fb)[2] + 40
    d.rounded_rectangle([(W - bw) // 2, 928, (W + bw) // 2, 968], radius=20,
                        fill=(255, 255, 255, 235), outline=(206, 222, 183, 255), width=2)
    box = d.textbbox((0, 0), label, font=fb)
    d.text(((W - box[2]) // 2, 928 + 20 - box[1] // 2 - 2), label, font=fb, fill=SAGE_DEEP)

    bg.convert("RGB").save(os.path.join(OUT, "blog_thumb_chiikawa_memo.png"))
    print("saved blog_thumb_chiikawa_memo.png")


# --------------------------------------------------------------------------
# 2. 설치·실행 가이드 1200x900
# --------------------------------------------------------------------------
def make_guide():
    W, H = 1200, 900
    bg = pastel_bg(W, H, top="F8FCEF", bottom="D3E3B8", tile_alpha=0.18, tile_scale=0.72)
    sticker(bg, "bloom_pink.png", (1128, 66), 54, 0.85)
    sticker(bg, "butterfly.png", (26, 796), 62, 0.85)

    d = ImageDraw.Draw(bg)
    text_in(d, (64, 52), "HOW TO RUN", font(15, "Bold"), PALE, 560, "kicker")
    text_in(d, (62, 76), "설치하고 바로 쓰는 4단계", font(38, "Bold"), INK, 620, "title")
    text_in(d, (64, 132), "윈도우 PC · 설치 없이 실행 파일만 받으면 끝", font(17), MUTED, 640, "sub")

    steps = [
        ("①", "내려받기", "Releases에서 ChiikawaMemo-windows-x64.exe 파일을 받아요."),
        ("②", "실행", "원하는 폴더에 두고 더블클릭하면 바로 창이 떠요."),
        ("③", "SmartScreen", "‘Windows의 PC 보호’가 뜨면 추가 정보 → 실행을 눌러 주세요."),
        ("④", "트레이에 상주", "창을 닫아도 트레이에 남아요. 아이콘 더블클릭으로 다시 열기."),
    ]
    y = 200
    for num, head, body in steps:
        d.ellipse([64, y, 100, y + 36], fill=CORAL)
        nf = font(19, "Bold")
        nb = d.textbbox((0, 0), num, font=nf)
        d.text((82 - (nb[2] - nb[0]) / 2 - nb[0], y + 18 - (nb[3] - nb[1]) / 2 - nb[1] - 1),
               num, font=nf, fill=(255, 255, 255, 255))
        text_in(d, (114, y - 3), head, font(20, "Bold"), INK, 640, f"step{num}-head")
        lines = wrap(d, body, font(15), 470)
        ly = y + 26
        for ln in lines:
            text_in(d, (114, ly), ln, font(15), MUTED, 640, f"step{num}-body")
            ly += 22
        y = ly + 20

    # TIP
    text_in(d, (66, 470), "TIP", font(13, "Bold"), PALE, 600, "tip-kicker")
    tip_lines = wrap(d, "설치 프로그램이 없어서 실행 파일 하나만 있으면 돼요. "
                        "폴더째 옮겨도 설정은 그대로 남습니다.", font(15), 520)
    ty = 494
    for ln in tip_lines:
        text_in(d, (66, ty), ln, font(15), MUTED, 620, "tip")
        ty += 23

    # 안내 박스
    box_top = 672
    d.rounded_rectangle([62, box_top, 620, box_top + 118], radius=22, fill=(255, 255, 255, 232),
                        outline=(213, 227, 190, 255), width=2)
    text_in(d, (86, box_top + 18), "설정은 자동으로 저장돼요", font(17, "Bold"), INK, 600, "box-head")
    text_in(d, (86, box_top + 48), r"%APPDATA%\ChiikawaMemo\data.json", font(14, "Bold"),
            SAGE_DEEP, 600, "box-path")
    text_in(d, (86, box_top + 76), "메모·할 일·캘린더·디데이·테마·투명도까지 그대로 복원됩니다.",
            font(13), MUTED, 606, "box-body")

    # 앱 화면 2장
    memo = shot(seed(tab="memo"), scale=0.62)
    paste_shot(bg, memo, (664, 92), radius=28, blur=26, alpha=65, offset=(0, 16))
    cal = shot(seed(tab="calendar", theme="snow", char="hachiware"), scale=0.58)
    paste_shot(bg, cal, (952, 262), radius=26, blur=24, alpha=58, offset=(0, 14))

    d = ImageDraw.Draw(bg)
    text_in(d, (664, 92 + memo.height + 14), "실행하면 이 창이 바로 떠요", font(13, "Bold"), MUTED,
            960, "cap1")

    # 오른쪽 아래 캐릭터
    trio = Image.open(os.path.join(ROOT, "assets", "trio.png")).convert("RGBA")
    th = 138
    trio = trio.resize((int(trio.width * th / trio.height), th), Image.LANCZOS)
    bg.alpha_composite(trio, (W - trio.width - 40, H - th - 28))

    bg.convert("RGB").save(os.path.join(OUT, "blog_guide_chiikawa_memo.png"))
    print("saved blog_guide_chiikawa_memo.png")


make_thumb()
make_guide()
if WARN:
    print("⚠ 넘침:", WARN)
else:
    print("text fit ok")
