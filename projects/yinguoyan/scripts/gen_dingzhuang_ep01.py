# -*- coding: utf-8 -*-
"""
《因果眼》G3 定妆照自动生成脚本（第1集所需资产）
调用火山方舟 Seedream 文生图接口，密钥从项目根目录 .env 读取。

用法（在项目根目录运行）：
  python3 scripts/gen_dingzhuang_ep01.py test    # 单张测试（女主定脸1张，验证API通不通）
  python3 scripts/gen_dingzhuang_ep01.py faces   # 三个主角每人4张定脸候选，供用户挑选
  python3 scripts/gen_dingzhuang_ep01.py rest    # 其余全部图（自动携带已定稿的定脸图做参考）

产出统一先落到 02_assets/_gen/ 暂存区，用户挑选定稿后再归档到正式目录。
费用参考：Seedream 2K 约 0.2-0.3 元/张。
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "02_assets", "_gen")
CHAR_DIR = os.path.join(ROOT, "02_assets", "char")
ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"


def load_env():
    env = {}
    path = os.path.join(ROOT, ".env")
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


ENV = load_env()
API_KEY = ENV.get("ARK_API_KEY", "")
MODEL = ENV.get("SEEDREAM_MODEL", "doubao-seedream-4-0-250828")
SIZE = ENV.get("SEEDREAM_SIZE", "1440x2560")  # 9:16 竖屏

# ---------- 提示词零件（与资产库卡片逐字一致，禁止改动） ----------
PREFIX = ("2.5D国漫插画风格，现代都市豪门质感，精致立体的五官刻画，细腻的皮肤与发丝渲染，"
          "干净流畅的线条，电影感光影，柔和的体积光，冷暖对比克制的高级色调，微胶片颗粒质感，"
          "景深层次分明，画面精致华丽。")
NEG = ("。禁止真人写实照片质感，禁止低幼Q版比例，禁止欧美漫画粗线条，禁止3D游戏建模质感，"
       "禁止文字水印logo，禁止多余肢体与畸形手指")
STUDIO = "中性平静表情，无戏剧光效，均匀柔光，纯浅灰色摄影棚背景，"
V_FRONT = "正面半身标准照构图，肩部以上至腰部入画，直视镜头，竖屏9:16"
V_FULL = "全身站立标准照构图，头脚完整入画，双手自然垂放，竖屏9:16"
V_SIDE = "四分之三侧面半身构图，面部转向侧前方，竖屏9:16"

SZW = ("二十四五岁的年轻女性，身形纤细挺拔，鹅蛋脸，眉形细长微挑，清冷的杏眼，眼神沉静锐利，"
       "鼻梁高挺，唇形薄而线条清晰，左眼尾下方一颗小黑痣，乌黑长直发自然垂落及腰，肤色白皙冷调，"
       "气质清冷坚韧、疏离克制。")
SZW_SICK = ("二十四五岁的年轻女性，身形纤细，鹅蛋脸，眉形细长微挑，清冷的杏眼，眼神虚弱黯淡，"
            "鼻梁高挺，唇形薄而线条清晰，左眼尾下方一颗小黑痣，乌黑长直发散乱，肤色白皙冷调。")
GJC = ("二十七八岁的年轻男性，肩宽腿长身形挺拔，轮廓分明的长方脸，剑眉，深邃的狭长凤眼，"
       "眼神温和却笑不达眼底，鼻梁高挺，薄唇，短黑发三七分梳理整齐，肤色偏白，气质矜贵沉稳。")
XRY = ("二十三四岁的年轻女性，身形娇小柔美，心形小圆脸，弯眉，含水的桃花眼，眼神楚楚动人，"
       "小巧圆润的鼻子，饱满的樱桃唇，深棕色大波浪长发半扎，肤色白皙暖调，气质甜美娇柔。")

C_SZW_02 = "穿米白色真丝睡袍，长发披散。"
C_SZW_04 = "穿白色病号服，脸色灰败，唇色苍白。"
C_GJC_01 = "穿炭黑色高级修身西装，白衬衫，深色领带，袖扣精致。"
C_XRY_01 = "穿藕粉色雪纺连衣裙，泡泡袖，配珍珠发夹。"
# 许如意的"甜美"组合易被画成3D动画质感，其提示词一律附加二维锁
GUARD_2D = "二维手绘插画质感，赛璐璐平涂上色，动漫插画线稿感，绝对不是3D渲染。"


def char_prompt(desc, costume, view, sick=False):
    expr = "平静虚弱的表情，无戏剧光效，均匀柔光，纯浅灰色摄影棚背景，" if sick else STUDIO
    return PREFIX + desc + costume + expr + view + NEG


# 定脸候选（faces 阶段）：文件名前缀 -> 提示词
FACES = {
    "char_szw_02_front_v1": char_prompt(SZW, C_SZW_02, V_FRONT),
    "char_gjc_01_front_v1": char_prompt(GJC, C_GJC_01, V_FRONT),
    "char_xry_01_front_v1": char_prompt(GUARD_2D + XRY, C_XRY_01, V_FRONT),
}

# 其余图（rest 阶段）：文件名 -> (提示词, 参考图文件名或None)
REST = {
    "char_szw_02_full_v1.png": (char_prompt(SZW, C_SZW_02, V_FULL), "char_szw_02_front_v1.png"),
    "char_szw_02_side_v1.png": (char_prompt(SZW, C_SZW_02, V_SIDE), "char_szw_02_front_v1.png"),
    "char_szw_04_front_v1.png": (char_prompt(SZW_SICK, C_SZW_04, V_FRONT, sick=True), "char_szw_02_front_v1.png"),
    "char_szw_04_full_v1.png": (char_prompt(SZW_SICK, C_SZW_04, V_FULL, sick=True), "char_szw_02_front_v1.png"),
    "char_szw_04_side_v1.png": (char_prompt(SZW_SICK, C_SZW_04, V_SIDE, sick=True), "char_szw_02_front_v1.png"),
    "char_gjc_01_full_v1.png": (char_prompt(GJC, C_GJC_01, V_FULL), "char_gjc_01_front_v1.png"),
    "char_gjc_01_side_v1.png": (char_prompt(GJC, C_GJC_01, V_SIDE), "char_gjc_01_front_v1.png"),
    "char_xry_01_full_v1.png": (char_prompt(GUARD_2D + XRY, C_XRY_01, V_FULL), "char_xry_01_front_v1.png"),
    "char_xry_01_side_v1.png": (char_prompt(GUARD_2D + XRY, C_XRY_01, V_SIDE), "char_xry_01_front_v1.png"),
    "set_yiyuan_night_v1.png": (
        PREFIX + "现代医院VIP单人病房，白色病床居中，床头左侧监护仪屏幕发着幽光，输液架立在床侧，"
        "浅色窗帘半掩，房间宽敞而冷清，冷白色调，夜间只有仪器光与一盏壁灯。空镜无人，室内广角构图，"
        "竖屏9:16" + NEG, None),
    "set_szwroom_night_v1.png": (
        PREFIX + "顾家老宅内的主卧，新中式风格，深色木质大床配素色床品，靠窗一张木质梳妆台，"
        "台上立着一面带雕花铜底座的旧式圆形铜镜，墙上挂着日历，落地窗垂纱帘，色调沉静素雅，"
        "陈设精致克制。夜晚，床头暖黄台灯为主光源，窗外月光透纱帘。空镜无人，室内广角构图，"
        "竖屏9:16" + NEG, None),
    "prop_phone_v1.png": (
        PREFIX + "一部十年前样式的旧智能手机，小屏幕厚机身，深灰色金属边框，屏幕亮着冷白光，"
        "放在深色木质桌面上。道具特写构图，柔光，竖屏9:16" + NEG, None),
}


def file_to_dataurl(path):
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return "data:image/png;base64," + b64


def generate(prompt, out_path, ref_path=None):
    body = {
        "model": MODEL,
        "prompt": prompt,
        "size": SIZE,
        "response_format": "url",
        "watermark": False,
    }
    if ref_path:
        body["image"] = file_to_dataurl(ref_path)
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("  [失败] HTTP %s：%s" % (e.code, e.read().decode()[:500]))
        return False
    url = data["data"][0]["url"]
    with urllib.request.urlopen(url, timeout=180) as img:
        with open(out_path, "wb") as f:
            f.write(img.read())
    print("  [完成] %s" % os.path.basename(out_path))
    return True


def main():
    if not API_KEY:
        print("错误：.env 里 ARK_API_KEY 还没填。")
        sys.exit(1)
    os.makedirs(OUT_DIR, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    ok = fail = 0

    if mode == "test":
        name, prompt = next(iter(FACES.items()))
        print("单张测试：%s" % name)
        ok += generate(prompt, os.path.join(OUT_DIR, name + "_cand1.png"))
    elif mode == "faces":
        n = int(ENV.get("FACE_CANDIDATES", "4"))
        for name, prompt in FACES.items():
            print("定脸候选：%s ×%d" % (name, n))
            for i in range(1, n + 1):
                if generate(prompt, os.path.join(OUT_DIR, "%s_cand%d.png" % (name, i))):
                    ok += 1
                else:
                    fail += 1
                time.sleep(1)
    elif mode == "rest":
        for name, (prompt, ref) in REST.items():
            ref_path = os.path.join(CHAR_DIR, ref) if ref else None
            if ref_path and not os.path.exists(ref_path):
                print("  [跳过] %s：参考图 %s 尚未定稿归档" % (name, ref))
                fail += 1
                continue
            print("生成：%s%s" % (name, "（带定脸参考）" if ref_path else ""))
            if generate(prompt, os.path.join(OUT_DIR, name), ref_path):
                ok += 1
            else:
                fail += 1
            time.sleep(1)
    else:
        print("未知模式：%s（可用：test / faces / rest）" % mode)
        sys.exit(1)
    print("\n汇总：成功 %d 张，失败/跳过 %d 张。产出目录：02_assets/_gen/" % (ok, fail))


if __name__ == "__main__":
    main()
