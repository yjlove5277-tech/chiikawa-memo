"""치이카와 메모지 배경 패턴 생성

풀밭 일러스트의 포인트(작은 꽃·잎·반짝이)를 손그림 느낌의 라인아트로 다시 그린다.
출력: assets/pattern/*.png (투명 PNG) + tile.png (240px 반복 타일)
색: 코랄 핑크 · 세이지그린 (버터/아이보리 없음)
"""
import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "pattern")

CORAL = (238, 122, 106, 255)      # #EE7A6A 코랄
CORAL_SOFT = (246, 158, 160, 255)  # #F69EA0
PINK = (240, 168, 186, 255)        # #F0A8BA
SAGE = (150, 176, 120, 255)        # #96B078
SAGE_SOFT = (186, 208, 156, 255)   # #BAD09C
SS = 4  # supersample


def _canvas(size):
    return Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))


def _finish(im, size):
    return im.resize((size, size), Image.LANCZOS)


def petal_flower(size=256, petals=5, fill=PINK, edge=CORAL, rot=-90.0, inner=True):
    """동글동글한 꽃 — 레퍼런스의 작은 꽃처럼 가운데에서 바깥으로 뻗은 꽃잎 + 진한 테두리

    꽃잎은 회전한 타원으로 그려 서로 살짝 겹치게 한다(원을 늘어놓으면 꽃으로 안 읽힘).
    """
    S = size * SS
    im = _canvas(size)
    line = max(2, int(S * 0.013))
    petal_w, petal_h = S * 0.300, S * 0.180  # 꽃잎 긴지름 / 짧은지름
    dist = S * 0.185                          # 중심에서 꽃잎 중심까지

    for i in range(petals):
        ang = rot + 360.0 * i / petals
        pw, ph = int(petal_w + line * 2), int(petal_h + line * 2)
        layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([line, line, pw - line - 1, ph - line - 1],
                                      fill=fill, outline=edge, width=line)
        layer = layer.rotate(-ang, resample=Image.BICUBIC, expand=True)
        cx = S / 2 + dist * math.cos(math.radians(ang))
        cy = S / 2 + dist * math.sin(math.radians(ang))
        im.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

    d = ImageDraw.Draw(im)
    r_core = S * 0.085
    cx = cy = S / 2
    d.ellipse([cx - r_core, cy - r_core, cx + r_core, cy + r_core],
              fill=(255, 255, 255, 255), outline=edge, width=line)
    if inner:
        r_seed = S * 0.032
        d.ellipse([cx - r_seed, cy - r_seed, cx + r_seed, cy + r_seed], fill=SAGE_SOFT)
    return _finish(im, size)


def daisy(size=256):
    """흰 데이지 — 가운데 노란 점"""
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    line = max(2, int(S * 0.014))
    n = 6
    for i in range(n):
        ang = math.radians(360.0 * i / n)
        px, py = cx + S * 0.200 * math.cos(ang), cy + S * 0.200 * math.sin(ang)
        d.ellipse([px - S * 0.078, py - S * 0.078, px + S * 0.078, py + S * 0.078],
                  fill=(255, 255, 255, 255), outline=(176, 196, 148, 255), width=line)
    r = S * 0.080
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(248, 222, 150, 255),
              outline=(214, 176, 104, 255), width=line)
    return _finish(im, size)


def leaf(size=256, color=SAGE):
    """잎 — 끝이 뾰족한 타원 + 잎맥"""
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx, cy = S / 2, S / 2
    d.polygon([(cx, cy - S * 0.36), (cx + S * 0.17, cy), (cx, cy + S * 0.36), (cx - S * 0.17, cy)],
              fill=color)
    d.line([(cx, cy - S * 0.30), (cx, cy + S * 0.30)], fill=(255, 255, 255, 170),
           width=max(2, int(S * 0.012)))
    return _finish(im, size)


def clover(size=256, color=SAGE):
    """세잎 클로버"""
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx, cy = S / 2, S * 0.44
    for ang in (-90, 30, 150):
        a = math.radians(ang)
        px, py = cx + S * 0.16 * math.cos(a), cy + S * 0.16 * math.sin(a)
        r = S * 0.155
        d.ellipse([px - r, py - r, px + r, py + r], fill=color)
    d.line([(cx, cy + S * 0.10), (cx - S * 0.02, cy + S * 0.44)],
           fill=color, width=max(3, int(S * 0.030)))
    return _finish(im, size)


def sparkle(size=128, color=CORAL_SOFT):
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    r1, r2 = S * 0.42, S * 0.10
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=color)
    return _finish(im, size)


def heart_dot(size=96, color=PINK):
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx, cy, k = S / 2, S * 0.52, S * 0.36
    pts = []
    for i in range(361):
        t = math.pi * i / 180.0
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * k / 16.0, cy + y * k / 16.0))
    d.polygon(pts, fill=color)
    return _finish(im, size)


def make_tile_soft(size=240):
    """배경(월페이퍼·블로그)용 연한 타일 — 진한 테두리 없이 파스텔 면만 (전체 화면에 깔아도 탁해지지 않게)"""
    pale_coral = (248, 205, 195, 255)
    pale_sage = (206, 222, 178, 255)
    pale_pink = (250, 219, 226, 255)
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    def put(img, xy, alpha=1.0):
        a = img.copy()
        a.putalpha(a.split()[-1].point(lambda v: int(v * alpha)))
        tile.alpha_composite(a, xy)

    put(petal_flower(58, fill=pale_pink, edge=pale_coral, inner=pale_sage), (6, 8), 0.9)
    put(daisy_soft(54, pale_sage), (150, 6), 0.9)
    put(sparkle(20, pale_coral), (112, 26), 0.9)
    put(heart_dot(18, pale_pink), (188, 80), 0.9)
    put(petal_flower(34, petals=5, fill=pale_coral, edge=pale_coral, inner=pale_pink),
        (54, 148), 0.85)
    put(leaf(30, color=pale_sage), (168, 150), 0.9)
    put(sparkle(14, pale_sage), (22, 178), 0.85)
    put(daisy_soft(28, pale_sage), (128, 196), 0.8)
    put(heart_dot(14, pale_pink), (206, 202), 0.7)
    return tile


def daisy_soft(size=256, edge=(214, 228, 194, 255)):
    S = size * SS
    im = _canvas(size)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    n = 6
    for i in range(n):
        ang = math.radians(360.0 * i / n)
        px, py = cx + S * 0.185 * math.cos(ang), cy + S * 0.185 * math.sin(ang)
        d.ellipse([px - S * 0.105, py - S * 0.105, px + S * 0.105, py + S * 0.105],
                  fill=(255, 255, 255, 255))
    r = S * 0.080
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=edge)
    return _finish(im, size)


def make_tile(size=240):
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    def put(img, xy, alpha=1.0):
        a = img.copy()
        a.putalpha(a.split()[-1].point(lambda v: int(v * alpha)))
        tile.alpha_composite(a, xy)

    put(petal_flower(54), (8, 10), 0.95)
    put(daisy(50), (150, 4), 0.95)
    put(clover(46), (96, 62), 0.9)
    put(leaf(34), (28, 84), 0.9)
    put(heart_dot(20), (188, 72), 0.85)
    put(sparkle(22), (120, 30), 0.9)
    put(petal_flower(30, petals=5, fill=CORAL_SOFT, edge=CORAL), (60, 150), 0.8)
    put(leaf(28, color=SAGE_SOFT), (168, 148), 0.85)
    put(sparkle(14), (18, 182), 0.8)
    put(daisy(26), (128, 196), 0.7)
    put(heart_dot(14), (206, 200), 0.6)
    return tile


def main():
    os.makedirs(OUT, exist_ok=True)
    petal_flower(256).save(os.path.join(OUT, "flower_coral.png"))
    petal_flower(256, petals=5, fill=CORAL_SOFT, edge=CORAL).save(
        os.path.join(OUT, "flower_pink.png"))
    daisy(256).save(os.path.join(OUT, "daisy.png"))
    leaf(256).save(os.path.join(OUT, "leaf.png"))
    clover(256).save(os.path.join(OUT, "clover.png"))
    sparkle(128).save(os.path.join(OUT, "sparkle.png"))
    heart_dot(96).save(os.path.join(OUT, "heart_small.png"))
    tile = make_tile(240)
    tile.save(os.path.join(OUT, "tile.png"))
    make_tile_soft(240).save(os.path.join(OUT, "tile_soft.png"))

    # 확인용 시트 (세이지 배경)
    dbg = os.path.join(HERE, "_debug")
    os.makedirs(dbg, exist_ok=True)
    bg = Image.new("RGBA", (1120, 300), (234, 243, 224, 255))
    x = 10
    for nm in ("flower_coral", "flower_pink", "daisy", "leaf", "clover", "sparkle", "heart_small"):
        im = Image.open(os.path.join(OUT, nm + ".png")).convert("RGBA")
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        bg.alpha_composite(im, (x, 20))
        x += im.width + 10
    for yy in range(210, 300, tile.height):
        for xx in range(0, 1120, tile.width):
            bg.alpha_composite(tile, (xx, yy))
    bg.convert("RGB").save(os.path.join(dbg, "pattern_check.png"))
    print("patterns done ->", OUT)


if __name__ == "__main__":
    main()
