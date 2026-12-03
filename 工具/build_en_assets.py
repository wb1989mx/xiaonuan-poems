# -*- coding: utf-8 -*-
r"""英语素材转 webp：场景、词卡裁切、贴纸，落到 app/public/assets/en/{unit}/。

目录约定：
  素材库/英语/{unit}/场景/s1..s4.png
  素材库/英语/{unit}/词卡/sheet.png        3 列 × 2 行六格，按行序取前 N 格
  素材库/英语/{unit}/贴纸/sticker.png

用法：
  python 工具\build_en_assets.py E1U1
  python 工具\build_en_assets.py E1U1 --words 5
"""
import os, sys
from PIL import Image

ROOT = r"D:\Doubao\活学活用\儿童学习平台"
SRC = os.path.join(ROOT, "素材库", "英语")
OUT = os.path.join(ROOT, "app", "public", "assets", "en")

SCENE_W = 1440          # 与诗词一致：1440 宽，q58，门禁 120KB
SCENE_Q = 58
SCENE_GATE = 120 * 1024
WORD_SIZE = 512
WORD_Q = 80
STICKER_SIZE = 512


def save_webp(im, path, q):
    im = im.convert("RGB") if im.mode in ("RGBA", "P", "LA") else im
    im.save(path, "WEBP", quality=q, method=6)
    kb = os.path.getsize(path) / 1024
    return kb


def do_scenes(uid, out):
    d = os.path.join(SRC, uid, "场景")
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith(".png"):
            continue
        im = Image.open(os.path.join(d, f))
        w, h = im.size
        if w > SCENE_W:
            im = im.resize((SCENE_W, round(h * SCENE_W / w)), Image.LANCZOS)
        dst = os.path.join(out, f.replace(".png", ".webp"))
        kb = save_webp(im, dst, SCENE_Q)
        print(f"  场景 {f}: {im.size[0]}x{im.size[1]} {kb:.0f}KB", "⚠超门禁" if kb * 1024 > SCENE_GATE else "")


def whiten_bg(im, start=240, end=255):
    """把接近白的底色推到纯白，乘到纸底上才不出现灰方块"""
    im = im.convert("RGB")
    px = im.load()
    w, h = im.size
    span = max(1, end - start)
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum = max(r, g, b)
            if lum <= start:
                continue
            t = (lum - start) / span
            if t > 1:
                t = 1.0
            px[x, y] = (
                round(r * (1 - t) + 255 * t),
                round(g * (1 - t) + 255 * t),
                round(b * (1 - t) + 255 * t),
            )
    return im


def cut_bg(im, tol=30):
    """从四边泛洪，把与边界连通的近白区域抠成透明，去掉纸底灰方块"""
    from collections import deque
    from PIL import ImageFilter
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    thr = 255 - tol
    seen = bytearray(w * h)
    q = deque()

    def white(i, j):
        r, g, b = px[i, j]
        return min(r, g, b) >= thr

    for i in range(w):
        for j in (0, h - 1):
            if white(i, j) and not seen[j * w + i]:
                seen[j * w + i] = 1
                q.append((i, j))
    for j in range(h):
        for i in (0, w - 1):
            if white(i, j) and not seen[j * w + i]:
                seen[j * w + i] = 1
                q.append((i, j))
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < w and 0 <= nj < h and not seen[nj * w + ni] and white(ni, nj):
                seen[nj * w + ni] = 1
                q.append((ni, nj))
    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for j in range(h):
        row = j * w
        for i in range(w):
            if seen[row + i]:
                ap[i, j] = 0
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.0))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return out


def fit_content(im, pad=0.08):
    """按透明通道紧裁内容，再补成正方形，让每张词卡里的物件视觉大小接近"""
    bbox = im.getchannel("A").getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    side = int(max(w, h) * (1 + pad * 2))
    canvas = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((WORD_SIZE, WORD_SIZE), Image.LANCZOS)


def do_words(uid, out, count, rows=2, fit=True):
    src = os.path.join(SRC, uid, "词卡", "sheet.png")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    cw, ch = w // 3, h // rows
    for i in range(count):
        r, c = divmod(i, 3)
        tile = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch))
        # 词卡：等比缩放到 512 见方，留 8% 白边，保证不同物件视觉重量接近
        side = min(cw, ch)
        tile = tile.crop(((cw - side) // 2, (ch - side) // 2, (cw + side) // 2, (ch + side) // 2))
        tile = tile.resize((WORD_SIZE, WORD_SIZE), Image.LANCZOS)
        tile = whiten_bg(tile)
        tile = cut_bg(tile)
        if fit:
            tile = fit_content(tile)
        dst = os.path.join(out, f"w{i + 1}.webp")
        tile.save(dst, "WEBP", quality=WORD_Q, method=6)
        kb = os.path.getsize(dst) / 1024
        print(f"  词卡 w{i + 1}: {kb:.0f}KB")


def do_sticker(uid, out):
    src = os.path.join(SRC, uid, "贴纸", "sticker.png")
    im = Image.open(src).convert("RGB").resize((STICKER_SIZE, STICKER_SIZE), Image.LANCZOS)
    dst = os.path.join(out, "sticker.webp")
    kb = save_webp(im, dst, 82)
    print(f"  贴纸: {kb:.0f}KB")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    uid = args[0] if args else "E1U1"
    count = 5
    if "--words" in sys.argv:
        count = int(sys.argv[sys.argv.index("--words") + 1])
    rows = 2
    if "--rows" in sys.argv:
        rows = int(sys.argv[sys.argv.index("--rows") + 1])
    fit = "--nofit" not in sys.argv
    out = os.path.join(OUT, uid)
    os.makedirs(out, exist_ok=True)
    print(uid)
    do_scenes(uid, out)
    if os.path.exists(os.path.join(SRC, uid, "词卡", "sheet.png")):
        do_words(uid, out, count, rows, fit)
    do_sticker(uid, out)
    files = sorted(os.listdir(out))
    total = sum(os.path.getsize(os.path.join(out, f)) for f in files) / 1024
    print(f"共 {len(files)} 个文件，{total:.0f}KB -> {out}")


if __name__ == "__main__":
    main()
