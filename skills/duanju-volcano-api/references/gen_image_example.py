# -*- coding: utf-8 -*-
"""
《因果眼》第1集分镜底图生成 v3（主图派生法·重新生成的14张）。
提示词=计划文件 e01_分镜底图计划_v3.md 的14条＋参考图分工句（图N点名绑定）。
产出到 02_assets/_gen/。c07 依赖 c04、c09b 依赖 c01，脚本按顺序执行。
"""
import base64
import json
import os
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "02_assets", "_gen")
A = os.path.join(ROOT, "02_assets")
SB = os.path.join(ROOT, "03_storyboard", "e01")
ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
KEY = ENV["ARK_API_KEY"]
MODEL = ENV.get("SEEDREAM_MODEL", "doubao-seedream-5-0-lite-260128")
SIZE = "1440x2560"

P = ("2.5D国漫插画风格，现代都市豪门质感，精致立体的五官刻画，细腻的皮肤与发丝渲染，"
     "干净流畅的线条，电影感光影，柔和的体积光，冷暖对比克制的高级色调，微胶片颗粒质感，"
     "景深层次分明，画面精致华丽。")
NEG = ("。禁止真人写实照片质感，禁止低幼Q版比例，禁止欧美漫画粗线条，禁止3D游戏建模质感，"
       "禁止文字水印logo，禁止多余肢体与畸形手指")
L1 = "主光源为床头监护仪的幽光（冷蓝白）与门口壁灯的微弱暖光，整体昏暗压抑。"
SZWS = "沈知微（女主角，二十四五岁，鹅蛋脸清冷杏眼，乌黑长直发散乱，穿白色病号服，脸色苍白如纸、面容干净憔悴）"
GJCS = "顾景琛（她的丈夫，二十七八岁，高大挺拔，短黑发三七分，炭黑色修身西装白衬衫深色领带，眼神温和却笑不达眼底）"
XRYS = "许如意（闺蜜，二十三四岁，娇小柔美，深棕色大波浪长发半扎珍珠发夹，藕粉色雪纺连衣裙）"

# 参考图路径
R = {
 "szw_sheet": os.path.join(A, "char", "char_szw_sheet_v2.png"),
 "gjc_sheet": os.path.join(A, "char", "char_gjc_sheet_v2.png"),
 "xry_sheet": os.path.join(A, "char", "char_xry_sheet_v2.png"),
 "szw_head":  os.path.join(A, "char", "char_szw_headshot_v2.png"),
 "set1": os.path.join(A, "set", "set_yiyuan_night_v2.png"),
 "set2": os.path.join(A, "set", "set_szwroom_night_v2.png"),
 "ph":   os.path.join(A, "prop", "prop_phone_v2.png"),
 "m1": os.path.join(SB, "e01_s1_master_v2.png"),
 "m2": os.path.join(SB, "e01_s2_master_v2.png"),
 "c01": os.path.join(OUT, "e01_c01_v2.png"),
 "c04": os.path.join(OUT, "e01_c04_v2.png"),
}

def fenggong(*pairs):
    return "参考图分工：" + "；".join("图%d为%s（%s以图%d为准）" % (i+1, name, duty, i+1)
                                    for i, (name, duty) in enumerate(pairs)) + "。"

# 按依赖顺序排列：(文件名, 提示词, 参考图key列表)
SHOTS = [
 ("e01_c01_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c01的底图：病房床头监护仪的特写空镜，与场景主图为同一空间同一时刻。"
  "画面主体是床头的监护仪，屏幕上绿色心跳折线缓慢跳动，屏幕幽光映亮机身与旁边输液管的一角，背景是昏暗虚化的病房。"
  "光线：监护仪屏幕的幽光是画面唯一主光源。镜头贴近监护仪正面平视拍摄。竖屏9:16。"
  + fenggong(("病房场景定妆图", "监护仪样式与房间陈设"), ("本场场景主图", "空间氛围与光线")) + NEG,
  ["set1", "m1"]),
 ("e01_c04_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c04的底图：高角度俯拍病床上的女主角。"
  + SZWS + "躺在白色病床上，头靠枕头、长发散乱铺开，被子盖到胸口，双手放在被面上；"
  "她眼神虚弱却死死盯着画面右上方（床边站立者的方向），嘴唇微启虚弱地说话，头肩占画面中上部约二分之一。"
  "光线：监护仪幽光从画面左侧照亮她苍白的侧脸。镜头位于病床右侧上方、向下俯拍她的上半身。竖屏9:16。"
  + fenggong(("沈知微的角色设定表", "人物长相与发型"), ("本场场景主图", "床品陈设、病号服与光线")) + NEG,
  ["szw_sheet", "m1"]),
 ("e01_c02_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c02的底图：从病床上沈知微的视角仰视她的丈夫。"
  "画面中" + GJCS + "站在病床右侧紧挨床沿，上半身与头部占画面上方三分之二，居高临下俯视镜头方向，"
  "神情温和却冷漠，嘴唇微启正在说话；画面下缘是白色被面的一角（躺着的人的视角前景），他身后是病房天花板与门口区壁灯的暖光。"
  "光线：" + L1 + "监护仪幽光从画面左下方映上他的下颌。镜头位于病床枕头的位置、向上仰拍。竖屏9:16。"
  + fenggong(("顾景琛的角色设定表", "人物长相、发型与西装"), ("本场场景主图", "空间关系与光线")) + NEG,
  ["gjc_sheet", "m1"]),
 ("e01_c05_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c05的底图：陪护椅上的闺蜜转头说话。"
  + XRYS + "坐在床尾陪护区的陪护椅上，膝上放着剥了一半的橘子与橘皮，上半身占画面中部约二分之一；"
  "她头转向画面右侧、望向床边站立者的方向，神情自然、语气轻快地说话，嘴唇微启；她身旁左侧可见病床床尾的白色被面一角。"
  "光线：" + L1 + "她的面部受光柔和偏冷。镜头位于她正面偏左、与她坐姿视线齐平拍摄。竖屏9:16。"
  + fenggong(("许如意的角色设定表", "人物长相、发型与裙装"), ("本场场景主图", "陪护椅位置、橘子与光线")) + NEG,
  ["xry_sheet", "m1"]),
 ("e01_c07_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c07的底图：高角度俯拍病床上女主角的面部特写（与图2为同一机位、更近）。"
  + SZWS + "躺在枕上，双眼布满血丝，死死瞪着画面右上方，嘴唇颤抖着用尽力气说话，面部占画面中部约二分之一。"
  "光线：监护仪幽光从画面左侧照亮她苍白的脸。镜头位于病床右侧上方、向下俯拍她的面部。竖屏9:16。"
  + fenggong(("沈知微的角色设定表", "人物长相"), ("本镜的上一景别底图c04", "机位角度、床品与光线的延续")) + NEG,
  ["szw_sheet", "c04"]),
 ("e01_c08_a_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c08的首帧底图：微俯越肩构图的贴耳低语。"
  "画面前景左下是病床上" + SZWS + "的侧脸轮廓与散乱黑发；" + GJCS + "俯下身，脸凑近她耳边约一拳距离，"
  "神情温和、眼帘低垂，两人头部占画面中部；背景是昏暗的病房与窗边区。"
  "光线：监护仪幽光照亮两人面部的近光面。镜头从床头左侧越过她的肩膀拍向俯身的男人。竖屏9:16。"
  + fenggong(("顾景琛的角色设定表", "男人的长相与西装"), ("沈知微的角色设定表", "前景女子的长相"), ("本场场景主图", "空间与光线")) + NEG,
  ["gjc_sheet", "szw_sheet", "m1"]),
 ("e01_c08_b_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c08的尾帧底图：微俯越肩构图的贴耳低语。"
  "画面前景左下是病床上" + SZWS + "的侧脸轮廓与散乱黑发；" + GJCS + "俯下身，脸凑近她耳边约一拳距离，"
  "嘴角挂起一丝轻蔑的笑意、唇几乎贴着她的耳廓低语，两人头部占画面中部；背景是昏暗的病房与窗边区。"
  "光线：监护仪幽光照亮两人面部的近光面。镜头从床头左侧越过她的肩膀拍向俯身的男人。竖屏9:16。"
  + fenggong(("顾景琛的角色设定表", "男人的长相与西装"), ("沈知微的角色设定表", "前景女子的长相"), ("本场场景主图", "空间与光线")) + NEG,
  ["gjc_sheet", "szw_sheet", "m1"]),
 ("e01_c09_b_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c09的尾帧底图：与图1完全相同构图的监护仪特写，"
  "唯一区别是屏幕上的心跳折线已拉成一条平直的绿线。光线：屏幕幽光。镜头贴近监护仪正面平视。竖屏9:16。"
  + fenggong(("本镜首帧底图c01", "构图、监护仪样式与光线完全一致"), ("病房场景定妆图", "陈设细节")) + NEG,
  ["c01", "set1"]),
 ("e01_c10_v2.png",
  P + "这是AI漫剧《因果眼》第1集场1分镜c10的底图：高角度俯瞰整间病房的远景。"
  "从天花板角度向下俯瞰：中央病床上躺着" + SZWS + "，床右侧立着" + GJCS + "，床尾陪护椅上坐着" + XRYS + "，"
  "三人位置与场景主图完全一致，每人占画面高度约五分之一；画面完整呈现病床区、陪护区、窗边区与门口区。"
  "光线：" + L1 + "镜头位于房间正上方俯瞰。竖屏9:16。"
  + fenggong(("本场场景主图", "三人的站位、衣着与整个房间的陈设光线")) + NEG,
  ["m1"]),
 ("e01_c11_a_v2.png",
  P + "这是AI漫剧《因果眼》第1集场2分镜c11的首帧底图：主卧夜，女主角睡梦中。"
  "沈知微（穿米白色真丝睡袍，长发披散）闭眼躺在睡床区的床上，眉头紧蹙、神情痛苦，被子盖到肩口，侧脸贴着枕头，占画面中部。"
  "光线：床头台灯的暖黄光从画面右侧照在被面与她的侧脸，窗外月光透纱帘补入冷光。"
  "镜头位于床尾正面、略俯视拍她的上半身。竖屏9:16。"
  + fenggong(("沈知微的角色设定表", "人物长相与发型"), ("本场场景主图", "床品、睡袍、台灯与光线")) + NEG,
  ["szw_sheet", "m2"]),
 ("e01_c12_v2.png",
  P + "这是AI漫剧《因果眼》第1集场2分镜c12的底图：女主角视角的手机屏幕特写（POV）。"
  "画面主体是一只纤细的手握着一部十年前样式的旧智能手机（小屏幕厚机身，深灰色金属边框），"
  "屏幕亮起、显示浅色气泡布局的短信对话界面轮廓（界面文字模糊，具体内容由后期字幕呈现），背景是虚化的米白色被面。"
  "光线：屏幕冷白光映亮持机的手指。镜头从持机人眼睛的位置向下拍摄手机。竖屏9:16。"
  + fenggong(("旧手机的道具定妆图", "手机的外观样式"), ("本场场景主图", "被面环境与光线")) + NEG,
  ["ph", "m2"]),
 ("e01_c13_v2.png",
  P + "这是AI漫剧《因果眼》第1集场2分镜c13的底图：卧室左侧墙面日历的特写（POV）。"
  "画面主体是米白色墙面上挂着的一本纸质日历，版式清晰、纸页微微泛黄（年份与日期由后期贴图处理），"
  "日历周围是素净墙面，画面右缘透出台灯暖光的余晖。镜头正对墙面平视拍摄。竖屏9:16。"
  + fenggong(("卧室场景定妆图", "日历与墙面样式"), ("本场场景主图", "光线氛围")) + NEG,
  ["set2", "m2"]),
 ("e01_c15_v2.png",
  P + "这是AI漫剧《因果眼》第1集场2分镜c15的底图：手部特写。"
  "米白色被面背景上，一只纤细的手悬停在亮起的旧手机屏幕上方两三厘米处，指尖微微颤抖、迟迟没有落下；"
  "屏幕的冷白光从下方映亮指尖与掌缘。镜头贴近手部平视拍摄。竖屏9:16。"
  + fenggong(("旧手机的道具定妆图", "手机的外观样式"), ("本场场景主图", "被面环境与光线")) + NEG,
  ["ph", "m2"]),
 ("e01_c16_v2.png",
  P + "这是AI漫剧《因果眼》第1集场2分镜c16的底图：全集结尾卡点，女主角的面部特写。"
  "沈知微（米白色真丝睡袍，长发披散，左眼尾下方一颗小黑痣）的面部占画面大部，"
  "手机屏幕的冷白光从画面下方映亮她的脸，她直视镜头方向，眼神从震惊转为狠厉决绝，嘴唇抿紧；"
  "背景是虚化的暗色卧室与台灯暖光。镜头正面平视她的脸。竖屏9:16。"
  + fenggong(("沈知微的头肩特写定妆图", "面部长相与痣的位置"), ("本场场景主图", "睡袍、环境与光线")) + NEG,
  ["szw_head", "m2"]),
]


def dataurl(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def gen(name, prompt, refs):
    body = {"model": MODEL, "prompt": prompt, "size": SIZE,
            "response_format": "url", "watermark": False}
    imgs = [dataurl(R[k]) for k in refs]
    body["image"] = imgs if len(imgs) > 1 else imgs[0]
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY,
                                          "Content-Type": "application/json"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read())
            with urllib.request.urlopen(data["data"][0]["url"], timeout=300) as img:
                with open(os.path.join(OUT, name), "wb") as f:
                    f.write(img.read())
            print("[完成] %s" % name)
            return True
        except Exception as e:
            print("[重试%d] %s %s" % (attempt + 1, name, e))
            time.sleep(3)
    print("[失败] %s" % name)
    return False


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ok = 0
    for name, prompt, refs in SHOTS:
        if gen(name, prompt, refs):
            ok += 1
        time.sleep(1)
    print("\n汇总：成功 %d / %d" % (ok, len(SHOTS)))
