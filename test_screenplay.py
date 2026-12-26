import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from screenplay import parse,subtitles,artwork
from studio import sound,validate

class ScriptTests(unittest.TestCase):
    def test_10_minute_story(self):
        jobs=parse('\n\n'.join(['[park fly 10]\nMax: Ready?']*60))
        for j in jobs:
            validate(j)
        self.assertEqual(sum(j['seconds']*24 for j in jobs),14400)
    def test_preserve_dialogue(self):
        shots=parse('Hello!\nActor: Yes.\n\n[pier walk 4]\nNarrator: Hi.','n','a')
        self.assertEqual(shots[0]['speech'],[[None,'n','Hello!'],[None,'a','Yes.']])
        self.assertEqual(shots[1]['seconds'],4)
    def test_bad_input(self):
        for script in ('','[park dive 10]\nOops','Max:','[park walk 0]\nOops'):
            with self.assertRaises(ValueError):
                parse(script)
    def test_missing_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                artwork(tmp)
    def test_caption_offsets(self):
        jobs=[dict(seconds=10,cues=[[.2,1.2,'test']])]*2
        self.assertIn('00:00:10,200 --> 00:00:11,200',subtitles(jobs))
    def test_timing(self):
        class Audio:
            def clip(self,*args): return self
            def __mul__(self,value): return self
            def astype(self,fmt): return self
            def tobytes(self): return b'\x01\x05'*12000
        with tempfile.TemporaryDirectory() as tmp,patch('studio.voice') as voice:
            voice.return_value.create.return_value=(Audio(),24000)
            job=parse('Hello\nMax: Wow!')[0]
            sound(job,Path(tmp),False)
            self.assertFalse(any(job['mouth'][:16]))
            self.assertGreater(max(job['mouth']),0)
            self.assertGreater(job['cues'][1][0],job['cues'][0][1])
            job=parse('[park idle 1]\nHi\nMax: Wow!')[0]
            with self.assertRaises(ValueError):
                sound(job,Path(tmp),False)
    def test_directed_pilot(self):
        jobs=parse((Path(__file__).parent/'stories/signal.txt').read_text())
        self.assertEqual(sum(j['seconds'] for j in jobs),15)
        self.assertEqual([j['camera'] for j in jobs],['wide','close','track'])
        self.assertEqual([j['fx'] for j in jobs],['spark','pulse','burst'])
        with self.assertRaises(ValueError):
            parse('[pier fly 4 wide typo]\nHello')
