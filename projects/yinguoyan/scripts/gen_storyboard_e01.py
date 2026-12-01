# -*- coding: utf-8 -*-
"""
《因果眼》第1集分镜图生成脚本（G5）。
提示词与 03_storyboard/e01/e01_分镜表_v2.md 对应（两处同步修改）。
共19张（13单帧＋3个首尾帧×2），产出到 02_assets/_gen/，验收后归档 03_storyboard/e01/。
用法：python3 scripts/gen_storyboard_e01.py [镜号，如 c04；缺省跑全部]
费用：Seedream 免费额度内。
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "02_assets", "_gen")
A = os.path.join(ROOT, "02_assets")
ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
KEY = ENV["ARK_API_KEY"]
MODEL = ENV.get("SEEDREAM_MODEL", "doubao-seedream-4-5-251128")
SIZE = "1440x2560"

# ---- 资产库零件（逐字引用，禁止改写） ----
P = ("2.5D国漫插画风格，现代都市豪门质感，精致立体的五官刻画，细腻的皮肤与发丝渲染，"
     "干净流畅的线条，电影感光影，柔和的体积光，冷暖对比克制的高级色调，微胶片颗粒质感，"
     "景深层次分明，画面精致华丽。")
NEG = ("。禁止真人写实照片质感，禁止低幼Q版比例，禁止欧美漫画粗线条，禁止3D游戏建模质感，"
       "禁止文字水印logo，禁止多余肢体与畸形手指")
G2D = "二维手绘插画质感，赛璐璐平涂上色，动漫插画线稿感，绝对不是3D渲染。"
S1 = ("现代医院VIP单人病房，白色病床居中，床头左侧监护仪屏幕发着幽光，输液架立在床侧，"
      "浅色窗帘半掩，房间宽敞而冷清，冷白色调，夜间只有仪器光与一盏壁灯。")
S2 = ("顾家老宅内的主卧，新中式风格，深色木质大床配素色床品，靠窗一张木质梳妆台，"
      "台上立着一面带雕花铜底座的旧式圆形铜镜，墙上挂着日历，落地窗垂纱帘，色调沉静素雅，"
      "陈设精致克制。夜晚，床头暖黄台灯为主光源，窗外月光透纱帘。")
SZW = ("二十四五岁的年轻女性，身形纤细挺拔，鹅蛋脸，眉形细长微挑，清冷的杏眼，眼神沉静锐利，"
       "鼻梁高挺，唇形薄而线条清晰，左眼尾下方一颗小黑痣，乌黑长直发自然垂落及腰，肤色白皙冷调，"
       "气质清冷坚韧、疏离克制。")
GJC = ("二十七八岁的年轻男性，肩宽腿长身形挺拔，轮廓分明的长方脸，剑眉，深邃的狭长凤眼，"
       "眼神温和却笑不达眼底，鼻梁高挺，薄唇，短黑发三七分梳理整齐，肤色偏白，气质矜贵沉稳。"
       "穿炭黑色高级修身西装，白衬衫，深色领带，袖扣精致。")
XRY = ("二十三四岁的年轻女性，身形娇小柔美，心形小圆脸，弯眉，含水的桃花眼，眼神楚楚动人，"
       "小巧圆润的鼻子，饱满的樱桃唇，深棕色大波浪长发半扎，肤色白皙暖调，气质甜美娇柔。"
       "穿藕粉色雪纺连衣裙，泡泡袖，配珍珠发夹。")
SZW_SICK = SZW + "穿白色病号服，脸色灰败，唇色苍白，长发散乱，面部皮肤干净，全脸只有左眼尾下方那一颗小黑痣。"
SZW_HOME = SZW + "穿米白色真丝睡袍，长发披散。"

R = {
    "szw": os.path.join(A, "char", "char_szw_sheet_v1.png"),
    "gjc": os.path.join(A, "char", "char_gjc_sheet_v1.png"),
    "xry": os.path.join(A, "char", "char_xry_sheet_v1.png"),
    "s1":  os.path.join(A, "set", "set_yiyuan_night_v1.png"),
    "s2":  os.path.join(A, "set", "set_szwroom_night_v1.png"),
    "ph":  os.path.join(A, "prop", "prop_phone_v1.png"),
}

# 镜号 -> (提示词, 参考图key列表)
SHOTS = {
 "e01_c01_v1.png": (P + S1 + "画面主体为床头监护仪的特写，屏幕上绿色心跳折线缓慢跳动，幽光映亮四周。特写，平视，竖屏9:16" + NEG, ["s1"]),
 "e01_c02_v1.png": (P + S1 + GJC + "他立于病床边，居高临下俯视床上的人，神情温和却冷漠，正在开口说话。中近景，低角度仰拍，竖屏9:16" + NEG, ["gjc", "s1"]),
 "e01_c03_v1.png": (P + G2D + S1 + XRY + "她坐在床尾的椅子上低头剥着一只橘子，眼皮不抬，嘴角带着敷衍的笑意开口说话。近景，平视，竖屏9:16" + NEG, ["xry", "s1"]),
 "e01_c04_v1.png": (P + G2D + S1 + SZW_SICK + "她躺在病床上，眼神虚弱却死死盯着床边方向，虚弱地开口。特写，高角度俯拍，竖屏9:16" + NEG, ["szw", "s1"]),
 "e01_c05_v1.png": (P + G2D + S1 + XRY + "她转头看向画面右侧站立者的方向，神情自然、语气轻快地说话。近景，平视，竖屏9:16" + NEG, ["xry", "s1"]),
 "e01_c06_v1.png": (P + S1 + GJC + "他站在床边，眼皮低垂看向别处，神情淡漠地开口。近景，平视微仰，竖屏9:16" + NEG, ["gjc", "s1"]),
 "e01_c07_v1.png": (P + G2D + S1 + SZW_SICK + "她眼中布满血丝，死死瞪着床边的人，嘴唇颤抖着用尽力气说话。特写，高角度俯拍，竖屏9:16" + NEG, ["szw", "s1"]),
 "e01_c08_a_v1.png": (P + G2D + S1 + GJC + "微俯越肩构图，单人病房内唯一一张病床，前景是病床上脸色灰败的女病人侧脸轮廓，他俯下身脸凑近她耳边，神情温和。近景，竖屏9:16" + NEG, ["gjc", "szw", "s1"]),
 "e01_c08_b_v1.png": (P + G2D + S1 + GJC + "微俯越肩构图，单人病房内唯一一张病床，前景是病床上脸色灰败的女病人侧脸轮廓，他嘴角挂着轻蔑的笑意贴着她耳边低语。近景，竖屏9:16" + NEG, ["gjc", "szw", "s1"]),
 "e01_c09_a_v1.png": (P + S1 + "画面主体为床头监护仪的特写，屏幕上绿色心跳折线缓慢跳动。大特写，平视，竖屏9:16" + NEG, ["s1"]),
 "e01_c09_b_v1.png": (P + S1 + "画面主体为床头监护仪的特写，屏幕上心跳折线拉成一条平直的绿线。大特写，平视，竖屏9:16" + NEG, ["s1"]),
 "e01_c10_v1.png": (P + G2D + S1 + "高角度俯瞰整间病房，病床上躺着虚弱的女人，床边立着一男一女两道身影，画面昏暗压抑。远景，高角度俯拍，竖屏9:16" + NEG, ["gjc", "xry", "szw", "s1"]),
 "e01_c11_a_v1.png": (P + S2 + SZW_HOME + "她闭眼躺在床上，眉头紧蹙，神情痛苦。中近景，平视，竖屏9:16" + NEG, ["szw", "s2"]),
 "e01_c11_b_v1.png": (P + S2 + SZW_HOME + "她猛地从床上坐起，大口喘气，右手攥着一部十年前样式的旧智能手机，长发散乱。中近景，平视，竖屏9:16" + NEG, ["szw", "s2", "ph"]),
 "e01_c12_v1.png": (P + "深色床品背景上，一只纤细的手握着一部十年前样式的旧智能手机，小屏幕厚机身，深灰色金属边框，屏幕亮起显示浅色气泡布局的短信界面轮廓，界面文字模糊。大特写，主观视角，竖屏9:16" + NEG, ["ph"]),
 "e01_c13_v1.png": (P + S2 + "画面主体为米白色墙面上挂着的一本纸质日历，版式清晰，纸页微微泛黄。特写，平视，竖屏9:16" + NEG, ["s2"]),
 "e01_c14_v1.png": (P + S2 + SZW_HOME + "她垂眼盯着手中亮起的手机屏幕，屏幕冷光映在脸上，哑声开口。近景，平视，竖屏9:16" + NEG, ["szw", "s2", "ph"]),
 "e01_c15_v1.png": (P + "深色床品背景，一只纤细的手悬停在亮起的旧手机屏幕上方，指尖微微发抖，迟迟没有落下。手部特写，平视，竖屏9:16" + NEG, ["ph"]),
 "e01_c16_v1.png": (P + S2 + SZW_HOME + "面部特写，手机屏幕的冷光从下方映亮她的脸，她直视前方，眼神狠厉决绝。面部特写，平视，竖屏9:16" + NEG, ["szw", "s2"]),
}


def dataurl(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def gen(name, prompt, refs):
    body = {"model": MODEL, "prompt": prompt, "size": SIZE,
            "response_format": "url", "watermark": False}
    imgs = [dataurl(R[k]) for k in refs]
    if imgs:
        body["image"] = imgs if len(imgs) > 1 else imgs[0]
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY,
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read())
        with urllib.request.urlopen(data["data"][0]["url"], timeout=300) as img:
            with open(os.path.join(OUT, name), "wb") as f:
                f.write(img.read())
        print("[完成] %s" % name)
        return True
    except urllib.error.HTTPError as e:
        print("[失败] %s HTTP %s：%s" % (name, e.code, e.read().decode()[:300]))
        return False
    except Exception as e:
        print("[失败] %s %s" % (name, e))
        return False


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    ok = fail = 0
    for name, (prompt, refs) in SHOTS.items():
        if only and only not in name:
            continue
        if gen(name, prompt, refs):
            ok += 1
        else:
            fail += 1
        time.sleep(1)
    print("\n汇总：成功 %d，失败 %d。产出：02_assets/_gen/" % (ok, fail))


if __name__ == "__main__":
    main()
