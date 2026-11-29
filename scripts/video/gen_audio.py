# -*- coding: utf-8 -*-
"""生成 46 条中文旁白 TTS + 5 条背景音乐，下载到 audio/。可断点续跑。"""
import json
import os
import shutil
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
AUDIO = os.path.join(WORK, "audio")
ASSETS = os.path.join(HERE, "assets")
SHOTS = os.path.join(HERE, "shots.json")
STATE = os.path.join(WORK, "audio_state.json")

VOICE = "Chinese (Mandarin)_Gentleman"


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {}


def save(st):
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def fetch(node_id, dest):
    au = mc.asset_url(node_id)
    url = au.get("download_url") or au.get("url")
    with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as f:
        f.write(r.read())


def tts_batch(items):
    """items: list of (sid, text) -> 下载 mp3"""
    reqs = []
    for sid, text in items:
        reqs.append({"text": text, "voice_id": VOICE, "speed": 1.0,
                     "emotion": "neutral", "output_file": sid + ".mp3"})
    res = mc.call("connector__matrix__batch_text_to_audio", {"requests": reqs})
    ok = res.get("success_items") or []
    print(f"  tts ok={len(ok)}/{len(reqs)} failed={res.get('failed_items')}", flush=True)
    for it in ok:
        idx = it.get("index")
        sid = items[idx][0] if isinstance(idx, int) and idx < len(items) else None
        if sid is None:
            sid = os.path.splitext(it.get("file_name", ""))[0]
        dest = os.path.join(AUDIO, sid + ".mp3")
        fetch(it["node_id"], dest)
        print(f"  got {sid} {os.path.getsize(dest)//1024}KB", flush=True)
    return [i.get("index") for i in ok]


def music_batch(plants):
    reqs = []
    for pl in plants:
        reqs.append({"prompt": pl["music"], "format": "mp3", "bitrate": 128000,
                     "sample_rate": 44100, "output_file": "music-" + pl["id"] + ".mp3"})
    res = mc.call("connector__matrix__batch_text_to_music", {"requests": reqs})
    ok = res.get("success_items") or []
    print(f"  music ok={len(ok)}/{len(reqs)} failed={res.get('failed_items')}", flush=True)
    for it in ok:
        idx = it.get("index")
        pid = plants[idx]["id"] if isinstance(idx, int) and idx < len(plants) else None
        if pid is None:
            pid = (it.get("file_name", "").replace("music-", "").replace(".mp3", ""))
        dest = os.path.join(AUDIO, "music-" + pid + ".mp3")
        fetch(it["node_id"], dest)
        print(f"  got music-{pid} {os.path.getsize(dest)//1024}KB", flush=True)


def seed_from_repo(subdir, name):
    """仓库里已带了一份生成好的音频（scripts/video/assets/<subdir>/）。

    工作目录里没有但仓库里有时，直接复制过去，不重复消耗生成额度。
    """
    src = os.path.join(ASSETS, subdir, name)
    dest = os.path.join(AUDIO, name)
    if os.path.exists(dest):
        return False
    if not os.path.exists(src):
        return False
    shutil.copy(src, dest)
    print(f"  取用仓库内素材 {subdir}/{name}", flush=True)
    return True


def main():
    os.makedirs(AUDIO, exist_ok=True)
    data = json.load(open(SHOTS, encoding="utf-8"))
    st = load_state()
    todo = []
    for pl in data["plants"]:
        for i, s in enumerate(pl["shots"], 1):
            sid = f"{pl['id']}-{i:02d}"
            dest = os.path.join(AUDIO, sid + ".mp3")
            if os.path.exists(dest) and os.path.getsize(dest) > 1000:
                continue
            if seed_from_repo("audio", sid + ".mp3"):
                continue
            todo.append((sid, s["narration"]))
    print(f"tts todo={len(todo)}", flush=True)
    for i in range(0, len(todo), 10):
        chunk = todo[i:i + 10]
        tts_batch(chunk)

    mtodo = []
    for pl in data["plants"]:
        name = "music-" + pl["id"] + ".mp3"
        dest = os.path.join(AUDIO, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 1000:
            continue
        if seed_from_repo("music", name):
            continue
        mtodo.append(pl)
    print(f"music todo={len(mtodo)}", flush=True)
    if mtodo:
        music_batch(mtodo)
    print("AUDIO DONE", flush=True)


if __name__ == "__main__":
    main()
