# -*- coding: utf-8 -*-
"""
seed-tts-2.0 第3轮：综合说戏词（上文情境＋人物状态＋怎么念三合一）＋换音色实测。
用户反馈：U1不够虚弱（缺处境状态）；U3最好但后半句过慢；知微换"开朗姐姐2.0"试。
产出：04_voice/_tts2_test/
"""
import base64
import json
import os
import uuid
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "_tts2_test")
os.makedirs(OUT, exist_ok=True)
API = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
APPID = ENV.get("VOLC_TTS2_APPID") or ENV["VOLC_TTS_APPID"]
TOKEN = ENV.get("VOLC_TTS2_TOKEN") or ENV["VOLC_TTS_ACCESS_TOKEN"]
RESOURCE = ENV.get("VOLC_TTS2_RESOURCE_ID", "seed-tts-2.0")

F_KL = "zh_female_kailangjiejie_uranus_bigtts"   # 开朗姐姐2.0（ID按命名规律推测，报错则要控制台确认）
F_VV = "zh_female_vv_uranus_bigtts"
M_YZ = "zh_male_m191_uranus_bigtts"

# 综合说戏词模板：〔上文情境〕＋〔身体/心理状态〕＋〔怎么念〕
INST_L03 = ("她躺在病床上弥留，油尽灯枯，刚听见丈夫冷漠地宣判她净身出户；"
            "用极其虚弱的气声说，气若游丝几乎发不出声，每个字之间都要喘一口气攒力气，"
            "声音里带着不甘和恨，但没有力气吼出来")
INST_L07B = ("他俯身贴在垂死妻子的耳边，布局十年今夜收官；"
             "用只有两人能听见的音量低声说，前半句是假客气的问句，短暂停顿后，"
             "后半句一字一顿但语速保持正常不拖沓，语气温和却咄咄逼人，藏着得逞的坏笑")
INST_L04 = ("她刚从死过一次的噩梦里惊醒，确认自己重生回到十年前，攥着那条没删的短信；"
            "由震惊转为狠厉，一字一顿地宣战，声音压得低但字字砸实，语速不快不慢")

TASKS = [
    ("K1_那辆车_开朗姐姐.mp3", F_KL, "那辆车，不是意外。", INST_L03),
    ("K2_宣战_开朗姐姐.mp3", F_KL, "这一世，我一个字，都不删。", INST_L04),
    ("V1b_那辆车_vv综合版.mp3", F_VV, "那辆车，不是意外。", INST_L03),
    ("Y3b_证据呢_云舟节奏修正.mp3", M_YZ, "证据呢？你连明天，都没有。", INST_L07B),
]


def tts2(speaker, text, instruction):
    req_params = {
        "text": text,
        "speaker": speaker,
        "audio_params": {"format": "mp3", "sample_rate": 24000},
        "additions": json.dumps(
            {"model": "seed-tts-2.0-expressive", "context_texts": [instruction]},
            ensure_ascii=False),
    }
    body = {"user": {"uid": "yinguoyan"}, "req_params": req_params}
    req = urllib.request.Request(API, data=json.dumps(body, ensure_ascii=False).encode(),
        headers={
            "X-Api-App-Id": APPID,
            "X-Api-Access-Key": TOKEN,
            "X-Api-Resource-Id": RESOURCE,
            "X-Api-Request-Id": str(uuid.uuid4()),
            "Content-Type": "application/json",
        })
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read().decode("utf-8", "ignore")
    audio = b""
    last_err = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("data"):
            audio += base64.b64decode(obj["data"])
        if obj.get("code") not in (0, None, 20000000):
            last_err = "code=%s msg=%s" % (obj.get("code"), obj.get("message"))
    if not audio:
        raise RuntimeError(last_err or ("无音频，响应前300字：" + raw[:300]))
    return audio


if __name__ == "__main__":
    for name, spk, text, inst in TASKS:
        try:
            audio = tts2(spk, text, inst)
            with open(os.path.join(OUT, name), "wb") as f:
                f.write(audio)
            print("[完成] %s" % name)
        except Exception as e:
            print("[失败] %s：%s" % (name, str(e)[:200]))
