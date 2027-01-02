"""Four complete icons, easy to hard. python examples.py <folder> writes them and sheet.png there.
Copy one that is close to what you need and change the shapes."""
import sys
from sticker import *

def burger():                                   # easy: wide layers, each one over the one below
    p = Sticker()
    p.add(poly([(62, 392), (450, 392)] + soft([(450, 392), (446, 452), (396, 486), (256, 492), (116, 486), (66, 452), (62, 392)]), 12), 'bread', by=(12, 16))
    p.add(poly(box(40, 324, 472, 410), 40), 'brown', by=(12, 15))                                                            # meat
    p.add(poly([(52, 292), (460, 292), (470, 330), (372, 338), (312, 394), (252, 338), (42, 330)], 8), 'gold', by=(8, 9))    # cheese, one corner hangs down
    p.add(poly(box(60, 262, 452, 310), 22), 'red', by=(8, 10))                                                               # tomato
    p.add(poly([(40, 224), (472, 224)] + [(472 - 432 * k / 120, 272 + 20 * math.sin(k / 120 * math.pi * 11)) for k in range(121)], 8), 'green', by=(6, 11))        # lettuce, wavy
    p.add(poly([(48, 238)] + soft([(48, 238), (58, 142), (136, 56), (256, 30), (376, 56), (454, 142), (464, 238)]), 14), 'bread', by=(18, 18))
    for x, y, t in ((190, 96, -20), (268, 78, 10), (346, 104, 24), (144, 152, -30), (226, 142, 8), (306, 146, -14), (386, 164, 30), (270, 196, 12), (186, 200, -8), (350, 206, 10)):       # seeds: no line, only a shade under them
        for dx, dy, c in ((2, 4, '#C46E24'), (0, 0, '#FFF3D6')): p.flat(poly(place(arc(0, 0, 9, 14, 0, 360), (x + dx, y + dy), t)), c)
    p.shine(*soft([(84, 180), (100, 140), (130, 108)]), w=15); return p.done()

def sword():                                    # medium: drawn upright around 0,0, then turned with T
    p = Sticker(); T = lambda P: place(P, (318, 194), 45, 1.18); at = lambda x, y: T([(x, y)])[0]
    blade = p.add(poly(T([(-46, 96), (-46, -168), (0, -250), (46, -168), (46, 96)]), 3), 'ice', by=(5, 6))
    p.flat(poly(T([(0, 100), (0, -238), (38, -166), (38, 100)])), '#8DA9D8', blade); p.flat(tube(T([(0, 100), (0, -160)]), 12), '#5F7DB6', blade)      # dark half and groove
    p.shine(*T([(-26, -150), (-26, -60)]), w=12); p.shine(at(-26, -34), w=12)
    grip = p.add(tube(T([(0, 120), (0, 226)]), 46), 'red', by=(6, 6))
    for y in (140, 166, 192): p.flat(tube(T([(-30, y + 12), (30, y - 8)]), 8), '#8E1020', grip)
    p.add(poly(T(soft([(-122, 66), (-60, 84), (0, 80), (60, 84), (122, 66), (112, 116), (50, 124), (0, 130), (-50, 124), (-112, 116)], True)), 6), 'gold', by=(8, 9))
    x, y = at(0, 102); p.add(disc(x, y, 25), 'blue', by=(5, 6), line=6); p.shine((x - 7, y - 8), w=9)
    x, y = at(0, 240); p.add(disc(x, y, 38), 'gold', by=(7, 8)); p.shine((x - 12, y - 12), w=11); return p.done()

def potion():                                   # glass: pale tones outside, the liquid is a print inside with its own shade
    p = Sticker(); p.add(poly(box(212, 20, 300, 120), 14), 'wood'); p.flat(disc(238, 58, 6), '#C67F38'); p.flat(disc(272, 78, 7), '#C67F38')                # cork
    glass = ('#D5F3FF', '#8FC4E6', '#FFFFFF'); p.add(poly(box(204, 100, 308, 230), 6) | disc(256, 326, 166), glass, by=(8, 9))
    inner = p.flat(disc(256, 326, 142), '#EAFAFF'); wave = poly(soft([(70, 312), (130, 284), (200, 296), (262, 322), (330, 318), (440, 280)]) + [(440, 520), (70, 520)])
    liquid = p.flat(wave, '#C13BF0', inside=inner, shade='#7E1FC0', by=(20, 18)); p.flat(edge(liquid, 0, -12), '#EE8DFF')                                    # shade below, bright surface above
    for x, y, r in ((210, 372, 22), (300, 352, 15), (272, 412, 26), (338, 398, 12), (182, 428, 12), (246, 262, 14), (290, 226, 10)): p.flat(disc(x, y, r), '#F2A8FF'); p.flat(disc(x - r * .25, y - r * .25, r * .42), '#FFFFFF')
    p.add(poly(box(188, 92, 324, 134), 14), glass, by=(6, 8)); p.add(tube([(210, 190), (302, 190)], 26), 'gold', by=(4, 6)); p.add(star(256, 204, 40, 5, .52), 'gold', by=(5, 6))
    p.shine(*arc(256, 326, 118, 118, 196, 236), w=17); p.shine(*arc(256, 326, 118, 118, 180, 181), w=17); return p.done()

def chest():                                    # hard: lid, content and front in the right order, so nothing has to be cut out
    p = Sticker(); p.add(poly(arc(256, 176, 210, 134, 180, 360) + [(456, 250), (56, 250)], 12), 'gold')
    p.add(poly(arc(256, 184, 172, 100, 180, 360) + [(428, 260), (84, 260)], 8), ('#6B3518', '#4B2110', '#6B3518'), line=6)                                    # dark inside of the lid
    for x in (170, 256, 342): p.flat(tube([(x, 100), (x, 250)], 6), '#4B2110')
    for x, y, r in ((120, 236, 46), (392, 236, 46), (176, 206, 48), (336, 204, 48), (256, 184, 54), (216, 240, 46), (300, 240, 46), (146, 262, 42), (366, 262, 42), (256, 262, 46)):
        p.add(disc(x, y, r, r * .82), 'gold', by=(6, 8), line=6); p.flat(ring(x, y, r * .7, r * .56, .78), '#E28F0A')
    p.gem((338, 212), 20, 96, 58, ('#C2185B', '#E0307A', '#FF5C9C', '#FF85B6', '#FFC0DA'))
    front = p.add(poly([(66, 262), (446, 262), (440, 462), (72, 462)], 10), 'oak', by=(12, 14))                                                             # covers the lower half of the pile
    for y in (332, 398): p.flat(tube([(40, y), (470, y)], 6), '#7A3F1B', inside=front)
    for x in (92, 420): p.add(poly([(x - 32, 262), (x + 32, 262), (x + 30, 462), (x - 30, 462)], 10), 'gold', by=(8, 8))
    p.add(poly(box(40, 250, 472, 296), 12), 'gold', by=(8, 9))
    for x in (92, 420):
        for y in (274, 428): p.flat(disc(x, y, 9), '#B8690A')
    p.add(poly(soft([(206, 262), (306, 262), (310, 340), (256, 384), (202, 340)], True), 6), 'steel', by=(8, 9)); p.flat(disc(256, 312, 17), INK); p.flat(poly([(248, 316), (264, 316), (270, 350), (242, 350)], 3), INK)       # lock
    p.shine((112, 126), (152, 88), w=12); return p.done()

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'icons'; icons = draw_all([burger, sword, potion, chest], out)
    sheet(icons, os.path.join(out, 'sheet.png')); print('Look at', os.path.abspath(os.path.join(out, 'sheet.png')))
