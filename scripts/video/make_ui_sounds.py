# -*- coding: utf-8 -*-
"""程序化合成界面交互音效（ffmpeg aevalsrc / anoisesrc），交付给程序角色接线。

不改动任何 Vue 代码，只产出音频素材 + 交接说明。
音色取向：温和、短促、不喧哗，适合博物馆触控大屏。
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("VIDEO_WORK") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "video-work"))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "app", "public", "sounds")
FF = os.environ.get("FFMPEG", r"D:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe")

# 名称 → (说明, aevalsrc 表达式, 时长秒)
SOUNDS = {
    "click": ("按钮点击（听故事 / 去找它），木质轻叩",
              "0.28*sin(2*PI*1180*t)*exp(-38*t)+0.16*sin(2*PI*1760*t)*exp(-52*t)"
              "+0.08*sin(2*PI*2640*t)*exp(-70*t)", 0.12),
    "tap": ("轻点/次级操作，弱于 click",
            "0.18*sin(2*PI*820*t)*exp(-46*t)+0.07*sin(2*PI*1230*t)*exp(-60*t)", 0.10),
    "confirm": ("确认进入故事，两声上行柔和音",
                "0.20*sin(2*PI*660*t)*exp(-12*t)*(1-lt(t\\,0.11))"
                "+0.20*sin(2*PI*990*(t-0.11))*exp(-9*t)*lt(t\\,0.11)", 0.55),
    "back": ("返回/退出，两声下行",
             "0.20*sin(2*PI*880*t)*exp(-13*t)*(1-lt(t\\,0.10))"
             "+0.20*sin(2*PI*587*(t-0.10))*exp(-10*t)*lt(t\\,0.10)", 0.50),
    "appear": ("角色亮相/探头，清亮铃音",
               "0.16*sin(2*PI*880*t)*exp(-5.5*t)+0.10*sin(2*PI*1320*t)*exp(-7*t)"
               "+0.05*sin(2*PI*1760*t)*exp(-9*t)", 0.90),
    "complete": ("故事结束/进入寻找邀请，三音上行",
                 "0.16*sin(2*PI*523*t)*exp(-9*t)*(1-lt(t\\,0.12))"
                 "+0.16*sin(2*PI*659*(t-0.12))*exp(-9*t)*(lt(t\\,0.12)-lt(t\\,0.24))"
                 "+0.18*sin(2*PI*784*(t-0.24))*exp(-7*t)*lt(t\\,0.24)", 0.95),
    "locate": ("地图定位/寻找真位，短促提示音",
               "0.18*sin(2*PI*1046*t)*exp(-30*t)+0.10*sin(2*PI*1568*t)*exp(-42*t)", 0.22),
}

# 转场：带通噪声扫频，做成柔和 whoosh
WHOOSH = ("aevalsrc=0.10*sin(2*PI*(180+900*t)*t)*exp(-3.2*t):s=48000:d=0.7")
WHOOSH2 = ("aevalsrc=0.07*sin(2*PI*(1400-900*t)*t)*exp(-3.6*t):s=48000:d=0.6")

NOTE = {
    "click": "主按钮（听故事 / 去找它）点击",
    "tap": "次级按钮或轻点，作为 click 的弱化版",
    "confirm": "点击「听故事」后切入画中画",
    "back": "点击「返回」退出当前步骤",
    "appear": "角色被发现、探头亮相",
    "complete": "故事播放结束、转入「去找它」邀请",
    "locate": "地图上定位真实植株位置",
    "transition": "界面状态切换的轻柔 whoosh",
    "transition-out": "退出画中画回到主界面的反向 whoosh",
}


def run(args):
    p = subprocess.run(args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{args[:3]} failed:\n{p.stderr[-1500:]}")


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for name, (desc, expr, d) in SOUNDS.items():
        dest = os.path.join(OUT, name + ".mp3")
        run([FF, "-y", "-hide_banner", "-loglevel", "error",
             "-f", "lavfi", "-i", f"aevalsrc={expr}:s=48000:d={d}",
             "-af", "afade=t=in:st=0:d=0.004,alimiter=limit=0.9",
             "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", dest])
        made.append({"file": name + ".mp3", "note": NOTE.get(name, desc),
                     "duration": d, "bytes": os.path.getsize(dest)})
        print(f"{name}.mp3  {d}s  {os.path.getsize(dest)//1024}KB", flush=True)

    for name, expr in (("transition", WHOOSH), ("transition-out", WHOOSH2)):
        dest = os.path.join(OUT, name + ".mp3")
        run([FF, "-y", "-hide_banner", "-loglevel", "error",
             "-f", "lavfi", "-i", expr,
             "-af", "afade=t=in:st=0:d=0.05,afade=t=out:st=0.45:d=0.25,"
                    "alimiter=limit=0.9",
             "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", dest])
        made.append({"file": name + ".mp3", "note": NOTE[name],
                     "duration": 0.7, "bytes": os.path.getsize(dest)})
        print(f"{name}.mp3  0.7s  {os.path.getsize(dest)//1024}KB", flush=True)

    with open(os.path.join(OUT, "sounds.json"), "w", encoding="utf-8") as f:
        json.dump(made, f, ensure_ascii=False, indent=2)
    print(f"共 {len(made)} 个音效 → {OUT}")


if __name__ == "__main__":
    main()
