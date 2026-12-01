# -*- coding: utf-8 -*-
"""
《因果眼》第1集配音生成脚本（豆包TTS HTTP接口）。
清单来源：04_voice/e01/e01_配音清单_v1.md（人读版）；本脚本是其API参数翻译（机器执行版）。
用法：python3 scripts/gen_voice_e01.py test        # 只合成 S2-L04 一句试听
      python3 scripts/gen_voice_e01.py all         # 合成全部12句
产出：04_voice/e01/e01_sX_lXX.mp3
费用：全集约142字，不足1元。
"""
import base64
import json
import os
import sys
import time
import uuid
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "e01")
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

# 句ID -> (音色, 文本, 情绪参数emotion或None, 语速speed_ratio)
# 情绪参数为豆包TTS支持的枚举值，由配音清单的人读指令翻译而来
LINES = {
 "e01_s1_l01": (V_GJC, "律师昨天来过。字，你签得很漂亮。", "annoyed", 1.05),
 "e01_s1_l02": (V_XRY, "姐，净身出户，也算出户。想开点。", "happy", 1.1),
 "e01_s1_l03": (V_SZW, "那辆车……不是意外……", "sad", 0.9),
 "e01_s1_l04": (V_XRY, "医生说就这两天了。景琛哥，丧葬的钱——", None, 1.1),
 "e01_s1_l05": (V_GJC, "走公司账。她最爱公司。", None, 1.0),
 "e01_s1_l06": (V_SZW, "是你们……换了司机……", "sad", 0.9),
 "e01_s1_l07": (V_GJC, "证据呢？你连明天都没有。", "annoyed", 1.05),
 "e01_s1_l08": (V_SZW, "沈知微，三十二岁。替顾家挣了十年钱，死在丈夫和闺蜜的笑声里。", "novel_dialog", 1.0),
 "e01_s2_l01": (V_SZW, "梦……？", "surprise", 1.0),
 "e01_s2_l02": (V_SZW, "这条短信……", "surprise", 1.0),
 "e01_s2_l03": (V_SZW, "前世，她当它是姐妹撒娇，笑着删了。", "novel_dialog", 1.0),
 "e01_s2_l04": (V_SZW, "这一世，我一个字都不删。", "angry", 1.05),
}


def tts(sid, voice, text, emotion, speed):
    audio = {"voice_type": voice, "encoding": "mp3", "speed_ratio": speed}
    if emotion:
        audio["emotion"] = emotion
        audio["enable_emotion"] = True
    body = {
        "app": {"appid": APPID, "token": TOKEN, "cluster": CLUSTER},
        "user": {"uid": "yinguoyan"},
        "audio": audio,
        "request": {"reqid": str(uuid.uuid4()), "text": text,
                    "text_type": "plain", "operation": "query"},
    }
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer;" + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("[失败] %s HTTP %s：%s" % (sid, e.code, e.read().decode()[:400]))
        return False
    if data.get("code") != 3000:
        print("[失败] %s 接口返回：%s" % (sid, json.dumps(data, ensure_ascii=False)[:400]))
        return False
    with open(os.path.join(OUT, sid + ".mp3"), "wb") as f:
        f.write(base64.b64decode(data["data"]))
    print("[完成] %s.mp3（%s，情绪=%s，语速=%s）" % (sid, voice.split("_")[2], emotion or "默认", speed))
    return True


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    todo = {"e01_s2_l04": LINES["e01_s2_l04"]} if mode == "test" else LINES
    ok = 0
    for sid, (v, t, e, s) in todo.items():
        if tts(sid, v, t, e, s):
            ok += 1
        time.sleep(0.5)
    print("\n汇总：成功 %d / %d" % (ok, len(todo)))
