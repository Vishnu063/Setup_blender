import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from aura_pipeline import scan_content


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
class ReviewTests(unittest.TestCase):
    def scan(self, video, audio):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "sample.mkv"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            video + ":s=160x90:r=10", "-f", "lavfi", "-i", audio,
                            "-t", "5", "-c:v", "ffv1", "-c:a", "pcm_s16le",
                            str(path)], check=True)
            return {f.split(":")[0] for f in scan_content(path)}

    def test_blank(self):
        self.assertEqual(self.scan("color=c=black", "anullsrc"),
                         {"freeze_start", "black_start", "silence_start"})

    def test_hold(self):
        self.assertEqual(self.scan("color=c=blue", "sine"), {"freeze_start"})

    def test_motion(self):
        self.assertFalse(self.scan("testsrc2=duration=5", "sine"))
