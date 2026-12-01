# -*- coding: utf-8 -*-
"""
《了尘和尚》gpt-image-2 生成 —— **并行批量版**（线程池）。
与 gen.py 的区别：gen.py 一张出完再出下一张（串行）；本脚本一次并发提交多张、谁好谁落盘。
复用 gen.py 的构包/鉴权/落盘/重试逻辑（import gen.gen）。

**依赖铁律（重要）**：本脚本把传进来的一份 jobs 文件里的所有任务当作"彼此独立、可并行"来跑。
  - 若某张分镜图挂了"上一镜"当参考图（refs 里有另一个本批要生成的 c** 图），它必须等那张先出来——
    这种**有先后依赖的任务不能放在同一个 jobs 文件里并行**，要拆成"波次"：
    波1（被依赖的锚点镜，只挂 master＋定妆）先跑完 → 波2（挂锚点的其余镜）再跑。
  - 判定：一个 job 的 refs 若指向 02_assets/_gen/ 下另一个"本批还没生成"的 png，就是有依赖，必须放后一波。

用法：
  python3 scripts/gen_batch.py <jobs.json>              # 并发跑全部（默认 CAP=4）
  python3 scripts/gen_batch.py <jobs.json> --cap 6      # 自定并发数
  python3 scripts/gen_batch.py <jobs.json> <name>       # 只跑其中一个（退化为单张）
产出：02_assets/_gen/<name>.png。约 $0.031/张。
"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen as G  # 复用 gen.gen(job) / GEN 目录 / 重试逻辑

CAP_DEFAULT = 4

def run(jobs, cap):
    # 自检：提醒潜在的"波内依赖"（refs 指向本批其它任务的产物）
    names = {j["name"] for j in jobs}
    for j in jobs:
        for r in j.get("refs", []):
            base = os.path.splitext(os.path.basename(r))[0]
            if base in names and base != j["name"]:
                print("[⚠依赖警告] %s 挂了本批任务 %s 当参考——若 %s 尚未生成会被 gen 跳过。"
                      "请把有依赖的任务放到后一波跑。" % (j["name"], base, base))
    total = 0.0
    ok, fail = [], []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=cap) as ex:
        futs = {ex.submit(G.gen, j): j["name"] for j in jobs}
        for fut in as_completed(futs):
            name = futs[fut]
            try:
                c = fut.result()
            except Exception as e:
                print("[异常 %s] %s" % (name, e)); c = None
            if c is None:
                fail.append(name)
            else:
                ok.append(name)
                try: total += float(c)
                except: pass
    print("\n== 并行完成 ｜成功 %d ｜失败 %d ｜耗时 %.1fs ｜合计 $%.4f ==" %
          (len(ok), len(fail), time.time()-t0, total))
    if fail:
        print("[失败清单，可按名重跑]:", " ".join(fail))
    return fail

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit("用法：python3 scripts/gen_batch.py <jobs.json> [--cap N] [name]")
    jobs = json.load(open(args[0], encoding="utf-8"))
    cap = CAP_DEFAULT
    rest = args[1:]
    if "--cap" in rest:
        i = rest.index("--cap"); cap = int(rest[i+1]); del rest[i:i+2]
    if rest:  # 只跑指定 name
        jobs = [j for j in jobs if j["name"] == rest[0]]
        if not jobs: sys.exit("jobs 里没有 name=%s" % rest[0])
    print("[并行生图] 任务=%d ｜CAP=%d" % (len(jobs), cap))
    run(jobs, cap)
