"""Emit a screenplay header without overwriting an existing project."""
import argparse

MODES = {"comic": ("Pip", "aura", 60), "survival": ("Nori", "fantasy", 30)}


def header(mode, topic):
    if not topic.strip() or len(topic.splitlines()) != 1:
        raise ValueError("Supply one nonempty topic line")
    actor, contract, fps = MODES[mode]
    return f"""Skill: story-lens-blender
Workflow: .agents/workflows/story-lens.md
Mode: {mode}
Character: {actor}
Master: private/story/{actor}.blend
Topic: {topic.strip()}
Voice: Kokoro
Pilot: 20 seconds, 1280x720, 30 fps, 600 frames. Stop for approval.
Final: 1920x1080, {fps} fps, 16:9
Technical validation only: {contract}
Read .agents/skills/story-lens-blender/SKILL.md, REFERENCE_CINEMATIC.md and SHOT_REVIEW.md before blocking. Validate a frame-accurate shot plan with shot_timing.py."""


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=MODES)
    p.add_argument("topic")
    a = p.parse_args()
    print(header(a.mode, a.topic))
