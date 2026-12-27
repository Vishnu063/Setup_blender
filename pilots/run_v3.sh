#!/usr/bin/env bash
# Retiming rehearsal from existing editable V2 pair. Explicitly pass --guide or model+voices.
set -euo pipefail
cd "$(dirname "$0")/.."
src=${1:?V2 project directory}
out=${2:?fresh output directory}
shift 2
mkdir -p "$(dirname "$out")"
mkdir "$out"
out=$(cd "$out" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 pilots/v3_audio.py "$out" "$@"
c++ -O3 -std=c++17 pilots/preview.cpp -o "$work/lens"
for h in Pip Nori; do
    mode=1 spec=aura
    if [[ $h == Nori ]]; then mode=0 spec=fantasy; fi
    blender -b "$src/$h-V2.blend" -Y --python-exit-code 1 -P pilots/v3_retime.py -- "$out" "$out"
    blender -b "$out/$h-V3.blend" -Y --python-exit-code 1 -P pilots/export.py -- "$work/mesh" all
    cp "$out/$h.srt" "$work/sub.srt"
    "$work/lens" 1600 "$mode" 480 <"$work/mesh" | ffmpeg -v error -f rawvideo -pix_fmt rgb24 -s 1600x900 -r 30 -i - -i "$out/$h.wav" -vf "scale=1280:720:flags=lanczos,subtitles='$work/sub.srt':force_style='FontName=DejaVu Sans,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00201410,Outline=1.5,Shadow=0.45,MarginV=14'" -af loudnorm=I=-16:TP=-1.5:LRA=8 -ar 48000 -ac 2 -c:a aac -b:a 160k -c:v libx264 -threads 3 -preset veryfast -crf 16 -pix_fmt yuv420p -movflags +faststart "$out/$h-V3.mp4"
    python3 aura_pipeline.py check-video "$spec" preview "$out/$h-V3.mp4" 16
done
