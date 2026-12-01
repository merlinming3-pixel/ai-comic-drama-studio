# -*- coding: utf-8 -*-
"""
《因果眼》第1集视频片段生成（v3线16:9横屏，Seedance 2.0）。
用法：python3 scripts/gen_video_e01_16x9.py c06
产出：05_clips/e01/e01_cXX_v3.mp4
提示词=七层结构（风格/剧情情绪根源+台词原文/画面锚点/运镜+禁止项/精细动态/收尾/参考图分工）。
试跑纪律：先跑c06（双人同框+口型同步，技术含量最高）经用户验收，再逐步补齐其余镜头。
计费约1元/秒（720p测试档更低）。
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
RESOLUTION = ENV.get("SEEDANCE_RESOLUTION", "720p")

# 七层第1层：全局风格（逐字=风格卡v2.1前缀）
P = ("写实系3D国漫CG渲染，影视级国产年番质感，PBR物理材质，成熟成年人的真实五官与八头身比例，"
     "五官立体深邃、成人向精致面容，写实级皮肤纹理细腻通透，发丝根根清晰，"
     "电影级景深，冷暖撞色光影，画面干净无噪点，影视级镜头质感。")
ANCHOR = "完全沿用参考图的构图、人物站位、场景、机位、光影，禁止大幅改动画面结构，禁止调换人物位置。"


def img_item(path, role):
    with open(path, "rb") as f:
        url = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return {"type": "image_url", "image_url": {"url": url}, "role": role}


def audio_item(path):
    with open(path, "rb") as f:
        url = "data:audio/mp3;base64," + base64.b64encode(f.read()).decode()
    return {"type": "audio_url", "audio_url": {"url": url}, "role": "reference_audio"}


C = lambda n: os.path.join(SB, n)
A = lambda n: os.path.join(VO, n)

# 镜头 -> (秒数, 七层视频提示词, 底图, 尾帧或None, 参考音频或None)
CLIPS = {
 "c01": (4,
   P + "剧情：深夜病房，弥留之际的宁静假象，只有仪器还在数着倒计时。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "画面动态：监护仪屏幕上的绿色心电波形匀速向右爬行、规律跳动，读数数字轻微闪烁，"
   "屏幕幽光在仪器边框上微微波动，画面其余部分完全静止。"
   "收尾：波形一直规律跳动到画面结束，场景样貌全程与参考图一致。",
   C("e01_c01_v3.png"), None, None),

 "c02": (4,
   P + "剧情：前世弥留之夜，病床上的妻子仰视床边的丈夫顾景琛，他居高临下宣判式地开口："
   "【律师昨天来过。字，你签得很漂亮。】温和的语气里没有一丝温度。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止大幅推拉。"
   "人物动态：男人只有面部在表演——他低头俯视镜头方向，嘴唇随台词开合，口型与参考音频完全同步，"
   "说到【签得很漂亮】时嘴角轻轻一勾又归于平静；身体保持站立不动，天花板与壁灯静止。"
   "收尾：说完后他静静俯视镜头，画面在静止中结束，人物长相与场景全程与参考图一致。",
   C("e01_c02_v3.png"), None, A("e01_s1_l01.mp3")),

 "c03": (4,
   P + "剧情：病床边，闺蜜许如意坐在陪护椅上剥橘子，头也不抬地对床上垂死的正妻说风凉话："
   "【姐，净身出户，也算出户。想开点。】语气甜美，事不关己。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：前景女子低着头，指尖持续做剥橘子的小动作，嘴唇随台词开合，口型与参考音频完全同步，"
   "嘴角挂着敷衍的浅笑，全程没有抬头；中景病床上的病人与右后景站立的男人保持静止。"
   "收尾：说完后她继续低头剥橘子，画面在她指尖的小动作中结束，人物与场景全程与参考图一致。",
   C("e01_c03_v3.png"), None, A("e01_s1_l02.mp3")),

 "c04": (4,
   P + "剧情：病床上弥留的沈知微用尽力气开口，气声破碎："
   "【那辆车……不是意外……】说一个字都要攒半口气。"
   + ANCHOR +
   "运镜：镜头缓慢向她的脸推近，禁止平移、禁止旋转。"
   "人物动态：她只有面部在表演——胸口微弱起伏，嘴唇轻微开合，口型与参考音频完全同步，"
   "半睁的双眼努力聚焦，睫毛微微颤动；头部陷在枕头里几乎不动，被面与输液管静止。"
   "收尾：说完后她的眼睛仍勉强睁着，画面在推近中结束，病容与场景全程与参考图一致。",
   C("e01_c04_v3.png"), None, A("e01_s1_l03.mp3")),

 "c05": (4,
   P + "剧情：许如意转头看向床尾方向站着的顾景琛，谈起丧葬费像谈日用品："
   "【医生说就这两天了。景琛哥，丧葬的钱——】话说到一半戛然而止。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：前景女子保持转头姿态，嘴唇随台词开合，口型与参考音频完全同步，神情自然轻快，"
   "说到最后一个字忽然停住、嘴微张；手里捏着剥了一半的橘子不动，中景病床与右后景男人保持静止。"
   "收尾：她停在话说一半的微张嘴型上，画面静止结束，人物与场景全程与参考图一致。",
   C("e01_c05_v3.png"), None, A("e01_s1_l04.mp3")),

 "c07": (4,
   P + "剧情：病床上的沈知微用生命里最后的力气指控，死死盯着床边的丈夫："
   "【是你们……换了司机……】每个字都从齿缝里挤出来。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：她只有面部在表演——布满血丝的双眼死死盯向画面右上方，眼神是恨与清醒，"
   "嘴唇颤抖着开合，口型与参考音频完全同步，下颌绷紧；头部几乎不动，枕头与被面静止。"
   "收尾：说完后她仍死死盯着那个方向，画面静止结束，面容与场景全程与参考图一致。",
   C("e01_c07_v3.png"), None, A("e01_s1_l06.mp3")),

 "c08": (6,
   P + "剧情：顾景琛俯身贴在垂死妻子的耳边，用只有两人能听见的音量低声说："
   "【证据呢？你连明天都没有。】说完嘴角浮起轻蔑的笑意——全剧第一记重锤。"
   + ANCHOR +
   "运镜：镜头缓慢向两人的脸推近，禁止平移、禁止旋转。"
   "人物动态：俯身的男人嘴唇随台词开合，口型与参考音频完全同步，说完后嘴角缓缓浮起轻蔑笑意；"
   "床上的女人瞳孔轻微颤动、呼吸变乱，两人的身体姿态保持不变。"
   "收尾：他贴在她耳边带笑定住，画面在推近中结束，人物与场景全程与参考图一致。",
   C("e01_c08a_v3.png"), None, A("e01_s1_l07.mp3")),

 "c09": (4,
   P + "剧情：生命终止的瞬间——监护仪上的心跳停了。"
   "画面动态：监护仪屏幕上的绿色心电波形由规律跳动逐渐变缓，最后拉成一条水平直线，读数归零，"
   "屏幕幽光定格，画面从首帧的跳动状态自然过渡到尾帧的直线状态。"
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "收尾：直线横贯屏幕定格到画面结束，监护仪样貌全程与参考图一致。",
   C("e01_c09a_v3.png"), C("e01_c09b_v3.png"), None),

 "c10": (5,
   P + "剧情：俯瞰整间病房，沈知微死了，丈夫与闺蜜静立床边，像一场戏落幕。"
   + ANCHOR +
   "运镜：镜头缓慢拉远，同时画面渐渐变暗，禁止平移、禁止旋转。"
   "画面动态：三个人物全部静止如剪影，只有监护仪的幽光轻微闪烁，窗外城市夜景灯火微微流动。"
   "收尾：画面拉远变暗至近乎黑场结束，房间布局全程与参考图一致。",
   C("e01_c10_v3.png"), None, None),

 "c11": (4,
   P + "剧情：重生一瞬——沈知微从噩梦中猛地惊醒，发现自己回到了十年前的卧室，脱口而出："
   "【梦……？】惊魂未定。"
   "画面锚点：场景、床位、机位、光影完全沿用参考图，禁止大幅改动画面结构。"
   "运镜：轻微手持感的固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：女人从首帧的躺卧姿态猛地坐起，动作干脆有爆发力，坐起后大口喘气、胸口起伏，"
   "随后开口说话，口型与参考音频完全同步，双眼圆睁；右手全程攥着旧手机。"
   "收尾：她坐在床上喘着气定住，画面从首帧姿态自然过渡到尾帧姿态，人物与房间全程与参考图一致。",
   C("e01_c11a_v3.png"), C("e01_c11b_v3.png"), A("e01_s2_l01_pad.mp3")),

 "c12": (4,
   P + "剧情：她低头看见手机屏幕上那条记忆里一字不差的暧昧短信——信息炸弹在深夜炸开。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "画面动态：手机屏幕的冷白光轻微闪烁，握着手机的手指微微收紧，"
   "屏幕上的短信文字保持清晰锐利、一字不变，两侧被面静止。"
   "收尾：手指攥紧手机定住，画面静止结束，屏幕内容与场景全程与参考图完全一致。",
   C("e01_c12_v3.png"), None, None),

 "c13": (4,
   P + "剧情：她抬头看向墙上的日历——日期停在十年前，时间倒流的实锤。"
   + ANCHOR +
   "运镜：镜头向墙上的日历缓慢推近，禁止平移、禁止旋转。"
   "画面动态：日历纸页极轻微地颤动一下，【2016年6月】几个大字保持清晰锐利、一字不变，"
   "左侧纱帘上的月光轻微流动。"
   "收尾：推近到日历大字定格结束，日历样式与文字全程与参考图完全一致。",
   C("e01_c13_v3.png"), None, None),

 "c14": (4,
   P + "剧情：确认短信真实存在后，沈知微盯着屏幕哑声开口："
   "【这条短信……】难以置信正在变成确认。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "人物动态：她只有面部在表演——低头盯着手机，屏幕冷光在她脸上轻微闪烁，"
   "嘴唇随台词开合，口型与参考音频完全同步，眉头锁紧，眼神从震惊慢慢沉下来；"
   "双手捧着手机不动，左后景铜镜与右侧台灯静止。"
   "收尾：说完后她仍盯着屏幕，画面静止结束，人物与场景全程与参考图一致。",
   C("e01_c14_v3.png"), None, A("e01_s2_l02_pad.mp3")),

 "c15": (4,
   P + "剧情：前世她笑着删了这条短信；这一世，指尖悬在删除键上方，迟迟没有落下。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止推拉。"
   "画面动态：悬停在屏幕上方的指尖微微发抖，始终不落下，屏幕冷白光稳定发亮，"
   "手腕极轻微地起伏，被面与背景静止。"
   "收尾：指尖仍悬停颤抖，画面静止结束，手、手机与场景全程与参考图一致。",
   C("e01_c15_v3.png"), None, None),

 "c16": (6,
   P + "剧情：全集卡点——沈知微抬起头，眼神从震惊转为狠厉，对着前方一字一顿地宣战："
   "【这一世，我一个字都不删。】说完画面渐暗。"
   + ANCHOR +
   "运镜：镜头向她的脸缓慢推近，禁止平移、禁止旋转。"
   "人物动态：她静止半秒后开口，嘴唇一字一顿地开合，口型与参考音频完全同步，"
   "眼神在说话过程中由震惊转为狠厉清醒，下颌绷紧，眼底光变冷；肩部以下不动，背景静止。"
   "收尾：说完最后一个字，她双眼定住，画面渐渐变暗至黑场结束，人物与场景全程与参考图一致。",
   C("e01_c16_v3.png"), None, A("e01_s2_l04.mp3")),

 "c06": (4,
   P +
   "剧情：前世弥留之夜，病床上的妻子刚用尽力气指控车祸有诈，无人理会。"
   "坐在床尾的许如意转头问站着的丈夫顾景琛丧葬的钱怎么办，他面朝她平静作答："
   "【走公司账。她最爱公司。】——把垂死的妻子当一件公务处理，语气平淡得没有一丝波澜。"
   + ANCHOR +
   "运镜：固定机位，禁止平移、禁止旋转、禁止大幅推拉。"
   "人物动态：站立的男人只有面部与头部在表演——他望着左前方的女子，眼皮低垂又缓缓抬起，"
   "嘴唇随台词开合，口型与参考音频完全同步，说到最后一句时嘴角浮起一丝极淡的讥诮随即消失；"
   "身体其余部分保持站立姿态不动。左下前景虚化的女子背影保持坐姿静止，只有发丝极轻微浮动。"
   "收尾：说完后他闭上嘴，眼神平静地停在女子方向，画面在静止中结束，"
   "人物长相、服装与场景样貌全程与参考图完全一致。",
   C("e01_c06_v3.png"), None, A("e01_s1_l05.mp3")),
}


def submit(cid, dur, prompt, first, last, audio):
    if audio:
        text = (prompt + " --resolution %s --duration %d --ratio 16:9 --watermark false" % (RESOLUTION, dur))
        content = [{"type": "text", "text": text}, img_item(first, "reference_image")]
        if last:
            content.append(img_item(last, "reference_image"))
        content.append(audio_item(audio))
    else:
        text = (prompt + " --resolution %s --duration %d --ratio 16:9 --watermark false" % (RESOLUTION, dur))
        content = [{"type": "text", "text": text}, img_item(first, "first_frame")]
        if last:
            content.append(img_item(last, "last_frame"))
    body = {"model": MODEL, "content": content}
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())["id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %d：%s" % (e.code, e.read().decode()[:500]))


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
    print("[提交] %s（%d秒%s%s）" % (cid, dur, "，首尾帧" if last else "", "，带参考音频口型同步" if audio else ""))
    try:
        tid = submit(cid, dur, prompt, first, last, audio)
        url = poll(tid)
        out = os.path.join(OUT, "e01_%s_v3.mp4" % cid)
        with urllib.request.urlopen(url, timeout=300) as v:
            with open(out, "wb") as f:
                f.write(v.read())
        print("[完成] e01_%s_v3.mp4" % cid)
        return True
    except Exception as e:
        print("[失败] %s：%s" % (cid, str(e)[:400]))
        return False


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    todo = sys.argv[1:] or ["c06"]
    ok = 0
    for cid in todo:
        if gen(cid):
            ok += 1
    print("\n汇总：成功 %d / %d" % (ok, len(todo)))
