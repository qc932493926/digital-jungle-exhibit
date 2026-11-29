# -*- coding: utf-8 -*-
"""成片终检：分辨率/时长/帧数/编码/faststart/音轨真伪。"""
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MEDIA = os.path.join(REPO, "app", "public", "media")
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "video-work"))
FF = os.environ.get("FFMPEG", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe")
FFP = os.environ.get("FFPROBE", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffprobe.exe")

FILES = ["pingpo", "zhulongcao", "beiyezong", "keke", "lizhi"]


def run(args):
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return p.returncode, p.stdout, p.stderr


def check(path):
    rc, out, _ = run([FFP, "-v", "error", "-show_entries",
                      "stream=index,codec_type,codec_name,width,height,r_frame_rate,"
                      "nb_frames,sample_rate,channels,duration",
                      "-show_entries", "format=duration,size,bit_rate,format_name",
                      "-of", "json", path])
    info = json.loads(out)
    raw = open(path, "rb").read()
    moov = raw.find(b"moov")
    mdat = raw.find(b"mdat")
    faststart = moov != -1 and (mdat == -1 or moov < mdat)
    # 音轨真伪（volumedetect 输出在 stderr）
    rc2, aout, aerr = run([FF, "-hide_banner", "-i", path, "-af", "volumedetect",
                           "-f", "null", "-"])
    mean = maxv = "-"
    for line in (aerr or "").splitlines():
        if "mean_volume" in line:
            mean = line.split(":")[-1].strip()
        if "max_volume" in line:
            maxv = line.split(":")[-1].strip()
    return {"file": os.path.basename(path),
            "streams": info.get("streams"), "format": info.get("format"),
            "faststart": faststart,
            "moov_offset": moov, "mdat_offset": mdat,
            "mean_volume": mean, "max_volume": maxv}


def main():
    report = []
    for name in FILES:
        p = os.path.join(MEDIA, name + ".mp4")
        if not os.path.exists(p):
            print(f"缺失 {p}")
            continue
        r = check(p)
        report.append(r)
        v = [s for s in r["streams"] if s["codec_type"] == "video"]
        a = [s for s in r["streams"] if s["codec_type"] == "audio"]
        print(f"{r['file']}: {v[0]['width']}x{v[0]['height']} {v[0]['codec_name']} "
              f"{v[0]['r_frame_rate']} frames={v[0].get('nb_frames')} "
              f"dur={r['format']['duration']} audio={a[0]['codec_name'] if a else 'NONE'}"
              f"({a[0].get('sample_rate') if a else '-'}) faststart={r['faststart']} "
              f"vol(mean/max)={r['mean_volume']}/{r['max_volume']} "
              f"size={int(r['format']['size'])//1024}KB", flush=True)
    os.makedirs(WORK, exist_ok=True)
    with open(os.path.join(WORK, "verify_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
