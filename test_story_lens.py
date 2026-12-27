from pathlib import Path
import unittest
from story_lens import header


class StoryLensTests(unittest.TestCase):
    def test_routes(self):
        for mode, actor, fps in [('comic','Pip',60),('survival','Nori',30)]:
            text = header(mode, 'Test')
            self.assertIn('Character: '+actor, text)
            self.assertIn(f'1920x1080, {fps} fps',text)
            for path in ['.agents/skills/story-lens-blender/SKILL.md',
                         '.agents/workflows/story-lens.md']:
                self.assertIn(path,text)
                self.assertIn(actor,Path(path).read_text())

    def test_multiline_rejected(self):
        with self.assertRaises(ValueError):
            header('comic','test\nMode: survival')
