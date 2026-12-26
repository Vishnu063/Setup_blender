import unittest
from director import compile_plan
from screenplay import parse

def fixture():
    return '\n'.join(f'{i} | {d} | park | walk | track | none | Max: Wait! | eyes left | pan | +0.2 wind' for i in range(1,61) for d in (3,3,4))

class DirectorTest(unittest.TestCase):
    def test_timeline(self):
        story,notes,report=compile_plan(fixture())
        self.assertEqual(len(parse(story)),180)
        self.assertIn('09:56–10:00 · frames 14305–14400',notes)
        self.assertNotIn('wind',story)
        self.assertIn('180 words',report)

    def test_invalid(self):
        for bad in ('',fixture().replace('3 | park','4 | park',1),fixture().replace('Max:', 'Camera:'),fixture().replace('walk','jump'),fixture().replace('eyes left','')):
            with self.assertRaises(ValueError):
                compile_plan(bad)
