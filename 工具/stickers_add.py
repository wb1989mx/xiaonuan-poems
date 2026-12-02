# -*- coding: utf-8 -*-
"""给新增的诗补贴纸：复用 stickers.py 的圆心裁切逻辑，只处理新条目。"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("stickers", os.path.join(HERE, "stickers.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)

EXTRA = [
    ("11_江南", "11", "https://aka.doubaocdn.com/s/WHf6s7slkf"),
    ("12_悯农", "12", "https://aka.doubaocdn.com/s/5dnVRv5Lvt"),
    ("13_画鸡", "13", "https://aka.doubaocdn.com/s/cN6Pmf8Lz1"),
    ("14_画", "14", "https://aka.doubaocdn.com/s/WpZCOboiaU"),
    ("15_风", "15", "https://aka.doubaocdn.com/s/QgQVhCGn3R"),
    ("16_古朗月行", "16", "https://aka.doubaocdn.com/s/cO93Its9Qt"),
    ("17_赠汪伦", "17", "https://aka.doubaocdn.com/s/VrwckJOTAz"),
    ("18_寻隐者不遇", "18", "https://aka.doubaocdn.com/s/DqjjyKrVgj"),
]

for folder, num, url in EXTRA:
    d = os.path.join(st.ROOT, folder, "贴纸")
    os.makedirs(d, exist_ok=True)
    im = st.load(url)
    p = os.path.join(d, f"{num}-sticker.png")
    st.build(im, p, num)
    print(f"{num} {im.size} -> 512  {os.path.getsize(p)/1024:.0f}KB  {p}")
