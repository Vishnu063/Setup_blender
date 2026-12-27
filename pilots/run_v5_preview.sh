#!/usr/bin/env bash
# V5 1080p look-development preview, not a substitute for native EEVEE.
set -euo pipefail
cd "$(dirname "$0")/.."
src=${1:?V4 project directory}
audio=${2:?V4 WAV/SRT directory}
out=${3:?fresh destination}
mkdir -p "$(dirname "$out")"; mkdir "$out";out=$(cd "$out" && pwd)
work=$(mktemp -d);trap 'rm -rf "$work"' EXIT
c++ -O3 -std=c++17 pilots/preview.cpp -o "$work/lens"
for h in Pip Nori;do
  mode=0;spec=fantasy
  if [[ "$h" == Pip ]];then mode=1;spec=aura;fi
  blender -b "$src/$h-V4.blend" -Y --python-exit-code 1 -t 3 -P pilots/v5_clarity.py -- "$out"
  blender -b "$out/$h-V5.blend" -Y --python-exit-code 1 -t 3 -P pilots/export.py -- "$work/mesh" all
  cp "$audio/$h.srt" "$work/sub.srt"
  "$work/lens" 2240 "$mode" 480 <"$work/mesh" | ffmpeg -v error -f rawvideo -pix_fmt rgb24 -s 2240x1260 -r 30 -i - -i "$audio/$h.wav" -vf "scale=1920:1080:flags=lanczos,subtitles='$work/sub.srt':force_style='FontName=DejaVu Sans,FontSize=18,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00201410,Outline=1.7,Shadow=0.35,MarginV=14'" -af loudnorm=I=-16:TP=-1.5:LRA=8 -ar 48000 -ac 2 -c:a aac -b:a 192k -c:v libx264 -threads 3 -preset veryfast -crf 14 -pix_fmt yuv420p -r 30 -fps_mode cfr -movflags +faststart "$out/$h-V5-1080p.mp4"
  ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json "$out/$h-V5-1080p.mp4" > "$out/$h-V5-probe.json"
  python3 - "$out/$h-V5-probe.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))['streams']
v=next(s for s in d if 'width' in s);a=next(s for s in d if 'width' not in s)
assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(1920,1080,'30/1','480')
assert abs(float(v['duration'])-16)<.034 and abs(float(a['duration'])-16)<.07
print('Verified 1920x1080, 480 frames, 30 FPS, 16s and audio.')
PY
done
