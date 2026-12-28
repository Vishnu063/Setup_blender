import math, unittest
from puppet import ik, walk_feet, actor_pose, DIMS
class MotionTests(unittest.TestCase):
 def test_reachable(self):
  a=(0,0); b=(120,70); k,e=ik(a,b,112,108,-1)
  self.assertAlmostEqual(math.dist(a,k),112)
  self.assertAlmostEqual(math.dist(k,e),108)
  self.assertAlmostEqual(math.dist(b,e),0)
 def test_unreachable(self):
  k,e=ik((0,0),(400,0),112,108,-1)
  self.assertLess(math.hypot(*e),220)
  self.assertAlmostEqual(math.dist(k,e),108)
 def test_stance_locked(self):
  for side in range(2):
   last=None
   for i in range(90):
    p,planted=walk_feet(i/30,300,180,800)[side]
    if planted and last and last[1]:self.assertAlmostEqual(math.dist(p,last[0]),0)
    last=p,planted
 def test_pose(self):
  p,c,h=actor_pose((700,600),840)
  self.assertEqual(len(p),15)
  self.assertEqual(len(c),2)
  self.assertTrue(all(q['name'] in DIMS for q in p))
 def test_grip(self):
  b=(850,470)
  p,c,h=actor_pose((700,600),840,wrist=b)
  self.assertLess(math.dist(b,h),.01)
if __name__=='__main__':unittest.main()
