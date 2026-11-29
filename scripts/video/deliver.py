# -*- coding: utf-8 -*-
"""按 App 的播放约定交付资产：

  app/public/clips/<plant>-NN.mp4      逐镜短片（裁到分镜时长）+ 该段音乐床（不含旁白）
  app/public/narration/<plant>-NN.mp3  逐镜旁白（电平归一到 -18dB）
  app/public/media/<plant>.mp4         30.000 秒成片（旁白 + 音乐床，旁白优先）

程序侧 CharacterStage.vue 的约定：
  STORY_CLIPS  → /clips/pingpo-01.mp4 …  顺序播放，@ended 接下一条
  narrationSrc → /narration/pingpo-01.mp3  （与片段同名）
  画面元素无声，旁白由独立 <audio> 播放 → 所以片段里放音乐床、旁白单独给
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
sys.path.insert(0, HERE)
FF = os.environ.get("FFMPEG", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe")
FFP = os.environ.get("FFPROBE", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffprobe.exe")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PUBLIC = os.path.join(REPO, "app", "public")
CLIPS_OUT = os.path.join(PUBLIC, "clips")
NARR_OUT = os.path.join(PUBLIC, "narration")
MEDIA_OUT = os.path.join(PUBLIC, "media")
WORK_CLIPS = os.path.join(WORK, "clips")
AUDIO = os.path.join(WORK, "audio")
OUT = os.path.join(WORK, "out_deliver")

NARR_DB = -18.0     # 旁白目标平均电平
BED_DB = -26.0      # 音乐床目标平均电平（比旁白低 8dB，能听见但不压旁白）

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


def dur(path):
    return float(probe(path, "format=duration")["format"]["duration"])


def mean_db(path):
    p = subprocess.run([FF, "-hide_banner", "-i", path, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    for line in p.stderr.splitlines():
        if "mean_volume" in line:
            try:
                return float(line.split(":")[-1].strip().split()[0])
            except ValueError:
                pass
    return None


def gain_to(target, src, lo=-8.0, hi=20.0):
    if src is None:
        return 0.0
    return max(lo, min(hi, target - src))


def build_bed(plant):
    """生成该株恰好 30 秒的音乐床 WAV，落到目标平均电平。"""
    src = os.path.join(AUDIO, f"music-{plant}.mp3")
    if not os.path.exists(src):
        return None
    raw = os.path.join(OUT, f"{plant}-bed-raw.wav")
    run([FF, "-y", "-hide_banner", "-loglevel", "error", "-stream_loop", "-1", "-i", src,
         "-af", "atrim=0:30,apad=whole_dur=30", "-t", "30",
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", raw])
    g = gain_to(BED_DB, mean_db(raw))
    bed = os.path.join(OUT, f"{plant}-bed.wav")
    # 先压动态，把安静段落抬起来（否则会被旁白盖住），再做整体电平对齐
    run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", raw,
         "-af", "acompressor=threshold=-30dB:ratio=4:attack=150:release=500:makeup=8dB,"
                f"volume={g:.2f}dB,afade=t=in:st=0:d=1.2,afade=t=out:st=28:d=2",
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", bed])
    return bed


def deliver_plant(plant):
    pid = plant["id"]
    shots = plant["shots"]
    total = sum(s["dur"] for s in shots)
    if total != 30:
        raise RuntimeError(f"{pid} 分镜总时长 {total}")
    # 片段齐全性
    missing = [s["id"] for s in shots
               if not os.path.exists(os.path.join(WORK_CLIPS, s["id"] + ".mp4"))]
    if missing:
        return {"id": pid, "skipped": True, "missing": missing}

    bed = build_bed(pid)
    os.makedirs(CLIPS_OUT, exist_ok=True)
    os.makedirs(NARR_OUT, exist_ok=True)
    os.makedirs(MEDIA_OUT, exist_ok=True)

    # --- 1) 逐镜短片：裁到分镜时长 + 对应音乐床切片 ---
    t = 0.0
    for s in shots:
        sid = s["id"]
        src = os.path.join(WORK_CLIPS, sid + ".mp4")
        n = s["dur"] * 30
        seg = os.path.join(OUT, f"{sid}-clip.mp4")
        args = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", src]
        if bed:
            args += ["-i", bed]
            fc = (f"[0:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,"
                  f"crop=1920:1080,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS[v];"
                  f"[1:a]atrim=start={t:.3f}:end={t + s['dur']:.3f},asetpts=PTS-STARTPTS,"
                  f"aformat=sample_fmts=fltp:channel_layouts=stereo[a]")
            args += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
        else:
            args += ["-vf", f"fps=30,scale=1920:1080:force_original_aspect_ratio=increase,"
                           f"crop=1920:1080,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS",
                    "-an"]
        args += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                 "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                 "-movflags", "+faststart", "-t", str(s["dur"]), seg]
        run(args)
        shutil.copy(seg, os.path.join(CLIPS_OUT, sid + ".mp4"))

        # --- 2) 逐镜旁白：电平归一；超长的句子压进镜头时长，避免被下一段切掉 ---
        nsrc = os.path.join(AUDIO, sid + ".mp3")
        g = gain_to(NARR_DB, mean_db(nsrc))
        nd = dur(nsrc)
        af = f"volume={g:.2f}dB,alimiter=limit=0.7"
        if nd > s["dur"] * 1.02:
            tempo = min(nd / s["dur"], 1.25)
            af = f"atempo={tempo:.4f}," + af
        ndst = os.path.join(NARR_OUT, sid + ".mp3")
        run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", nsrc,
             "-af", af,
             "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", ndst])
        t += s["dur"]

    # --- 3) 30 秒成片：旁白 + 音乐床（旁白出现时音乐自动让位）---
    inputs, filters, vchains, achains = [], [], [], []
    for i, s in enumerate(shots):
        sid = s["id"]
        inputs += ["-i", os.path.join(CLIPS_OUT, sid + ".mp4")]
        n = s["dur"] * 30
        filters.append(f"[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
        vchains.append(f"[v{i}]")
        filters.append(f"[{i}:a]atrim=0:{s['dur']},asetpts=PTS-STARTPTS,"
                       f"aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
        achains.append(f"[a{i}]")
    fc = ";".join(filters)
    fc += ";" + "".join(vchains) + f"concat=n={len(shots)}:v=1:a=0[vcat]"
    fc += ";" + "".join(achains) + f"concat=n={len(shots)}:v=0:a=1[narr]"
    if bed:
        inputs += ["-i", bed]
        fc += (";[narr]asplit=2[n1][n2];"
               f"[{len(shots)}:a]atrim=0:30,asetpts=PTS-STARTPTS[bedraw];"
               "[bedraw][n1]sidechaincompress=threshold=0.05:ratio=6:attack=25:"
               "release=450:makeup=1[duck];"
               "[duck][n2]amix=inputs=2:duration=first:dropout_transition=0:"
               "normalize=0:weights='1 1',alimiter=limit=0.95[m]")
    else:
        fc += ";[narr]alimiter=limit=0.95[m]"
    fc += ";[vcat]null[vfinal]"
    if pid == "lizhi":
        chain = "[vfinal]"
        for i, (st, en, _t, fname) in enumerate(LIZHI_ANNOT):
            nxt = f"[txt{i}]"
            fc += (f";{chain}drawtext={FONT}:textfile={fname}:fontcolor=white:"
                   f"fontsize=36:box=1:boxcolor=black@0.45:boxborderw=14:"
                   f"x=70:y=h-150:enable='between(t,{st},{en})'{nxt}")
            chain = nxt
        fc += f";{chain}null[vout]"
        vlabel = "[vout]"
    else:
        vlabel = "[vfinal]"
    final = os.path.join(MEDIA_OUT, f"{pid}.mp4")
    run([FF, "-y", "-hide_banner", "-loglevel", "error"] + inputs +
        ["-filter_complex", fc, "-map", vlabel, "-map", "[m]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", "-t", "30", final], cwd=OUT)
    info = probe(final, "stream=codec_name,codec_type,width,height,r_frame_rate,duration:"
                       "format=duration,size")
    return {"id": pid, "final": final, "info": info}


def main():
    os.makedirs(OUT, exist_ok=True)
    # drawtext 的 textfile 用相对路径解析，文本落在 OUT 里，拼接时以 OUT 为工作目录
    for st, en, txt, fname in LIZHI_ANNOT:
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            f.write(txt)
    data = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
    only = sys.argv[1:]
    for plant in data["plants"]:
        if only and plant["id"] not in only:
            continue
        try:
            r = deliver_plant(plant)
        except Exception as e:
            print(f"{plant['id']} 失败: {e}", flush=True)
            continue
        if r.get("skipped"):
            print(f"{plant['id']} 跳过，缺片段: {r['missing']}", flush=True)
        else:
            print(f"{plant['id']}: {json.dumps(r['info'], ensure_ascii=False)}", flush=True)


if __name__ == "__main__":
    main()
