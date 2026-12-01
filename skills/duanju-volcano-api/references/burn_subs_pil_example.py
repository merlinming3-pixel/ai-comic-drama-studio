# -*- coding: utf-8 -*-
"""
无libass环境的字幕烧录方案：读SRT → PIL渲染每条字幕为1280x720透明PNG（苹方字体，
白字黑边，底部居中）→ ffmpeg overlay 按时间区间叠加 → 出成片。
用法：python3 scripts/burn_subs_pil.py <rough.mp4> <srt> <输出.mp4>
"""
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FONT = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 34)
MARGIN_BOTTOM = 42


def parse_srt(path):
    txt = open(path, encoding="utf-8").read()
    cues = []
    for m in re.finditer(
            r"(\d+)\s+(\d\d):(\d\d):(\d\d)[,.](\d+)\s*-->\s*(\d\d):(\d\d):(\d\d)[,.](\d+)\s*\n(.*?)(?:\n\s*\n|\Z)",
            txt, re.S):
        g = m.groups()
        t0 = int(g[1]) * 3600 + int(g[2]) * 60 + int(g[3]) + int(g[4]) / 1000.0
        t1 = int(g[5]) * 3600 + int(g[6]) * 60 + int(g[7]) + int(g[8]) / 1000.0
        cues.append((t0, t1, g[9].strip().replace("\n", " ")))
    return cues


def render(text, out_png):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), text, font=FONT, stroke_width=2)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (W - tw) // 2 - bbox[0]
    y = H - MARGIN_BOTTOM - th - bbox[1]
    d.text((x, y), text, font=FONT, fill=(255, 255, 255, 255),
           stroke_width=2, stroke_fill=(0, 0, 0, 220))
    img.save(out_png)


if __name__ == "__main__":
    rough, srt, final = sys.argv[1], sys.argv[2], sys.argv[3]
    tmp = os.path.join(os.path.dirname(os.path.abspath(srt)), "_subpng")
    os.makedirs(tmp, exist_ok=True)
    cues = parse_srt(srt)
    print("字幕条数：%d" % len(cues))

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", rough]
    for i, (t0, t1, text) in enumerate(cues):
        png = os.path.join(tmp, "s%02d.png" % i)
        render(text, png)
        cmd += ["-i", png]
    chains = []
    prev = "0:v"
    for i, (t0, t1, _) in enumerate(cues):
        label = "v%d" % i
        chains.append("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[%s]"
                      % (prev, i + 1, t0, t1, label))
        prev = label
    cmd += ["-filter_complex", ";".join(chains), "-map", "[%s]" % prev, "-map", "0:a",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", final]
    subprocess.run(cmd, check=True)
    print("[成片] %s" % final)
