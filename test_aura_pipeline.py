import json
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest
import aura_pipeline as p

class AuraIntegrationTests(unittest.TestCase):
    def test_profiles(self):
        profiles = p.load_profiles()
        self.assertEqual(profiles["aura"]["final"]["fps"] * 600, 36000)
        self.assertEqual(profiles["leo"]["final"]["fps"] * 600, 18000)
        self.assertEqual(profiles["leo"]["rig"], "LEO_RIG")

    def test_master_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "Leo.blend"
            path.write_bytes(b"master")
            sha = p.fingerprint(path)
            self.assertTrue(p.verify_master(path, sha))
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                p.verify_master(path, sha)

    def test_learning_append(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "private" / "lessons.jsonl"
            for i in range(2):
                p.record_lesson(path, "leo", "defect", "fix", f"evidence {i}", "reviewed")
            self.assertEqual(len(path.read_text().splitlines()), 2)
            self.assertEqual(json.loads(path.read_text().splitlines()[0])["profile"], "leo")
            with self.assertRaises(ValueError):
                p.record_lesson(path, "aura", "defect", "", "evidence", "result")

    def test_video_contract(self):
        pfs = p.load_profiles()
        profile = pfs["aura"]
        data = {"streams": [
            {"codec_type":"video","codec_name":"h264","width":1920,"height":1080,"avg_frame_rate":"60/1","r_frame_rate":"60/1","duration":"20","nb_read_frames":"1200"},
            {"codec_type":"audio","codec_name":"aac","sample_rate":"48000","channels":2}
        ],"format":{"duration":"20"}}
        self.assertTrue(all(p.check_probe(data, profile["final"], profile["audio"], Fraction(20)).values()))
        data["streams"][0]["nb_read_frames"] = "1199"
        with self.assertRaises(ValueError):
            p.check_probe(data, profile["final"], profile["audio"], Fraction(20))

if __name__ == "__main__":
    unittest.main()
