"""Story Lens V3 rehearsal timing, in 30 fps frame coordinates."""
FPS = 30
END = 480
CUTS = {
    'Pip': ([1,53,100,146,261,304,349,384,413,450,475,545,601],
            [1,39,74,108,180,218,254,281,305,333,355,426,481]),
    'Nori': ([1,65,136,199,246,295,364,421,472,546,601],
             [1,51,100,147,184,219,278,321,361,429,481]),
}
LINES = {
    'Pip': [(0.18,3.36,'You heard the bell before you touched it.','narrator'),
            (4.35,5.58,'Hello?','character'),
            (5.96,7.48,'Then glass shattered.','narrator'),
            (7.49,9.30,'But the clock was fine.','narrator'),
            (14.23,15.95,'This time, you listened.','narrator')],
    'Nori': [(0.12,2.58,'Every house had to keep one light burning.','narrator'),
             (3.38,7.19,'When a light went out, a house vanished from the map.','narrator'),
             (7.42,9.18,"That's my brother's street.",'character'),
             (9.27,11.85,'One fuse. Two homes.','narrator')]
}
def mapped(hero, f):
    """Piecewise-linear map, with adjacent integer frames at hard camera cuts."""
    a,b = CUTS[hero]
    if f >= a[-1]-1:return b[-1]+f-a[-1]
    for i in range(len(a)-1):
        if f <= a[i+1]-1 or i==len(a)-2:
            x,z=a[i],a[i+1]-1
            return b[i]+(f-x)*(b[i+1]-1-b[i])/(z-x)
        if f < a[i+1]:
            return b[i+1]-(a[i+1]-f)
    raise AssertionError(f)
def time(hero, t):
    return (mapped(hero, t*FPS+1)-1)/FPS
