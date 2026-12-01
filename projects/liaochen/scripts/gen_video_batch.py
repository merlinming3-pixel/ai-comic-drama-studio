# -*- coding: utf-8 -*-
"""
《了尘和尚》Seedance 图生视频 —— **并行批量版**（火山方舟异步任务）。
与 gen_video.py 的区别：不再"提交一条→干等→再提交下一条"，而是
  ①一次把最多 CAP 条提交出去、拿到 task_id；②统一轮询；③谁好了立刻下载、并补位提交下一条。
等待时间从"每条相加"变成"最慢那条"。CAP 默认 8（火山同账号并发上限约 10，留 2 条余量）。

用法：python3 scripts/gen_video_batch.py <jobs.json> [name]        # 跑全部 / 只跑其中一条
      python3 scripts/gen_video_batch.py <jobs.json> --cap 5       # 自定并发数
jobs.json 结构与 gen_video.py 完全一致，可直接复用同一份 jobs 文件。
产出：05_clips/eNN/<name>.mp4（按 name 前缀落盘）。约 1 元/秒。
"""
import json, os, sys, time
import urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_video import build, _req, BASE, outdir_for  # 复用同一套构包/鉴权/落盘规则

CAP_DEFAULT = 8
POLL_EVERY = 15      # 秒，轮询间隔
TIMEOUT = 1800       # 秒，单条最长等待

def submit(job):
    """提交一条，返回 task_id；失败返回 None。"""
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(_req(BASE, build(job)), timeout=120) as r:
                return json.loads(r.read())["id"]
        except urllib.error.HTTPError as e:
            body = e.read().decode()[:400]
            print("[提交失败 %s] HTTP %d %s" % (job["name"], e.code, body))
            # 并发超限时退避重试
            if e.code in (429, 503) and attempt < 3:
                time.sleep(20 * attempt); continue
            return None
        except (urllib.error.URLError, OSError) as e:
            if attempt == 3:
                print("[提交失败 %s] %s" % (job["name"], e)); return None
            time.sleep(5 * attempt)

def query(tid):
    """查询任务状态，返回 (status, video_url_or_error)。"""
    try:
        with urllib.request.urlopen(_req(BASE + "/" + tid), timeout=60) as r:
            d = json.loads(r.read())
    except (urllib.error.URLError, OSError):
        return "pending", None      # 网络抖动当未完成，下轮再查
    st = d.get("status")
    if st == "succeeded":
        return st, d["content"]["video_url"]
    if st in ("failed", "cancelled"):
        return st, json.dumps(d.get("error", {}), ensure_ascii=False)[:300]
    return "pending", None

def download(name, url):
    out = os.path.join(outdir_for(name), name + ".mp4")
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(url, timeout=300) as v, open(out, "wb") as f:
                f.write(v.read())
            return out
        except (urllib.error.URLError, OSError) as e:
            if attempt == 3:
                print("[下载失败 %s] %s" % (name, e)); return None
            time.sleep(3 * attempt)

def run(jobs, cap):
    queue = list(jobs)
    inflight = {}          # tid -> (job, t0)
    done, failed = [], []
    total = len(jobs)
    t_start = time.time()
    while queue or inflight:
        # 补位提交
        while queue and len(inflight) < cap:
            job = queue.pop(0)
            tid = submit(job)
            if tid:
                inflight[tid] = (job, time.time())
                print("[提交] %s ｜%s ｜%d秒 ｜在跑 %d 条 ｜排队 %d 条"
                      % (job["name"], job["mode"], job["dur"], len(inflight), len(queue)))
            else:
                failed.append(job["name"])
            time.sleep(1)
        if not inflight:
            break
        time.sleep(POLL_EVERY)
        # 轮询
        for tid in list(inflight):
            job, t0 = inflight[tid]
            st, payload = query(tid)
            if st == "succeeded":
                del inflight[tid]
                out = download(job["name"], payload)
                if out:
                    done.append(job["name"])
                    print("[完成] %s ｜耗时 %.0fs ｜已完成 %d/%d" % (out, time.time() - t0, len(done), total))
                else:
                    failed.append(job["name"])
            elif st in ("failed", "cancelled"):
                del inflight[tid]
                failed.append(job["name"])
                print("[任务%s] %s ｜%s" % (st, job["name"], payload))
            elif time.time() - t0 > TIMEOUT:
                del inflight[tid]
                failed.append(job["name"])
                print("[超时放弃] %s" % job["name"])
    print("== 成功 %d/%d ｜总耗时 %.1f 分钟 ==" % (len(done), total, (time.time() - t_start) / 60))
    if failed:
        print("== 失败清单：%s ==" % "、".join(failed))
    return failed

if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    if not args:
        sys.exit("用法：python3 scripts/gen_video_batch.py <jobs.json> [name] [--cap N]")
    cap = CAP_DEFAULT
    if "--cap" in args:
        i = args.index("--cap"); cap = int(args[i + 1]); del args[i:i + 2]
    jobs = json.load(open(args[0], encoding="utf-8"))
    if len(args) > 1:
        jobs = [j for j in jobs if j["name"] == args[1]]
        if not jobs: sys.exit("jobs 里没有 name=%s" % args[1])
    print("== 共 %d 条 ｜合计 %d 秒 ｜并发上限 %d ==" % (jobs and len(jobs) or 0, sum(j["dur"] for j in jobs), cap))
    run(jobs, cap)
