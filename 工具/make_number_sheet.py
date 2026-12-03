# -*- coding: utf-8 -*-
r"""数字单元（E1U4）词卡母版：3 列 × 4 行，1–10 各一格。

数字让绘画模型画不准，所以自己画：大号数字 + 下方的计数点
（每行 5 个，最多两行），暖橙色，孩子既能认字形也能点数。

用法：python 工具\make_number_sheet.py E1U4
输出：素材库/英语/{unit}/词卡/sheet.png（1500×2000，第 11、12 格留白）
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\Doubao\活学活用\儿童学习平台"
SRC = os.path.join(ROOT, "素材库", "英语")

CELL = 500
COLS, ROWS = 3, 4
DOT = (226, 128, 78)
DOT_EDGE = (198, 104, 58)
NUM = (214, 116, 66)
BG = (255, 255, 255)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\comicbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]


def load_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_card(n, size=CELL):
    im = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(im)

    # 数字
    font = load_font(230)
    txt = str(n)
    bbox = d.textbbox((0, 0), txt, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - tw) / 2 - bbox[0], 44 - bbox[1]), txt, font=font, fill=NUM)

    # 计数点：每行 5 个
    r = 17
    gap = 16
    per_row = 5
    rows = (n + per_row - 1) // per_row
    block_h = rows * (2 * r) + (rows - 1) * gap
    y0 = size - 74 - block_h
    for i in range(n):
        c, row = i % per_row, i // per_row
        cnt = min(per_row, n - row * per_row)
        row_w = cnt * (2 * r) + (cnt - 1) * gap
        x = (size - row_w) / 2 + c * (2 * r + gap)
        y = y0 + row * (2 * r + gap)
        d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=DOT, outline=DOT_EDGE, width=3)
    return im


def main():
    uid = sys.argv[1] if len(sys.argv) > 1 else "E1U4"
    out_dir = os.path.join(SRC, uid, "词卡")
    os.makedirs(out_dir, exist_ok=True)
    sheet = Image.new("RGB", (CELL * COLS, CELL * ROWS), BG)
    for i in range(10):
        r, c = divmod(i, COLS)
        sheet.paste(draw_card(i + 1), (c * CELL, r * CELL))
    dst = os.path.join(out_dir, "sheet.png")
    sheet.save(dst)
    print(f"写完 {dst}  {sheet.size}")


if __name__ == "__main__":
    main()
