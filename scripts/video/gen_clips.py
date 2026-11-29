# -*- coding: utf-8 -*-
"""批量生成 46 条分镜片段（Hailuo-2.3 / 1080P / 6s），可断点续跑。

服务端限制同时在跑的任务数（实测 5），超出返回 429 并要求先查询已有任务。
查询接口偶发「调用结果不可用」，连续失败的任务视为失效，重新入队生成。

依赖：mcode-tools CLI（用 mcode-tools skill 配置连接器）。
输出：$VIDEO_WORK/clips/<shot-id>.mp4，状态写 $VIDEO_WORK/state.json。
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
CLIPS = os.path.join(WORK, "clips")
STATE = os.path.join(WORK, "state.json")
SHOTS = os.path.join(HERE, "shots.json")

MODEL = "MiniMax-Hailuo-2.3"
RES = "1080P"
DUR = 6
MAX_INFLIGHT = 5
POLL = 12
MAX_QUERY_FAIL = 4      # 连续查询失败次数上限


def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STATE)


def all_shots():
    """把 shots.json 展开成 46 条可直接提交的镜头描述。

    最终提示词 = 该株风格 + 镜头描述 + 该株通用尾巴约束（形态/禁项）。
    """
    with open(SHOTS, encoding="utf-8") as f:
        data = json.load(f)
    out = []
    for plant in data["plants"]:
        for i, shot in enumerate(plant["shots"], 1):
            out.append({
                "id": f"{plant['id']}-{i:02d}",
                "plant": plant["id"],
                "style": plant["style"],
                "tail": plant["tail"],
                "ref": shot.get("ref"),
                "prompt": plant["style"] + " " + shot["prompt"] + " " + plant["tail"],
            })
    return out


def submit(shot):
    args = {"model": MODEL, "prompt": shot["prompt"], "duration": DUR, "resolution": RES}
    if shot.get("ref"):
        up = mc.upload(shot["ref"])
        args["input_image"] = {"url": up["temp_url"],
                               "mime_type": up.get("mime_type", "image/png")}
        args["reference_type"] = "first_frame"
    try:
        res = mc.call("connector__matrix__submit_video_generation", args)
    except Exception as e:
        msg = str(e)
        if "429" in msg or "limit reached" in msg:
            return None
        raise
    return res.get("task_id") or res.get("data", {}).get("task_id")


def download(node_id, dest):
    au = mc.asset_url(node_id)
    url = au.get("download_url") or au.get("url")
    with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as f:
        f.write(r.read())


def main():
    os.makedirs(CLIPS, exist_ok=True)
    shots = all_shots()
    st = load_state()
    by_id = {s["id"]: s for s in shots}

    for s in shots:
        p = os.path.join(CLIPS, s["id"] + ".mp4")
        if os.path.exists(p) and os.path.getsize(p) > 10000:
            st[s["id"]] = {"status": "done", "path": p, "file": "reused"}

    inflight = {}
    fails = {}
    for sid, info in st.items():
        if sid in by_id and info.get("task_id") and info.get("status") != "done":
            inflight[sid] = info["task_id"]
            fails[sid] = 0
    # 已完成的任务从在跑列表移除
    for sid in list(inflight):
        if st.get(sid, {}).get("status") == "done":
            del inflight[sid]

    queue = [s["id"] for s in shots
             if st.get(s["id"], {}).get("status") != "done" and s["id"] not in inflight]
    save_state(st)
    print(f"待生成 {len(queue)}，恢复在跑 {len(inflight)}", flush=True)

    while queue or inflight:
        # 1) 补满槽位
        while queue and len(inflight) < MAX_INFLIGHT:
            sid = queue.pop(0)
            tid = submit(by_id[sid])
            if tid is None:
                print(f"429 限流，退避重排 {sid}", flush=True)
                time.sleep(20)
                queue.insert(0, sid)
                break
            inflight[sid] = tid
            fails[sid] = 0
            st[sid] = {"task_id": tid, "status": "submitted"}
            save_state(st)
            print(f"提交 {sid} -> {tid}（在跑 {len(inflight)}，队列 {len(queue)}）", flush=True)

        # 2) 轮询
        for sid, tid in list(inflight.items()):
            try:
                q = mc.query(tid, MODEL)
            except Exception as e:
                fails[sid] = fails.get(sid, 0) + 1
                print(f"查询失败 {sid}（{fails[sid]}/{MAX_QUERY_FAIL}）：{str(e)[:60]}", flush=True)
                if fails[sid] >= MAX_QUERY_FAIL:
                    print(f"任务失效，重新排队 {sid}", flush=True)
                    st[sid] = {"status": "lost", "task_id": tid}
                    save_state(st)
                    del inflight[sid]
                    queue.insert(0, sid)
                continue
            fails[sid] = 0
            r_id = q.get("task_id")
            status = (q.get("status") or q.get("data", {}).get("status") or "").lower()
            if r_id and r_id != tid:
                # 接口返回了别的任务：只认状态为终态时的结果，running 不采纳
                print(f"注意 {sid} 请求 {tid} 返回 {r_id}（{status}）", flush=True)
                if status not in ("succeeded", "success", "failed", "cancelled", "canceled"):
                    continue
            if status in ("succeeded", "success"):
                node_id = q.get("node_id") or q.get("data", {}).get("node_id")
                fname = q.get("file_name") or q.get("data", {}).get("file_name")
                try:
                    dest = os.path.join(CLIPS, sid + ".mp4")
                    download(node_id, dest)
                    st[sid] = {"task_id": tid, "status": "done", "node_id": node_id,
                               "file": fname, "path": dest}
                    save_state(st)
                    print(f"完成 {sid}（{os.path.getsize(dest)//1024}KB，剩余 {len(queue)}）",
                          flush=True)
                    del inflight[sid]
                except Exception as e:
                    print(f"下载失败 {sid}: {e}", flush=True)
            elif status in ("failed", "cancelled", "canceled"):
                st[sid] = {"task_id": tid, "status": status,
                           "error": json.dumps(q, ensure_ascii=False)[:300]}
                save_state(st)
                print(f"任务{status} {sid}", flush=True)
                del inflight[sid]
        if queue or inflight:
            time.sleep(POLL)

    ok = sum(1 for s in shots if st.get(s["id"], {}).get("status") == "done")
    print(f"全部结束：{ok}/{len(shots)}", flush=True)


if __name__ == "__main__":
    main()
