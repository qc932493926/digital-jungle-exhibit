# -*- coding: utf-8 -*-
"""把 Ark 生成的 18 段拼成 5 条 30.000 秒成片，写入 app/public/media/。

优先使用 Ark 原生音轨（generate_audio=true）；若某段无音轨，回退到已做好的
中文旁白 + 音乐床（audio/ 目录）。末段统一重编码，保证 H.264 + AAC + faststart。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
sys.path.insert(0, HERE)
FF = os.environ.get("FFMPEG", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe")
FFP = os.environ.get("FFPROBE", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffprobe.exe")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MEDIA = os.environ.get("VIDEO_OUT_MEDIA", os.path.join(REPO, "app", "public", "media"))
OUT = os.path.join(HERE, "out_ark")
CLIPS = os.path.join(WORK, "clips_ark")
AUDIO = os.path.join(WORK, "audio")

FONT = r"fontfile='C\:/Windows/Fonts/msyh.ttc'"
LIZHI_ANNOT = [
    (20.0, 21.7, "据《荔枝谱》记载：三四年不生虫", "lizhi_line1.txt"),
    (21.7, 23.0, "然绝无正味", "lizhi_line2.txt"),
]


def run(args, cwd=HERE):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{args[:4]} failed:\n{p.stderr[-2500:]}")
    return p.stdout


def probe(path, entries):
    return json.loads(run([FFP, "-v", "error", "-show_entries", entries, "-of", "json", path]))


def has_audio(path):
    st = probe(path, "stream=codec_type")
    return any(s.get("codec_type") == "audio" for s in st.get("streams", []))


def build(plant, segs):
    pid = plant["id"]
    inputs, filters, chains = [], [], []
    for i, seg in enumerate(segs):
        clip = os.path.join(CLIPS, seg["name"] + ".mp4")
        if not os.path.exists(clip):
            raise RuntimeError(f"缺少片段 {clip}")
        inputs += ["-i", clip]
        n = seg["dur"] * 30
        filters.append(
            f"[{i}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
        chains.append(f"[v{i}]")
    fc = ";".join(filters) + ";" + "".join(chains) + \
        f"concat=n={len(segs)}:v=1:a=0[vcat]"
    chain = "[vcat]"
    if pid == "lizhi":
        for i, (st, en, _t, fname) in enumerate(LIZHI_ANNOT):
            nxt = f"[txt{i}]"
            fc += (f";{chain}drawtext={FONT}:textfile={fname}:fontcolor=white:"
                   f"fontsize=36:box=1:boxcolor=black@0.45:boxborderw=14:"
                   f"x=70:y=h-150:enable='between(t,{st},{en})'{nxt}")
            chain = nxt
    fc += f";{chain}null[vfinal]"
    vpath = os.path.join(OUT, f"{pid}-v.mp4")
    run([FF, "-y", "-hide_banner", "-loglevel", "error"] + inputs +
        ["-filter_complex", fc, "-map", "[vfinal]", "-an",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-r", "30", "-movflags", "+faststart", vpath])

    # 音轨：优先原生，其次旁白+音乐床
    if all(has_audio(os.path.join(CLIPS, s["name"] + ".mp4")) for s in segs):
        ainputs, afilters = [], []
        for i, seg in enumerate(segs):
            clip = os.path.join(CLIPS, seg["name"] + ".mp4")
            ainputs += ["-i", clip]
            afilters.append(
                f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                f"atrim=0:{seg['dur']},asetpts=PTS-STARTPTS[a{i}]")
            chains.append(f"[a{i}]")
        afc = ";".join(afilters) + ";" + "".join(chains) + \
            f"concat=n={len(segs)}:v=0:a=1,alimiter=limit=0.95[aout]"
        apath = os.path.join(OUT, f"{pid}-a.wav")
        run([FF, "-y", "-hide_banner", "-loglevel", "error"] + ainputs +
            ["-filter_complex", afc, "-map", "[aout]", "-t", "30",
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", apath])
        src = apath
    else:
        src = os.path.join(HERE, "out", f"{pid}-mixed.wav")
        if not os.path.exists(src):
            raise RuntimeError(f"{pid} 无原生音轨且缺旁白混音 {src}")
    final = os.path.join(MEDIA, f"{pid}.mp4")
    os.makedirs(MEDIA, exist_ok=True)
    run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", vpath, "-i", src,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", "-t", "30", final])
    return final


def main():
    os.makedirs(OUT, exist_ok=True)
    for st, en, txt, fname in LIZHI_ANNOT:
        open(fname, "w", encoding="utf-8").write(txt)
    segs_all = json.load(open(os.path.join(HERE, "ark_plan.json"), encoding="utf-8"))
    data = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    for plant in data["plants"]:
        segs = [s for s in segs_all if s["name"].startswith(plant["id"] + "-")]
        if len(segs) != len(plant["shots"]):
            print(f"跳过 {plant['id']}：分段数 {len(segs)} 与镜头数不符")
            continue
        f = build(plant, segs)
        info = probe(f, "stream=codec_name,codec_type,width,height,r_frame_rate,duration:"
                       "format=duration,size")
        print(f"{plant['id']}: {json.dumps(info, ensure_ascii=False)}", flush=True)


if __name__ == "__main__":
    main()
