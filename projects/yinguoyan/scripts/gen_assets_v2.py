# -*- coding: utf-8 -*-
"""
《因果眼》资产重制脚本 v2（Seedream 5.0-lite ＋ 前因后果式定妆提示词）。
用法：python3 scripts/gen_assets_v2.py face szw|gjc|xry|all
产出到 02_assets/_gen/v2/，用户确认定稿脸后再进入视图/设定表阶段。
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "02_assets", "_gen", "v2")

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip()
KEY = ENV["ARK_API_KEY"]
MODEL = ENV.get("SEEDREAM_MODEL", "doubao-seedream-5-0-lite-260128")
SIZE = ENV.get("SEEDREAM_SIZE", "1440x2560")
ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

# ---- 公共零件（逐字引用资产卡） ----
P = ("2.5D国漫插画风格，现代都市豪门质感，精致立体的五官刻画，细腻的皮肤与发丝渲染，"
     "干净流畅的线条，电影感光影，柔和的体积光，冷暖对比克制的高级色调，微胶片颗粒质感，"
     "景深层次分明，画面精致华丽。")
NEG = ("。禁止真人写实照片质感，禁止低幼Q版比例，禁止欧美漫画粗线条，禁止3D游戏建模质感，"
       "禁止文字水印logo，禁止多余肢体与畸形手指")
STUDIO = ("中性平静表情，无戏剧光效，摄影棚均匀柔光从正前上方打亮人物，"
          "纯浅灰色摄影棚背景，正面全身站立构图，从头顶到鞋完整入画，双手自然垂放，"
          "直视镜头，身材比例为真实成年人八头身，竖屏9:16")

# ---- 前因后果式定妆提示词：用途声明＋世界观＋人物全息＋标准描述词＋造型 ----
FACES = {
 "szw": (P + "这是AI漫剧《因果眼》的角色定妆照：女主角沈知微的正面全身站立像，"
   "用于锁定她在全剧中的官方形象与身材比例。故事发生在当代中国都市的豪门世家。"
   "人物档案：沈知微，女，二十四五岁，身高168厘米，身形纤细挺拔、约四十八公斤的轻盈体态；"
   "出身普通人家、凭自己努力嫁入顾家的少夫人，历经背叛后重生，性格隐忍聪慧，气质清冷坚韧、疏离克制。"
   "外貌：鹅蛋脸，眉形细长微挑，清冷的杏眼，眼神沉静锐利，鼻梁高挺，唇形薄而线条清晰，"
   "左眼尾下方一颗小黑痣，乌黑长直发自然垂落及腰，肤色白皙冷调。"
   "穿素雅浅色系真丝衬衫与及踝长裙，剪裁利落，首饰极简。" + STUDIO + NEG),
 "gjc": (P + "这是AI漫剧《因果眼》的角色定妆照：主要角色顾景琛（女主的丈夫、对手）的正面全身站立像，"
   "用于锁定他在全剧中的官方形象与身材比例。故事发生在当代中国都市的豪门世家。"
   "人物档案：顾景琛，男，二十七八岁，身高185厘米，肩宽腿长、约七十五公斤的挺拔体格；"
   "顾氏集团继承人，表面温和矜贵、实则精于算计，掌控欲强。"
   "外貌：轮廓分明的长方脸，剑眉，深邃的狭长凤眼，眼神温和却笑不达眼底，鼻梁高挺，薄唇，"
   "短黑发三七分梳理整齐，肤色偏白。穿炭黑色高级修身西装，白衬衫，深色领带，袖扣精致。" + STUDIO + NEG),
 "xry": (P + "这是AI漫剧《因果眼》的角色定妆照：女配角许如意（女主的闺蜜、暗中觊觎顾家的第三者）的正面全身站立像，"
   "用于锁定她在全剧中的官方形象与身材比例。故事发生在当代中国都市的豪门世家。"
   "人物档案：许如意，女，二十三四岁，身高158厘米，身形娇小柔美、约四十五公斤；"
   "出身普通、渴望跻身豪门，表面甜美娇柔、我见犹怜，内心藏着嫉妒与算计。"
   "外貌：心形小圆脸，弯眉，含水的桃花眼，眼神楚楚动人，小巧圆润的鼻子，饱满的樱桃唇，"
   "深棕色大波浪长发半扎，肤色白皙暖调，面部皮肤光洁。穿藕粉色雪纺连衣裙，泡泡袖，配珍珠发夹。" + STUDIO + NEG),
}


def gen(name, prompt, refs=None):
    body = {"model": MODEL, "prompt": prompt, "size": SIZE,
            "response_format": "url", "watermark": False}
    if refs:
        imgs = []
        for p in refs:
            with open(p, "rb") as f:
                imgs.append("data:image/png;base64," + base64.b64encode(f.read()).decode())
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
        print("[失败] %s HTTP %s：%s" % (name, e.code, e.read().decode()[:400]))
        return False
    except Exception as e:
        print("[失败] %s %s" % (name, e))
        return False


def main():
    os.makedirs(OUT, exist_ok=True)
    stage = sys.argv[1] if len(sys.argv) > 1 else "face"
    who = sys.argv[2] if len(sys.argv) > 2 else "all"
    if stage == "face":
        for code, prompt in FACES.items():
            if who != "all" and who != code:
                continue
            gen("char_%s_full_v2.png" % code, prompt)
            time.sleep(1)
    else:
        print("未知阶段：%s" % stage)


if __name__ == "__main__":
    main()
