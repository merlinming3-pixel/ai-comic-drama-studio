# -*- coding: utf-8 -*-
"""
《因果眼》第1集视频 v3：全新规则版（新底图＋v2说戏配音＋七层提示词含交流四要素/表演五件套/景别锁）。
并发模式：全部提交→统一轮询（视频接口天然异步）。
用法：python3 scripts/gen_video_e01_v3.py c03 c06
产出：05_clips/e01_v3/
"""
import base64
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "03_storyboard", "e01")
VO = os.path.join(ROOT, "04_voice", "e01_v2")
OUT = os.path.join(ROOT, "05_clips", "e01_v3")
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
RESOLUTION = ENV.get("SEEDANCE_RESOLUTION", "720p")

P = ("写实系3D国漫CG渲染，影视级国产年番质感，PBR物理材质，成熟成年人的真实五官与八头身比例，"
     "五官立体深邃、成人向精致面容，写实级皮肤纹理细腻通透，发丝根根清晰，"
     "电影级景深，冷暖撞色光影，画面干净无噪点，影视级镜头质感。")

C = lambda n: os.path.join(SB, n)
A = lambda n: os.path.join(VO, n)

# 镜号 -> (秒数, 七层提示词, 底图, 尾帧或None, 音频或None)
CLIPS = {
 "c03": (6,
   P + "剧情：前世弥留之夜，闺蜜许如意坐在病床边剥着橘子，对床上垂死的沈知微说风凉话："
   "【姐，净身出户，也算出户。想开点。】——这句话是对床上的病人说的"
   "（心理动机：抢到了她的男人，忍不住在她咽气前晒一晒，小人得志、藏不住的得意）。"
   "画面锚点：完全沿用参考图的构图、人物站位、场景、机位、光影——隔床双人构图：画面左侧是坐着剥橘子的许如意，"
   "画面右下是病床与躺着的沈知微，禁止大幅改动画面结构，禁止调换人物位置。"
   "**近景取景与参考图完全一致，禁止拉远。**"
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：许如意整个人是松弛的、带着得意的：她斜坐在陪护椅里，手上剥橘子的动作从头到尾没有停过，"
   "头随说话的节奏轻轻晃，肩膀随呼吸起伏，嘴唇随台词开合、口型与参考音频完全同步；"
   "说到【也算出户】时身体朝床的方向凑近了半寸、嘴角压不住地翘起来，说完【想开点】直起身子，"
   "眼尾余光扫过床上的人，鼻息里带出一点笑，然后继续低头剥橘子，指尖不紧不慢。"
   "整个过程中，床上的沈知微闭着眼，但她的眉心从对方开口起就慢慢蹙紧，"
   "搭在被沿的手指一点点收拢，在【想开点】落下的那刻攥住了被角。"
   "窗帘在夜风里极轻微地浮动，监护仪的波形持续爬行。两人都不出画框、不离开各自的位置。"
   "收尾：她低头剥着橘子，动作自然收住；人物长相、服装与场景全程与参考图完全一致。",
   C("e01_c03_v3.png"), None, A("e01_s1_l02.mp3")),

 "c06": (4,
   P + "剧情：许如意隔着病床问顾景琛丧葬的钱怎么办，他对她平静作答："
   "【走公司账。她最爱公司。】——当着躺在两人中间的垂死妻子，谈她的身后事"
   "（这句话是对前景的许如意说的；心理动机：妻子已是处理完的旧账——居高临下的宣判，轻描淡写比咆哮更狠；"
   "演法提示：说这句时一眼都不看病床）。"
   "画面锚点：完全沿用参考图的构图、人物站位、场景、机位、光影——过肩近景：画面左下前景是许如意虚化的发顶与肩线，"
   "画面下部是病床与躺着的沈知微，中近景右侧是站立的顾景琛，禁止大幅改动画面结构，禁止调换人物位置。"
   "**近景取景与参考图完全一致，他占画面中部偏右，禁止拉远。**"
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：顾景琛整个人是端着的、公务式的冷静：他站在床边，重心在两脚间极缓慢地游移，"
   "肩线随呼吸起落，下颌随语句微微起伏；视线落在前景女子的方向，全程没有一次瞟向床上的病人；"
   "嘴唇随台词开合，口型与参考音频完全同步；说到【她最爱公司】时下颌几不可察地抬了半分、"
   "最后一个字轻轻放下，说完才缓缓眨一次眼，垂着的指尖在裤缝旁轻轻捻了一下。"
   "整个过程中，前景许如意的发顶随听话轻轻点动、肩线微微起伏；"
   "床上的病人胸口微弱起伏，眉心随他的话一点点蹙起，在【她最爱公司】落地时到达顶点。"
   "窗玻璃上城市灯火微微闪烁，监护仪波形持续爬行。三人都不离开各自的位置。"
   "收尾：他闭口，目光停在她的方向，动作自然收住；全程与参考图完全一致。",
   C("e01_c06_v3.png"), None, A("e01_s1_l05.mp3")),
}


def img_item(path, role):
    with open(path, "rb") as f:
        url = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return {"type": "image_url", "image_url": {"url": url}, "role": role}


def audio_item(path):
    with open(path, "rb") as f:
        url = "data:audio/mp3;base64," + base64.b64encode(f.read()).decode()
    return {"type": "audio_url", "audio_url": {"url": url}, "role": "reference_audio"}


def submit(cid):
    dur, prompt, first, last, audio = CLIPS[cid]
    text = prompt + " --resolution %s --duration %d --ratio 16:9 --watermark false" % (RESOLUTION, dur)
    if audio:
        content = [{"type": "text", "text": text}, img_item(first, "reference_image")]
        if last:
            content.append(img_item(last, "reference_image"))
        content.append(audio_item(audio))
    else:
        content = [{"type": "text", "text": text}, img_item(first, "first_frame")]
        if last:
            content.append(img_item(last, "last_frame"))
    body = {"model": MODEL, "content": content}
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            tid = json.loads(resp.read())["id"]
        print("[提交] %s -> %s" % (cid, tid))
        return tid
    except urllib.error.HTTPError as e:
        print("[提交失败] %s：HTTP %d %s" % (cid, e.code, e.read().decode()[:300]))
        return None


def poll_all(tasks, timeout=1200):
    t0 = time.time()
    done = {}
    while time.time() - t0 < timeout and len(done) < len(tasks):
        for cid, tid in tasks.items():
            if cid in done or tid is None:
                continue
            req = urllib.request.Request(BASE + "/" + tid,
                headers={"Authorization": "Bearer " + KEY})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
            st = data.get("status")
            if st == "succeeded":
                url = data["content"]["video_url"]
                out = os.path.join(OUT, "e01_%s_v3.mp4" % cid)
                with urllib.request.urlopen(url, timeout=300) as v:
                    with open(out, "wb") as f:
                        f.write(v.read())
                print("[完成] e01_%s_v3.mp4" % cid)
                done[cid] = True
            elif st in ("failed", "cancelled"):
                print("[失败] %s：%s" % (cid, json.dumps(data.get("error", {}), ensure_ascii=False)[:300]))
                done[cid] = False
        time.sleep(6)
    return done


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    todo = sys.argv[1:] or ["c03", "c06"]
    tasks = {cid: submit(cid) for cid in todo}   # 全部提交
    poll_all({k: v for k, v in tasks.items() if v})  # 统一轮询
