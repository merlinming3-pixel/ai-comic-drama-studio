# -*- coding: utf-8 -*-
"""
语音合成大模型2.0（v3接口）连通性探针＋说戏能力实测。
接口：POST https://openspeech.bytedance.com/api/v3/tts/unidirectional
鉴权：X-Api-App-Id + X-Api-Access-Key + X-Api-Resource-Id: seed-tts-2.0
响应：HTTP chunked 流式JSON行，逐行取 data 字段(base64)拼接成音频。
测试：T0基线 / T1说戏指令 / T2状态标签 / T3上下文引用（判定：括号是否被念出来→时长对比）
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

SPK = "zh_female_gaolengyujie_moon_bigtts"

TASKS = [
    ("T0_基线.mp3", "那辆车，不是意外。", None),
    ("T1_指令.mp3", "[#用虚弱的气声说，词与词之间攒着力气，每个字都从齿缝里挤出来]那辆车，不是意外。", None),
    ("T2_标签.mp3", "[躺在病床上气息奄奄，用尽最后力气，眼里含着恨]那辆车，不是意外。", {"use_tag_parser": True}),
    ("T3_上下文.mp3", "[#证据呢？你连明天都没有。]这一世，我一个字都不删。", None),
]


def tts2(text, additions=None):
    req_params = {
        "text": text,
        "speaker": SPK,
        "audio_params": {"format": "mp3", "sample_rate": 24000},
    }
    if additions:
        req_params["additions"] = json.dumps(additions)
    body = {"user": {"uid": "yinguoyan"}, "req_params": req_params}
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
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
        raise RuntimeError(last_err or ("无音频返回，原始响应前300字：" + raw[:300]))
    return audio


if __name__ == "__main__":
    for name, text, adds in TASKS:
        try:
            audio = tts2(text, adds)
            with open(os.path.join(OUT, name), "wb") as f:
                f.write(audio)
            print("[完成] %s（%d字节）" % (name, len(audio)))
        except urllib.error.HTTPError as e:
            print("[失败] %s：HTTP %d %s" % (name, e.code, e.read().decode()[:300]))
        except Exception as e:
            print("[失败] %s：%s" % (name, str(e)[:300]))
