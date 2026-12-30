"""The dungeon under the castle in its four states: what lies, stands and hangs where. b0 as he found it: snow, broken lids, ice. b1 swept, and the
masons are in. b2 whole again, with fire and gold. b3 awake. The states are earned by raids won (TM_Castle.EarnedBelow).

Nobody's way in is ever narrower for it: the lanes, the traps, the watch's beds and posts, and the candles keep their room (checks/walk.py, solid.py)."""
import math
import castle as C, layout as L
from dress import D

ALL, OLD, NEW, FINE, STAR, KEPT = 'b0123', 'b0', 'b1', 'b23', 'b3', 'b123'
def R(n): return L.REGIONS[n]
def shelves(at, x, y, h, w=168, rows=3, seed=1):
    D(ALL, ('loculi_', w, rows), x, y, 0, h, at=at); [D(s, ('loculi_in_', w, rows, seed, k), x, y, 0, h, at=at) for s, k in ((OLD, 'old'), (NEW, 'clean'), (FINE, 'fine'))]
def coffin(at, x, y, h, seed=1, broken=True):
    D(OLD, ('coffin_', 'broken' if broken else 'whole', seed), x, y, 0, h, at=at); D(NEW, ('coffin_', 'whole', 1), x, y, 0, h, at=at); D(FINE, ('coffin_', 'gilt', 1), x, y, 0, h, at=at)
    a = math.radians(h); D(FINE, ('gravegifts_', seed % 3), x + math.sin(a) * 34, y + math.cos(a) * 34, 83, h, at=at)
def picture(at, k, x, y, z, h, s=1., ice=0):
    D('b01', ('relief_', k, False), x, y, z, h, s, at=at); D(FINE, ('relief_', k, True), x, y, z, h, s, at=at); ice and D(OLD, ('reliefice_', 190, ice), x, y, z + 226 * s, h, s, at=at)
def hanging(at, i, x, y, z, h, s=1., torn=False): torn and D(OLD, 'tatter', x, y, z, h, s, at=at); D(FINE, f'banner{i % 6}', x, y, z, h, s, at=at)
def bowl(at, x, y): D(OLD, ('firebowl_', 'cold'), x, y, at=at); D(NEW, ('firebowl_', 'cold'), x, y, at=at); D(FINE, ('firebowl_', 'lit'), x, y, at=at)
def guard(at, x, y, h, s=1.):
    D(ALL, 'statuebase', x, y, 0, h, s, at=at); D(ALL, 'oldguard', x, y, 60 * s, h, s, at=at)
def sway(at, x, y, z, up): D(FINE, ('lantern_', up), x, y, z, at=at)


def porch():
    a = 'xa'; shelves(a, -480, 250, 90, seed=1); picture(a, 2, 480, 330, 112, 270, .9); [picture(a, k, x, 608, 0, 180, .8, ice=k) for k, x in ((3, -355), (1, 355))]; picture(a, 0, 330, 0, 0, 0)
    [guard(a, x, 560, 180) for x in (-216, 216)]; [hanging(a, i, x, 608, 640, 180, .72, torn=True) for i, x in ((4, -216), (1, 216))]; [hanging(a, i, x, 304, 660, h, .7) for i, x, h in ((2, -480, 90), (3, 480, 270))]
    [bowl(a, x, 556) for x in (-318, 318)]; [D(OLD, ('drift_', 250, 130, 52, (0, 0, 0), i), x, 2, 0, 0, at=a) for i, x in ((3, -330), (4, 330))]; D(OLD, ('stones_', 150, 110, 46, 5), -338, 440, 0, 20, at=a); D(OLD, ('litter_', 230, 540, 1, .8), 0, 300, 0, 0, at=a)
    D(OLD, ('roots_', 210, 300, 2), 480, 130, 620, 270, at=a); D(OLD, ('icicles_', 200, 60, 14, (0, 0, 0), 3), 0, 600, 262, 180, at=a)
    D(NEW, 'scaffold', 330, 330, 0, 90, at=a); D(NEW, 'stoneyard', -350, 430, 0, 90, at=a); D(NEW, ('duckboards_', 110, 560, 1), 0, 304, at=a); D(NEW, 'bucket', 262, 120, 0, 0, at=a)
    D(FINE, ('runner_', 110, 520, 'rug_song'), 0, 304, 0, at=a); [sway(a, x, 304, 700, 330) for x in (-250, 250)]; D(FINE, ('gravecandles_', 13, 3), -330, 3, 0, 0, at=a); D(FINE, 'incense', 262, 120, at=a)
    [D(STAR, 'floorline', x, 304, at=a) for x in (-74, 74)]; D(STAR, 'ghostcandles', 0, 304, 440, at=a); D(STAR, ('nightvault_', 620, 480, 46, 1, 90), 0, 304, 690, at=a); D(STAR, ('wisps_', 9, 700, 420, 1), 0, 300, 0, at=a)


def passage():
    a, b = 'xb', 'xg'; [shelves(a, x, y, h, seed=q) for x, y, h, q in ((-420, 1080, 90, 2), (-420, 1586, 90, 3), (420, 1376, 270, 4))]; picture(a, 1, -420, 1333, 0, 90, ice=2); picture(a, 0, 300, 884, 0, 0, ice=3); picture(a, 3, -290, 884, 0, 0)
    [guard(a, x, 1690, 180) for x in (-300, 300)]; [D(ALL, 'warden', x, 1392, 300, h, 1.15, at=a) for x, h in ((-212, 90), (212, 270))]
    [hanging(a, i, x, y, 900, h, 1., torn=i in (1, 4)) for i, x, y, h in ((0, -420, 1080, 90), (1, -420, 1586, 90), (2, 420, 1080, 270), (4, 420, 1620, 270), (5, -300, 1740, 180), (3, 300, 1740, 180), (3, -300, 884, 0), (5, 300, 884, 0))]
    [picture(a, k, x, 1392, 420, h, 1.2) for k, x, h in ((2, -420, 90), (3, 420, 270))]; bowl(a, 384, 1000); bowl(a, -385, 1714)
    D(OLD, ('stones_', 130, 100, 44, 8), 278, 960, 0, 0, at=a); D(OLD, ('litter_', 240, 800, 2, .6), 0, 1312, at=a); [D(OLD, ('drift_', 200, 90, 40, (0, 0, 0), i), x, y, 0, h, at=a) for i, x, y, h in ((5, 418, 1690, 270), (6, -300, 886, 0))]
    [D(OLD, ('roots_', 260, 360, s), x, y, 880, h, at=a) for s, x, y, h in ((3, -160, 1740, 180), (4, 420, 1376, 270))]; D(STAR, ('rootflowers_', 260, 300, 3), 0, 1740, 900, 180, at=a); [D(OLD, ('icicles_', 140, 50, 12, (0, 0, 0), s), x, 1392, 300, h, at=a) for s, x, h in ((7, -266, 270), (8, 266, 90))]
    D(NEW, 'scaffold', -316, 1130, 0, 90, at=a); D(NEW, 'sawhorse', 290, 1180, 0, 90, at=a); D(NEW, ('duckboards_', 120, 820, 2), 0, 1312, at=a); D(NEW, 'ladder', -418, 1465, 0, 90, at=a)
    D(FINE, ('runner_', 110, 820, 'rug_song'), 0, 1312, at=a); [D(FINE, ('chandelier_', 330.), 0, y, 600, y % 50, at=a) for y in (1098, 1526)]
    [D(STAR, 'floorline', x, y, at=a) for x in (-74, 74) for y in (1110, 1515)]; D(STAR, 'ghostcandles', 0, 1312, 400, at=a); D(STAR, ('nightvault_', 640, 760, 64, 2, 150), 0, 1312, 940, at=a); D(STAR, ('wisps_', 12, 700, 700, 2), 0, 1312, at=a)
    # past the second trap
    coffin(b, 190, 2012, 90, 4); coffin(b, -190, 2012, 270, 5); [picture(b, k, x, 2084, 150, h, ice=k) for k, x, h in ((3, -420, 90), (1, 420, 270))]; [bowl(b, x, 2158) for x in (-366, 366)]; [hanging(b, i, x, 2208, 860, 180, 1.) for i, x in ((2, -270), (0, 270))]; [hanging(b, i, x, 1960, 860, 0, 1., torn=True) for i, x in ((4, -270), (1, 270))]
    D(OLD, ('icestal_', 130, 6, 2), 268, 2150, at=b); D(OLD, ('litter_', 220, 230, 3, .9), 0, 2084, at=b); D(NEW, 'bucket', 262, 2140, at=b); D(NEW, ('duckboards_', 110, 220, 3), 0, 2084, at=b); D(FINE, ('gravecandles_', 9, 5, 90), 262, 2206, 0, 180, at=b); D(FINE, ('gravecandles_', 9, 6, 90), -250, 2206, 0, 180, at=b); D(FINE, ('runner_', 110, 220, 'rug_song'), 0, 2084, at=b); D(STAR, ('nightvault_', 620, 200, 30, 3, 90), 0, 2084, 900, at=b)


def offering():
    a = 'xc'; shelves(a, 1044, 1580, 270, 168, 2, 6); picture(a, 0, 1044, 1140, 20, 270, .9); picture(a, 2, 600, 1024, 20, 0, .9); picture(a, 1, 910, 1024, 20, 0, .9, ice=4); picture(a, 3, 640, 1728, 20, 180, .9, ice=5); picture(a, 0, 920, 1728, 90, 180, .8); [picture(a, k, 468, y, 60, 90, .6) for k, y in ((2, 1302), (1, 1454))]
    D(OLD, ('litter_', 400, 520, 4, .5), 740, 1390, at=a); D(OLD, ('icicles_', 300, 46, 18, (0, 0, 0), 9), 760, 1420, 286, 0, at=a); D(OLD, ('stones_', 90, 80, 34, 9), 560, 1470, 0, 0, at=a); D(NEW, 'sawhorse', 580, 1500, 0, 70, .8, at=a); D(NEW, 'bucket', 640, 1090, at=a)
    [sway(a, x, y, 286, 56) for x, y in ((620, 1200), (620, 1560), (940, 1330))]; D(FINE, ('heap_', 44, 24, 7, 90), 850, 1690, at=a); D(FINE, ('gravecandles_', 12, 7), 890, 1026, 0, 0, at=a); D(FINE, 'incense', 566, 1470, at=a)
    D(STAR, ('floorsigns_', 118, 1), 788, 1376, at=a); D(STAR, ('nightvault_', 480, 600, 34, 4, 26), 756, 1376, 284, at=a); D(STAR, ('wisps_', 8, 420, 560, 3), 750, 1370, at=a)


def gallery():
    a = 'xd'; picture(a, 0, 448, 2676, 0, 270, ice=6); picture(a, 3, -448, 2630, 210, 90, .72); [picture(a, k, x, 2272, 60, 0, .9) for k, x in ((1, -318), (2, 300))]; [picture(a, k, x, 3168, 60, 180, .9) for k, x in ((2, -318), (0, 318))]; picture(a, 2, 0, 2400, 480, 0, 1.7); picture(a, 1, 0, 3040, 480, 180, 1.7)
    [hanging(a, i, s * 448, y, 930, 90 if s < 0 else 270, 1., torn=i in (1, 5)) for i, s, y in ((0, -1, 2500), (1, -1, 2720), (2, -1, 2940), (3, 1, 2500), (4, 1, 2720), (5, 1, 2940))]; [hanging(a, i, x, 2400, 900, 0, .9) for i, x in ((4, -330), (2, 330))]; [hanging(a, i, x, 3040, 900, 180, .9) for i, x in ((3, -330), (0, 330))]
    D(OLD, ('stones_', 120, 100, 40, 10), 330, 2716, at=a); D(OLD, ('litter_', 260, 700, 5, .5), 0, 2760, at=a); D(OLD, ('roots_', 300, 420, 5, 12), 448, 2720, 900, 270, at=a); D(OLD, ('icestal_', 140, 6, 3), -330, 2866, at=a); D(OLD, ('icicles_', 260, 60, 16, (0, 0, 0), 11), -320, 2404, 384, 0, at=a); D(OLD, ('icicles_', 260, 60, 16, (0, 0, 0), 12), 320, 3036, 384, 180, at=a)
    D(NEW, 'scaffold', 338, 2690, 0, 90, at=a); D(NEW, ('duckboards_', 120, 500, 4), 0, 2772, at=a); D(NEW, 'timberstack', -330, 2850, 0, 0, .8, at=a)
    D(FINE, ('runner_', 110, 500, 'rug_song'), 0, 2772, at=a); D(FINE, ('rug_', 'rug_fire', 190, 250), -334, 2612, 0, 0, at=a); [D(FINE, ('gilding_', 24, 460), x, y, at=a) for x in (-208, 208) for y in (2592, 2848)]; D(FINE, ('chandelier_', 360.), 0, 2720, 580, 12, at=a); [sway(a, x, y, 940, 470) for x, y in ((-330, 2612), (330, 2720), (-330, 2880))]; D(FINE, ('gravecandles_', 12, 8), -330, 2866, 0, 0, at=a); D(FINE, 'incense', 330, 2716, at=a)
    D(STAR, ('floorsigns_', 150, 2), 0, 2720, at=a); D(STAR, 'ghostcandles', 0, 2720, 380, at=a); D(STAR, ('nightvault_', 700, 560, 60, 5, 140), 0, 2720, 940, at=a); D(STAR, ('rootflowers_', 300, 360, 5), 448, 2830, 900, 270, at=a); D(STAR, ('wisps_', 10, 760, 560, 4), 0, 2720, at=a)


def last_chamber():
    c = lambda x, y: f'xf{"w" if x < -400 else "e" if x > 400 else "m"}{0 if y < 3900 else 1 if y < 4600 else 2}'; X0, X1, Y0, Y1 = R('F')[:4]
    for s in (-1, 1):  # both long walls: shelves, coffins, stone women, turn about
        x, h = (X0, 90) if s < 0 else (X1, 270); [shelves(c(x, y), x, y, h, 150, 4, 11 + i + (s > 0) * 6) for i, y in enumerate((3450, 3800, 4080, 4420, 4668, 5010))]
        for i, y in enumerate((3625, 4255, 4835)): coffin(c(x, y), x, y, h, 20 + i + (s > 0) * 3, broken=(i + (s > 0)) % 3 != 2); picture(c(x, y), (i + (s > 0) * 2) % 4, x, y, 430, h, 1., ice=(20 + i) * (i != 1))
        guard(c(x, 4545), x - s * 46, 4545, h, 1.05); s > 0 and guard(c(x, 3940), x - s * 46, 3940, h, 1.05); guard(c(s * 460, 3860), s * 460, 3860, h + 180, 1.2)
        [hanging(c(x, y), i + (s > 0) * 2, x, y, 1180, h, 1.2, torn=i in (1, 4)) for i, y in enumerate((3450, 3800, 4080, 4420, 4668, 5010))]
        # by the door, and round the back
        picture(c(s * 310, Y0), 3 if s < 0 else 1, s * 310, Y0, 0, 0, ice=26); picture(c(s * 650, Y0), 0 if s < 0 else 2, s * 650, Y0, 0, 0); hanging(c(s * 310, Y0), 4 if s < 0 else 5, s * 310, Y0, 1150, 0, 1.5); hanging(c(s * 650, Y0), 1 if s < 0 else 0, s * 650, Y0, 1150, 0, 1.5, torn=True)
        coffin(c(s * 660, 3440), s * 660, 3420, 0, 30 + s, broken=s < 0); guard(c(s * 500, 5280), s * 490, 5284, 180, 1.45); bowl(c(s * 430, 4880), s * 420, 4850); bowl(c(s * 640, 3300), s * 424, 3310); picture(c(s * 720, Y1), 1 if s < 0 else 3, s * 720, Y1, 0, 180, ice=27); hanging(c(s * 720, Y1), 2 if s < 0 else 3, s * 720, Y1, 1150, 180, 1.5)
        D(FINE, ('gilding_', 60, 800), s * 790, 3990, at=c(s * 790, 3990)); D(FINE, ('gilding_', 60, 800), s * 790, 4638, at=c(s * 790, 4638)); [D(FINE, ('gilding_', 38, 608), s * 288, y, at='xfm0') for y in (3648, 3968)]
        D(FINE, ('swag_', 530, 90, 'damask_r4' if s < 0 else 'damask_r1', 70), s * 790, 4314, 730, 90, at=c(s * 790, 4314)); D(FINE, ('chandelier_', 560.), s * 560, 4860, 760, 9, 1.2, at=c(s * 560, 4860)); D(FINE, ('chandelier_', 560.), s * 560, 3560, 760, 31, 1.2, at=c(s * 560, 3560))
        [hanging(c(s * 646, 4192), i, s * 716, y, 320, 90 if s > 0 else 270, .55) for i, y in ((2 if s < 0 else 5, 4192),)]; D(ALL, 'urns', s * 646, 4192, 330, 40 * s, 1.5, at=c(s * 646, 4192))
        D(OLD, ('roots_', 340, 520, 40 + s, 14), s * 640, Y1, 1000, 180, at=c(s * 640, Y1)); D(STAR, ('rootflowers_', 340, 400, 40 + s), s * 720, Y1, 760, 180, at=c(s * 640, Y1)); D(STAR, ('wisps_', 16, 560, 1700, 6 + s), s * 720, 4300, at=c(s * 720, 4300))
    m = 'xfm2'; D(ALL, 'glyphwall', 0, Y1, 0, 180, at=m); D(STAR, 'glyphlight', 0, Y1, 0, 180, at=m); D(OLD, ('reliefice_', 420, 31), -60, Y1 - 36, 320, 180, 1.3, at=m); D(OLD, ('drift_', 460, 110, 60, (0, 0, 0), 32), 60, Y1 - 30, 0, 180, at=m)
    [D(st, ('longship_', k), 0, 4880, 0, 180, at='xship') for st, k in ((OLD, 'ruin'), (NEW, 'mend'), ('b2', 'fine'), (STAR, 'loft'))]; D(STAR, 'shiplights', 0, 4880, 0, 180, at='xship'); D(STAR, 'shiplamps', 0, 4880, 0, 180, at='xship'); [D(FINE, ('gravecandles_', 14, 9 + s, 130), s * 150, Y1 - 96, 0, 180, at=m) for s in (-1, 1)]
    # the way up to the lord's door
    a = 'xfm0'; D(OLD, ('litter_', 420, 1000, 6, .45), 0, 3790, at=a); D(OLD, ('stones_', 150, 120, 46, 12), 470, 3700, at='xfe0'); D(NEW, ('duckboards_', 120, 980, 5), 0, 3790, at=a); D(FINE, ('runner_', 150, 980, 'rug_song'), 0, 3790, at=a); D(FINE, ('chandelier_', 420.), 0, 3808, 860, 20, 1.5, at=a)
    D(STAR, ('floorsigns_', 215, 3), 0, 3808, at=a); [D(STAR, 'ghostcandles', x, y, z, at=a) for x, y, z in ((0, 3808, 480), (-520, 3800, 560), (520, 4100, 600), (0, 4720, 520))]; D(STAR, ('nightvault_', 1500, 1700, 150, 6, 420), 0, 4300, 1420, at=a)
    # the ruin, and the masons
    D(OLD, ('drums_', 38, 5, 4), 590, 4450, 0, 8, at='xfe1'); D(OLD, ('stones_', 230, 160, 74, 13), -560, 4720, at='xfw2'); D(OLD, 'shaft', -560, 4720, 12, at='xfw2'); D(OLD, ('stones_', 150, 130, 50, 14), 600, 5080, at='xfe2'); [D(OLD, ('icestal_', h, 7, s), x, y, at=c(x, y)) for s, h, x, y in ((5, 210, -330, 5150), (6, 170, 300, 5150), (7, 240, -920, 5230), (8, 190, 930, 5240), (9, 150, 470, 4060))]; [D(OLD, ('drift_', 360, 170, 70, (0, 0, 0), s), x, y, 0, h, at=c(x, y)) for s, x, y, h in ((33, -900, Y1 - 2, 180), (34, 880, Y1 - 2, 180), (35, 860, Y0 + 2, 0))]
    D(NEW, 'scaffold', 236, 5150, 0, 0, at=m); D(NEW, 'scaffold', -620, 4650, 0, 90, at='xfw2'); D(NEW, 'timberstack', 560, 4720, 0, 90, at='xfe2'); D(NEW, 'stoneyard', -560, 5080, 0, 0, at='xfw2'); D(NEW, 'sawhorse', 560, 5100, 0, 30, at='xfe2'); D(NEW, 'bucket', -200, 5140, at=m); D(NEW, 'stoneyard', 470, 3700, 0, 90, at='xfe0'); D(NEW, 'sawhorse', 440, 4120, 0, 90, at='xfe1'); D(NEW, 'stoneyard', -430, 4090, 0, 90, at='xfw1'); D(KEPT, 'gardenbench', -632, 3990, 0, 270, at='xfw1'); D(OLD, ('stones_', 130, 110, 44, 15), -700, 4010, at='xfw1')
    # four corners, each something of its own
    D(KEPT, 'armsrack', -760, 5300, 0, 180, at='xfw2'); D(KEPT, 'armour', -900, 5290, 0, 160, at='xfw2'); D(KEPT, 'crossed', X0, 5200, 150, 90, 1.2, at='xfw2'); D(KEPT, 'crossed_axes', -900, Y1, 190, 180, 1.2, at='xfw2'); D(KEPT, 'gardenbench', X0 + 60, 5190, 0, 90, at='xfw2'); D(FINE, ('rug_', 'rug_arms', 190, 260), -880, 5160, 0, 0, at='xfw2')
    D(KEPT, 'warden', 900, 5300, 0, 200, 1.1, at='xfe2'); D(KEPT, 'gardenbench', X1 - 60, 5180, 0, 270, at='xfe2'); D(FINE, ('gravecandles_', 18, 12, 150, 46), 900, Y1 - 4, 0, 180, at='xfe2'); D(FINE, ('rug_', 'rug_song', 190, 260), 880, 5160, 0, 0, at='xfe2'); D(FINE, 'incense', 790, 5290, at='xfe2')
    shelves('xfe0', 860, Y0, 0, 168, 4, 24); D(KEPT, 'gardenbench', 930, 3420, 0, 270, at='xfe0'); D(FINE, 'incense', 470, 3700, at='xfe0'); D(FINE, 'incense', -470, 3700, at='xfw0'); D(FINE, ('gravecandles_', 16, 13, 140), 480, 4096, 0, 0, at='xfe1'); D(FINE, ('gravecandles_', 16, 14, 140), -480, 4096, 0, 0, at='xfw1')


def furnish(): porch(); passage(); offering(); gallery(); last_chamber()
