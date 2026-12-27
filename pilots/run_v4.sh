#!/usr/bin/env bash
# One native EEVEE worker. Requires local Kokoro and acoustic aligner for final narration.
set -euo pipefail
cd "$(dirname "$0")/.."
src=${1:?directory containing V3 blend files}
out=${2:?new output directory}
shift 2
mkdir -p "$(dirname "$out")";mkdir "$out";out=$(cd "$out" && pwd)
python3 pilots/v3_audio.py "$out" "$@"
if [[ -n "${RHUBARB_BIN:-}" ]]; then
    python3 pilots/v4_lips.py "$out" --rhubarb "$RHUBARB_BIN"
elif [[ " $* " == *" --guide "* ]]; then
    python3 pilots/v4_lips.py "$out"
else
    python3 pilots/v4_lips.py "$out" --pocketsphinx
fi
for h in Pip Nori; do
    blender -b "$src/$h-V3.blend" -Y --python-exit-code 1 -P pilots/v4_refine.py -- "$out" "$out"
    blender -b "$out/$h-V4.blend" -Y --python-exit-code 1 -P pilots/native_render.py -- "$out/$h-native" 1 480 "${NATIVE_PERCENT:-100}" "${NATIVE_SAMPLES:-24}"
    # Keep encoded picture at true rendered resolution. Caption file path is isolated for libass.
    work=$(mktemp -d)
    cp "$out/$h.srt" "$work/sub.srt"
    ffmpeg -v error -framerate 30 -start_number 1 -i "$out/$h-native/frame-%04d.png" -i "$out/$h.wav" -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,subtitles='$work/sub.srt':force_style='FontName=DejaVu Sans,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00201410,Outline=1.5,Shadow=0.45,MarginV=14'" -af loudnorm=I=-16:TP=-1.5:LRA=8 -ar 48000 -ac 2 -c:a aac -b:a 160k -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -r 30 -fps_mode cfr -movflags +faststart "$out/$h-V4-native.mp4"
    rm -rf "$work"
    ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json "$out/$h-V4-native.mp4" > "$out/$h-native-probe.json"
    python3 - "$out/$h-native-probe.json" <<'PYVERIFY'
import json,sys
from fractions import Fraction
s=json.load(open(sys.argv[1]))["streams"]
v=next(x for x in s if "width" in x)
a=next(x for x in s if "width" not in x)
assert int(v["nb_frames"])==480 and Fraction(v["r_frame_rate"])==30
assert abs(float(v["duration"])-16)<.034 and abs(float(a["duration"])-16)<.07
print("Native video: 480 frames, 30 FPS, 16 seconds, audio present")
PYVERIFY
done
