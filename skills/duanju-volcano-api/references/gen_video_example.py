# -*- coding: utf-8 -*-
"""
《因果眼》第1集视频片段生成脚本（Seedance 2.0，方舟异步任务接口）。
用法：python3 scripts/gen_video_e01.py c01        # 生成单个镜头
      python3 scripts/gen_video_e01.py all        # 生成全部16段
产出：05_clips/e01/e01_cXX_v1.mp4
计费参考：约1元/秒（720p测试档更低），对话段带参考音频做口型同步。
"""
import base64
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "03_storyboard", "e01")
VO = os.path.join(ROOT, "04_voice", "e01")
OUT = os.path.join(ROOT, "05_clips", "e01")
BASE = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
KEY = ENV["ARK_API_KEY"]
MODEL = ENV.get("SEEDANCE_MODEL", "doubao-seedance-2-0-260128")
RESOLUTION = ENV.get("SEEDANCE_RESOLUTION", "720p")  # 测试期720p，量产期再议

def img_item(path, role):
    with open(path, "rb") as f:
        url = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return {"type": "image_url", "image_url": {"url": url}, "role": role}

def audio_item(path):
    with open(path, "rb") as f:
        url = "data:audio/mp3;base64," + base64.b64encode(f.read()).decode()
    return {"type": "audio_url", "audio_url": {"url": url}}

# 镜头 -> (秒数, 视频动态提示词, 底图, 尾帧底图或None, 参考音频或None)
C = lambda n: os.path.join(SB, n)
A = lambda n: os.path.join(VO, n)
CLIPS = {
 "c01": (4, "监护仪屏幕上心跳折线缓慢规律跳动，屏幕幽光轻微闪烁，固定机位", C("e01_c01_v2.png"), None, None),
 "c02": (4, "他居高临下俯视镜头方向，神情温和冷漠地说话，口型与参考音频完全同步，固定机位", C("e01_c02_v2.png"), None, A("e01_s1_l01.mp3")),
 "c03": (4, "她低头剥着橘子，头也不抬地说话，嘴角敷衍地笑，口型与参考音频完全同步，固定机位", C("e01_c03_v2.png"), None, A("e01_s1_l02.mp3")),
 "c04": (4, "她躺在病床上虚弱地说话，胸口微弱起伏，口型与参考音频完全同步，镜头缓慢推近", C("e01_c04_v2.png"), None, A("e01_s1_l03.mp3")),
 "c05": (4, "她转头说话，神情自然轻快，说到最后一个字戛然而止，口型与参考音频完全同步，固定机位", C("e01_c05_v2.png"), None, A("e01_s1_l04.mp3")),
 "c06": (4, "他眼皮低垂淡漠地说话，几乎没有表情变化，口型与参考音频完全同步，固定机位", C("e01_c06_v2.png"), None, A("e01_s1_l05.mp3")),
 "c07": (4, "她双眼含泪用尽力气说话，嘴唇颤抖，口型与参考音频完全同步，固定机位", C("e01_c07_v2.png"), None, A("e01_s1_l06.mp3")),
 "c08": (6, "男人俯身贴近女人耳边低声说话，嘴角浮起轻蔑笑意，口型与参考音频完全同步，固定机位，画面从首帧自然过渡到尾帧", C("e01_c08_a_v2.png"), C("e01_c08_b_v2.png"), A("e01_s1_l07.mp3")),
 "c09": (4, "监护仪心跳折线由跳动逐渐拉成一条直线，屏幕幽光定格，固定机位", C("e01_c09_a_v2.png"), C("e01_c09_b_v2.png"), None),
 "c10": (5, "画面缓慢拉远并渐渐变暗，三人静止如剪影，只有监护仪幽光闪烁", C("e01_c10_v2.png"), None, None),
 "c11": (4, "女人从躺卧猛地坐起大口喘气，随后开口说话，口型与参考音频完全同步，轻微手持感，画面从首帧自然过渡到尾帧", C("e01_c11_a_v2.png"), C("e01_c11_b_v2.png"), A("e01_s2_l01.mp3")),
 "c12": (4, "手机屏幕光轻微闪烁，握手机的手指微微收紧，屏幕上的短信文字保持清晰不变，固定机位", C("e01_c12_v2.png"), None, None),
 "c13": (4, "镜头向墙上日历缓慢推近，纸页轻轻颤动", C("e01_c13_v2.png"), None, None),
 "c14": (4, "她盯着手机屏幕哑声说话，屏幕冷光在脸上闪烁，口型与参考音频完全同步，固定机位", C("e01_c14_v2.png"), None, A("e01_s2_l02.mp3")),
 "c15": (4, "指尖在屏幕上方微微颤抖，悬停不落，屏幕光闪烁，固定机位", C("e01_c15_v2.png"), None, None),
 "c16": (6, "她静止半秒后开口，眼神由震惊转为狠厉，一字一顿说话，口型与参考音频完全同步，镜头缓慢推近，说完之后画面渐暗", C("e01_c16_v2.png"), None, A("e01_s2_l04.mp3")),
}


def submit(cid, dur, prompt, first, last, audio):
    # 两种模式不可混用：带音频=参考媒体模式（reference_image/reference_audio）；无音频=首尾帧模式
    if audio:
        text = (prompt + "。2.5D国漫插画风格，人物与场景和参考图完全一致，人物口型与参考音频完全同步。"
                " --resolution %s --duration %d --ratio 9:16 --watermark false" % (RESOLUTION, dur))
        content = [{"type": "text", "text": text}, img_item(first, "reference_image")]
        if last:
            content.append(img_item(last, "reference_image"))
        ai = audio_item(audio); ai["role"] = "reference_audio"
        content.append(ai)
    else:
        text = (prompt + "。2.5D国漫插画风格，画面与首帧图片完全同一人物同一场景。"
                " --resolution %s --duration %d --ratio 9:16 --watermark false" % (RESOLUTION, dur))
        content = [{"type": "text", "text": text}, img_item(first, "first_frame")]
        if last:
            content.append(img_item(last, "last_frame"))
    body = {"model": MODEL, "content": content}
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())["id"]


def poll(task_id, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        req = urllib.request.Request(BASE + "/" + task_id,
            headers={"Authorization": "Bearer " + KEY})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        st = data.get("status")
        if st == "succeeded":
            return data["content"]["video_url"]
        if st in ("failed", "cancelled"):
            raise RuntimeError("任务%s：%s" % (st, json.dumps(data.get("error", {}), ensure_ascii=False)[:300]))
        time.sleep(6)
    raise RuntimeError("轮询超时")


def gen(cid):
    dur, prompt, first, last, audio = CLIPS[cid]
    print("[提交] %s（%d秒%s%s）" % (cid, dur, "，首尾帧" if last else "", "，带参考音频" if audio else ""))
    try:
        tid = submit(cid, dur, prompt, first, last, audio)
        url = poll(tid)
        out = os.path.join(OUT, "e01_%s_v1.mp4" % cid)
        with urllib.request.urlopen(url, timeout=300) as v:
            with open(out, "wb") as f:
                f.write(v.read())
        print("[完成] e01_%s_v1.mp4" % cid)
        return True
    except Exception as e:
        print("[失败] %s：%s" % (cid, str(e)[:400]))
        return False


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    arg = sys.argv[1] if len(sys.argv) > 1 else "c01"
    todo = list(CLIPS) if arg == "all" else [arg]
    ok = 0
    for cid in todo:
        if gen(cid):
            ok += 1
    print("\n汇总：成功 %d / %d" % (ok, len(todo)))
