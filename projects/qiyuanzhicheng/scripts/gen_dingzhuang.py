# -*- coding: utf-8 -*-
"""
《起源之城》G3 定妆图生成脚本
调用火山方舟 Seedream 文生图接口，密钥从项目根目录 .env 读取（严禁写入其他文件）。
风格：东方废土奇幻·半写实厚涂CG（已定稿主风格）。
产出统一先落到 02_assets/_gen/ 暂存区，人审挑选后再按命名规范归档。

用法（项目根目录运行）：
  python3 scripts/gen_dingzhuang.py faces      # 批量生成全部角色正脸图
  python3 scripts/gen_dingzhuang.py test <key> # 单张测试
  python3 scripts/gen_dingzhuang.py list       # 列出所有 job_key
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
SIZE_TALL = "1728x3072"   # 竖版：正脸/单体定妆
SIZE_SHEET = "3072x1728"  # 横版：多视图设定表（本轮不生成，留给三视图阶段）

# ---------- 风格基底（每条第一句，压风格漂移；不写负面词，避免反向召唤） ----------
STYLE = ("东方废土奇幻，半写实厚涂CG质感，电影级戏剧光影，皮肤与布料有真实重量和肌理，"
         "大地色系为主，暖橙侧光。")
STYLE_DARK = ("东方废土奇幻，半写实厚涂CG质感，电影级戏剧光影，生物质感真实、细节丰富，"
              "冷阴色调、幽冷光。")
PORTRAIT = "正面半身近景肖像，头部到胸口入画，面向镜头，五官清晰放大，纯白背景。"
HEAD_DARK = "头部与肩部近景，面向镜头，结构清晰、细节丰富、有威慑力，纯白背景。"
FACE_BASE = "五官端正、左右对称，比例协调，嘴角端正不歪斜，皮肤有真实肌理。"
FACE_YOUNG = FACE_BASE + "清俊精致、耐看好看的面容。"

# 人物正脸：key -> (风格, 面容质量, 描述, ref)
LY = "char_ly_02_front_v1.png"   # 陆砚已定脸，作同人换发型的参考
HUMANS = {
    # 陆砚三套（同一张脸，只换发型/服装；01白衬衫、02原生服[已出]、03长发）
    "char_ly_01_front_v1": (STYLE, FACE_YOUNG,
        "二十一岁东方青年男子，短黑发利落，眼神沉稳坚毅、清俊阳刚不阴柔；穿现代都市白衬衫、领口微敞、袖口卷起，与荒凉世界格格不入。面容与参考图一致。", LY),
    "char_ly_03_front_v1": (STYLE, FACE_YOUNG,
        "二十一岁东方青年男子，长黑发束起，眼神更沉稳大气；深色劲装外袍立领，衣领处游走极淡金蓝符文。面容与参考图一致。", LY),
    # 主角团
    "char_al_01_front_v1": (STYLE, FACE_YOUNG,
        "约二十岁东方女子，面容清丽英气、不柔弱，眼神锐利冷静，黑发利落束起；身着边陲守卫的深褐轻皮甲，领口护颈。", None),
    "char_hw_01_front_v1": (STYLE, FACE_BASE,
        "年近五十东方老将，络腮胡，面相刚硬、饱经战阵、身形壮实，眼神耿直威严；老式厚重军甲的护肩与护颈。", None),
    "char_sb_01_front_v1": (STYLE, FACE_BASE,
        "年迈东方老者，须发花白，面容沟壑纵横、沉稳如石，眼神深邃；灰布短打劳作装领口。", None),
    "char_nq_01_front_v1": (STYLE, FACE_YOUNG,
        "约十六岁瘦小东方少年，面容机灵清秀、眼神灵动雀跃；破旧布衣领口，市井斥候的跳脱感。", None),
    "char_syl_01_front_v1": (STYLE, FACE_BASE,
        "中年东方账房先生，清瘦，眯眼精明、文气内敛；青布长褂领口，账房管事的斯文气。", None),
    "char_lxm_01_front_v1": (STYLE, FACE_YOUNG,
        "约十七岁东方少年营造学徒，面庞略圆、憨厚朴实、眼神急切认真，皮肤有真实毛孔与肌理、半写实厚涂质感、与其他写实角色统一的真实感；短打劳作装领口。", None),
    "char_xe_01_front_v1": (STYLE, FACE_YOUNG,
        "约十八岁东方少女医师，温婉清秀而利落，发髻略散，眼神温和坚定；粗布裙装领口，脖颈红绳坠一枚乳白色微光小石符。", None),
    "char_tds_01_front_v1": (STYLE, FACE_BASE,
        "壮年东方掘进士兼铁匠，魁梧厚重、古铜肤色、面相粗犷阳刚绝不阴柔，眼神憨直；皮围裙与护肩，炉火气。", None),
    "char_az_01_front_v1": (STYLE, FACE_YOUNG,
        "约十六岁东方少年弩手，瘦削清俊、眼神极静极专注、神射手气质，少年老成；旧布衣领口与一条护臂。", None),
    "char_cy_01_front_v1": (STYLE, FACE_BASE,
        "四十余岁东方建造师，儒雅中带匠人执拗、面相沉稳有见识；建造师公会的青袍立领。", None),
    # 人类反派
    "char_hsy_01_front_v1": (STYLE, FACE_BASE,
        "中年东方奸商，富态圆滑、一笑满脸褶子、眼里精光；绸面棉袍领口，市侩富商气。", None),
    "char_ft_01_front_v1": (STYLE, FACE_BASE,
        "中年东方官员，保养得体、笑面藏针；郡城督办的体面绸袍领口，绵里藏针的官僚气。", None),
    # 关键配角
    "char_sz_01_front_v1": (STYLE, FACE_BASE,
        "中老年东方老弩手，面容朴实、身形微佝；一身旧守军皮甲领口，老兵的憨厚。", None),
    "char_cl_01_front_v1": (STYLE, FACE_BASE,
        "中年东方转运小吏，尖瘦、眼神闪烁鬼祟；郡城仓署的褐色吏员短袍领口。", None),
}

# 黑暗侧副首领正脸（头部近景，冷阴调）：key -> 描述
DARK = {
    "char_yz_01_front_v1": "一头黑暗巨狼兽人的头部近景，明确的狼头结构、狼吻狼耳、獠牙外露，皮毛为主、只混生少量暗黑鳞片，一双细长的竖瞳幽蓝冷光，周身缠绕黑雾，凶悍诡厉。",
    "char_fj_01_front_v1": "黑暗藤系统领的头部近景，木质荆棘与藤蔓缠绕成头冠和面部轮廓，一双幽绿的眼，枯枝腐斑质感，阴沉威严。",
    "char_sg_01_front_v1": "黑暗地底系副首领的头部近景，由苍白土褐的几丁质虫壳碎片拼合成一张扭曲的、似人的脸孔，眉眼口鼻依稀可辨却全由虫甲碎片拼凑而成，缝隙渗着微光，恐怖诡异、令人不安。",
    "char_ths_01_front_v1": "母巢孕育的六级巨兽头部近景，藤木与腐斑覆盖的狰狞巨兽头颅，绿黑色，庞大压迫。",
    "char_kl_01_front_v1": "远古遗迹守卫的头部近景，一具由古老巨石构成的无面石巨人头，关节缝隙透出幽蓝符文光，庄严沉默。",
    "char_tq_01_front_v1": "暗影猎犬群首领的头部近景，灰黑兽形、獠牙外露、竖瞳凶光，精悍敏捷。",
}


# 黑暗侧量产小怪·全身代表图（冷阴调）：key -> 描述
BODY_DARK = "全身代表图，主体完整居中、姿态清楚，纯净浅冷灰背景、适度留白，画面简洁干净不杂乱。"
MOBS = {
    "char_dcteng_01_front_v1": "一只一级毒刺藤怪的全身代表图：体型不大的低阶小怪，只由几根暗黑藤蔓与荆棘缠成一个不大的团体，身上零星生着黑亮的短毒刺，仅两三条藤条像触手；低伏贴地、正要爬扑的姿态，形体简洁利落、不庞大不繁复，枯木腐质感，仅透一点点幽冷微光，凶悍但小巧。",
}


# 全身定妆大图（整体形象＋脸的唯一参考真相源；挂各自正脸锁脸）：key -> (风格, 面容质量, 描述, 正脸ref)
BODY_FULL = ("全身正面站姿定妆大图：人物从头顶到脚底完整入画、双脚与鞋子完整可见、脚部绝不裁切，居中站立、全身清晰完整，"
             "面部端正精致清晰、五官与参考正脸图完全一致，纯净浅暖灰背景、适度留白，画面简洁干净不堆杂细节。")
FULLBODY = {
    "char_ly_01_body_v1": (STYLE, FACE_YOUNG,
        "二十一岁东方青年男子，短黑发利落，清俊阳刚不阴柔；穿现代都市白衬衫、领口微敞、袖口卷起、配深色长裤、脚穿一双黑色皮鞋（现代皮鞋是他落废土的标志性违和特色），与荒凉世界格格不入。面容与参考正脸图完全一致。",
        "char_ly_01_front_v1.png"),
    "char_al_01_body_v1": (STYLE, FACE_YOUNG,
        "约二十岁东方女子战士，面容清丽英气不柔弱，眼神锐利冷静，黑发利落束成马尾；身着边陲守卫的深褐轻皮甲（护肩护颈、束腰）、绑腿旧靴，手持一杆长枪。面容与参考正脸图完全一致。",
        "char_al_01_front_v1.png"),
}


def build_jobs():
    jobs = {}
    for k, (style, faceq, desc, ref) in HUMANS.items():
        jobs[k] = (style + PORTRAIT + faceq + "角色：" + desc, SIZE_TALL, ref)
    for k, desc in DARK.items():
        jobs[k] = (STYLE_DARK + HEAD_DARK + desc, SIZE_TALL, None)
    for k, desc in MOBS.items():
        jobs[k] = (STYLE_DARK + BODY_DARK + desc, SIZE_TALL, None)
    for k, (style, faceq, desc, ref) in FULLBODY.items():
        jobs[k] = (style + BODY_FULL + faceq + "角色：" + desc, SIZE_TALL, ref)
    return jobs


JOBS = build_jobs()


def generate(prompt, out_path, size, ref_path=None):
    body = {"model": MODEL, "prompt": prompt, "size": size,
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
        print("  [失败] HTTP %s：%s" % (e.code, e.read().decode()[:400]))
        return False
    url = data["data"][0]["url"]
    with urllib.request.urlopen(url, timeout=180) as img, open(out_path, "wb") as f:
        f.write(img.read())
    print("  [完成] %s" % os.path.basename(out_path))
    return True


def main():
    if not API_KEY:
        print("错误：.env 里 ARK_API_KEY 为空。"); sys.exit(1)
    os.makedirs(OUT_DIR, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for k in JOBS: print(k)
        return
    if mode == "test":
        key = sys.argv[2]
        prompt, size, ref = JOBS[key]
        print("单张测试：%s（%s）" % (key, size))
        generate(prompt, os.path.join(OUT_DIR, key + ".png"), size,
                 os.path.join(CHAR_DIR, ref) if ref else None)
        return
    if mode == "faces":
        ok = fail = 0
        only = sys.argv[2:] if len(sys.argv) > 2 else list(JOBS.keys())
        for key in only:
            prompt, size, ref = JOBS[key]
            print("生成：%s%s" % (key, "（带定脸参考）" if ref else ""))
            if generate(prompt, os.path.join(OUT_DIR, key + ".png"), size,
                        os.path.join(CHAR_DIR, ref) if ref else None):
                ok += 1
            else:
                fail += 1
            time.sleep(1)
        print("\n汇总：成功 %d，失败 %d。产出：02_assets/_gen/" % (ok, fail))


if __name__ == "__main__":
    main()
