# -*- coding: utf-8 -*-
"""
《了尘和尚》Seedance 2.0 图生视频脚本（火山方舟异步任务）。
key＝根 .env 的 ARK_API_KEY。分辨率 480p 铁律、横屏 16:9。
用法：python3 scripts/gen_video.py <jobs.json> [name]
jobs.json = [{"name","dur","mode","images":[分镜图路径...],"audio":路径或null,"prompt"}]
  mode：
    "long"  多图长镜  → 每图 role=reference_image、无音频、时间线内部切镜（≤3镜变化/条）
    "lip"   对白口型  → 图 role=reference_image（可多张）＋音频 role=reference_audio、口型同步
    "ff"    首尾帧    → images[0]=first_frame、images[1]=last_frame、无音频（不能和reference_image混用）
    "single"单图放镜  → images[0]=first_frame、无音频、模型按物理往后演
产出：05_clips/e01/<name>.mp4。约1元/秒。首跑先试1条。
"""
import base64, json, os, sys, time
import urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "05_clips", "e01")  # 默认；实际按 job name 前缀 eNN 落盘（见 outdir_for）
BASE = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"

ENV = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); ENV[k.strip()] = v.strip()
KEY = ENV["ARK_API_KEY"]
MODEL = ENV.get("SEEDANCE_MODEL", "doubao-seedance-2-0-260128")
RES = "480p"  # 铁律

def outdir_for(name):
    ep = name[:3] if name[:1] == "e" and name[1:3].isdigit() else "e01"
    d = os.path.join(ROOT, "05_clips", ep)
    os.makedirs(d, exist_ok=True)
    return d

def _img(path, role):
    with open(path, "rb") as f:
        return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(f.read()).decode()}, "role": role}

def _audio(path):
    with open(path, "rb") as f:
        return {"type": "audio_url", "audio_url": {"url": "data:audio/mp3;base64," + base64.b64encode(f.read()).decode()}, "role": "reference_audio"}

def build(job):
    mode, imgs, audio = job["mode"], job.get("images", []), job.get("audio")
    text = job["prompt"] + " --resolution %s --duration %d --ratio 16:9 --watermark false" % (RES, int(job["dur"]))
    content = [{"type": "text", "text": text}]
    if mode == "ff":
        content.append(_img(imgs[0], "first_frame"))
        if len(imgs) > 1: content.append(_img(imgs[1], "last_frame"))
    elif mode == "single":
        content.append(_img(imgs[0], "first_frame"))
    else:  # long / lip
        for p in imgs: content.append(_img(p, "reference_image"))
        if audio: content.append(_audio(audio))
    return {"model": MODEL, "content": content}

def _req(url, data=None):
    h = {"Authorization": "Bearer " + KEY}
    if data is not None: h["Content-Type"] = "application/json"; data = json.dumps(data).encode()
    return urllib.request.Request(url, data=data, headers=h)

def submit(job):
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(_req(BASE, build(job)), timeout=120) as r:
                return json.loads(r.read())["id"]
        except urllib.error.HTTPError as e:
            print("[HTTP %d] %s" % (e.code, e.read().decode()[:500])); return None
        except (urllib.error.URLError, OSError) as e:
            if attempt == 3: print("[网络失败] %s" % e); return None
            time.sleep(3 * attempt)

def poll(tid, timeout=1200):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(_req(BASE + "/" + tid), timeout=60) as r:
                d = json.loads(r.read())
        except (urllib.error.URLError, OSError):
            time.sleep(6); continue
        st = d.get("status")
        if st == "succeeded": return d["content"]["video_url"]
        if st in ("failed", "cancelled"):
            print("[任务%s] %s" % (st, json.dumps(d.get("error", {}), ensure_ascii=False)[:400])); return None
        time.sleep(8)
    print("[轮询超时]"); return None

def gen(job):
    name = job["name"]
    print("[提交] %s ｜%s ｜%d秒 ｜图%d %s" % (name, job["mode"], job["dur"], len(job.get("images", [])), "＋音频" if job.get("audio") else ""))
    t0 = time.time(); tid = submit(job)
    if not tid: return False
    url = poll(tid)
    if not url: return False
    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(outdir_for(name), name + ".mp4")
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(url, timeout=300) as v, open(out, "wb") as f:
                f.write(v.read())
            break
        except (urllib.error.URLError, OSError) as e:
            if attempt == 3: print("[下载失败] %s" % e); return False
            time.sleep(3)
    print("[完成] %s ｜耗时 %.0fs" % (out, time.time() - t0))
    return True

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: sys.exit("用法：python3 scripts/gen_video.py <jobs.json> [name]")
    jobs = json.load(open(args[0], encoding="utf-8"))
    if len(args) > 1: jobs = [j for j in jobs if j["name"] == args[1]]
    ok = 0
    for j in jobs:
        if gen(j): ok += 1
        time.sleep(1)
    print("== 成功 %d/%d ==" % (ok, len(jobs)))
