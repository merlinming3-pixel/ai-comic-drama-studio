# -*- coding: utf-8 -*-
"""
配音表现力AB实验（第1集最差三句）。
现有接口（openspeech v1 + bigtts音色）上实测三个手段：
  B版＝SSML显式停顿（<break>替代省略号，若接口拒绝SSML则自动记录失败）
  C版＝改写标点＋更低语速＋情绪参数微调（纯现有参数组合的上限）
现版A＝04_voice/e01/ 里已有的mp3，AB对比试听。
产出：04_voice/_ab_test/
"""
import base64
import json
import os
import uuid
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "_ab_test")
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

V_SZW = "zh_female_gaolengyujie_moon_bigtts"
V_GJC = "zh_male_ruyaqingnian_mars_bigtts"
V_XRY = "zh_female_sajiaonvyou_moon_bigtts"

# (文件名, 音色, 文本, text_type, emotion, speed)
TASKS = [
    # l06 是你们……换了司机……（虚弱控诉）
    ("l06_B_ssml.mp3", V_SZW,
     '<speak>是你们<break time="700ms"/>换了<break time="300ms"/>司机<break time="500ms"/></speak>',
     "ssml", "sad", 0.8),
    ("l06_C_param.mp3", V_SZW, "是你们，换了司机。", "plain", "tear", 0.75),
    # l07 证据呢？你连明天都没有。（咄咄逼人）
    ("l07_B_ssml.mp3", V_GJC,
     '<speak>证据呢？<break time="600ms"/>你连明天，都没有。</speak>',
     "ssml", "angry", 0.95),
    ("l07_C_param.mp3", V_GJC, "证据呢？你连明天，都没有。", "plain", "hate", 0.9),
    # l04 医生说就这两天了。景琛哥，丧葬的钱——（小人得志的日常感）
    ("l04_B_ssml.mp3", V_XRY,
     '<speak>医生说就这两天了。<break time="400ms"/>景琛哥，丧葬的钱<break time="200ms"/></speak>',
     "ssml", "happy", 1.05),
    ("l04_C_param.mp3", V_XRY, "医生说就这两天了。景琛哥，丧葬的钱。", "plain", "novel_dialog", 1.0),
]


def tts(voice, text, text_type, emotion, speed):
    body = {
        "app": {"appid": APPID, "token": TOKEN, "cluster": CLUSTER},
        "user": {"uid": "yinguoyan"},
        "audio": {"voice_type": voice, "encoding": "mp3", "speed_ratio": speed},
        "request": {"reqid": str(uuid.uuid4()), "text": text,
                    "text_type": text_type, "operation": "query"},
    }
    if emotion:
        body["audio"]["emotion"] = emotion
        body["audio"]["enable_emotion"] = True
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer;" + TOKEN, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    if data.get("code") != 3000:
        raise RuntimeError("code=%s msg=%s" % (data.get("code"), data.get("message")))
    return base64.b64decode(data["data"])


if __name__ == "__main__":
    for name, voice, text, ttype, emo, spd in TASKS:
        try:
            audio = tts(voice, text, ttype, emo, spd)
            with open(os.path.join(OUT, name), "wb") as f:
                f.write(audio)
            print("[完成] %s" % name)
        except Exception as e:
            print("[失败] %s：%s" % (name, str(e)[:200]))
