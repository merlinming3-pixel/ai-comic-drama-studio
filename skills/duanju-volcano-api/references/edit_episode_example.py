# -*- coding: utf-8 -*-
"""
《因果眼》第1集 G8 剪辑合成（v3线16:9）。
流程：逐段规范化（统一编码/帧率/音轨，旁白镜铺旁白音轨，旁白比画面长时克隆末帧撑齐）
→ concat 缝合 → 生成SRT字幕 → 烧字幕出成片 06_final/e01_final_v1.mp4。
用法：python3 scripts/edit_e01.py
"""
import os
import subprocess
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIP = os.path.join(ROOT, "05_clips", "e01")
VO = os.path.join(ROOT, "04_voice", "e01")
FIN = os.path.join(ROOT, "06_final")
TMP = os.path.join(CLIP, "_edit")
os.makedirs(FIN, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

# (镜号, 字幕文本或None, 旁白音频或None)
SEQ = [
 ("c01", None, None),
 ("c02", "律师昨天来过。字，你签得很漂亮。", None),
 ("c03", "姐，净身出户，也算出户。想开点。", None),
 ("c04", "那辆车……不是意外……", None),
 ("c05", "医生说就这两天了。景琛哥，丧葬的钱——", None),
 ("c06", "走公司账。她最爱公司。", None),
 ("c07", "是你们……换了司机……", None),
 ("c08", "证据呢？你连明天都没有。", None),
 ("c09", None, None),
 ("c10", "沈知微，三十二岁。替顾家挣了十年钱，死在丈夫和闺蜜的笑声里。", "e01_s1_l08.mp3"),
 ("c11", "梦……？", None),
 ("c12", None, None),
 ("c13", None, None),
 ("c14", "这条短信……", None),
 ("c15", "前世，她当它是姐妹撒娇，笑着删了。", "e01_s2_l03.mp3"),
 ("c16", "这一世，我一个字都不删。", None),
]


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-show_entries", "stream=codec_type", "-of", "json", path],
        capture_output=True, text=True).stdout
    data = json.loads(out)
    dur = float(data["format"]["duration"])
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return dur, has_audio


def normalize(idx, cid, nar):
    src = os.path.join(CLIP, "e01_%s_v3.mp4" % cid)
    dst = os.path.join(TMP, "seg%02d.mp4" % idx)
    dur, has_audio = probe(src)
    if nar:
        nar_path = os.path.join(VO, nar)
        ndur, _ = probe(nar_path)
        lead = 0.3                      # 旁白晚0.3秒进
        target = max(dur, lead + ndur + 0.3)
        pad = max(0.0, target - dur)
        vf = "scale=1280:720,fps=30"
        if pad > 0.01:
            vf += ",tpad=stop_mode=clone:stop_duration=%.3f" % pad
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-i", nar_path,
            "-filter_complex",
            "[0:v]%s[v];[1:a]adelay=%d|%d,apad,atrim=0:%.3f,aformat=sample_rates=44100:channel_layouts=stereo[a]"
            % (vf, int(lead*1000), int(lead*1000), target),
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", dst]
    elif has_audio:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", src,
            "-vf", "scale=1280:720,fps=30",
            "-af", "aformat=sample_rates=44100:channel_layouts=stereo",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", dst]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", src,
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-vf", "scale=1280:720,fps=30", "-shortest",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", dst]
    subprocess.run(cmd, check=True)
    return dst


def ts(sec):
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return "%02d:%02d:%06.3f" % (h, m, s)


if __name__ == "__main__":
    segs = []
    for i, (cid, sub, nar) in enumerate(SEQ):
        print("[规范化] %s" % cid)
        segs.append(normalize(i, cid, nar))

    # 拼接
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write("file '%s'\n" % s)
    rough = os.path.join(TMP, "e01_rough.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", lst, "-c", "copy", rough], check=True)

    # 字幕（逐段起止）
    srt = os.path.join(TMP, "e01.srt")
    t = 0.0; n = 0; lines = []
    for seg, (cid, sub, nar) in zip(segs, SEQ):
        d, _ = probe(seg)
        if sub:
            n += 1
            lines.append("%d\n%s --> %s\n%s\n" % (n, ts(t + 0.15).replace(".", ","),
                ts(t + d - 0.15).replace(".", ","), sub))
        t += d
    with open(srt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # 烧字幕出成片
    final = os.path.join(FIN, "e01_final_v1.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", rough,
        "-vf", "subtitles=%s:force_style='FontName=PingFang SC,FontSize=14,Outline=1,Shadow=0,MarginV=30'" % srt.replace("'", r"\'"),
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", final], check=True)
    d, _ = probe(final)
    print("[成片] %s（%.1f秒）" % (final, d))
