# -*- coding: utf-8 -*-
"""增量构建新批次的素材：场景 / 贴纸 / 音频，缺什么跳什么，不覆盖已有别的诗的产物。
用法：python 工具/build_new_poems.py 11 12 13 ...
"""
import os, subprocess, sys
from PIL import Image

ROOT = r"D:\Doubao\活学活用\儿童学习平台"
SRC = os.path.join(ROOT, "素材库", "诗词")
OUT = os.path.join(ROOT, "app", "public", "assets", "poems")
FFMPEG = r"C:\Users\win\tools\ffmpeg\ffmpeg.exe"

CATALOG = {"11": "江南", "12": "悯农", "13": "画鸡", "14": "画",
           "15": "风", "16": "古朗月行", "17": "赠汪伦", "18": "寻隐者不遇"}


def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    return im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)


def save_webp(im, dst, q=90):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=q, method=6)


def build(num):
    name = CATALOG.get(num)
    if not name:
        print(f"{num} 不在目录里，跳过")
        return
    d = os.path.join(SRC, f"{num}_{name}")
    outdir = os.path.join(OUT, num)
    os.makedirs(outdir, exist_ok=True)
    done, missing = [], []

    for i in range(1, 5):
        p = os.path.join(d, "场景", f"{num}-s{i}.png")
        if not os.path.exists(p):
            missing.append(f"s{i}")
            continue
        im = fit(Image.open(p).convert("RGB"), 1440, 1080)
        dst = os.path.join(outdir, f"s{i}.webp")
        kb = None
        for q in (82, 78, 74, 70, 66, 62, 58):
            save_webp(im, dst, q)
            kb = os.path.getsize(dst) / 1024
            if kb <= 120:
                break
        if kb > 120:
            im = im.resize((round(im.width * 0.94), round(im.height * 0.94)), Image.LANCZOS)
            save_webp(im, dst, 70)
            kb = os.path.getsize(dst) / 1024
        done.append(f"s{i} {kb:.0f}KB")

    p = os.path.join(d, "贴纸", f"{num}-sticker.png")
    if os.path.exists(p):
        im = Image.open(p).convert("RGBA")
        dst = os.path.join(outdir, "sticker.webp")
        save_webp(im, dst, 90)
        done.append(f"sticker {os.path.getsize(dst)/1024:.0f}KB")
    else:
        missing.append("sticker")

    for k in ("1", "2", "3", "4", "5", "6", "7", "full"):
        src = os.path.join(d, "音频", f"{num}-{k}.wav")
        if not os.path.exists(src):
            missing.append(f"a{k}")
            continue
        dst = os.path.join(outdir, f"a{k}.m4a")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
                        "-ac", "1", "-ar", "48000", "-c:a", "aac", "-b:a", "96k", dst], check=True)
        done.append(f"a{k} {os.path.getsize(dst)/1024:.0f}KB")

    print(f"{num} {name}: 完成 {len(done)} 项 -> {' / '.join(done) if done else '无'}")
    if missing:
        print(f"   缺：{', '.join(missing)}")


if __name__ == "__main__":
    nums = sys.argv[1:] or ["11", "12"]
    for n in nums:
        build(n)
