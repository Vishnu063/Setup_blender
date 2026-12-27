#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=${1:-private/pilots-v2}
mkdir -p "$(dirname "$out")"
mkdir "$out"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
c++ -O3 -std=c++17 pilots/preview.cpp -o "$work/lens"
python3 pilots/sound.py "$out" "${@:2}"
for h in Pip Nori; do
    color=FFFFFF mode=1 spec=aura
    if [[ $h == Nori ]]; then color=42E3FF mode=0 spec=fantasy; fi
    blender -b "private/story/$h.blend" -Y --python-exit-code 1 -P pilots/build.py -- "$work"
    blender -b "$work/$h-V2.blend" -Y --python-exit-code 1 -P pilots/pack.py -- "$out/$h.wav" "$out/$h-V2.blend"
    blender -b "$out/$h-V2.blend" -Y --python-exit-code 1 -P pilots/export.py -- "$work/mesh" all
    "$work/lens" 1920 "$mode" 600 <"$work/mesh" | ffmpeg -v error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -vf scale=1280:720:flags=lanczos -c:v libx264 -threads 4 -preset veryfast -crf 14 -pix_fmt yuv420p -y "$work/raw.mp4"
    cp "$out/$h.srt" "$work/sub.srt"
    ffmpeg -v error -i "$work/raw.mp4" -i "$out/$h.wav" -vf "subtitles='$work/sub.srt':force_style='FontName=DejaVu Sans,FontSize=14,Bold=1,PrimaryColour=&H00${color},OutlineColour=&H00201410,Outline=1.35,Shadow=0.45,MarginV=14'" -af loudnorm=I=-16:TP=-1.5:LRA=8 -ar 48000 -ac 2 -c:a aac -b:a 160k -c:v libx264 -crf 16 -preset fast -threads 4 -movflags +faststart "$out/$h-V2.mp4"
    python3 aura_pipeline.py check-video "$spec" preview "$out/$h-V2.mp4" 20
done
