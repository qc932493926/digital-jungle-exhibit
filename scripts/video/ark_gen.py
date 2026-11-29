# -*- coding: utf-8 -*-
"""按分镜表把每株切成若干段（每段时长 ≤ max_seg 秒），生成 Ark 视频任务并下载。

复用 shots.json 里已按任务书正文校准过的 46 条镜头提示词。
分段规则：连续镜头合并，直到再加一个就超过 max_seg；段时长 = 段内镜头时长之和（整数）。
"""
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark_client as ark

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
CLIPS = os.path.join(WORK, "clips_ark")
STATE = os.path.join(HERE, "ark_state.json")

MAX_SEG = int(os.environ.get("ARK_MAX_SEG", "10"))     # 每段最长秒数
MODEL = os.environ.get("ARK_MODEL", "doubao-seedance-2-5-260628")
RES = os.environ.get("ARK_RES", "1080p")
RATIO = os.environ.get("ARK_RATIO", "16:9")
AUDIO = os.environ.get("ARK_AUDIO", "1") == "1"
WORKERS = int(os.environ.get("ARK_WORKERS", "3"))      # 个人账号并发上限 3

_lock = threading.Lock()


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {}


def save_state(st):
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, STATE)


MIN_SEG = int(os.environ.get("ARK_MIN_SEG", "4"))       # 模型最短时长（秒）


def plan_segments(shots, max_seg=MAX_SEG, min_seg=MIN_SEG):
    """把一株的镜头切成段：每段时长落在 [min_seg, max_seg]，段数尽量少且均衡。

    用 DP 找「连续分组 + 每组和合法」的切法，避免出现末尾 3 秒这种低于模型下限的碎段。
    """
    durs = [s["dur"] for s in shots]
    n = len(durs)
    total = sum(durs)

    def feasible(k):
        # 把 n 个镜头切成 k 个连续组，每组和 ∈ [min_seg, max_seg]
        # dp[i][j] = 前 i 个镜头分成 j 组是否可行
        dp = [[False] * (k + 1) for _ in range(n + 1)]
        dp[0][0] = True
        for i in range(n):
            for j in range(k):
                if not dp[i][j]:
                    continue
                s = 0
                for t in range(i, n):
                    s += durs[t]
                    if s > max_seg:
                        break
                    if s >= min_seg:
                        dp[t + 1][j + 1] = True
        return dp[n][k]

    def reconstruct(k):
        dp = [[None] * (k + 1) for _ in range(n + 1)]
        dp[0][0] = []
        for i in range(n):
            for j in range(k):
                if dp[i][j] is None:
                    continue
                s = 0
                for t in range(i, n):
                    s += durs[t]
                    if s > max_seg:
                        break
                    if s >= min_seg:
                        cand = dp[i][j] + [(i, t + 1)]
                        if dp[t + 1][j + 1] is None or len(cand) < len(dp[t + 1][j + 1]):
                            dp[t + 1][j + 1] = cand
        return dp[n][k]

    best_k = None
    for k in range(max(1, -(-total // max_seg)), total // min_seg + 1):
        if feasible(k):
            best_k = k
            break
    if best_k is None:          # 兜底：贪心，允许末段小于下限（后续按需补时）
        best_k = max(1, -(-total // max_seg))
        groups, cur = [], []
        for s in shots:
            trial = cur + [s]
            if len(cur) and sum(x["dur"] for x in trial) > max_seg:
                groups.append(cur)
                cur = [s]
            else:
                cur = trial
        if cur:
            groups.append(cur)
    else:
        groups = []
        for a, b in reconstruct(best_k):
            groups.append(shots[a:b])

    out = []
    for i, grp in enumerate(groups, 1):
        dur = sum(x["dur"] for x in grp)
        body = " ".join(x["prompt_core"] for x in grp)
        first_ref = grp[0].get("ref")
        refs, seen = [], set()
        for x in grp:
            r = x.get("ref")
            if r and r not in seen:
                seen.add(r)
                refs.append(r)
        out.append({
            "id": f"{grp[0]['id']}..{grp[-1]['id']}",
            "name": f"{grp[0]['id'].split('-')[0]}-s{i:02d}",
            "shots": [x["id"] for x in grp],
            "dur": dur,
            "prompt": body,
            "ref": first_ref,
            "refs": refs,
            "single": len(grp) == 1,
        })
    return out


def build_segments():
    data = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    allsegs = []
    for plant in data["plants"]:
        shots = []
        for i, s in enumerate(plant["shots"], 1):
            shots.append({
                "id": f"{plant['id']}-{i:02d}",
                "dur": s["dur"],
                "prompt_core": s["prompt"],
                "ref": s.get("ref"),
            })
        for seg in plan_segments(shots):
            seg["plant"] = plant["id"]
            seg["style"] = plant["style"]
            seg["tail"] = plant["tail"]
            seg["full_prompt"] = (seg["style"] + " " + seg["prompt"] + " " + seg["tail"])
            allsegs.append(seg)
    return allsegs


def upload_ref(path):
    """把本地参考图变成公网可访问 URL（mcode-tools upload_temp_url）。"""
    import mc
    up = mc.upload(path)
    return up["temp_url"]


def run_one(seg, st):
    name = seg["name"]
    dest = os.path.join(CLIPS, name + ".mp4")
    with _lock:
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            return
    images = []
    # 段首镜头若带参考图 → 首帧锁定构图；段内其它参考图 → 仅作形态参考，不锁开场画面
    refs = seg.get("refs") or ([seg["ref"]] if seg.get("ref") else [])
    for idx, ref in enumerate(refs):
        try:
            url = upload_ref(ref)
            if idx == 0 and seg.get("single"):
                role = "first_frame"
            else:
                role = "reference_image"
            images.append({"type": "image_url", "image_url": {"url": url}, "role": role})
        except Exception as e:
            print(f"  参考图上传失败，改纯文生视频：{e}", flush=True)
    try:
        tid = ark.create_task(seg["full_prompt"], duration=seg["dur"], resolution=RES,
                              ratio=RATIO, model=MODEL, images=images,
                              generate_audio=AUDIO)
    except Exception as e:
        print(f"提交失败 {name}: {str(e)[:200]}", flush=True)
        return
    with _lock:
        st[name] = {"task_id": tid, "status": "submitted", "dur": seg["dur"]}
        save_state(st)
    print(f"提交 {name}（{seg['dur']}s）-> {tid}", flush=True)
    while True:
        try:
            r = ark.wait_task(tid, poll=10, timeout=2400)
        except Exception as e:
            print(f"轮询异常 {name}: {str(e)[:120]}", flush=True)
            time.sleep(10)
            continue
        status = r.get("status")
        if status == "succeeded":
            url = (r.get("content") or {}).get("video_url")
            try:
                ark.download(url, dest)
            except Exception as e:
                print(f"下载失败 {name}: {e}", flush=True)
                return
            with _lock:
                st[name] = {"task_id": tid, "status": "done", "dur": seg["dur"],
                            "path": dest, "usage": r.get("usage")}
                save_state(st)
            print(f"完成 {name}（{os.path.getsize(dest)//1024}KB，"
                  f"用量 {r.get('usage')}）", flush=True)
            return
        else:
            with _lock:
                st[name] = {"task_id": tid, "status": status,
                            "error": json.dumps(r.get("error"), ensure_ascii=False)[:300]}
                save_state(st)
            print(f"任务 {status} {name}", flush=True)
            return


def main():
    os.makedirs(CLIPS, exist_ok=True)
    segs = build_segments()
    st = load_state()
    todo = []
    for seg in segs:
        dest = os.path.join(CLIPS, seg["name"] + ".mp4")
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            st.setdefault(seg["name"], {"status": "done", "path": dest, "dur": seg["dur"]})
            continue
        if st.get(seg["name"], {}).get("status") == "done":
            continue
        todo.append(seg)
    save_state(st)
    plan = [{"name": s["name"], "dur": s["dur"], "shots": s["shots"]} for s in segs]
    json.dump(plan, open(os.path.join(HERE, "ark_plan.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"共 {len(segs)} 段（每株约 {len(segs)//5} 段），待生成 {len(todo)}", flush=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        list(ex.map(lambda s: run_one(s, st), todo))
    ok = sum(1 for s in segs if st.get(s["name"], {}).get("status") == "done")
    print(f"结束：{ok}/{len(segs)}", flush=True)


if __name__ == "__main__":
    main()
