# -*- coding: utf-8 -*-
"""mcode-tools connector CLI 封装（JSON 安全版）。

CLI 路径默认取 MCODE_TOOLS 环境变量，其次取当前用户主目录下的
~/.minimax/bin/mcode-tools.cmd（Windows）。也可以直接写死一份可用路径。
"""
import json
import os
import subprocess
import sys
import tempfile

_HOME = os.path.expanduser("~")
CLI = (os.environ.get("MCODE_TOOLS")
       or os.path.join(_HOME, ".minimax", "bin", "mcode-tools.cmd")
       or os.path.join(_HOME, ".minimax", "bin", "mcode-tools"))


def run(args, timeout=600):
    p = subprocess.run([CLI] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def call(tool_name, args_obj, timeout=600):
    """调用 connector 工具，返回解析后的 JSON。"""
    if os.environ.get("VIDEO_OFFLINE") == "1":
        raise RuntimeError(f"VIDEO_OFFLINE=1，拒绝调用 {tool_name}（离线自检模式）")
    fd, args_file = tempfile.mkstemp(suffix=".json", prefix="mcode_args_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(args_obj, f, ensure_ascii=False)
        rc, out, err = run(["connector", "call", tool_name, "--args-file", args_file], timeout)
    finally:
        try:
            os.remove(args_file)
        except OSError:
            pass
    if rc != 0:
        raise RuntimeError(f"{tool_name} failed rc={rc}: {err or out}")
    try:
        return json.loads(out)
    except Exception:
        raise RuntimeError(f"{tool_name} non-json output: {out[:800]}")


def upload(path):
    rc, out, err = run(["upload_temp_url", path])
    if rc != 0:
        raise RuntimeError(f"upload failed {path}: {err or out}")
    return json.loads(out)


def query(task_id, model="MiniMax-Hailuo-2.3"):
    return call("connector__matrix__query_video_generation",
                {"task_id": task_id, "model": model})


def submit(model, prompt, duration=6, resolution="1080P",
           input_image=None, reference_type="first_frame"):
    args = {"model": model, "prompt": prompt, "duration": duration,
            "resolution": resolution}
    if input_image:
        args["input_image"] = input_image
        args["reference_type"] = reference_type
    return call("connector__matrix__submit_video_generation", args)


def asset_url(node_id):
    rc, out, err = run(["get_asset_url", node_id])
    if rc != 0:
        raise RuntimeError(f"get_asset_url failed {node_id}: {err or out}")
    return json.loads(out)


if __name__ == "__main__":
    print(json.dumps(call(sys.argv[1], json.loads(sys.argv[2])), ensure_ascii=False)[:2000])
