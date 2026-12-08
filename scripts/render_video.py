import json, subprocess, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"output"
story=json.loads((OUT/"story.json").read_text(encoding="utf-8"))

def run(cmd):
    print("RUN:", " ".join(map(str,cmd)))
    subprocess.run(cmd,check=True)

# Stitch six rendered 12fps image sequences into a single silent video.
concat=[]
for shot in range(1,7):
    pattern=OUT/f"shot_{shot}_%04d.png"
    clip=OUT/f"shot_{shot}.mp4"
    run(["ffmpeg","-y","-framerate","12","-i",str(pattern),"-vf",
         "scale=1080:1920:flags=lanczos,format=yuv420p","-c:v","libx264",
         "-preset","veryfast","-crf","23","-an",str(clip)])
    concat.append(clip)
concat_file=OUT/"concat.txt"
concat_file.write_text("".join(f"file '{p.name}'\n" for p in concat),encoding="utf-8")
silent=OUT/"silent.mp4"
run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat_file),"-c","copy",str(silent)])

# Fit video to narration duration: loop visuals if narration is longer, trim if shorter.
probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(OUT/"voice.mp3")],text=True)
duration=float(probe.strip())
music=ROOT/"assets"/"music.mp3"
style="FontName=DejaVu Sans,FontSize=42,Bold=1,PrimaryColour=&H0000D7FF,OutlineColour=&H00101010,BorderStyle=1,Outline=4,Shadow=1,Alignment=2,MarginV=180"
vf=f"subtitles={OUT/'captions.srt'}:force_style='{style}'"
cmd=["ffmpeg","-y","-stream_loop","-1","-i",str(silent),"-i",str(OUT/"voice.mp3")]
if music.exists():
    cmd += ["-stream_loop","-1","-i",str(music)]
cmd += ["-t",f"{duration:.2f}","-vf",vf,"-map","0:v:0"]
if music.exists():
    cmd += ["-filter_complex","[1:a]volume=1.0[voice];[2:a]volume=0.10[music];[voice][music]amix=inputs=2:duration=first[a]","-map","[a]"]
else:
    cmd += ["-map","1:a:0"]
cmd += ["-c:v","libx264","-preset","veryfast","-crf","23","-c:a","aac","-b:a","128k","-movflags","+faststart",str(OUT/"short.mp4")]
run(cmd)
print("Rendered final vertical Short.")
