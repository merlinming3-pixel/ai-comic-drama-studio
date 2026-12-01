# -*- coding: utf-8 -*-
"""
《了尘和尚》gpt-image-2 生成脚本（OpenRouter）
接口：POST https://openrouter.ai/api/v1/images ｜ key：项目根 .env 的 OPENROUTER_API_KEY
规格定死：1280x720（16:9 横屏）、medium、png

用法：
  python3 scripts/gen.py <jobs.json>            # 跑文件里全部任务
  python3 scripts/gen.py <jobs.json> <name>     # 只跑其中一个任务(按name)
jobs.json 结构：[{"name":"char_lc_01_sheet_v1","prompt":"...","refs":["/abs/ref.png", ...]}]
  refs 可空（定妆无参考）。产出落 02_assets/_gen/<name>.png，人审后归档 char/ 或 set/。
"""
import base64, json, os, sys, time
import urllib.request, urllib.error

MODEL = "openai/gpt-image-2"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(ROOT, "02_assets", "_gen")
BASE = "https://openrouter.ai/api/v1/images"
SIZE = "1280x720"

def get_key():
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("OPENROUTER_API_KEY=") and not line.startswith("#"):
                v = line.split("=", 1)[1].strip()
                if v:
                    return v
    sys.exit("根 .env 的 OPENROUTER_API_KEY 为空")

def data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()

def gen(job):
    name, prompt, refs = job["name"], job["prompt"], job.get("refs", [])
    for p in refs:
        if not os.path.exists(p):
            print("[跳过 %s] 参考图不存在：%s" % (name, p)); return None
    body = {"model": MODEL, "prompt": prompt, "size": SIZE,
            "quality": "medium", "output_format": "png"}
    if refs:
        body["input_references"] = [
            {"type": "image_url", "image_url": {"url": data_uri(p)}} for p in refs]
    req = urllib.request.Request(
        BASE, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + get_key(), "Content-Type": "application/json"})
    # (黑图告警见下方保存后检查)
    print("[提交] %s ｜参考图=%s …" % (name, ",".join(os.path.basename(r) for r in refs) or "无"))
    t0 = time.time()
    data = None
    for attempt in range(1, 6):  # 429/503限流退避 + 网络瞬断重试（其它HTTP业务错不重试、直接返回）
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read())
            break
        except urllib.error.HTTPError as e:
            code = e.code; msg = e.read().decode()[:500]
            if code in (429, 503) and attempt < 5:
                wait = 15 * attempt
                print("[限流 %s] HTTP %d，%d秒后重试(第%d次)…" % (name, code, wait, attempt)); time.sleep(wait); continue
            print("[HTTP %d %s] %s" % (code, name, msg)); return None
        except (urllib.error.URLError, OSError) as e:
            if attempt == 5:
                print("[放弃 %s] 网络错误重试仍失败：%s" % (name, e)); return None
            print("[网络错误 %s 第%d次] %s，%d秒后重试…" % (name, attempt, e, 3 * attempt))
            time.sleep(3 * attempt)
    imgs = data.get("data", [])
    if not imgs or not imgs[0].get("b64_json"):
        print("[无图返回]", json.dumps(data, ensure_ascii=False)[:900]); return None
    os.makedirs(GEN, exist_ok=True)
    fn = os.path.join(GEN, "%s.png" % name)
    with open(fn, "wb") as f:
        f.write(base64.b64decode(imgs[0]["b64_json"]))
    cost = data.get("usage", {}).get("cost", "?")
    print("[完成] %s ｜耗时 %.1fs ｜花费 $%s" % (fn, time.time()-t0, cost))
    return cost

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit("用法：python3 scripts/gen.py <jobs.json> [name]")
    jobs = json.load(open(args[0], encoding="utf-8"))
    if len(args) > 1:
        jobs = [j for j in jobs if j["name"] == args[1]]
        if not jobs:
            sys.exit("jobs 里没有 name=%s" % args[1])
    total = 0.0
    for j in jobs:
        c = gen(j)
        try: total += float(c)
        except: pass
        time.sleep(1)
    print("== 本次合计花费 $%.4f ==" % total)
