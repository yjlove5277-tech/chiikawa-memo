"""치이카와 풀밭 일러스트에서 캐릭터·꽃·나비 누끼 추출

입력: attachments/2026-11-27/IMG_6064-*.jpg  (파스텔 연두 배경 + 치이카와·하치와레·우사기)
출력:
  assets/chiikawa.png          치이카와 (흰 몸 + 파란 리본)
  assets/hachiware.png         하치와레
  assets/usagi.png             우사기 (노란 토끼)
  assets/bloom_pink.png        코랄 핑크 꽃 (큰 것)
  assets/bloom_white.png       흰 꽃
  assets/bloom_small.png       작은 꽃
  assets/butterfly.png         노란 나비
  assets/trio.png              세 캐릭터 나란히 (블로그·미리보기용)
  assets/chiikawa_icon.png     헤더·트레이용 얼굴 배지 512px
  assets/chiikawa_icon_256.png
  assets/app_icon.ico          Windows ICO (16~256)

배경색(#CEDDB7)과의 거리 + 테두리 플러드필로 마스크를 만들고,
3배 업스케일·가우시안 알파·경계색 치환으로 초록 헤일로 없이 뽑는다.
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
SRC = os.path.join(
    ROOT, "..", "..", "attachments", "2026-11-27",
    "IMG_6064-95b7249530e24a96b8b2761f6e5ec1f7.jpg",
)
BG = np.array([206.0, 221.0, 183.0])  # 풀밭 배경색
S = 3  # 업스케일 배율


def foreground_mask(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    dist = np.linalg.norm(rgb.astype(np.float32) - BG, axis=2)
    same = (dist < 26).astype(np.uint8)
    flood = same.copy()
    m = np.zeros((h + 2, w + 2), np.uint8)
    seeds = ([(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
             + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)])
    for x, y in seeds:
        if flood[y, x] == 1:
            cv2.floodFill(flood, m, (x, y), 2)
    fg = (flood != 2).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return fg


def smooth_alpha(mask: np.ndarray, scale: int = S) -> np.ndarray:
    """1x 이진 마스크 → 경계를 부드럽게 만든 뒤 확대한 알파 (0~1)"""
    b = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.15)
    t = np.clip((b - 0.44) / 0.24, 0.0, 1.0)
    a = t * t * (3.0 - 2.0 * t)  # smoothstep
    h, w = mask.shape
    a = cv2.resize(a, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4)
    return np.clip(a, 0, 1)


def extract(rgb: np.ndarray, mask: np.ndarray, pad: int = 6) -> Image.Image:
    """마스크가 가리키는 영역을 투명 PNG 로. 경계의 배경색 번짐은 내부색으로 치환."""
    ys, xs = np.where(mask > 0)
    y0, y1 = max(0, ys.min() - pad), min(mask.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(mask.shape[1], xs.max() + pad + 1)
    crop = rgb[y0:y1, x0:x1]
    cm = mask[y0:y1, x0:x1]
    h, w = cm.shape

    a = smooth_alpha(cm)
    inner = cm.astype(bool)
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    near = crop[iy, ix].astype(np.float32)

    up = cv2.resize(crop.astype(np.float32), (w * S, h * S), interpolation=cv2.INTER_LANCZOS4)
    near_up = cv2.resize(near, (w * S, h * S), interpolation=cv2.INTER_NEAREST)
    a = cv2.GaussianBlur(a, (0, 0), 0.55)

    edge_w = np.clip((0.90 - a) / 0.5, 0.0, 1.0)[:, :, None]
    color = np.clip(up * (1.0 - edge_w) + near_up * edge_w, 0, 255)
    rgba = np.dstack([color, a * 255.0]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")
    return im.crop(im.getbbox())


def build_badge(char: Image.Image, size: int = 512) -> Image.Image:
    """캐릭터를 흰 원 안에 여백을 두고 담은 배지 아이콘 (작은 크기에서도 형태가 읽히게)"""
    side = size
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)

    plate = Image.new("RGBA", (side, side), (255, 255, 255, 255))
    # 아주 옅은 세이지 테두리로 아이콘이 하얀 배경에 묻히지 않게
    ring = ImageDraw.Draw(plate)
    ring.ellipse((3, 3, side - 4, side - 4), outline=(206, 222, 183, 255), width=max(3, side // 64))
    plate.putalpha(mask)
    canvas.alpha_composite(plate)

    fit = 0.80 * side
    w, h = char.size
    ratio = fit / max(w, h)
    im = char.resize((max(1, int(w * ratio)), max(1, int(h * ratio))), Image.LANCZOS)
    canvas.alpha_composite(im, ((side - im.width) // 2, int(side * 0.5 - im.height * 0.52)))
    return canvas


def main():
    bgr = cv2.imread(SRC, cv2.IMREAD_COLOR)
    if bgr is None:
        raise SystemExit("source image not found: " + SRC)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    fg = foreground_mask(rgb)

    n, lbl, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    parts = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if area < 300:
            continue  # 연필 잔선·티끌
        comp = (lbl == i).astype(np.uint8)
        px = rgb[comp.astype(bool)].astype(np.float32)
        # 초록 잔디 덩어리(화면 아래쪽 헤지)는 배경이므로 제외
        if float(np.mean(px[:, 1] - np.maximum(px[:, 0], px[:, 2]))) > 15:
            continue
        parts.append({"mask": comp, "area": area, "bbox": (x, y, w, h)})

    parts.sort(key=lambda p: -p["area"])
    chars = [p for p in parts if p["area"] > 8000][:3]
    decos = [p for p in parts if 300 <= p["area"] <= 3500]

    # --- 캐릭터 식별: 파란 리본(치이카와) / 노란 몸(우사기) / 나머지(하치와레)
    def kind(p):
        px = rgb[p["mask"].astype(bool)].astype(int)
        blue = ((px[:, 2] - px[:, 0]) > 25) & (px[:, 2] > 130)
        if blue.mean() > 0.04:
            return "chiikawa"
        bright = px[px.max(axis=1) > 230]
        if len(bright) and bright.mean(axis=0)[2] < 230:
            return "usagi"
        return "hachiware"

    char_imgs = {}
    for p in chars:
        k = kind(p)
        char_imgs[k] = extract(rgb, p["mask"])
        char_imgs[k].save(os.path.join(ASSETS, f"{k}.png"))
        print(k, char_imgs[k].size, "area", p["area"])

    # --- 꽃·나비: 이 일러스트의 배치 순서(면적 큰 것부터)대로 이름을 붙인다
    #     나비 → 왼쪽 코랄 꽃 → 오른쪽 로즈 꽃 → 흰 데이지 → 작은 꽃 → 티니 꽃
    decos.sort(key=lambda p: -p["area"])
    deco_names = ["butterfly", "bloom_pink", "bloom_rose", "bloom_white",
                  "bloom_small", "bloom_tiny"]
    for name, p in zip(deco_names, decos):
        im = extract(rgb, p["mask"], pad=2)
        im.save(os.path.join(ASSETS, f"{name}.png"))
        print(name, im.size, "area", p["area"])

    # --- 세 캐릭터 나란히 (미리보기·블로그용)
    order = [k for k in ("chiikawa", "hachiware", "usagi") if k in char_imgs]
    if len(order) == 3:
        band_h = 260
        scaled = []
        for k in order:
            im = char_imgs[k]
            ratio = band_h / im.height
            scaled.append(im.resize((max(1, int(im.width * ratio)), band_h), Image.LANCZOS))
        gap = 18
        W = sum(i.width for i in scaled) + gap * (len(scaled) - 1)
        trio = Image.new("RGBA", (W, band_h), (0, 0, 0, 0))
        x = 0
        for im in scaled:
            trio.alpha_composite(im, (x, 0))
            x += im.width + gap
        trio.save(os.path.join(ASSETS, "trio.png"))
        print("trio", trio.size)

    # --- 아이콘
    chi = char_imgs.get("chiikawa")
    if chi is not None:
        badge = build_badge(chi, 512)
        badge.save(os.path.join(ASSETS, "chiikawa_icon.png"))
        badge.resize((256, 256), Image.LANCZOS).save(
            os.path.join(ASSETS, "chiikawa_icon_256.png"))
        badge.save(os.path.join(ASSETS, "app_icon.ico"),
                   sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
        # 헤더용 30px 미리보기와 동일한 작은 아이콘
        badge.resize((96, 96), Image.LANCZOS).save(os.path.join(ASSETS, "chiikawa_badge_96.png"))
    print("cutout done ->", ASSETS)


if __name__ == "__main__":
    main()
