import unittest
from shot_timing import validate_plan, REQUIRED

def shot(a,z,change='a new event',**kw):
    return dict({k:'specified' for k in REQUIRED}, start_frame=a,end_frame=z,change=change,**kw)

class EditorialTimingTests(unittest.TestCase):
    def plan(self):
        return {'fps':30,'total_frames':150,'shots':[shot(0,60),shot(60,150,'reaction')]}
    def test_contiguous_normal_speed(self):
        result=validate_plan(self.plan())
        self.assertEqual(result['duration_seconds'],5)
        self.assertEqual(result['warnings'],[])
    def test_gap_rejected(self):
        p=self.plan();p['shots'][1]['start_frame']=61
        with self.assertRaises(ValueError):validate_plan(p)
    def test_overflow_rejected(self):
        p=self.plan();p['speech']=[dict(start_frame=0,end_frame=30,speaker='Narrator',text='This line is too long',measured_seconds=2,engine='kokoro-onnx')]
        with self.assertRaises(ValueError):validate_plan(p)
    def test_long_hold_warns_not_forced(self):
        p=self.plan();p['shots']=[shot(0,150)]
        self.assertTrue(validate_plan(p)['warnings'])
        p['shots'][0]['hold_reason']='show the rescue after impact'
        self.assertFalse(validate_plan(p)['warnings'])
    def test_unverified_speech_is_flagged(self):
        p=self.plan();p['speech']=[dict(start_frame=0,end_frame=100,speaker='Narrator',text='A bright light filled the room')]
        self.assertIn('Kokoro',validate_plan(p)['warnings'][0])
    def test_speech_may_span_cut(self):
        p=self.plan();p['speech']=[dict(start_frame=0,end_frame=100,speaker='Narrator',text='A bright light filled the room',measured_seconds=2.5,engine='kokoro-onnx')]
        self.assertEqual(validate_plan(p)['warnings'],[])
    def test_missing_action(self):
        p=self.plan();p['shots'][0]['action']=''
        with self.assertRaises(ValueError):validate_plan(p)
    def test_repetition_flagged(self):
        p=self.plan();p['shots'][1]['change']='a new event'
        self.assertTrue(validate_plan(p)['warnings'])
