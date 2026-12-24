"""The consoles. Overall sizes are the manufacturer's published dimensions in millimetres."""
import math

import art
from lib import RACK_SCALE, Console, mul

# ---- grandMA (series 1) --------------------------------------------------------------------
G1 = (92, 97, 101)
G1_KEY = dict(w=11.5, h=10, color=(128, 132, 135), legend=(245, 245, 245), H=4.5)
G1_PRINT = (205, 210, 212)
YELLOW = dict(w=20, h=16, color=(248, 178, 22), legend=None, H=6)
RED = dict(w=13, h=11, color=(225, 45, 45), legend=(255, 220, 220), H=5)
F1 = dict(cap=(13, 20), color=(150, 153, 155), mark=(250, 250, 250), scale=(190, 195, 197))
K1 = dict(H=18, color=(150, 153, 156), dimple=(.42, .36))


APART = .6  # mm between surfaces that would share a plane: any closer and they flicker with Embeddium


def badge(p, a, b, s=1.0, sub="grandMA"):
    for i, ch in enumerate("MA"):
        p.rect(a - 19 * s + i * 20 * s, b - 8 * s, 18 * s, 17 * s, (212, 216, 218))
        p.text(a - 10 * s + i * 20 * s, b + .5 * s, ch, 13 * s, (60, 64, 67))
    p.text(a, b - 22 * s, sub, 13 * s, (244, 146, 40))


def ma1_body(c, outline, hf, hr, pad):
    """Sloped one-piece chassis with a leather-look wrist pad along the front."""
    W, D = c.W, c.D
    plane = ((0, hf), (D, hr))
    p = c.panel(0, W, (0, hf), (D, hr), G1, quad=False)
    c.slab(outline, plane, 12, mul(G1, .92), panel=p, steps=7, bottom_inset=0.03)
    c.feet(50, W - 50, 60, D - 50, 13)
    p.pad(pad, 9, (74, 78, 82), (86, 90, 94), 5)
    r = c.rear_panel(8, W - 8, D + 1, 22, hr - 12, (66, 69, 72))
    art.rear(r, "ma1")
    return p


def ma1_light(cid, name, W, D, hf, hr, seed, lamp=True):
    c = Console(cid, name, W, D, density=1.25 if W > 700 else 1.15, seed=seed)
    sx, sy = W / 730, D / 510
    X, Y = (lambda a: a * sx), (lambda b: b * sy)
    out = [(0, Y(88)), (X(70), 0), (W, 0), (W, D), (0, D)]
    p = ma1_body(c, out, hf, hr, [(X(14), Y(82)), (X(72), Y(14)), (W - 14, Y(14)), (W - 14, Y(62)), (X(72), Y(62)), (X(30), Y(88))])
    ks = min(sx, sy)
    k = dict(G1_KEY, w=11.5 * (.94 if sx < 1 else 1))
    def keys(a, b, n, m, pa, pb, **kw):
        p.keys(X(a), Y(b), n, m, pa * sx, pb * sy, **dict(k, **kw))
    p.key(X(46), Y(476), 16, 22, (20, 20, 21), (230, 230, 230), 6)
    keys(46, 448, 1, 1, 1, 1)
    p.fader(X(46), Y(330), Y(88), .8, **F1)
    keys(24, 196, 3, 4, 18, 17)
    keys(24, 108, 3, 2, 18, 17)
    p.screen(X(118), Y(304), 211 * ks, 158 * ks, art.ma1_fixtures if lamp else art.ma1_sheet, 5, 1.05)
    for i in range(4):
        p.knob(X(142 + i * 59), Y(272), 17, **K1)
    p.knob(X(384), Y(322), 17, **K1)
    keys(358, 362, 1, 6, 1, 19)
    keys(392, 382, 1, 3, 1, 40)
    for i in range(4):
        keys(130 + i * 59, 240, 2, 1, 18, 1)
    keys(366, 268, 2, 1, 22, 1)
    pos = [.9, .35, .8, .3, .82, .2, .25, .22, .28, .2]
    for i in range(10):
        a = 106 + i * 23 + (12 if i > 4 else 0)
        p.fader(X(a), Y(156), Y(60), pos[i], **F1)
        keys(a, 128, 1, 1, 1, 1)
        keys(a, 111, 1, 1, 1, 1)
    for i in range(3):
        p.key(X(367), Y(206 - i * 33), **YELLOW)
    keys(398, 112, 5, 4, 19, 21)
    p.fader(X(503), Y(112), Y(60), .25, **F1)
    keys(503, 200, 1, 1, 1, 1)
    p.fader(X(446), Y(356), Y(72), .3, **F1)
    keys(446, 452, 1, 1, 1, 1)
    keys(426, 330, 3, 1, 20, 1)
    p.key(X(446), Y(284), **RED)
    keys(472, 284, 3, 1, 22, 1)
    keys(556, 236, 3, 4, 20, 19)
    keys(548, 378, 3, 1, 20, 1)
    keys(630, 360, 4, 2, 18, 18)
    keys(684, 336, 1, 1, 1, 1)
    for dx, dy in ((0, 0), (-18, 0), (18, 0), (0, 17), (0, -17)):
        keys(674 + dx, 276 + dy, 1, 1, 1, 1)
    keys(626, 236, 1, 2, 1, 20)
    keys(656, 222, 3, 1, 18, 1)
    keys(548, 136, 4, 4, 18, 17)
    p.key(X(575), Y(116), 40 * sx, 10, G1_KEY["color"], G1_KEY["legend"], 4.5)
    p.wheel(X(634), Y(160), 15, 56, (62, 65, 68), 13)
    p.ball(X(684), Y(150), 22)
    badge(p, X(630), Y(474), 1.0)
    p.line([(X(92), Y(488)), (X(418), Y(488)), (X(418), Y(330)), (X(520), Y(250)), (X(520), Y(96)), (X(716), Y(96)),
            (X(716), Y(410)), (X(560), Y(410))], G1_PRINT, 1.3)
    p.line([(X(84), Y(488)), (X(84), Y(300)), (X(14), Y(300)), (X(14), Y(104)), (X(30), Y(94)), (X(510), Y(94))], G1_PRINT, 1.3)
    if lamp:
        base = p.at(W - 34, D * .95, 0)
        c.gooseneck(base, 190, 150)
    return c


def grandma1_full():
    W, D = 1200, 670
    c = Console("grandma1_full_size", "grandMA full-size", W, D, 1.6, seed=11)
    hf, hm, hr, wm = 64, 88, 166, 388
    front = [(0, 196), (40, 130), (770, 130), (886, 0), (1126, 0), (1200, 86), (1200, wm), (0, wm)]
    p = c.panel(0, W, (0, hf), (wm, hm), G1, quad=False)
    c.slab(front, ((0, hf), (wm, hm)), 12, mul(G1, .92), panel=p, steps=5, bottom_inset=.02)
    back = [(18, wm), (1200, wm), (1012, D), (44, D)]
    s = c.panel(0, W, (wm, hm), (D, hr), mul(G1, .97), quad=False)
    c.slab(back, ((wm, hm), (D, hr)), 12, mul(G1, .92), panel=s, steps=5)
    c.feet(70, 1060, 190, D - 60, 13)
    r = c.rear_panel(60, 1000, D + 1, 24, 150, (66, 69, 72))
    art.rear(r, "ma1")
    c.box(120, 420, 22, 50, 126, 140, (40, 42, 44))
    c.box(436, 740, 22, 50, 126, 140, (40, 42, 44))
    # wrist pads
    for q in ([(22, 194), (50, 142), (760, 142), (776, 190)], [(776, 190), (760, 142), (890, 12), (1120, 12), (1120, 70), (900, 70)],
              [(1120, 12), (1186, 90), (1150, 90), (1120, 70)]):
        p.pad(q, 8, (74, 78, 82), (86, 90, 94), 3)
    k = G1_KEY
    for g, x0 in enumerate((58, 414)):
        for i in range(10):
            a = x0 + i * 23.5 + (8 if i > 4 else 0)
            p.fader(a, 268, 62, [.7, .6, .75, .2, .3, .5, .8, .35, .6, .45][(i + g * 3) % 10], **F1)
            for b in (244, 227, 210):
                p.key(a, b, **k)
            p.key(a, 362, **k)
            if i % 2 == 0:
                p.key(a, 346, **k)
        p.line([(x0 - 18, 378), (x0 - 18, 198), (x0 + 240, 198), (x0 + 240, 378)], G1_PRINT, 1.3)
    p.keys(310, 340, 3, 2, 19, 17, **k)
    for i in range(3):
        p.key(330, 306 - i * 30, **YELLOW)
    p.keys(672, 212, 4, 5, 18, 18, **k)
    p.keys(672, 318, 4, 3, 18, 17, **k)
    for g in range(2):
        p.keys(766 + g * 98, 214, 5, 5, 18, 18, **k)
    p.fader(958, 212, 72, .5, **F1)
    for i in range(4):
        p.knob(784 + i * 62, 350, 19, **K1)
        p.keys(776 + i * 62, 318, 2, 1, 17, 1, **k)
    p.keys(992, 330, 5, 2, 18, 18, **k)
    p.keys(986, 226, 3, 4, 18, 18, **k)
    p.keys(1048, 190, 4, 4, 17, 17, **k)
    p.keys(1048, 276, 4, 2, 17, 17, **k)
    p.key(1136, 290, **RED)
    p.wheel(1134, 236, 17, 62, (62, 65, 68), 14)
    p.fader(1174, 190, 70, .55, **F1)
    for dx, dy in ((0, 0), (-18, 0), (18, 0), (0, 17), (0, -17)):
        p.key(1160 + dx, 330 + dy, **k)
    p.keys(920, 112, 4, 3, 18, 18, **k)
    p.keys(920, 180, 3, 1, 20, 1, **k)
    p.ball(1106, 118, 32)
    p.keys(1044, 160, 3, 1, 18, 1, **k)
    p.line([(752, 378), (752, 200), (900, 84), (1120, 84), (1186, 130), (1186, 378)], G1_PRINT, 1.3)
    # screens
    sw, sh = 220, 165
    for i, f in enumerate((art.ma1_sheet, art.ma1_fixtures, art.ma1_command)):
        a = (72, 428, 786)[i]
        s.screen(a, 62, sw, sh, f, 6, 1.1)
        s.keys(a + sw + 22, 118, 1, 6, 1, 20, **k)
        s.knob(a + sw + 24, 78, 18, **K1)
        s.line([(a - 14, 246), (a + sw + 44, 246), (a + sw + 44, 48), (a - 14, 48)], G1_PRINT, 1.3, True)
        s.keys(a + 14, 30, 8, 1, 27, 1, **k)
    s.fader(1076, 70, 66, .4, **F1)
    badge(s, 1126, 50, .7)
    s.ball(1046, 168, 9, (245, 120, 20), glow=False)
    c.gooseneck(s.at(150, 268, 0), 120, 135)
    c.gooseneck(s.at(985, 268, 0), 120, 135)
    return c


def grandma1_micro():
    W, D = 480, 435
    c = Console("grandma1_micro", "grandMA micro", W, D, 1.1, seed=14)
    P = lambda x, y: ((x - 484) * 2.043, (363 - y) * 2.06)
    p = ma1_body(c, [(0, 62), (76, 0), (W, 0), (W, D), (0, D)], 54, 150,
                 [(16, 62), (78, 8), (W - 8, 8), (W - 8, 50), (70, 50)])
    k = G1_KEY
    def keys(x, y, n, m, dx, dy, **kw):
        a, b = P(x, y)
        p.keys(a, b, n, m, dx, dy, **dict(k, **kw))
    a, b = P(509, 171)
    p.key(a, b, 14, 20, (20, 20, 21), (230, 230, 230), 6)
    keys(509, 188, 1, 1, 1, 1)
    a, b = P(509, 232)
    p.fader(a, b, 60, .72, **F1)
    for y in (297, 279, 256):
        keys(502, y, 3, 1, 15.5, 1, w=11)
    for y in (330, 318, 288, 266):
        keys(502, y, 3, 1, 15.5, 1, w=11)
    a, b = P(526, 245)
    p.screen(a, b, 211, 158, art.ma1_keypad, 5, 1.0)
    for x in (538, 565, 592, 618):
        p.knob(*P(x, 257), 16, **K1)
    p.knob(*P(644, 236), 16, **K1)
    pos = [.7, .55, .6, .2, .85, .75, .3, .5, .25, .55]
    for i in range(10):
        x = 530 + i * 9.6 + (3 if i > 4 else 0)
        a, b = P(x, 314)
        p.fader(a, b, 78, pos[i], **dict(F1, cap=(12, 19)))
        keys(x, 325, 1, 1, 1, 1, w=11)
    for i, x in enumerate((640, 655)):
        keys(x, 226 if i == 0 else 226, 1, 6 if i else 4, 1, 21)
    for j in range(4):
        keys(650, 325 - j * 14.5, 4, 1, 18, 1)
    a, b = P(698, 325)
    p.fader(a, b, 78, .12, **F1)
    keys(698, 278, 1, 1, 1, 1)
    a, b = P(670, 221)
    p.fader(a, b, 80, .1, **F1)
    a, b = P(662, 257)
    p.key(a, b, **RED)
    keys(671, 257, 2, 1, 20, 1)
    keys(662, 241, 3, 1, 19, 1)
    keys(642, 257, 1, 1, 1, 1)
    keys(698, 257, 1, 3, 1, 30)
    a, b = P(698, 183)
    badge(p, a, b, .95)
    p.line([P(517, 160), P(660, 160), P(660, 250), P(692, 270), P(692, 334), P(495, 334), P(495, 248), P(517, 248)], G1_PRINT, 1.2, True)
    return c


def grandma1_pico():
    W, D = 480, 435
    c = Console("grandma1_pico", "grandMA pico", W, D, 1.1, seed=15)
    p = ma1_body(c, [(0, 72), (62, 0), (W, 0), (W, D), (0, D)], 54, 150,
                 [(16, 70), (66, 8), (W - 8, 8), (W - 8, 54), (70, 54)])
    k = G1_KEY
    p.key(38, 408, 16, 20, (20, 20, 21), (230, 230, 230), 6)
    p.key(38, 384, **k)
    p.fader(38, 296, 66, .85, **F1)
    for i in range(4):
        p.keys(26, 112 + i * 27, 3, 1, 16, 1, **dict(k, w=11.5))
    p.screen(74, 254, 211, 158, art.ma1_faders, 5, 1.0)
    for i in range(4):
        p.knob(88 + i * 56, 226, 18, **K1)
    p.knob(322, 290, 18, **K1)
    for i, q in enumerate((.85, .9, .3, .25, .28)):
        p.fader(96 + i * 22, 126, 68, q, **F1)
        p.key(96 + i * 22, 98, **dict(k, led=(255, 60, 40) if i in (0, 2) else (250, 180, 40)))
    for i in range(3):
        p.key(228, 190 - i * 36, **YELLOW)
    p.keys(308, 326, 1, 6, 1, 17, **k)
    p.keys(340, 336, 1, 3, 1, 34, **k)
    p.keys(304, 246, 2, 1, 22, 1, **k)
    p.keys(276, 92, 3, 4, 20, 24, **k)
    p.key(356, 190, **RED)
    p.keys(378, 190, 4, 1, 19, 1, **k)
    p.keys(350, 104, 4, 4, 19, 18, **k)
    p.key(380, 84, 40, 10, k["color"], k["legend"], 4.5)
    p.keys(436, 92, 1, 4, 1, 24, **k)
    p.keys(356, 232, 4, 2, 20, 20, **k)
    for dx, dy in ((0, 0), (-19, 0), (19, 0), (0, 18), (0, -18)):
        p.key(420 + dx, 316 + dy, **k)
    p.keys(398, 356, 3, 1, 20, 1, **k)
    badge(p, 416, 404, .95)
    p.line([(66, 424), (366, 424), (366, 262), (262, 206), (262, 72), (466, 72), (466, 290)], G1_PRINT, 1.2)
    p.line([(60, 424), (60, 250), (12, 250), (12, 84), (214, 84), (214, 210)], G1_PRINT, 1.2)
    c.gooseneck(p.at(W - 26, 418, 0), 170, 130)
    return c


def rack_unit(cid, name, depth, units, density, seed, tex=(512, 512)):
    """19-inch gear at the scale of RackWorks' racks; rack() draws its chassis."""
    c = Console(cid, name, 482, depth, density, tex=tex, seed=seed, scale=RACK_SCALE)
    c.rack = (units, 4)
    return c


def rack(c, height, color=(40, 41, 43), handles=False, body_w=440, body=None):
    W, D = c.W, c.D
    dw = (W - body_w) / 2
    c.box(dw, W - dw, 3, height - 1, 4, D, body or mul(color, .95), shape=True)
    c.box(0, W, 1, height, 0, 4, color, shape=True)
    p = c.panel(0, W, (-.6, 1), (-.6, height), color)
    for a in (10, W - 10):
        for b in (16, height - 16):
            p.rect(a - 5, b - 3, 10, 6, (4, 4, 5), 3)
    if handles:
        for a in (24, W - 24):
            for b in (14, height - 14):
                c.box(a - 5, a + 5, b - 5, b + 5, -30, 0, (26, 26, 27))
            c.box(a - 6, a + 6, 8, height - 8, -40, -28, (30, 30, 31), shape=True)
    r = c.rear_panel(dw + 2, W - dw - 2, D + .8, 5, height - 4, mul(body or color, .85))
    return p, r


def grandma1_replay():
    c = rack_unit("grandma1_replay_unit", "grandMA replay unit", 430, 3, 1.0, 16)
    g = (84, 86, 90)
    p, r = rack(c, 132, g, handles=True)
    art.rear(r, "ma1")
    k = dict(G1_KEY, color=(150, 153, 156))
    p.rect(36, 10, 410, 112, (70, 72, 76), 3, outline=G1_PRINT, lw=1)
    p.text(85, 105, "grandMA", 8.5, (244, 146, 40))
    p.key(46, 104, **k)
    p.key(124, 104, **k)
    p.rect(44, 60, 84, 30, (26, 26, 28), 1)
    p.rect(48, 78, 76, 3, (8, 8, 9))
    p.rect(110, 65, 12, 4, (90, 92, 95))
    p.key(58, 34, 24, 18, (16, 16, 17), (240, 240, 240), 6)
    for i in range(8):
        p.rect(80 + i * 6, 30, 4, 6, (200, 204, 206))
    for i, q in enumerate((.9, .95, .6, .35, .2)):
        a = 150 + i * 42
        p.fader(a, 26, 72, q, **F1)
        p.key(a + 19, 102, **k)
        p.key(a + 19, 66, 12, 16, k["color"], k["legend"])
        p.key(a + 19, 42, 12, 16, k["color"], k["legend"])
    p.keys(372, 104, 6, 1, 11.5, 1, **dict(k, w=9.5, led=(250, 180, 40)))
    p.screen(384, 34, 44, 32, lambda d, w, h, r_: (d.rectangle((0, 0, w, h), fill=(60, 6, 8)),
                                                  d.text((w / 2, h / 2), "PROG", font=art.font(h * .5), fill=(255, 60, 50), anchor="mm")), 3, .7)
    p.keys(368, 40, 1, 2, 1, 22, **k)
    p.keys(441, 40, 1, 2, 1, 22, **dict(k, w=8))
    p.circle(364, 88, 4, (20, 20, 22), outline=(200, 200, 204), lw=1.2)
    return c


# ---- grandMA2 ------------------------------------------------------------------------------
G2 = (52, 53, 57)
G2_KEY = dict(w=17, h=15, color=(62, 63, 67), legend=(226, 200, 150), H=6)
F2 = dict(cap=(15, 25), color=(62, 63, 67), mark=(245, 150, 40))
K2 = dict(H=15, color=(60, 61, 65), dimple=(-.2, .46))
OR = (255, 130, 20)


def ma2_execs(p, X, Y, knob=True):
    """15 motor faders with their button rows, in photo coordinates."""
    rng = p.c.rng
    for g, gx in enumerate((140, 199.5, 258.5)):
        for i in range(5):
            x = gx + i * 10.6
            for y in (187.5, 198):
                p.key(X(x), Y(y), **G2_KEY)
            p.fader(X(x), Y(268), 72, .82 if g == 0 or (g == 1 and i == 0) else .06 + .1 * (rng.random() < .3), **F2)
            for y in (286, 302):
                led = None
                if rng.random() < .55:
                    led = (255, 50, 30) if y == 286 else (60, 220, 60)
                p.key(X(x), Y(y), led=led, **G2_KEY)
    if knob:
        p.knob(X(321), Y(188), 19.8, **K2)


def ma2_command(p, X, Y, wheel=True):
    k = G2_KEY
    for y in (222, 233, 247, 258, 274, 285):
        p.key(X(321), Y(y), **k)
    p.fader(X(340), Y(260), 110, .04, **F2)
    p.fader(X(351), Y(260), 110, .96, **F2)
    for y in (281, 292, 303):
        p.key(X(345), Y(y), 34, 16, k["color"], k["legend"], 6)
    for x in (378, 407, 436, 465):
        p.knob(X(x), Y(188), 19.8, **K2)
    p.screen(X(367), Y(270), 194, 114, art.ma2_color, 4, 1.1)
    for g in (370, 429):
        for i in range(5):
            for y in (286, 302):
                p.key(X(g + i * 11), Y(y), led=(255, 140, 30) if (i + y) % 3 == 0 else None, **k)
    for y in (187.5, 223, 235, 258, 270, 286, 302):
        p.key(X(493), Y(y), **k)
    p.knob(X(517), Y(188), 19.8, **K2)
    for x in (541, 556, 571, 586, 601, 630):
        p.key(X(x), Y(187.5), **k)
    for gx, n in ((515, 3), (552, 3)):
        for i in range(n):
            for y in (210, 221, 239):
                p.key(X(gx + i * 11), Y(y), led=(255, 50, 30) if (i, y) == (0, 239) else None, **k)
    for y in (210, 225, 241):
        p.key(X(589), Y(y), **k)
    for x in (515, 526):
        for y in (258, 270, 286, 302):
            p.key(X(x), Y(y), **k)
    for i in range(4):
        for y in (258, 269, 280, 291):
            p.key(X(541 + i * 11), Y(y), led=(255, 140, 30) if (i, y) == (0, 291) else None, **k)
    p.key(X(568), Y(302.5), 38, 14, k["color"], k["legend"], 6)
    for x, y in ((600, 291), (589, 291), (611, 291), (600, 280.5), (600, 301.5), (589, 259), (600, 259), (611, 259)):
        p.key(X(x), Y(y), **k)
    p.fader(X(630), Y(252), 64, .85, **F2)
    if wheel:
        p.wheel(X(630), Y(291), 20, 60, (38, 38, 41), 15)


def qwerty(p, a0, b0, w, h, color=(44, 45, 48), legend=(235, 170, 90)):
    """Compact console keyboard filling w x h."""
    rows, num = 5, 4
    ph = h / rows
    mw = w * .78
    pw = mw / 15
    for r in range(rows):
        b = b0 + h - ph * (r + .5)
        if r == 4:
            spans = [(0, 1.4), (1.4, 1.2), (2.6, 1.2), (3.8, 6.2), (10, 1.2), (11.2, 1.2), (12.4, 1.3), (13.7, 1.3)]
        else:
            lead = (1, 1.5, 1.8, 2.3)[r]
            spans = [(0, lead)]
            x = lead
            while x + 1 <= 13.6:
                spans.append((x, 1))
                x += 1
            spans.append((x, 15 - x))
        for x, s in spans:
            p.key(a0 + (x + s / 2) * pw, b, s * pw - 1.6, ph - 1.8, color, legend, 4)
        for i in range(num):
            p.key(a0 + w * .81 + (i + .5) * w * .19 / num, b, w * .19 / num - 1.6, ph - 1.8, color, legend, 4)


def rest_logo(c, u, w, v, slope, color):
    """MA badge pressed into an arm rest, on the sloped top at (w, v)."""
    p = c.panel(u, u + 40, (w, v + .9), (w + 15, v + .9 + 15 * slope), color, noise=1, edge=False, density=.8)
    for i, ch in enumerate("MA"):
        p.rect(1 + i * 19.5, 1, 18, p.L - 2, mul(color, .72), 1)
        p.text(10 + i * 19.5, p.L / 2, ch, 10, mul(color, 1.5))


# The part of a grandMA2 in front of the controls, seen from the side: (w, v).
MA2_REST = [(110, 57), (8, 57), (0, 64), (0, 86), (6, 98), (20, 107), (110, 119)]
MA2_REST_COL = [mul(G2, f) for f in (.5, .75, .95, 1.1, 1.2, 1.3, .7)]


def ma2_drawer(c, u0, u1, keyboard):
    """Arm rest that slides out over a tray: either a keyboard or an empty storage bay."""
    i, slide = len(c.drawers), 118
    c.drawers.append((u0, u1))
    slope, top = 12 / 90, mul(G2, 1.3)
    for opened in (False, True):
        c.layer = (i, opened)
        s = slide if opened else 0
        c.extrude([(w - s, v) for w, v in MA2_REST], u0, u1, MA2_REST_COL, steps=3)
        rest_logo(c, u1 - 62, 36 - s, 107 + 16 * slope, slope, top)
        if not opened:
            continue
        rail = (92, 94, 99)
        c.box(u0, u1, 59, 88, -8, 110, mul(G2, .55), shape=True)
        for a, b in ((u0, u0 + 20), (u1 - 20, u1)):
            c.box(a, b, 88, 108, -8, 110, mul(G2, .8), shape=True)
            c.box(a + 6, b - 6, 108, 108.8, -8, 110, rail)
        a, b = u0 + 20, u1 - 20
        t = c.panel(a, b, (-7, 89), (109, 103), (16, 17, 19) if keyboard else (74, 76, 80), edge=False)
        c.box(a, b, 88, 102.5, 108.5, 110, mul(G2, .6))
        if keyboard:
            qwerty(t, 3, 13, t.W - 6, t.L - 16)
        else:  # smooth tray with its finger slot
            t.rect(0, 0, t.W, 19, (30, 31, 33))
            t.rect(t.W * .36, 11, 74, 5, (128, 130, 134), 1)
            t.rect(0, t.L - 26, t.W, 26, (52, 54, 57))
    c.layer = None


def ma2_console(cid, name, W, model, lamps, seed):
    """Full-size, light and ultra-light share their control section and chassis.

    Side view, after the manufacturer's photo: a sloped 50 mm slab carries the controls and stands
    clear of the table in front; a narrower chassis is set back underneath it.
    """
    full, ultra = model == "full", model == "ultra"
    off = W - 935
    w_desk, desk = 110, 252
    D = 652
    c = Console(cid, name, W, D, 1.7 if full else 1.45, seed=seed)
    v0, v1 = 118, 156
    w1 = w_desk + math.sqrt(desk ** 2 - (v1 - v0) ** 2)
    rear_w, ins = D - 38, 34
    # The slab, then the chassis with its feet and carry handles.
    c.extrude([(w_desk, 62), (w1, 104), (w1, v1), (w_desk, v0)], 0, W, mul(G2, .85), skip=(2,), steps=5)
    c.extrude([(104, 12), (rear_w, 12), (rear_w, 150), (w1 - 4, 150), (94, 64)], ins, W - ins, mul(G2, .7), steps=5)
    c.feet(ins + 50, W - ins - 50, 150, rear_w - 50, 13)
    for u in (ins, W - ins - 22):
        grip = (26, 26, 28)
        c.extrude([(rear_w, 128), (rear_w, 146), (rear_w + 28, 140), (rear_w + 38, 126)], u, u + 22, grip, shape=False)
        c.extrude([(rear_w, 22), (rear_w, 40), (rear_w + 38, 58), (rear_w + 28, 34)], u, u + 22, grip, shape=False)
        c.box(u + APART, u + 22 - APART, 50, 130, rear_w + 24, rear_w + 38, grip, shape=True)
    p = c.panel(0, W, (w_desk, v0), (w1, v1), G2)
    Y = lambda y: (315 - y) * 1.774
    X = lambda x: off + (x - 120) * 1.774
    if full:
        ma2_execs(p, lambda x: (x - 120) * 1.774 - 4, Y)
        p.line([(off + 8, 6), (off + 8, desk - 6)], (24, 24, 26), 1.5)
    ma2_execs(p, X, Y)
    ma2_command(p, X, Y, wheel=not ultra)
    # Arm rests or drawers, and the trackball at the right.
    right = W - 104
    split = X(355)
    if ultra:  # one fixed rest right across the front
        c.extrude(MA2_REST, 0, right, MA2_REST_COL, steps=3)
        for u in (24, right - 62):
            rest_logo(c, u, 36, 107 + 16 * 12 / 90, 12 / 90, mul(G2, 1.3))
    else:
        for u0, u1 in ([(2, 351), (354, split - 1.5)] if full else [(2, split - 1.5)]):
            ma2_drawer(c, u0, u1, False)
        ma2_drawer(c, split + 1.5, right - 3, True)
    c.extrude(MA2_REST, right, W, MA2_REST_COL, skip=(5,), steps=3)
    t = c.panel(right, W, (20, 107), (110, 119), mul(G2, 1.3), edge=False)
    t.rect(8, 3, 88, t.L - 6, mul(G2, .8), 14)
    t.keys(22, t.L - 13, 4, 1, 20, 1, **dict(G2_KEY, h=13))
    t.ball(52, 37, 23, OR)
    # Monitor wing.
    ang, L = math.radians(48), 252
    bw, bv = w1 - 2, v1 + 4
    tw, tv = bw + math.cos(ang) * L, bv + math.sin(ang) * L
    nx, ny = math.sin(ang) * 30, -math.cos(ang) * 30
    c.extrude([(bw, bv), (tw, tv), (tw + nx, tv + ny), (bw + nx, bv + ny)], 0, W, mul(G2, .8), skip=(0,), steps=6)
    s = c.panel(0, W, (bw, bv), (tw, tv), mul(G2, .92))
    for u in (110, W - 110):
        c.extrude([(bw + 30, 145), (rear_w - 40, 145), (rear_w - 60, 170), (bw + 108, 236)], u - 14, u + 14, (30, 30, 32), shape=False)
    arts = [art.ma2_layout, art.ma2_executors, art.ma2_sheet] if full else [art.ma2_executors, art.ma2_sheet]
    base = off + 30 if not full else 24
    for i, f in enumerate(arts):
        if ultra and i == 0:  # no second screen: a blank glossy cover instead
            s.rect(0, 5, base + 341, s.L - 10, (11, 11, 13), 1)
            s.line([(10, 24), (base + 225, 24)], (62, 63, 68), 1)
            continue
        s.screen(base + i * 349, 22, 330, 206, f, 5, 1.25 if not full else 1.3)
    kx = base + len(arts) * 349 + 10
    s.keys(kx, 46, 1, 9, 1, 19.5, **dict(G2_KEY, h=14))
    s.keys(kx + 30, 28, 4, 1, 28, 1, **G2_KEY)
    s.key(W - 26, 84, **G2_KEY)
    for i in range(2):
        s.rect(W - 58 + i * 22, 24, 14, 5, (150, 152, 156), 1)
    s.text(W - 66, 196, "2", 60, mul(G2, 1.5))
    s.text(W - 66, 196, "grandMA", 13, (205, 207, 212))
    r = c.rear_panel(ins + 26, W - ins - 26, rear_w + 1, 40, 138, mul(G2, .6))
    art.rear(r, "ma2")
    if lamps:
        for u in (W * .2, W * .9):
            c.gooseneck((u, tv - 6, tw - 4), 110, 100)
    return c


def grandma2_replay():
    c = rack_unit("grandma2_replay_unit", "grandMA2 replay unit", 445, 3, 1.1, 24)
    p, r = rack(c, 130, (50, 51, 55), handles=True)
    for i in range(6):
        art.xlr(r, 330 - i * 28, 34, 11)
    art.ether(r, 356, 84, 2)
    art.dsub(r, 290, 94, 40, (200, 200, 204))
    art.dsub(r, 290, 74, 40, (200, 200, 204))
    art.usb(r, 226, 84, 2)
    art.fan(r, 140, 84, 32)
    art.power(r, 40, 60, True)
    r.rect(32, 88, 16, 24, (16, 16, 17), 1, outline=(120, 120, 122), lw=1)
    p.rect(40, 8, 405, 114, (44, 45, 49), 3)
    p.text(92, 24, "grandMA2", 11, (205, 207, 212))
    p.text(192, 24, "replay unit", 8, (170, 172, 178), False)
    p.rect(56, 98, 10, 6, (185, 186, 190))
    p.rect(74, 98, 10, 6, (185, 186, 190))
    p.circle(110, 101, 5, (20, 20, 22), outline=(230, 140, 30), lw=1.2)
    p.screen(262, 18, 158, 94, art.ma2_replay, 5, .95)
    return c


def wing_body(c, h0, h1, rest, color, top=None, curve=True):
    """Low wedge with a moulded arm rest; returns the control panel."""
    W, D = c.W, c.D
    vr = h0 + (h1 - h0) * rest / D
    prof = [(0, 12), (D - 12, 12), (D, 24), (D, h1), (rest, vr), (rest * .45, vr - 5), (rest * .14, vr - 15), (0, vr - 28)]
    cols = [mul(color, .5), mul(color, .7), mul(color, .8), color, mul(color, 1.3), mul(color, 1.25), mul(color, 1.1), mul(color, .9)]
    c.extrude(prof, 0, W, cols, skip=(3,), steps=6)
    c.feet(34, W - 34, 60, D - 40, 13)
    return c.panel(0, W, (rest, vr), (D, h1), top or color)


def grandma2_fader_wing():
    c = Console("grandma2_fader_wing", "grandMA2 fader wing", 425, 367, 1.0, seed=25)
    p = wing_body(c, 84, 150, 92, G2)
    for g in range(3):
        a0 = 66 + g * 103
        for b in (246, 228, 46, 28):
            p.keys(a0, b, 5, 1, 18.6, 1, **dict(G2_KEY, w=15.5, led=(60, 220, 60) if b == 28 and g == 1 else None))
        p.rect(a0 - 9, 196, 93, 24, (250, 186, 40), 1)
        p.rect(a0 - 9, 68, 93, 16, (250, 186, 40), 1)
        for i in range(5):
            p.line([(a0 + 9.3 + i * 18.6, 196), (a0 + 9.3 + i * 18.6, 220)], (90, 60, 10), .7)
            p.fader(a0 + i * 18.6, 98, 84, (.1, .5, .8, .3, .05)[(i + g) % 5], **dict(F2, cap=(14, 24), scale=(140, 142, 146)))
    p.knob(386, 244, 19.8, **K2)
    p.keys(388, 30, 1, 7, 1, 25, skip=((0, 3),), **G2_KEY)
    r = c.rear_panel(10, 415, 368, 30, 142, mul(G2, .75))
    art.ether(r, 330, 60, 1)
    art.warning(r, 210, 60)
    art.usb(r, 110, 60, 1)
    r.text(210, 92, "grandMA2 fader wing", 8, (200, 202, 206))
    return c


def ma2_onpc_command_wing():
    c = Console("grandma2_onpc_command_wing", "MA onPC command wing", 540, 400, 1.05, seed=26)
    g = (50, 50, 52)
    p = wing_body(c, 52, 75, 104, g)
    k = dict(G2_KEY, w=15, h=14)
    wk = lambda a, b, n, m, pa=18, pb=17, **kw: p.keys(a, b, n, m, pa, pb, **dict(k, **kw))
    for i in range(3):
        wk(24, 58 + i * 62, 1, 2, led=(255, 140, 30) if i == 0 else None)
    for i in range(6):
        a = 60 + i * 19 + (8 if i == 5 else 0)
        wk(a, 252, 1, 2)
        p.fader(a, 92, 118, (.9, .88, .92, .9, .85, .8)[i], **F2)
        wk(a, 24, 1, 2)
    for i in range(2):
        p.fader(200 + i * 18, 92, 160, .95, **F2)
    for i in range(3):
        p.key(206, 20 + i * 20, 32, 16, k["color"], k["legend"], 6)
    for i in range(4):
        p.knob(258 + i * 43, 258, 18, **K2)
    wk(250, 150, 3, 5)
    wk(312, 132, 3, 6)
    wk(250, 20, 2, 6, pb=20)
    wk(296, 36, 4, 5)
    p.key(336, 18, 36, 14, k["color"], k["legend"], 6)
    wk(384, 92, 3, 2)
    wk(384, 142, 2, 5, pb=18)
    for dx, dy in ((0, 0), (-18, 0), (18, 0), (0, 17), (0, -17)):
        p.key(406 + dx, 44 + dy, **k)
    wk(448, 230, 3, 1, 22)
    wk(492, 206, 1, 1)
    p.fader(466, 110, 70, .7, **F2)
    p.wheel(512, 136, 18, 60, (36, 36, 38), 14)
    p.text(478, 276, "onPC command", 9, (150, 152, 156))
    p.text(478, 264, "wing", 13, (150, 152, 156))
    r = c.rear_panel(8, 532, 401, 20, 70, mul(g, .7))
    art.power(r, 470, 25)
    art.usb(r, 416, 25, 1)
    for i, q in enumerate((386, 360, 60, 34)):
        art.xlr(r, q, 25, 10, 5 if i % 2 else 3)
    art.warning(r, 290, 25)
    art.dsub(r, 170, 25, 36)
    return c


def ma2_onpc_fader_wing():
    c = Console("grandma2_onpc_fader_wing", "MA onPC fader wing", 365, 395, 1.0, seed=27)
    g = (50, 50, 52)
    p = wing_body(c, 50, 70, 104, g)
    k = dict(G2_KEY, w=15, h=14)
    for i in range(15):
        a = 34 + i * 20.6 + (i // 5) * 4
        for b in (266, 248, 40, 22):
            p.key(a, b, **dict(k, led=(255, 140, 30) if b == 40 and i % 4 == 0 else None))
        p.fader(a, 82, 118, (.62, .55, .7, .4, .5, .35, .6, .48, .52, .3, .66, .42, .58, .5, .45)[i], **F2)
    for g0 in range(3):
        p.rect(24 + g0 * 107, 222, 102, 12, (70, 71, 74), 1)
    r = c.rear_panel(8, 357, 396, 18, 64, mul(g, .7))
    art.power(r, 290, 22)
    art.usb(r, 240, 22, 1)
    art.warning(r, 196, 22)
    for i in range(4):
        art.xlr(r, 130 - i * 28, 22, 10.5)
    return c


# ---- grandMA3 ------------------------------------------------------------------------------
G3 = (40, 40, 43)
G3_KEY = dict(w=15.5, h=13.5, color=(56, 56, 60), legend=(222, 224, 230), H=5.5)
AMBER, WHITE, GREENISH = (255, 150, 40), (245, 246, 255), (90, 235, 200)


def ma3_fader(p, a, q, lit=None):
    p.fader(a, 92, 72, q, (14.5, 22), (54, 54, 58), (240, 240, 240), lit, (120, 121, 126))


def ma3_execs(p, a0, groups, lit=(AMBER, None, None)):
    """Playback block: two encoder/key rows, motor faders with light pipes, two key rows."""
    rng = p.c.rng
    p.rect(a0 - 14, 80, groups * 106 - 2, 98, mul(p.color, .82), 2)
    for g in range(groups):
        for i in range(5):
            a = a0 + g * 106 + i * 19.5
            hot = lit[g % len(lit)]
            for b, kb in ((276, 253), (228, 205)):
                p.mini_encoder(a, b, hot if hot and rng.random() < .6 else WHITE)
                p.key(a, kb, **G3_KEY)
            on = lit[g % len(lit)]
            ma3_fader(p, a, (.82, .9, .7, .78, .86)[i] if on else (0.06 if rng.random() < .75 else .6), on or (70, 72, 78))
            for b in (54, 27):
                p.key(a, b, **G3_KEY)


def ma3_command(p, o):
    """Command section shared by the compact consoles and the onPC command wings."""
    k = G3_KEY
    A, B = (lambda x: (x - 181) * 1.5 + o), (lambda y: (320 - y) * 1.5)
    def ks(xs, ys, **kw):
        for x in xs:
            for y in ys:
                p.key(A(x), B(y), **dict(k, **kw))
    ks((352, 365), (126, 138, 150))
    for x in (391, 432, 473, 514, 556):
        p.dual_encoder(A(x), B(139))
    p.mini_encoder(A(580), B(124), WHITE, 3)
    for x, q in ((351.5, .35), (364.5, .05)):
        p.fader(A(x), B(255), 108, q, (15, 24), (54, 54, 58), (240, 240, 240), (70, 72, 78))
    ks((357.5,), (277, 290, 303), w=20)
    ks((393,), (178, 191, 204, 216, 229))
    ks((415, 428), (178, 191, 204, 216, 229))
    for i in range(8):
        x = 450 + i * 12.6 + (4 if i > 3 else 0)
        p.mini_encoder(A(x), B(177), AMBER if i == 2 else GREENISH if i == 5 else WHITE)
        ks((x,), (190, 208))
    p.mini_encoder(A(582), B(177), WHITE)
    ks((560, 582), (191,))
    ks((560,), (208,))
    ks((450, 462, 475), (229.5,))
    ks((497,), (229.5,), color=(86, 88, 94))
    ks((519, 531, 543), (229.5,))
    ks((393,), (252, 265))
    ks((393,), (290, 302.5))
    ks((416, 433, 450), (252, 268, 286))
    ks((416, 449), (302.5,))
    for i in range(4):
        ks((473 + i * 12.7,), (252, 265, 278, 290.5))
    ks((472,), (302.5,), color=(120, 122, 128), legend=(30, 30, 32))
    ks((485,), (302.5,))
    p.key(A(505), B(302.5), 24, 13.5, k["color"], k["legend"], 5.5)
    ks((532,), (252, 286, 302.5))
    ks((553,), (302.5,))
    p.wheel(A(586), B(270), 18, 58, (34, 34, 36), 15)


def ma3_command_full(p, o):
    """Full-size and light command section with two command screens."""
    k = G3_KEY
    A, B = (lambda x: (x - 488) * 1.94 + o), (lambda y: (333 - y) * 2.27)
    def ks(xs, ys, **kw):
        for x in xs:
            for y in ys:
                p.key(A(x), B(y), **dict(k, **kw))
    ks((495, 505), (197, 205, 213))
    for x in (535, 567, 599, 631, 663):
        p.dual_encoder(A(x), B(205), ring=(255, 170, 70))
    ks((688,), (213,))
    p.mini_encoder(A(688), B(200), WHITE, 3)
    p.screen(A(510), B(271), 150, 98, art.ma3_colorfaders, 4, 1.15)
    p.screen(A(614), B(271), 150, 98, art.ma3_cie, 4, 1.15)
    ks((495,), (230, 238.5, 250, 258.5, 267))
    ks((596, 605.5), (230, 238.5, 250, 258.5, 267))
    for i in range(8):
        x = 512 + i * 9.9 + (3 if i > 3 else 0)
        p.mini_encoder(A(x), B(281), AMBER if i == 2 else GREENISH if i == 5 else WHITE)
        ks((x,), (291, 301))
    ks((495,), (283, 294, 305, 321))
    ks((512, 522, 532), (321,))
    ks((548,), (321,), color=(86, 88, 94))
    ks((564, 574, 584), (321,))
    ks((600, 611), (282, 292, 303, 321))
    for i in range(4):
        ks((633 + i * 10,), (282, 292, 301.5, 311))
    ks((633,), (321,), color=(120, 122, 128), legend=(30, 30, 32))
    ks((643,), (321,))
    p.key(A(658), B(321), 24, 13.5, k["color"], k["legend"], 5.5)
    ks((676,), (290, 303, 321))
    ks((691,), (321,))
    p.wheel(A(690), B(294), 18, 60, (34, 34, 36), 15)


def ma3_master(p, o):
    """Grand master area: A/B faders and Go keys."""
    k = G3_KEY
    p.keys(o, 253, 2, 1, 22, 1, **k)
    p.mini_encoder(o, 276)
    p.mini_encoder(o + 22, 276)
    for i, q in enumerate((.96, .1)):
        p.fader(o + i * 22, 108, 112, q, (15, 24), (54, 54, 58), (240, 240, 240), (70, 72, 78))
    for b in (74, 50, 26):
        p.key(o + 11, b, 24, 15, k["color"], k["legend"], 5.5)


def ma3_drawer(c, u0, u1, profile, colors):
    """The middle arm rest slides out 105 mm over the keyboard."""
    i = len(c.drawers)
    c.drawers.append((u0, u1))
    for opened in (False, True):
        c.layer = (i, opened)
        c.extrude([(w - (105 if opened else 0), v) for w, v in profile], u0, u1, colors, steps=3)
        rest_logo(c, u1 - 62, 62 - (105 if opened else 0), 74 + 22 * 9 / 70, 9 / 70, mul(G3, 1.55))
        if opened:
            c.box(u0 + APART, u1 - APART, 34 + APART, 56, 3, 110, mul(G3, .55), shape=True)
            for a, b in ((u0 + APART, u0 + 12), (u1 - 12, u1 - APART)):
                c.box(a, b, 56, 72, 3, 110, mul(G3, .9), shape=True)
                c.box(a + 4, b - 4, 72, 72.8, 3, 110, (92, 93, 98))
            t = c.panel(u0 + 12, u1 - 12, (5, 57), (109, 69), (16, 16, 18), edge=False)
            c.box(u0 + 12, u1 - 12, 56, 68.5, 108.5, 110, mul(G3, .6))
            qwerty(t, 6, 5, t.W - 84, t.L - 9, (50, 50, 54), (222, 224, 230))
            t.rect(t.W - 70, 5, 64, t.L - 9, (44, 44, 48), 2, outline=(66, 66, 70), lw=1)
    c.layer = None


def ma3_desk(c, u0, u1, letterbox=True, rest=110, slope=34, split=(), drawer=None):
    """Desk section: arm rest, control panel and (optionally) the letterbox screen wedge.

    drawer is the index of the arm rest section that pulls out.
    """
    L = 325
    w1 = rest + math.sqrt(L * L - slope * slope)
    v0 = 82
    v1 = v0 + slope
    D0 = 539 if letterbox else w1 + 8
    prof = [(16, 14), (D0 - 24, 14), (D0, 30), (D0, v1), (w1, v1), (rest, v0)]
    if drawer is None:
        c.extrude(prof + [(16, v0 - 40)], u0, u1, [mul(G3, f) for f in (.5, .6, .8, .9, 1, .9, .8)], skip=(4,), steps=5)
    else:  # leave room for the keyboard under the arm rest
        c.extrude([(rest, 14)] + prof[1:], u0, u1, [mul(G3, f) for f in (.5, .6, .8, .9, 1, .8)], skip=(4,), steps=5)
        c.box(u0, u1, 14, 34, 16, rest, mul(G3, .7), shape=True)
    edges = [u0] + list(split) + [u1]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        args = (a + (1.5 if a > u0 else APART), b - (1.5 if b < u1 else APART),
                [(0, 34), (0, 46), (10, 60), (40, 74), (rest, v0 + 1), (rest, 34)],
                [mul(G3, .9), mul(G3, 1.15), mul(G3, 1.4), mul(G3, 1.55), mul(G3, .7), mul(G3, .5)])
        if i == drawer:
            ma3_drawer(c, *args)
        else:
            c.extrude(args[2], args[0], args[1], args[3], steps=3)
    p = c.panel(u0, u1, (rest, v0), (w1, v1), G3)
    lb = None
    if letterbox:
        w2, v2 = w1 + 72, v1 + 56
        c.extrude([(w1, v1), (w2, v2), (D0, v2), (D0, v1)], u0, u1, [mul(G3, .9)] * 4, skip=(0, 3), steps=4)
        lb = c.panel(u0, u1, (w1, v1), (w2, v2), mul(G3, .8))
    r = c.rear_panel(u0 + 10, u1 - 10, D0 + 1, 40, (v1 + 50) if letterbox else v1 - 4, mul(G3, .75))
    return p, lb, r, w1, v1, D0


def ma3_wing(c, W, w0, v0, screens, L=246, ang=70, arm_w=None, inset=0, blank=None):
    """Motorised monitor wing on its two side arms."""
    t = math.radians(ang)
    w1, v1 = w0 + math.cos(t) * L, v0 + math.sin(t) * L
    nx, ny = math.sin(t) * 20, -math.cos(t) * 20
    c.extrude([(w0, v0), (w1, v1), (w1 + nx, v1 + ny), (w0 + nx, v0 + ny)], inset + APART, W - inset - APART, mul(G3, .9), skip=(0, 2), steps=4)
    s = c.panel(inset, W - inset, (w0, v0), (w1, v1), (17, 17, 19), noise=1, density=4)
    b = c.rear_panel(inset, W - inset, w0 + nx, v0 + ny, v1 + ny, mul(G3, .95), lean=w1 - w0, density=2.6)
    m, h = b.W / 2, b.L / 2
    for i, ch in enumerate("MA"):
        b.rect(m - 50 + i * 51, h - 26, 49, 58, (196, 198, 202))
        b.text(m - 25.5 + i * 51, h + 2, ch, 44, (34, 34, 37))
    for i in range(int(b.W / 14)):
        b.circle(10 + i * 14, 8, 2, (14, 14, 15))
    aw = arm_w or 18
    for u in (0, W - aw):
        c.extrude([(w0 - 86, 56), (w0 - 4, 44), (w0 + 34, v0 - 8), (w0 + 44, v0 + 40), (w0 + 20, v0 + 44), (w0 - 70, 96)],
                  u, u + aw, mul(G3, 1.2), steps=4)
    sw, sh = 344, 194
    for a, f in screens:
        s.screen(a - inset, (s.L - sh) / 2 + 3, sw, sh, f, 4, 1.3)
    if blank:
        s.rect(blank[0], 6, blank[1], s.L - 12, (34, 34, 37), 2)
        s.rect(blank[0] + 20, 12, 30, 4, (14, 14, 15))
    return s


def ma3_side_module(p, o):
    """Extension block: right-hand encoders, wheels and keys."""
    k = G3_KEY
    for b in (266, 196):
        p.knob(o + 26, b, 18, 15, (52, 52, 56), None)
        p.keys(o + 4, b - 32, 3, 1, 21, 1, **dict(k, h=11))
    for i in range(2):
        p.wheel(o + 13 + i * 26, 112, 17, 58, (34, 34, 36), 15)
    for b in (54, 27):
        p.keys(o + 13, b, 2, 1, 26, 1, **k)


def ma3_letter(lb, a, w, f):
    lb.screen(a, (lb.L - 66) / 2, w, 66, f, 3, 1.3)


def ma3_big(cid, name, full, wing, seed):
    body = 1213 if full else 811
    pad = 21 if wing else 0
    W = body + 2 * pad
    c = Console(cid, name, W, 584 if wing else 539, 1.6 if full else 1.4, seed=seed)
    split = [pad + body - 640, pad + body - 170]
    p, lb, r, w1, v1, D0 = ma3_desk(c, pad, pad + body, split=[pad + 402] + split if full else split,
                                     drawer=2 if full else 1)
    off = 0
    if full:
        ma3_execs(p, 22, 3)
        ma3_side_module(p, 340)
        ma3_letter(lb, 12, 378, art.ma3_letterbox)
        off = 402
        p.line([(off, 4), (off, 321)], (20, 20, 22), 1.4)
    ma3_execs(p, off + 22, 3, (AMBER, AMBER, None) if full else (None, AMBER, None))
    ma3_master(p, off + 346)
    ma3_letter(lb, off + 12, 378, art.ma3_letterbox)
    ma3_command_full(p, off + 396)
    p.line([(off + 388, 4), (off + 388, 321)], (20, 20, 22), 1.4)
    ma3_letter(lb, off + 410, 386, art.ma3_encoderbar)
    c.feet(pad + 60, pad + body - 60, 90, 480, 15)
    art.rear(r, "ma3")
    if wing:
        f = [art.ma3_stage, art.ma3_sequence, art.ma3_pools] if full else [art.ma3_sequence, art.ma3_pools]
        ma3_wing(c, W, 484, 206, [((W - len(f) * 418) / 2 + 37 + i * 418, x) for i, x in enumerate(f)])
    return c


def ma3_extension():
    c = Console("grandma3_extension", "grandMA3 extension", 409, 539, 1.1, seed=35)
    p, lb, r, *_ = ma3_desk(c, 0, 409)
    ma3_execs(p, 22, 3)
    ma3_side_module(p, 340)
    ma3_letter(lb, 14, 381, art.ma3_letterbox)
    c.feet(50, 359, 90, 480, 15)
    art.rear(r, "ma3")
    return c


def ma3_compact(xt):
    W = 845 if xt else 661
    body = W - 40
    c = Console("grandma3_compact_xt" if xt else "grandma3_compact", "grandMA3 compact XT" if xt else "grandMA3 compact",
                W, 520, 1.4 if xt else 1.2, seed=37 if xt else 38)
    p, _, r, w1, v1, D0 = ma3_desk(c, 20, 20 + body, letterbox=False, rest=92)
    ma3_execs(p, 24, 3 if xt else 2, (AMBER, None, None))
    ma3_command(p, body - 620)
    c.feet(80, W - 80, 80, 390, 15)
    art.rear(r, "ma3")
    if xt:
        ma3_wing(c, W, 418, 152, [(54, art.ma3_seq_pools), (W - 54 - 344, art.ma3_pool_enc)], ang=66)
    else:
        ma3_wing(c, W, 418, 152, [(W - 26 - 344, art.ma3_pool_enc)], ang=66, blank=(8, 262))
    return c


def ma3_onpc_command(xt):
    h = 112 if xt else 102
    c = Console("grandma3_onpc_command_wing_xt" if xt else "grandma3_onpc_command_wing",
                "grandMA3 onPC command wing XT" if xt else "grandMA3 onPC command wing", 620, 427, 1.15, seed=39 + xt)
    p = wing_body(c, h - 34, h, 100, G3)
    ma3_execs(p, 24, 2, (None, AMBER) if xt else (AMBER, None))
    ma3_command(p, 0)
    r = c.rear_panel(8, 612, 428, 26, h - 4, mul(G3, .75))
    if xt:
        art.rear(r, "ma3")
    else:
        m = r.L / 2
        art.power(r, 548, m)
        art.usb(r, 490, m, 1)
        for i, q in enumerate((456, 430, 404, 378)):
            art.xlr(r, q, m, 10)
        art.xlr(r, 340, m, 10, 3)
        art.warning(r, 270, m)
    return c


def ma3_onpc_fader():
    c = Console("grandma3_onpc_fader_wing", "grandMA3 onPC fader wing", 240, 427, .9, tex=(512, 512), seed=41)
    p = wing_body(c, 68, 102, 100, G3)
    ma3_execs(p, 28, 2, (None, AMBER))
    r = c.rear_panel(6, 234, 428, 26, 98, mul(G3, .75))
    art.power(r, 170, 36)
    art.usb(r, 116, 36, 1)
    art.warning(r, 64, 36)
    return c


def ma3_rackunit(kind):
    """The 2U family: replay unit, onPC rack-unit and the processing units, whose fronts differ by one word."""
    cid, name, depth, seed, mark = {
        "onpc": ("grandma3_onpc_rack_unit", "grandMA3 onPC rack-unit", 249, 42, "onPC"),
        "replay": ("grandma3_replay_unit", "grandMA3 replay unit", 372, 43, None),
        "M": ("grandma3_processing_unit_m", "grandMA3 processing unit M", 372, 44, "M"),
        "L": ("grandma3_processing_unit_l", "grandMA3 processing unit L", 372, 45, "L"),
        "XL": ("grandma3_processing_unit_xl", "grandMA3 processing unit XL", 372, 46, "XL"),
    }[kind]
    processing = kind in ("M", "L", "XL")
    c = rack_unit(cid, name, depth, 2, .95, seed, tex=(1024, 256))
    p, r = rack(c, 88, (38, 38, 41))
    x0, x1 = 30, 292
    p.rect(x0, 10, x1 - x0, 68, (14, 14, 15), 2)
    row = 0
    y = 14
    while y < 77:
        a = x0 + 5 + (3.6 if row % 2 else 0)
        while a < x1 - 4:
            p.circle(a, y, 2.5, (46, 46, 50))
            p.circle(a, y, 1.9, (4, 4, 5))
            a += 7.2
        y += 6.2
        row += 1
    if processing:
        p.text(x1 - 12, 30, mark, 30, (150, 151, 156), anchor="rm")
    elif mark:
        p.text(104, 46, mark, 30, (88, 89, 94))
    p.screen(306, 15, 106, 62, art.ma3_rack, 4, .8)
    for i, ch in enumerate("MA"):
        p.rect(424 + i * 15, 62, 14, 14, (205, 36, 50))
        p.text(431 + i * 15, 69.4, ch, 11, (245, 235, 236))
    p.circle(438, 46, 4, (12, 12, 13), outline=(150, 152, 156), lw=1)
    art.usb(p, 438, 32, 1)
    art.usb(p, 438, 20, 1)
    p.text(360, 6.5, "grandMA3 processing unit" if processing else name, 4.5, (200, 202, 208), False)
    m = r.L / 2
    if processing:
        art.ether(r, 26, m + 20, 2)
        for i in range(8):
            art.xlr(r, 22 + i * 25, m - 16, 10)
        art.usb(r, 84, m + 20, 2)
        art.warning(r, 160, m + 20)
        r.text(236, m + 14, "grandMA3", 8, (200, 202, 208))
        for i, ch in enumerate("MA"):
            r.rect(222 + i * 15, m - 14, 14, 14, (205, 36, 50))
            r.text(229 + i * 15, m - 6.6, ch, 11, (245, 235, 236))
        art.fan(r, 318, m, 33)
        r.rect(389, m + 12, 18, 18, (190, 34, 40), 1, outline=(20, 20, 21), lw=1)
        r.circle(398, m - 14, 13, (24, 24, 26), outline=(90, 90, 93), lw=1)
        r.circle(398, m - 14, 8, (205, 170, 50))
        r.circle(398, m - 14, 6, (16, 16, 18))
        return c
    art.power(r, 398, m)
    for i in range(6 if kind == "replay" else 3):
        art.xlr(r, 350 - i * 25, m, 10)
    art.ether(r, 168, m, 2)
    art.usb(r, 100, m + 10, 2)
    art.dsub(r, 104, m - 10, 30)
    art.fan(r, 44, m, 26)
    return c


# ---- network processing units of the first two series --------------------------------------
def ma_nsp():
    """Network signal processor of the first grandMA: 1U, 180 mm deep."""
    c = rack_unit("ma_nsp", "MA NSP", 180, 1, .8, 51, tex=(1024, 128))
    g, ink = (104, 112, 108), (222, 226, 222)
    p, r = rack(c, 43.5, g)
    p.rect(34, 13, 14, 19, (20, 20, 21), 1, outline=(60, 62, 62), lw=1)
    p.rect(36, 23, 10, 7, (44, 44, 46), 1)
    for i, ch in enumerate("MA"):
        p.rect(58 + i * 11, 22, 10, 10, (214, 218, 216))
        p.text(63 + i * 11, 27.2, ch, 8, (60, 66, 63))
    p.text(69, 14, "LIGHTING", 4.6, ink)
    for a, word, tint in ((96, "MOUSE", (70, 150, 90)), (116, "KEYBOARD", (120, 80, 160))):
        p.circle(a, 24, 6.5, (28, 28, 30), outline=(150, 152, 152), lw=.8)
        p.circle(a, 24, 4.4, tint)
        p.text(a, 10, word, 3, ink)
    art.dsub(p, 146, 24, 26, (40, 70, 160))
    p.text(146, 10, "VGA", 3, ink)
    for i in range(3):
        for j in range(4):
            p.rect(172 + i * 16, 11 + j * 6.4, 13, 3, (14, 15, 15), 1.4)
    p.circle(228, 24, 1.4, (8, 8, 9))
    p.text(228, 10, "RESET", 3, ink)
    p.screen(240, 16, 76, 17, art.ma_nsp_lcd, 2.5, .55, H=1.2)
    p.text(278, 8.5, "NETWORK SIGNAL PROCESSOR", 4, ink)
    k = dict(w=9, h=8, color=(58, 62, 60), legend=ink, H=3)
    p.keys(330, 17, 1, 2, 1, 11, **k)
    p.key(346, 22, **k)
    p.key(359, 22, **k)
    p.text(346, 32, "PREV", 3, ink)
    p.text(359, 32, "NEXT", 3, ink)
    p.knob(386, 23, 10.5, H=11, color=(66, 70, 68), dimple=(.3, .4))
    p.text(386, 7.5, "DATA ENTRY", 3, ink)
    for i, (word, led) in enumerate((("DATA", (90, 230, 90)), ("LINK", (90, 230, 90)), ("ACTIVE", (250, 180, 50)), ("POWER", (90, 230, 90)))):
        p.circle(412, 34 - i * 7, 1.7, led)
        p.text(417, 34 - i * 7, word, 3.4, ink, anchor="lm")
    m = r.L / 2
    art.fan(r, 24, m, 16)
    art.ether(r, 62, m, 1)
    r.text(94, m + 6, "230 V", 5, ink)
    art.warning(r, 118, m - 6)
    for i in range(6):
        art.xlr(r, 176 + i * 26, m, 10)
    r.text(342, m, "CE", 8, ink)
    art.power(r, 388, m)
    return c


def ma2_npu():
    """Network processing unit of the grandMA2: 3U with two front handles."""
    c = rack_unit("ma_npu", "MA NPU", 332, 3, 1.1, 52)
    p, r = rack(c, 131.5, (50, 51, 55), handles=True)
    p.rect(40, 8, 402, 115, (42, 43, 47), 3)
    p.circle(62, 100, 8, (18, 18, 20), outline=(150, 152, 156), lw=1.2)
    p.circle(62, 100, 3, (60, 200, 90))
    for i in range(2):
        art.usb(p, 62, 40 - i * 13, 1)
    p.circle(80, 33, 2.6, (8, 8, 9), outline=(150, 152, 156), lw=.8)
    for i, ch in enumerate("MA"):
        p.rect(118 + i * 41, 48, 39, 42, (35, 36, 39), outline=(66, 67, 72), lw=1)
        p.text(137.5 + i * 41, 70, ch, 34, (58, 59, 64))
    p.text(158, 32, "NPU", 10, (190, 192, 198))
    p.text(158, 20, "network processing unit", 5.5, (170, 172, 178), False)
    p.screen(250, 20, 156, 92, art.ma2_npu, 5, .95)
    for i in range(8):
        art.xlr(r, 28 + i * 28, 34, 11)
    art.ether(r, 30, 92, 1)
    art.usb(r, 64, 92, 1)
    art.warning(r, 124, 92)
    art.fan(r, 288, 76, 34)
    art.power(r, 352, 92, True)
    r.circle(352, 46, 13, (30, 30, 32))
    r.circle(352, 46, 11.5, (205, 206, 210))
    r.circle(352, 46, 7, (90, 91, 95))
    r.rect(388, 80, 16, 24, (16, 16, 17), 1, outline=(120, 120, 122), lw=1)
    return c


BUILDERS = [
    grandma1_full,
    lambda: ma1_light("grandma1_light", "grandMA light", 730, 510, 52, 120, 12),
    lambda: ma1_light("grandma1_ultra_light", "grandMA ultra-light", 635, 490, 62, 157, 13, lamp=False),
    grandma1_micro,
    grandma1_pico,
    grandma1_replay,
    lambda: ma2_console("grandma2_full_size", "grandMA2 full-size", 1284, "full", True, 21),
    lambda: ma2_console("grandma2_light", "grandMA2 light", 935, "light", False, 22),
    lambda: ma2_console("grandma2_ultra_light", "grandMA2 ultra-light", 935, "ultra", True, 23),
    grandma2_replay,
    grandma2_fader_wing,
    ma2_onpc_command_wing,
    ma2_onpc_fader_wing,
    lambda: ma3_big("grandma3_full_size", "grandMA3 full-size", True, True, 31),
    lambda: ma3_big("grandma3_full_size_crv", "grandMA3 full-size CRV", True, False, 32),
    lambda: ma3_big("grandma3_light", "grandMA3 light", False, True, 33),
    lambda: ma3_big("grandma3_light_crv", "grandMA3 light CRV", False, False, 34),
    lambda: ma3_compact(True),
    lambda: ma3_compact(False),
    ma3_extension,
    lambda: ma3_rackunit("replay"),
    lambda: ma3_onpc_command(True),
    lambda: ma3_onpc_command(False),
    ma3_onpc_fader,
    lambda: ma3_rackunit("onpc"),
    ma_nsp,
    ma2_npu,
    lambda: ma3_rackunit("M"),
    lambda: ma3_rackunit("L"),
    lambda: ma3_rackunit("XL"),
]
