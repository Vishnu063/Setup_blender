import unittest
from pilots.v4_motion import PIP_STEPS, foot_at
from pilots.v4_lips import phone_shape,validate
class MotionLipsTests(unittest.TestCase):
    def test_schedule_and_stationary_anchors(self):
        for steps in PIP_STEPS.values():
            for (a,z,m),(a2,z2,m2) in zip(steps,steps[1:]):
                self.assertGreater(z,a);self.assertGreaterEqual(a2,z)
            def anchor(f):return (f*.01,0,.15,0)
            prev=None
            for f in range(1,481):
                pos,stance=foot_at(f,steps,anchor,(0,0,.15,0))
                self.assertGreaterEqual(pos[2],.15-1e-8)
                if stance and prev and prev[1]:self.assertEqual(pos,prev[0])
                prev=(pos,stance)
    def test_phone_mapping(self):
        self.assertEqual(phone_shape('M'),'A')
        self.assertEqual(phone_shape('OW1'),'E')
        self.assertEqual(phone_shape('SIL'),'X')
        self.assertEqual(phone_shape('F'),'G')
        self.assertEqual(phone_shape('DH'),'H')
    def test_alignment_validation(self):
        good=[{'start':0,'end':.15,'value':'X'},{'start':.15,'end':.3,'value':'A'}]
        self.assertEqual(validate(good,.3),good)
        with self.assertRaises(ValueError):validate(good,1)
        with self.assertRaises(ValueError):validate([{'start':0,'end':.3,'value':'Z'}],.3)
