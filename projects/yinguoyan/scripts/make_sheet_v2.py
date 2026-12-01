# -*- coding: utf-8 -*-
"""
角色设定表拼接 v2：定稿全身 + 侧面全身 + 背面全身 + 头肩特写，四列拼一张横表。
纯程序拼接不经过AI。用法：python3 scripts/make_sheet_v2.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "02_assets", "_gen", "v2")
CHAR = os.path.join(ROOT, "02_assets", "char")
W, H, GAP = 1440, 2560, 40
BG = (255, 255, 255)

for code in ["szw", "gjc", "xry"]:
    cols = [
        os.path.join(CHAR, "char_%s_full_v2.png" % code),
        os.path.join(GEN, "char_%s_sidefull_v2.png" % code),
        os.path.join(GEN, "char_%s_back_v2.png" % code),
        os.path.join(GEN, "char_%s_headshot_v2.png" % code),
    ]
    canvas = Image.new("RGB", (GAP + (W + GAP) * len(cols), H + 2 * GAP), BG)
    x = GAP
    for p in cols:
        canvas.paste(Image.open(p).resize((W, H)), (x, GAP))
        x += W + GAP
    out = canvas.resize((canvas.width // 2, canvas.height // 2))
    out.save(os.path.join(GEN, "char_%s_sheet_v2.png" % code))
    print("拼好：char_%s_sheet_v2.png" % code)
