# -*- coding: utf-8 -*-
"""火山引擎方舟（Ark）视频生成客户端 —— 裸 HTTP，无第三方依赖。

鉴权：Authorization: Bearer <ARK_API_KEY>
密钥来源优先级：环境变量 ARK_API_KEY → 本地密钥文件 .ark_key / .ark_key.txt
（密钥只读取不回显，不写入日志）
"""
import json
import os
import time
import urllib.error
import urllib.request

BASE = "https://ark.cn-beijing.volces.com/api/v3"

MODELS = {
    "2.5": "doubao-seedance-2-5-260628",
    "2.0": "doubao-seedance-2-0-260128",
    "2.0-fast": "doubao-seedance-2-0-fast-260128",
    "2.0-mini": "doubao-seedance-2-0-mini-260128",
}

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))


def get_key():
    k = os.environ.get("ARK_API_KEY", "").strip()
    if k:
        return k
    for fn in (".ark_key", ".ark_key.txt", "ark_key.txt"):
        p = os.path.join(HERE, fn)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                v = f.read().strip()
            if v:
                return v
    raise RuntimeError(
        "未找到 ARK_API_KEY。请设置环境变量 ARK_API_KEY，"
        f"或把密钥写入 {HERE}\\.ark_key（单行，纯文本）。")


def _request(method, path, body=None, key=None, timeout=120):
    url = BASE + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + key)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:600]
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {detail}")


def create_task(prompt, duration=10, resolution="1080p", ratio="16:9",
                model="doubao-seedance-2-5-260628", images=None,
                generate_audio=True, return_last_frame=False,
                watermark=False, key=None):
    """images: list of dict，形如
       {"type": "image_url", "image_url": {"url": "https://..."},
        "role": "first_frame" | "reference_image"}
    """
    key = key or get_key()
    content = [{"type": "text", "text": prompt}]
    content += images or []
    body = {
        "model": model,
        "content": content,
        "resolution": resolution,
        "ratio": ratio,
        "duration": int(duration),
        "generate_audio": bool(generate_audio),
        "watermark": bool(watermark),
    }
    if return_last_frame:
        body["return_last_frame"] = True
    resp = _request("POST", "/contents/generations/tasks", body, key)
    if resp.get("error"):
        raise RuntimeError(f"创建任务失败: {json.dumps(resp['error'], ensure_ascii=False)}")
    return resp.get("id") or resp.get("data", {}).get("id")


def get_task(task_id, key=None):
    key = key or get_key()
    return _request("GET", f"/contents/generations/tasks/{task_id}", None, key)


def list_tasks(task_ids=None, status=None, page_size=20, key=None):
    key = key or get_key()
    q = []
    if task_ids:
        for t in task_ids:
            q.append("filter.task_ids=" + t)
    if status:
        q.append("filter.status=" + status)
    q.append(f"page_size={page_size}")
    return _request("GET", "/contents/generations/tasks?" + "&".join(q), None, key)


def wait_task(task_id, poll=10, timeout=1800, key=None):
    """轮询直到 succeeded / failed / expired / cancelled，返回任务响应。"""
    key = key or get_key()
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = get_task(task_id, key)
        st = (r.get("status") or "").lower()
        if st in ("succeeded", "failed", "expired", "cancelled", "canceled"):
            return r
        time.sleep(poll)
    raise TimeoutError(f"任务 {task_id} 超时")


def download(video_url, dest, timeout=600):
    req = urllib.request.Request(video_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r, open(dest, "wb") as f:
        total = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            total += len(chunk)
    return total
