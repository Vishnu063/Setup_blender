"""Local profile preflight, integrity checks and QA evidence. No network writes."""
import argparse
import datetime as dt
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROFILE_FILE = ROOT / "visual_profiles.json"
LEDGER = ROOT / "private" / "aura-learning.jsonl"

def load_profiles(root=ROOT):
    data = json.loads((root / "visual_profiles.json").read_text())
    if data["schema_version"] != 1:
        raise ValueError("Unsupported profiles schema")
    profiles = data["profiles"]
    if set(profiles) != {"aura", "fantasy"}:
        raise ValueError("Expected aura and fantasy profiles")
    for name, p in profiles.items():
        if p["pilot_seconds"] != 20 or p["m1_8gb"]["workers"] != 1:
            raise ValueError("Pilot and worker constraints violated")
        for phase, width, height, fps in [
            ("preview", 1280, 720, 30),
            ("final", 1920, 1080, 60 if name == "aura" else 30)
        ]:
            if p[phase] != dict(width=width, height=height, fps=fps):
                raise ValueError(f"Invalid {name} {phase} resolution or FPS")
        if p["audio"] != dict(engine="kokoro-onnx", sample_rate=48000, channels=2):
            raise ValueError("Audio contract changed")
        if p["renderer"] != "BLENDER_EEVEE":
            raise ValueError("Unexpected renderer")
        skill = root / p["skill"]
        parts = skill.read_text(encoding="utf-8").split("---", 2)
        if len(parts) != 3 or parts[0] or not re.search(
            r"^name: " + re.escape(skill.parent.name) + r"$", parts[1], re.M
        ) or not re.search(r"^description: .+$", parts[1], re.M):
            raise ValueError("Invalid skill front matter")
        if skill.parent.name != ("what-if-aura-blender" if name == "aura" else "roblox-fantasy-story-blender"):
            raise ValueError("Skill name and folder mismatch")
        if not all(f"## {i}." in parts[2] for i in range(1, 7)):
            raise ValueError("Skill sections missing")
    if profiles["aura"]["character_policy"] != "original_aura_cast":
        raise ValueError("Aura must use original assets")
    if profiles["fantasy"]["character_policy"] != "original_fantasy_r6_cast" or profiles["fantasy"]["allowed_final_fps"] != [30, 60]:
        raise ValueError("Fantasy must use original assets, at 30 or 60 FPS")
    for f in ("FANTASY_INTEGRATION.md", ".agents/workflows/roblox-fantasy.md", "AGENTS.md", "AURA_INTEGRATION.md", ".agents/workflows/what-if-aura.md"):
        if not (root / f).is_file():
            raise ValueError(f"Missing integration file: {f}")
    return profiles

def fingerprint(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()

def verify_master(path, expected):
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise ValueError("Expected a SHA-256 hex string")
    if fingerprint(path) != expected.lower():
        raise ValueError("Master asset changed")
    return True

def scan_content(path):
    """Decode the first picture and sound streams. Return review flags with times."""
    result = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-v", "info",
        "-xerror", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0",
        "-vf", "scale=320:-2,blackdetect=d=0.5:pic_th=0.98,freezedetect=n=-60dB:d=2",
        "-af", "silencedetect=n=-55dB:d=4", "-f", "null", "-"
    ], stderr=subprocess.PIPE, text=True, check=True)
    return re.findall(r"(?:black_start|freeze_start|silence_start):\s*[\d.eE+-]+",
                      result.stderr)


def check_probe(data, settings, audio, seconds):
    if seconds <= 0 or (seconds * settings["fps"]).denominator != 1:
        raise ValueError("Seconds must map to a positive whole frame count")
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), {})
    fps = settings["fps"]
    checks = {
        "resolution": (v.get("width"), v.get("height")) == (settings["width"], settings["height"]),
        "frame_rate": Fraction(v.get("avg_frame_rate", "0/1")) == fps and Fraction(v.get("r_frame_rate", "0/1")) == fps,
        "frames": int(v.get("nb_read_frames", 0)) == seconds * fps,
        "video_duration": abs(Fraction(v.get("duration", "0")) - seconds) <= Fraction(1, fps),
        "container_duration": abs(Fraction(data.get("format", {}).get("duration", "0")) - seconds) <= Fraction(2, fps),
        "codecs": v.get("codec_name") == "h264" and a.get("codec_name") == "aac",
        "audio": int(a.get("sample_rate", 0)) == audio["sample_rate"] and a.get("channels") == audio["channels"],
    }
    if not all(checks.values()):
        raise ValueError("Video checks failed: " + ", ".join(k for k,v in checks.items() if not v))
    return checks

def record_lesson(path, profile, defect, fix, evidence, result):
    fields = dict(profile=profile, defect=defect, fix=fix, evidence=evidence, result=result)
    if profile not in {"aura", "fantasy"} or any(not s.strip() for s in fields.values()):
        raise ValueError("Lesson requires profile, defect, fix, evidence and result")
    fields["utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fields, ensure_ascii=False) + "\n")
    return fields

def doctor(profile, p, master=None):
    blender = shutil.which("blender")
    if not blender:
        local = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        blender = str(local) if local.is_file() else None
    path = Path(master) if master else ROOT / p.get("master", "private/characters")
    return {
        "profile": profile, "blender": blender,
        "ffmpeg": shutil.which("ffmpeg"), "ffprobe": shutil.which("ffprobe"),
        "kokoro_in_current_python": importlib.util.find_spec("kokoro_onnx") is not None,
        "free_disk_gib": round(shutil.disk_usage(ROOT).free / 2**30, 2),
        "master_exists": path.is_file(),
        "master_path": str(path),
        "mcp": "not checked; require live add-on handshake",
        "drive": "not checked; require authorized destination and remote verification",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    d = sub.add_parser("doctor"); d.add_argument("profile", choices=["aura","fantasy"]); d.add_argument("--master")
    f = sub.add_parser("fingerprint"); f.add_argument("path")
    m = sub.add_parser("verify-master"); m.add_argument("path"); m.add_argument("sha256")
    v = sub.add_parser("check-video"); v.add_argument("profile", choices=["aura","fantasy"]); v.add_argument("phase", choices=["preview","final"]); v.add_argument("path"); v.add_argument("seconds", type=Fraction); v.add_argument("--fps", type=int)
    l = sub.add_parser("lesson"); l.add_argument("profile", choices=["aura","fantasy"])
    for key in ("defect","fix","evidence","result"): l.add_argument(key)
    args = parser.parse_args()
    try:
        profiles = load_profiles()
        if args.command == "validate":
            print("Skill structure and profiles valid")
        elif args.command == "doctor":
            print(json.dumps(doctor(args.profile, profiles[args.profile], args.master), indent=2))
        elif args.command == "fingerprint":
            print(fingerprint(args.path))
        elif args.command == "verify-master":
            verify_master(args.path, args.sha256); print("Master unchanged")
        elif args.command == "check-video":
            data = json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json", args.path]))
            p = profiles[args.profile]
            settings = dict(p[args.phase])
            if args.fps is not None:
                allowed = p.get("allowed_final_fps", [settings["fps"]]) if args.phase == "final" else [settings["fps"]]
                if args.fps not in allowed:
                    raise ValueError("Unsupported FPS for this profile/phase")
                settings["fps"] = args.fps
            checks = check_probe(data, settings, p["audio"], args.seconds)
            flags = scan_content(args.path)
            print(json.dumps(dict(checks, review_flags=flags), indent=2))
            if flags:
                print("Review flagged intervals before delivery", file=sys.stderr)
                return 2
        elif args.command == "lesson":
            record_lesson(LEDGER, args.profile, args.defect, args.fix, args.evidence, args.result)
            print("Lesson saved to private ledger")
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError, subprocess.SubprocessError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())

