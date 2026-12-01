# -*- coding: utf-8 -*-
"""
角色设定表拼图工具：把已定稿的单人视图拼成一张横版设定表。
不经过AI，纯图像拼接，画风与单图 100% 一致。
用法：python3 scripts/make_sheet.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "02_assets", "_gen")
CHAR = os.path.join(ROOT, "02_assets", "char")

W, H = 1440, 2560          # 单图尺寸
GAP = 40                    # 图间留白
BG = (255, 255, 255)

# 每张设定表：三张全身图 + 一张定稿脸（取上半部做两格特写）
SHEETS = {
    "char_szw_sheet_v1.png": {
        "fulls": ["char_szw_02_full_v1.png", "char_szw_02_sidefull_v1.png", "char_szw_02_back_v1.png"],
        "face": os.path.join(CHAR, "char_szw_02_front_v1.png"),
    },
    "char_gjc_sheet_v1.png": {
        "fulls": ["char_gjc_01_full_v1.png", "char_gjc_01_sidefull_v1.png", "char_gjc_01_back_v1.png"],
        "face": os.path.join(CHAR, "char_gjc_01_front_v1.png"),
    },
    # 许如意的侧面/背面全身在该模型上易漂成3D，暂只收录可靠的正面视图，侧背面待补（第5集茶会前）
    "char_xry_sheet_v1.png": {
        "fulls": ["char_xry_01_full_v1.png"],
        "face": os.path.join(CHAR, "char_xry_01_front_v1.png"),
    },
}


def build(out_name, spec):
    canvas = Image.new("RGB", (GAP + (W + GAP) * (len(spec["fulls"]) + 1), H + 2 * GAP), BG)
    x = GAP
    for f in spec["fulls"]:
        img = Image.open(os.path.join(GEN, f))
        canvas.paste(img.resize((W, H)), (x, GAP))
        x += W + GAP
    # 第四列：定稿脸上半部（头肩特写）+ 面部放大
    face = Image.open(spec["face"])
    half_h = (H - GAP) // 2
    crop1 = face.crop((0, 0, W, int(W * half_h / W)))          # 头肩
    crop1 = face.crop((0, 0, W, half_h))
    crop2 = face.crop((180, 160, 1260, 160 + int(1080 * half_h / W)))  # 面部放大
    canvas.paste(crop1.resize((W, half_h)), (x, GAP))
    canvas.paste(crop2.resize((W, half_h)), (x, GAP + half_h + GAP))
    out = canvas.resize((canvas.width // 2, canvas.height // 2))  # 缩到一半，控制文件体积
    out.save(os.path.join(GEN, out_name))
    print("拼好：%s（%dx%d）" % (out_name, out.width, out.height))


if __name__ == "__main__":
    for name, spec in SHEETS.items():
        build(name, spec)
