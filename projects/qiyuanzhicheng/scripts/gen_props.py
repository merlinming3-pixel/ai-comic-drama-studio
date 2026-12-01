# -*- coding: utf-8 -*-
"""
《起源之城》G2/G5 道具与武器卡生成脚本（火山方舟 Seedream，密钥读 .env）
风格：东方废土奇幻·半写实厚涂CG，道具产品图（主体居中、干净中性背景、留白）。方形 1:1。
铁律（用户定稿 2026-07-09）：凡与人物定妆图里的随身武器/核心象征物重叠的道具，
    必须挂对应角色三视图 sheet 作参考生成，与人物身上那件锁死一致（如杏儿净化石）。
产出落 02_assets/_gen/，人审后归档 02_assets/prop/。

用法：
  python3 scripts/gen_props.py list
  python3 scripts/gen_props.py run <key> [<key> ...]
  python3 scripts/gen_props.py group A|B|C
"""
import base64, json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "02_assets", "_gen")
CHAR_DIR = os.path.join(ROOT, "02_assets", "char")
ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/images/generations"


def load_env():
    env = {}
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


ENV = load_env()
API_KEY = ENV.get("ARK_API_KEY", "")
MODEL = ENV.get("SEEDREAM_MODEL", "doubao-seedream-5-0-lite-260128")
SIZE = "2048x2048"  # 1:1 道具产品图

STYLE = ("东方废土奇幻，半写实厚涂CG质感，电影级柔和布光，道具产品图：主体道具居中、完整清晰、"
         "材质质感真实有重量，干净中性的浅暖灰背景、适度留白，构图干净不杂乱。")
# 挂人物参考时的锁一致前缀
REFLOCK = "严格参照参考图中人物所佩戴/持有的这件物品，形状、材质、颜色、纹样与之完全一致。道具单独产品图、只画这一件物品、不画人物："

# key -> (prompt, ref_sheet 或 None, group)
JOBS = {
    # ===== A 组：挂人物三视图参考 =====
    "prop_jhshi": (REFLOCK + "杏儿脖颈红绳上挂的那枚净化石成品石符：一枚乳白色、温润的椭圆卵形小石，"
        "表面浮着极淡的柔光，穿一根红绳。石符特写产品图。", "char_xe_01_sheet_v1.png", "A"),
    "prop_changqiang": (REFLOCK + "阿岚的长枪：深色金属的叶形枪头、锋利，枪头下系着穗子/布缨，长木枪杆缠着握把皮条。"
        "整杆长枪斜置的产品图。", "char_al_01_sheet_v1.png", "A"),
    "prop_peidao": (REFLOCK + "韩武的佩刀：黄铜华丽的刀柄与刀镡、连着刀鞘的一口战刀，老式厚重、饱经战阵。"
        "带鞘佩刀斜置的产品图。", "char_hw_01_sheet_v1.png", "A"),
    "prop_shounu": (REFLOCK + "阿准随身的那件木制单手狩猎射具（与参考图人物持有的完全同款）：横置的木弓臂、一条弦、"
        "长方木托与下方一个木握柄，旁边配一条褐色皮护腕。木质射具与皮护腕并置的产品图。", "char_az_01_sheet_v1.png", "A"),
    "prop_kuanggao": (REFLOCK + "铁大山的矿镐：粗木柄、铁制镐头（一头尖一头扁），沉重耐用的掘进工具。"
        "整把矿镐斜置的产品图。", "char_tds_01_sheet_v1.png", "A"),
    "prop_jugu": (REFLOCK + "岑越的矩尺：一把黄铜的直角曲尺（木工角尺），尺面有刻度，边缘磨得发亮。"
        "矩尺产品图。", "char_cy_01_sheet_v1.png", "A"),
    "prop_gonghuipai": (REFLOCK + "岑越的建造师公会腰牌：一枚圆形铜牌，正面铸着一个'匠'字，边缘一圈纹样，系挂扣。"
        "铜腰牌特写产品图。", "char_cy_01_sheet_v1.png", "A"),
    "prop_yubanzhi": (REFLOCK + "费通的玉扳指：一枚苍白温润的玉石戒指（扳指），环身有极淡刻纹，富贵气。"
        "玉扳指特写产品图。", "char_ft_01_sheet_v1.png", "A"),
    "prop_tanbiwadao": (REFLOCK + "鲁小满这个营造学徒随身的工具：一支炭笔和一把小瓦刀（抹泥刀），旧但顺手。"
        "炭笔与瓦刀并置的产品图。", "char_lxm_01_sheet_v1.png", "A"),

    # ===== B 组：剧情道具（独立生成）=====
    "prop_duanqiangtou": (STYLE + "道具：一枚断枪头——从长枪上崩断的半截金属枪尖，断口粗粝、金属发暗，"
        "缠着一小段旧布或皮绳（可系挂），一件承载父辈记忆的遗物感。断枪头特写。", None, "B"),
    "prop_duanqiang": (STYLE + "道具：一杆断成半截的长枪——枪杆从中崩断、只剩带枪头的上半截，断口毛糙，"
        "曾经趁手如今残破。半截断枪斜置。", None, "B"),
    "prop_yingzhong": (STYLE + "道具：一枚黑暗的'影种'信物——一颗诡异的深黑色种子/晶核状物，表面泛着幽冷微光、"
        "缠着丝丝黑气，令人不安。影种特写，背景中性偏冷。", None, "B"),
    "prop_junpai": (STYLE + "道具：一面东方古代样式的焦黑军牌——一枚长条形的旧铜牌（边角被火燎得发黑焦变形），"
        "牌面竖向阴刻着几个残缺模糊的汉字与一串数字编号，顶端一个小孔穿一根磨旧的粗麻绳（不是金属链）。"
        "画面里绝对不出现任何英文字母或拉丁文，只有汉字。焦黑铜军牌特写产品图。", None, "B"),
    "prop_gongwen": (STYLE + "道具：一卷郡城公文（郡城令）——半展开的旧绢纸/竹纸卷轴，上盖朱红官印、写着毛笔公文，"
        "两端木轴。公文卷轴产品图。", None, "B"),
    "prop_gongfangtu": (STYLE + "道具：一幅远古要塞攻防图——一张展开的旧绢地图，绘着一座山谷隘口要塞的布防全图，"
        "城墙、隘口、几处标红的泄水口，线条古朴。攻防图卷产品图。", None, "B"),
    "prop_suanpan": (STYLE + "道具：一把旧木算盘——木框、算珠齐整，账房常用之物，包浆温润。算盘产品图。", None, "B"),
    "prop_tuzhi": (STYLE + "道具：一卷建筑图纸——半展开的图纸上用炭笔绘着建筑结构图（塔、墙的剖面与尺寸线），"
        "工程手稿感、干净利落。图纸产品图。", None, "B"),
    "prop_shihe": (STYLE + "道具：一只提梁食盒——多层的旧木漆提盒，带提梁，市井吃食的容器，朴素有生活气。"
        "食盒产品图。", None, "B"),

    # ===== C 组：装备/奇物/材料（系统产物，独立生成）=====
    "prop_fubiwanjia": (STYLE + "道具：一只符壁腕甲——戴在小臂上的金属护腕装备，甲面盘着淡金蓝符文，"
        "可瞬间展开符文光盾（图中符文微微发光、蓄势待展）。腕甲产品图。", None, "C"),
    "prop_bianxiezhenpan": (STYLE + "道具：一只便携阵盘——一块可随身携带的圆形金属阵盘，盘面刻着法阵符纹、泛淡金光，"
        "落地即可展开成阵。阵盘产品图。", None, "C"),
    "prop_bileicanzhang": (STYLE + "道具：一页壁垒残章——一张古旧的符文残页/奇物卷片，纸面浮着微光符文，"
        "边缘残破（一次性奇物、用后即毁的脆弱感）。残章特写。", None, "C"),
    "prop_jhshui": (STYLE + "道具：净化水——盛在粗陶罐/木桶里的一泓清水，水体泛着淡青色的柔光（对黑暗有灼蚀之力），"
        "洁净透亮。净化水容器产品图。", None, "C"),
    "prop_jhjingcai": (STYLE + "道具：净化晶材——一块固体的半透明淡青晶体建材，棱角分明、内里微光，是净化后的建筑材料。"
        "晶材产品图。", None, "C"),
    "prop_huoyou": (STYLE + "道具：火油——盛在粗陶罐/木桶里的守城燃烧油，黑褐色黏稠、油面泛暗光，罐口塞着引布。"
        "火油罐产品图。", None, "C"),
    "prop_poanjingpian": (STYLE + "道具：破暗晶片——一枚稀有的剋暗战略晶片，深色晶体中透着冷冽的锐光，边缘锋利如刃，"
        "珍稀之物。晶片特写。", None, "C"),
    "prop_yijihexsuipian": (STYLE + "道具：遗迹核心碎片——一小块古老遗迹的核心残片，深色石质、表面刻着发光的淡蓝符纹，"
        "缠着一层柔和光晕（蕴着古老力量）。碎片特写。", None, "C"),
    "prop_jinghecanpian": (STYLE + "道具：世界晶核残片——一块大型的晶核残片，半透明的深色巨晶、内部流转着幽深光华，"
        "庞大而神秘（第二季核心之物的分量感）。晶核残片特写。", None, "C"),
}


def generate(prompt, out_path, ref_path=None):
    body = {"model": MODEL, "prompt": prompt, "size": SIZE,
            "response_format": "url", "watermark": False}
    if ref_path and os.path.exists(ref_path):
        with open(ref_path, "rb") as f:
            body["image"] = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    req = urllib.request.Request(
        ENDPOINT, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("  [失败] HTTP %s：%s" % (e.code, e.read().decode()[:400])); return False
    url = data["data"][0]["url"]
    with urllib.request.urlopen(url, timeout=180) as img, open(out_path, "wb") as f:
        f.write(img.read())
    print("  [完成] %s" % os.path.basename(out_path))
    return True


def run_keys(keys):
    os.makedirs(OUT_DIR, exist_ok=True)
    ok = fail = 0
    for k in keys:
        prompt, ref, _ = JOBS[k]
        print("生成：%s%s" % (k, "（挂人物参考）" if ref else ""))
        rp = os.path.join(CHAR_DIR, ref) if ref else None
        if generate(prompt, os.path.join(OUT_DIR, k + "_v1.png"), rp):
            ok += 1
        else:
            fail += 1
        time.sleep(1)
    print("\n汇总：成功 %d，失败 %d。产出：02_assets/_gen/" % (ok, fail))


def main():
    if not API_KEY:
        print("错误：.env 里 ARK_API_KEY 为空。"); sys.exit(1)
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for k, (_, ref, g) in JOBS.items():
            print("[%s] %s%s" % (g, k, "  <-ref " + ref if ref else ""))
    elif mode == "run":
        run_keys(sys.argv[2:])
    elif mode == "group":
        g = sys.argv[2].upper()
        run_keys([k for k, (_, _, gg) in JOBS.items() if gg == g])


if __name__ == "__main__":
    main()
