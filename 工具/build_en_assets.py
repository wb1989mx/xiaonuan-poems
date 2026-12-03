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


def do_words(uid, out, count):
    src = os.path.join(SRC, uid, "词卡", "sheet.png")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    cw, ch = w // 3, h // 2
    for i in range(count):
        r, c = divmod(i, 3)
        tile = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch))
        # 词卡：等比缩放到 512 见方，留 8% 白边，保证不同物件视觉重量接近
        side = min(cw, ch)
        tile = tile.crop(((cw - side) // 2, (ch - side) // 2, (cw + side) // 2, (ch + side) // 2))
        tile = tile.resize((WORD_SIZE, WORD_SIZE), Image.LANCZOS)
        dst = os.path.join(out, f"w{i + 1}.webp")
        kb = save_webp(tile, dst, WORD_Q)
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
    out = os.path.join(OUT, uid)
    os.makedirs(out, exist_ok=True)
    print(uid)
    do_scenes(uid, out)
    if os.path.exists(os.path.join(SRC, uid, "词卡", "sheet.png")):
        do_words(uid, out, count)
    do_sticker(uid, out)
    files = sorted(os.listdir(out))
    total = sum(os.path.getsize(os.path.join(out, f)) for f in files) / 1024
    print(f"共 {len(files)} 个文件，{total:.0f}KB -> {out}")


if __name__ == "__main__":
    main()
