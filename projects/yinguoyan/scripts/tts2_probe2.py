# -*- coding: utf-8 -*-
"""
seed-tts-2.0 第2轮探针：官方2.0音色（_uranus_）＋context_texts说戏指令实测。
对照组：
  U0 基线（纯台词，无指令）
  U1 说戏指令（additions.context_texts + expressive模型）
  U2 正文内联[#指令]（验证2.0正文吃不吃内联写法——时长判定是否被念出）
  U3 男声说戏（顾景琛句）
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

F_VV = "zh_female_vv_uranus_bigtts"
M_YZ = "zh_male_m191_uranus_bigtts"

# (文件名, 音色, 正文, 说戏指令或None)
TASKS = [
    ("U0_基线_vv.mp3", F_VV, "那辆车，不是意外。", None),
    ("U1_说戏_vv.mp3", F_VV, "那辆车，不是意外。",
     "用虚弱的气声说，词与词之间攒着力气，每个字都从齿缝里挤出来，带着恨意"),
    ("U2_内联指令_vv.mp3", F_VV, "[#用虚弱的气声说，每个字都从齿缝里挤出来]那辆车，不是意外。", None),
    ("U3_说戏_男声.mp3", M_YZ, "证据呢？你连明天，都没有。",
     "俯身贴在对方耳边低声说，前半句假客气，停顿后一字一顿，语气温和却咄咄逼人，带着布局得逞的坏笑"),
    ("U4_宣战_vv.mp3", F_VV, "这一世，我一个字，都不删。",
     "刚从噩梦里惊醒确认自己重生了，由震惊转为狠厉，一字一顿地宣战，声音压得低但字字砸实"),
]


def tts2(speaker, text, instruction):
    req_params = {
        "text": text,
        "speaker": speaker,
        "audio_params": {"format": "mp3", "sample_rate": 24000},
    }
    additions = {"model": "seed-tts-2.0-expressive"}
    if instruction:
        additions["context_texts"] = [instruction]
    req_params["additions"] = json.dumps(additions, ensure_ascii=False)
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
            print("[完成] %s（%d字节）" % (name, len(audio)))
        except urllib.error.HTTPError as e:
            print("[失败] %s：HTTP %d %s" % (name, e.code, e.read().decode()[:200]))
        except Exception as e:
            print("[失败] %s：%s" % (name, str(e)[:200]))
