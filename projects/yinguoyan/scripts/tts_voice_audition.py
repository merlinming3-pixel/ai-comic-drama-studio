# -*- coding: utf-8 -*-
"""
音色海选：给三位主角各试若干候选音色，每个音色合成同一句代表台词，供用户试听定夺。
候选ID来自豆包大模型音色列表（bigtts系列）；不存在/未开通的ID会报错并记录，不影响其他候选。
产出：04_voice/_audition/角色_音色名.mp3
"""
import base64
import json
import os
import uuid
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "_audition")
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

# 角色 -> (代表台词SSML, emotion, speed, [(标签, 音色ID), ...])
AUDITION = {
 "知微": ('<speak>这一世，<break time="500ms"/>我一个字，<break time="300ms"/>都不删。</speak>',
   "angry", 0.9, [
   ("现用_高冷御姐", "zh_female_gaolengyujie_moon_bigtts"),
   ("候选_爽快思思", "zh_female_shuangkuaisisi_moon_bigtts"),
   ("候选_知性温婉", "zh_female_zhixingwenwan_mars_bigtts"),
   ("候选_灿灿", "zh_female_cancan_mars_bigtts"),
 ]),
 "景琛": ('<speak>证据呢？<break time="600ms"/>你连明天，都没有。</speak>',
   "hate", 0.9, [
   ("现用_儒雅青年", "zh_male_ruyaqingnian_mars_bigtts"),
   ("候选_霸气青叔", "zh_male_baqiqingshu_moon_bigtts"),
   ("候选_醇厚低音", "zh_male_chunhoudiyin_mars_bigtts"),
   ("候选_深夜播客", "zh_male_shenyeboke_moon_bigtts"),
 ]),
 "如意": ('<speak>姐，净身出户，<break time="250ms"/>也算出户。<break time="400ms"/>想开点。</speak>',
   "happy", 1.1, [
   ("现用_撒娇女友", "zh_female_sajiaonvyou_moon_bigtts"),
   ("候选_魅力女友", "zh_female_meilinvyou_moon_bigtts"),
   ("候选_甜美悦悦", "zh_female_tianmeiyueyue_moon_bigtts"),
 ]),
}


def tts(voice, text, emotion, speed):
    body = {
        "app": {"appid": APPID, "token": TOKEN, "cluster": CLUSTER},
        "user": {"uid": "yinguoyan"},
        "audio": {"voice_type": voice, "encoding": "mp3", "speed_ratio": speed,
                  "emotion": emotion, "enable_emotion": True},
        "request": {"reqid": str(uuid.uuid4()), "text": text,
                    "text_type": "ssml", "operation": "query"},
    }
    req = urllib.request.Request(API, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer;" + TOKEN, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    if data.get("code") != 3000:
        raise RuntimeError("code=%s msg=%s" % (data.get("code"), data.get("message")))
    return base64.b64decode(data["data"])


if __name__ == "__main__":
    ok, bad = [], []
    for role, (text, emo, spd, cands) in AUDITION.items():
        for label, vid in cands:
            name = "%s_%s.mp3" % (role, label)
            try:
                audio = tts(vid, text, emo, spd)
                with open(os.path.join(OUT, name), "wb") as f:
                    f.write(audio)
                ok.append(name)
                print("[完成] %s" % name)
            except Exception as e:
                bad.append((name, str(e)[:120]))
                print("[失败] %s：%s" % (name, str(e)[:120]))
    print("\n可听 %d 个，失败 %d 个" % (len(ok), len(bad)))
