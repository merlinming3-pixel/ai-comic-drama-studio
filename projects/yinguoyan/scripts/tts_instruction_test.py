# -*- coding: utf-8 -*-
"""
语音指令/标签/上下文引用——现有账号能力边界实测。
同一句台词、同一音色（现用高冷御姐），四种写法对照：
  T0 基线：纯台词
  T1 指令：[#用……说]台词
  T2 标签：[情境描述]台词
  T3 上下文：[#上一句台词]本句台词
判定：对比时长——括号内容若被念出来，时长会显著变长（约4字/秒）；
      没被念出来且语气有变化＝功能生效（语气变化需人耳确认）。
产出：04_voice/_instruction_test/
"""
import base64
import json
import os
import uuid
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "_instruction_test")
os.makedirs(OUT, exist_ok=True)
API = "https://openspeech.bytedance.com/api/v1/tts"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
APPID = ENV["VOLC_TTS_APPID"]
TOKEN = ENV["VOLC_TTS_ACCESS_TOKEN"]
CLUSTER = ENV.get("VOLC_TTS_CLUSTER", "volcano_tts")

V = "zh_female_gaolengyujie_moon_bigtts"
V2 = "zh_female_sajiaonvyou_moon_bigtts"

TASKS = [
    ("T0_基线.mp3", V, "那辆车，不是意外。"),
    ("T1_指令.mp3", V, "[#用虚弱的气声说，词与词之间攒着力气，每个字都从齿缝里挤出来]那辆车，不是意外。"),
    ("T2_标签.mp3", V, "[躺在病床上气息奄奄，用尽最后力气，眼里含着恨]那辆车，不是意外。"),
    ("T3_上下文.mp3", V, "[#证据呢？你连明天都没有。]这一世，我一个字都不删。"),
    ("T3b_无上下文对照.mp3", V, "这一世，我一个字都不删。"),
    ("T4_如意指令.mp3", V2, "[#用甜腻里带着幸灾乐祸的语气，慢悠悠地说]姐，净身出户，也算出户。想开点。"),
]


def tts(voice, text):
    body = {
        "app": {"appid": APPID, "token": TOKEN, "cluster": CLUSTER},
        "user": {"uid": "yinguoyan"},
        "audio": {"voice_type": voice, "encoding": "mp3", "speed_ratio": 1.0},
        "request": {"reqid": str(uuid.uuid4()), "text": text,
                    "text_type": "plain", "operation": "query"},
    }
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer;" + TOKEN, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    if data.get("code") != 3000:
        raise RuntimeError("code=%s msg=%s" % (data.get("code"), data.get("message")))
    return base64.b64decode(data["data"])


if __name__ == "__main__":
    for name, voice, text in TASKS:
        try:
            audio = tts(voice, text)
            with open(os.path.join(OUT, name), "wb") as f:
                f.write(audio)
            print("[完成] %s" % name)
        except Exception as e:
            print("[失败] %s：%s" % (name, str(e)[:200]))
