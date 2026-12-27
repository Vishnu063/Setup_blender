import unittest
from pilots.pace_plan import CUTS,LINES,mapped,END,FPS
class PacingTests(unittest.TestCase):
    def test_hard_cut_adjacency_and_duration(self):
        for hero,(old,new) in CUTS.items():
            for a,b in zip(old,new):
                self.assertAlmostEqual(mapped(hero,a),b)
                if a>1:self.assertAlmostEqual(mapped(hero,a-1),b-1)
            self.assertEqual(mapped(hero,600),END)
    def test_monotonic(self):
        for hero in CUTS:
            frames=[mapped(hero,f) for f in range(1,601)]
            self.assertTrue(all(a<b for a,b in zip(frames,frames[1:])))
    def test_speech_slots(self):
        for hero,lines in LINES.items():
            end=0
            for a,z,text,role in lines:
                self.assertGreaterEqual(a,end)
                self.assertGreater(z,a)
                self.assertLessEqual(z,END/FPS)
                end=z
            self.assertEqual(sum(role=='character' for _,_,_,role in lines),1)
