import unittest, tempfile, json
from studio import BASE, validate, sound, upload, Path
from motion import gait

class Test(unittest.TestCase):
    def test_examples(self):
        for path in (BASE/'stories').glob('*.json'):
            for job in json.loads(path.read_text()):
                validate(job)
    def test_contact(self):
        for action,steps in [('walk',12),('run',18)]:
            for i in range(steps):
                targets=[gait((i+u)*6/steps,6,action)[1][i%2] for u in (.01,.4,.98)]
                self.assertEqual(len(set(targets)),1)
                self.assertEqual(targets[0][1],0)
    def test_speed(self):
        self.assertAlmostEqual(gait(6,6,'walk')[0]/6,1.16)
    def test_local_mirror(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            job={'seconds':1}
            sound(job,p,True)
            self.assertEqual(len(job['mouth']),24)
            upload(p,[p/'speech.wav'])
            (p/'speech.wav').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                upload(p,[p/'speech.wav'])
