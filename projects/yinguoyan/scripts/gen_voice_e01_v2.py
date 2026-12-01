# -*- coding: utf-8 -*-
"""
《因果眼》第1集配音 v2：seed-tts-2.0 说戏管线全量生成。
音色：知微/旁白=Vivi(vv)，顾景琛=云舟(m191)，许如意=灿灿2.0（暂定，待用户验收）。
说戏词=三合一模板（上文情境＋身体心理状态＋怎么念），经V1b/Y3b实测验证。
产出：04_voice/e01_v2/句ID.mp3（v1配音保留不动）
用法：python3 scripts/gen_voice_e01_v2.py [句ID...] 缺省=全部12句
"""
import base64
import json
import os
import sys
import time
import uuid
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "04_voice", "e01_v2")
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

V_SZW = "zh_female_vv_uranus_bigtts"        # 知微＋旁白（用户定角2026-07-04）
V_GJC = "zh_male_m191_uranus_bigtts"        # 顾景琛·云舟（用户定角）
V_XRY = "zh_female_cancan_uranus_bigtts"    # 许如意·灿灿2.0（暂定待验收）

# 句ID -> (音色, 台词, 三合一说戏词)
LINES = {
 "e01_s1_l01": (V_GJC, "律师昨天来过。字，你签得很漂亮。",
   "深夜病房，他站在垂死妻子的病床边宣判，十年布局今夜收官；"
   "用平静温和却没有一丝温度的语气说，像宣读一份文件，"
   "最后一句'签得很漂亮'像在夸一件物品，语气里带一点不易察觉的笑意"),

 "e01_s1_l02": (V_XRY, "姐，净身出户，也算出户。想开点。",
   "她抢到了姐妹的丈夫，此刻坐在垂死正妻的床尾剥着橘子晒战利品；"
   "用甜美轻快、幸灾乐祸的语气慢悠悠地说，小人得志藏不住的得意，"
   "'想开点'三个字尾音上扬带着笑"),

 "e01_s1_l03": (V_SZW, "那辆车，不是意外。",
   "她躺在病床上弥留，油尽灯枯，刚听见丈夫冷漠地宣判她净身出户；"
   "用极其虚弱的气声说，气若游丝几乎发不出声，每个字之间都要喘一口气攒力气，"
   "声音里带着不甘和恨，但没有力气吼出来"),

 "e01_s1_l04": (V_XRY, "医生说就这两天了。景琛哥，丧葬的钱——",
   "垂死的正妻刚挣扎着指控车祸有诈，她全当没听见，转头跟情夫谈正事，当事人就躺在两人中间；"
   "用自然轻快的语气说，像在谈一件日用品，"
   "最后'丧葬的钱'三个字说到一半突然停住，像话被人接走了"),

 "e01_s1_l05": (V_GJC, "走公司账。她最爱公司。",
   "情人问他丧葬费怎么办，垂死的妻子就躺在旁边；"
   "用处理公务的平淡语气说，语句均匀没有任何起伏，"
   "'她最爱公司'四个字轻描淡写地收尾，最后一个字轻轻放下不加重——比咆哮更狠"),

 "e01_s1_l06": (V_SZW, "是你们，换了司机……",
   "丈夫和闺蜜当着她的面商量她的身后事，她用生命里最后一口气指控他们；"
   "用极其虚弱的气声说，每个字都从齿缝里挤出来，字与字之间喘着气攒力，"
   "声音发抖，是恨也是不甘，说到最后气快断了"),

 "e01_s1_l07": (V_GJC, "证据呢？你连明天，都没有。",
   "他俯身贴在垂死妻子的耳边，布局十年今夜收官；"
   "用只有两人能听见的音量低声说，前半句是假客气的问句，短暂停顿后，"
   "后半句一字一顿但语速保持正常不拖沓，语气温和却咄咄逼人，藏着得逞的坏笑"),

 "e01_s1_l08": (V_SZW, "沈知微，三十二岁。我替顾家挣了十年钱，死在丈夫和闺蜜的笑声里。",
   "心跳已经停了，这是她死后的内心独白，给自己的一生盖棺定论；"
   "用平静得近乎冷的语气缓慢叙述，不煽情不哭腔，比哭更冷，"
   "像在念别人的讣告，念到'笑声里'三个字时几不可察地顿一下"),

 "e01_s2_l01": (V_SZW, "梦……？",
   "她刚从死过一次的噩梦里猛地惊醒坐起，大口喘着气，发现自己回到了十年前的卧室；"
   "用带着喘息的气音短促地问，惊魂未定，尾音上扬发颤"),

 "e01_s2_l02": (V_SZW, "这条短信……",
   "手机屏幕亮起，那条记忆里一字不差的暧昧短信就在眼前，前世的死和眼前的字对上了；"
   "用哑声缓慢地说，像从干涩的喉咙里磨出来，难以置信正在变成确认"),

 "e01_s2_l03": (V_SZW, "前世，我当她是姐妹撒娇，笑着删了。",
   "她盯着那条前世被自己笑着删掉的短信，这是她的内心独白；"
   "用平静低缓的语气说，带一丝对自己的嘲讽和钝痛，"
   "'笑着删了'四个字轻轻落下，像叹一口没叹出来的气"),

 "e01_s2_l04": (V_SZW, "这一世，我一个字，都不删。",
   "她刚从死过一次的噩梦里惊醒，确认自己重生回到十年前，攥着那条没删的短信；"
   "由震惊转为狠厉，一字一顿地宣战，声音压得低但字字砸实，语速不快不慢"),
}

ORDER = ["e01_s1_l01","e01_s1_l02","e01_s1_l03","e01_s1_l04","e01_s1_l05","e01_s1_l06",
         "e01_s1_l07","e01_s1_l08","e01_s2_l01","e01_s2_l02","e01_s2_l03","e01_s2_l04"]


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
    todo = sys.argv[1:] or ORDER
    ok = 0
    for lid in todo:
        spk, text, inst = LINES[lid]
        try:
            audio = tts2(spk, text, inst)
            with open(os.path.join(OUT, lid + ".mp3"), "wb") as f:
                f.write(audio)
            ok += 1
            print("[完成] %s.mp3" % lid)
        except Exception as e:
            print("[失败] %s：%s" % (lid, str(e)[:200]))
        time.sleep(0.5)
    print("\n汇总：成功 %d / %d" % (ok, len(todo)))
