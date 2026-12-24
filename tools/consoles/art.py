"""Screen artwork and rear connector panels. Everything here is drawn from scratch."""
import math

from lib import font, mul

CYAN, ORANGE = (70, 190, 200), (236, 150, 30)
POOL = [(230, 40, 40), (240, 130, 20), (240, 220, 40), (60, 200, 60), (40, 200, 210), (50, 80, 230), (170, 60, 220),
        (240, 70, 170), (240, 240, 240)]


def dash(d, x, y, w, color, h=2):
    d.rectangle((x, y, x + w, y + h), fill=color)


def grid(d, x0, y0, x1, y1, cols, rows, fn, gap=2):
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for r in range(rows):
        for c in range(cols):
            col = fn(c, r)
            if col:
                d.rectangle((x0 + c * cw, y0 + r * ch, x0 + (c + 1) * cw - gap, y0 + (r + 1) * ch - gap), fill=col)


# ---- series 1 -----------------------------------------------------------------------------
def ma1_fixtures(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(20, 70, 130))
    d.rectangle((0, 0, W, H * .08), fill=(30, 60, 170))
    dash(d, W * .03, H * .03, W * .3, (230, 230, 240), 4)

    def cell(c, r):
        if r < 8 and c < 8 and rng.random() < .82:
            return rng.choice([(200, 225, 70), (180, 215, 60), (220, 235, 110)])
        return (50, 130, 165)
    grid(d, 3, H * .1, W * .93, H * .86, 12, 11, cell, 2)
    for r in range(11):
        for c in range(12):
            dash(d, 8 + c * W * .9 / 12, H * .125 + r * H * .76 / 11, W * .035, (30, 60, 60), 2)
    grid(d, W * .94, H * .1, W, H * .86, 1, 8, lambda c, r: (235, 190, 60), 3)
    grid(d, 0, H * .88, W, H, 5, 1, lambda c, r: (170, 200, 215) if c != 1 else (60, 220, 90), 4)


def ma1_sheet(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(16, 22, 50))
    d.rectangle((0, 0, W, H * .08), fill=(120, 170, 215))
    cols = [(30, 170, 160), (70, 60, 150), (30, 140, 190), (110, 70, 160), (24, 40, 90)]
    grid(d, 0, H * .1, W, H * .6, 14, 1, lambda c, r: cols[c * 3 % 5], 3)
    for r in range(16):
        for c in range(14):
            if rng.random() < .85:
                dash(d, 4 + c * W / 14, H * .12 + r * H * .03, W * .045, (205, 225, 235), 2)
    d.rectangle((0, H * .63, W, H * .78), fill=(60, 60, 130))
    grid(d, 4, H * .65, W, H * .77, 10, 2, lambda c, r: (120, 120, 200), 4)
    grid(d, 0, H * .8, W * .78, H, 6, 2, lambda c, r: (235, 170, 50) if r == 0 else (205, 90, 40), 4)
    grid(d, W * .8, H * .8, W, H, 2, 2, lambda c, r: (220, 225, 230), 4)


def ma1_faders(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(130, 165, 175))
    d.rectangle((0, 0, W, H * .09), fill=(30, 60, 170))
    dash(d, W * .04, H * .035, W * .25, (240, 240, 250), 4)
    for i in range(10):
        x = 4 + i * W * .92 / 10
        w = W * .92 / 10 - 5
        d.rectangle((x, H * .11, x + w, H * .2), fill=rng.choice([(90, 220, 90), (230, 230, 120), (220, 160, 220), (200, 220, 230)]))
        d.rectangle((x, H * .22, x + w, H * .74), fill=(60, 85, 95))
        y = H * (.28 + .38 * rng.random())
        d.rectangle((x + w * .4, H * .24, x + w * .6, H * .72), fill=(20, 30, 36))
        d.rectangle((x + 3, y, x + w - 3, y + H * .05), fill=(245, 245, 245))
        d.rectangle((x, H * .76, x + w, H * .83), fill=(225, 235, 240))
    d.rectangle((0, H * .86, W, H), fill=(30, 70, 190))
    d.rectangle((W * .94, H * .1, W, H * .85), fill=(240, 180, 40))


def ma1_command(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(200, 225, 230))
    d.rectangle((0, 0, W, H * .08), fill=(70, 130, 200))
    grid(d, 4, H * .11, W * .7, H * .3, 5, 2, lambda c, r: (245, 250, 250) if (c + r) % 3 else (110, 190, 220), 5)
    d.rectangle((W * .73, H * .11, W * .97, H * .22), fill=(15, 25, 20))
    d.text((W * .85, H * .165), "12:11:35", font=font(H * .08), fill=(90, 250, 110), anchor="mm")
    grid(d, 4, H * .34, W * .7, H * .62, 8, 3, lambda c, r: (125, 190, 225) if c % 2 else (90, 165, 210), 4)
    grid(d, 4, H * .65, W * .7, H * .85, 6, 2, lambda c, r: (200, 110, 200) if c < 4 else (90, 200, 200), 5)
    grid(d, W * .73, H * .26, W * .97, H * .85, 3, 5, lambda c, r: (235, 245, 250) if r else (60, 200, 100), 5)
    d.rectangle((0, H * .88, W, H), fill=(150, 200, 235))


def ma1_keypad(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(190, 195, 200))
    d.rectangle((0, 0, W, H * .08), fill=(40, 60, 170))
    d.text((W / 2, H * .04), "Channel Bank", font=font(H * .055), fill=(255, 255, 255), anchor="mm")
    grid(d, 4, H * .1, W * .62, H * .24, 8, 2, lambda c, r: [(220, 60, 60), (240, 240, 245), (90, 90, 220), (200, 80, 200)][c % 4], 3)
    grid(d, 4, H * .28, W * .62, H * .8, 8, 4, lambda c, r: (245, 245, 250) if c < 6 else (90, 90, 215), 4)
    grid(d, W * .66, H * .28, W * .97, H * .64, 2, 3, lambda c, r: (225, 70, 70) if (c, r) == (0, 0) else (240, 240, 245), 4)
    d.rectangle((W * .4, H * .68, W * .62, H * .78), fill=(60, 215, 70))
    grid(d, 0, H * .84, W, H * .93, 4, 1, lambda c, r: (235, 235, 240), 5)
    d.rectangle((0, H * .94, W * .24, H), fill=(190, 20, 20))


# ---- grandMA2 -----------------------------------------------------------------------------
def _ma2_frame(d, W, H):
    d.rectangle((0, 0, W, H), fill=(9, 9, 11))
    d.rectangle((0, 0, W, H * .05), fill=(40, 30, 10))
    d.ellipse((4, 2, 4 + H * .045, 2 + H * .045), fill=ORANGE)
    dash(d, W * .06, H * .02, W * .12, (235, 210, 150), 3)
    for i in range(9):
        y = H * (.07 + i * .088)
        d.rectangle((W * .935, y, W - 3, y + H * .07), fill=(44, 40, 32))
        dash(d, W * .945, y + H * .03, W * .035, (220, 170, 80), 2)
    d.rectangle((0, H * .93, W * .92, H), fill=(24, 24, 28))
    d.rectangle((W * .93, H * .93, W, H), fill=(40, 160, 60))


def ma2_executors(d, W, H, rng):
    _ma2_frame(d, W, H)
    for r in range(9):
        y = H * (.07 + r * .092)
        d.rectangle((2, y, W * .925, y + H * .08), fill=(62, 60, 58))
        d.rectangle((2, y, W * .925, y + H * .022), fill=(150, 92, 22))
        for c in range(15):
            x = W * .06 + c * W * .057
            dash(d, x, y + H * .045, W * .03, (225, 225, 220), 2)
            d.line((x - 4, y, x - 4, y + H * .08), fill=(12, 12, 12), width=2)


def ma2_sheet(d, W, H, rng):
    _ma2_frame(d, W, H)
    d.rectangle((2, H * .07, W * .6, H * .52), fill=(18, 18, 112))
    for r in range(11):
        y = H * (.09 + r * .038)
        for c in range(6):
            dash(d, W * .02 + c * W * .1, y, W * (.03 + .04 * rng.random()), (200, 210, 250), 2)
        if r in (5, 6):
            d.rectangle((W * .12, y - 3, W * .2, y + 5), fill=(200, 40, 40))
    d.rectangle((W * .31, H * .1, W * .33, H * .5), fill=(90, 220, 230))
    grid(d, W * .76, H * .14, W * .9, H * .42, 2, 4, lambda c, r: rng.choice([(150, 70, 110), (200, 110, 40), (90, 90, 160)]), 4)
    for r in range(2):
        y = H * (.55 + r * .1)
        d.rectangle((2, y, W * .925, y + H * .085), fill=(70, 68, 64))
        for c in range(12):
            dash(d, W * .03 + c * W * .074, y + H * .05, W * .04, (230, 230, 225), 2)
    d.rectangle((2, H * .76, W * .92, H * .78), fill=(60, 170, 150))
    d.rectangle((2, H * .79, W * .11, H * .91), fill=(40, 200, 70))
    grid(d, W * .13, H * .8, W * .9, H * .9, 10, 1, lambda c, r: (48, 48, 52), 5)
    d.rectangle((W * .14, H * .945, W * .5, H * .985), fill=(205, 40, 30))


def ma2_pools(d, W, H, rng):
    _ma2_frame(d, W, H)
    for b in range(3):
        y = H * (.07 + b * .28)
        d.rectangle((2, y, W * .06, y + H * .12), fill=(150, 92, 22))

        def cell(c, r):
            return (58, 58, 62) if rng.random() < .65 else (26, 26, 30)
        grid(d, W * .065, y, W * .92, y + H * .26, 12, 3, cell, 4)
        for c in range(9):
            q = POOL[(c + b * 2) % 9]
            d.rectangle((W * (.075 + c * .071), y + H * .04, W * (.105 + c * .071), y + H * .065), fill=q)


def ma2_layout(d, W, H, rng):
    _ma2_frame(d, W, H)
    d.rectangle((2, H * .07, W * .92, H * .3), fill=(90, 88, 80))
    for r in range(6):
        for c in range(14):
            dash(d, W * .02 + c * W * .064, H * (.085 + r * .036), W * .04, (230, 226, 200), 2)
    d.rectangle((2, H * .33, W * .66, H * .74), fill=(20, 22, 130))
    for r in range(9):
        dash(d, W * .03, H * (.36 + r * .042), W * (.3 + .25 * rng.random()), (160, 170, 240), 2)
    x, y, r = W * .8, H * .55, H * .14
    for i in range(24):
        t = i / 24 * 2 * math.pi
        d.ellipse((x + math.cos(t) * r - 3, y + math.sin(t) * r - 3, x + math.cos(t) * r + 3, y + math.sin(t) * r + 3),
                  fill=(230, 60, 40) if i < 17 else (80, 30, 20))
    grid(d, W * .02, H * .78, W * .9, H * .9, 10, 1, lambda c, r: (48, 60, 64), 5)


def ma2_color(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(8, 8, 10))
    n = 40
    for i in range(n):
        t = i / n
        q = [(255, 40, 40), (255, 220, 30), (40, 220, 60), (30, 200, 230), (50, 60, 240), (230, 50, 220), (255, 40, 40)]
        k = t * 6
        a, b = q[int(k)], q[int(k) + 1]
        f = k - int(k)
        d.rectangle((0, H * .58 * t, W * .1, H * .58 * (t + 1 / n) + 1), fill=tuple(int(a[j] + (b[j] - a[j]) * f) for j in range(3)))
    bars = [((90, 220, 190), .9), ((60, 180, 80), .7), None, ((40, 170, 220), .4), ((230, 40, 160), .5), ((245, 225, 40), .45),
            None, ((220, 30, 40), .2), ((40, 180, 70), .05), ((30, 60, 240), .85)]
    for i, b in enumerate(bars):
        if b:
            x = W * (.12 + i * .087)
            d.rectangle((x, H * .02, x + W * .07, H * .58), outline=(90, 90, 90), width=2)
            d.rectangle((x, H * (.58 - .56 * b[1]), x + W * .07, H * .58), fill=b[0])
    d.rectangle((0, H * .61, W, H * .65), fill=(50, 160, 140))
    grid(d, 2, H * .68, W, H * .98, 10, 2, lambda c, r: (46, 42, 36), 4)
    for r in range(2):
        for c in range(10):
            dash(d, W * (.02 + c * .1), H * (.74 + r * .15), W * .05, (230, 180, 90), 2)


def ma2_replay(d, W, H, rng):
    ma2_color(d, W, int(H * .62), rng)
    d.rectangle((0, H * .62, W, H), fill=(14, 14, 60))
    grid(d, 2, H * .66, W, H * .96, 6, 2, lambda c, r: (170, 40, 60) if c % 2 else (60, 60, 160), 5)


def ma2_npu(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(8, 8, 10))
    d.rectangle((0, 0, W, H * .1), fill=(232, 190, 40))
    d.text((W * .03, H * .05), "NPU", font=font(H * .08), fill=(20, 20, 20), anchor="lm")
    for i in range(8):
        y = H * (.16 + i * .095)
        dash(d, W * .03, y + H * .03, W * .08, (225, 225, 230), 3)
        d.rectangle((W * .15, y, W * .78, y + H * .07), fill=(24, 26, 50))
        d.rectangle((W * .15, y, W * (.2 + .5 * rng.random()), y + H * .07), fill=(50, 90, 225))
    grid(d, W * .82, H * .16, W * .98, H * .9, 1, 4, lambda c, r: (232, 190, 40) if r == 0 else (52, 52, 58), 5)


def ma_nsp_lcd(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(120, 200, 70))
    for i, line in enumerate(("MA Lighting   NSP", "DMX 1-4   Link OK")):
        d.text((W * .04, H * (.28 + i * .46)), line, font=font(H * .38), fill=(20, 50, 16), anchor="lm")


# ---- grandMA3 -----------------------------------------------------------------------------
def _ma3_frame(d, W, H):
    d.rectangle((0, 0, W, H), fill=(14, 15, 18))
    d.rectangle((0, 0, W * .045, H), fill=(24, 26, 31))
    for i in range(8):
        dash(d, W * .012, H * (.05 + i * .11), W * .02, (120, 130, 145), 4)
    d.rectangle((W * .05, 0, W, H * .05), fill=(34, 36, 43))
    dash(d, W * .06, H * .02, W * .12, (210, 215, 225), 3)
    d.rectangle((W * .05, H * .93, W, H), fill=(30, 32, 38))
    dash(d, W * .07, H * .96, W * .16, (235, 200, 60), 3)
    d.rectangle((W * .95, H * .07, W, H * .92), fill=(26, 28, 33))
    for i in range(7):
        dash(d, W * .96, H * (.1 + i * .115), W * .025, (150, 155, 165), 3)


def ma3_stage(d, W, H, rng):
    _ma3_frame(d, W, H)
    x0, y0, x1, y1 = W * .06, H * .07, W * .6, H * .92
    d.rectangle((x0, y0, x1, y1), fill=(10, 8, 22))
    d.rectangle((x0, y1 - H * .16, x1, y1), fill=(70, 30, 90))
    cx = (x0 + x1) / 2
    for i in range(9):
        t = (i - 4) / 4
        bx = cx + t * (x1 - x0) * .36
        tx = cx + t * (x1 - x0) * .12
        col = [(60, 60, 250), (250, 60, 120), (120, 60, 250)][i % 3]
        for k, f in ((1.0, .45), (.5, .9)):
            w = (x1 - x0) * .05 * k
            d.polygon([(tx - 2, y0 + H * .08), (tx + 2, y0 + H * .08), (bx + w, y1 - H * .06), (bx - w, y1 - H * .06)], fill=mul(col, f))
    for i in range(9):
        d.ellipse((cx + (i - 4) / 4 * (x1 - x0) * .12 - 4, y0 + H * .06, cx + (i - 4) / 4 * (x1 - x0) * .12 + 4, y0 + H * .06 + 8), fill=(250, 250, 250))
    d.rectangle((x0, y0, x1, y1), outline=(235, 235, 235), width=2)
    for r in range(2):
        for c in range(9):
            d.rectangle((W * (.62 + c * .036), H * (.08 + r * .21), W * (.65 + c * .036), H * (.27 + r * .21)), fill=(52, 54, 60))
    for r in range(12):
        dash(d, W * .63, H * (.54 + r * .03), W * (.1 + .18 * rng.random()), (150, 155, 165), 2)


def ma3_sequence(d, W, H, rng):
    _ma3_frame(d, W, H)
    d.rectangle((W * .06, H * .07, W * .56, H * .92), fill=(20, 21, 25))
    for r in range(18):
        y = H * (.1 + r * .045)
        if r == 6:
            d.rectangle((W * .06, y - 4, W * .56, y + 8), fill=(40, 110, 60))
        dash(d, W * .07, y, W * .03, (235, 200, 60), 3)
        dash(d, W * .12, y, W * (.06 + .08 * rng.random()), (220, 224, 232), 3)
        for c in range(6):
            if rng.random() < .8:
                dash(d, W * (.29 + c * .045), y, W * .028, (130, 136, 150), 3)
    grid(d, W * .58, H * .07, W * .94, H * .3, 8, 3, lambda c, r: (70, 74, 84) if rng.random() < .6 else (32, 34, 40), 4)
    d.rectangle((W * .58, H * .33, W * .94, H * .92), fill=(6, 6, 8))
    for c in range(3):
        for r in range(9):
            dash(d, W * (.6 + c * .12), H * (.36 + r * .06), W * .07, (200, 190, 90), 2)


def ma3_pools(d, W, H, rng):
    _ma3_frame(d, W, H)

    def grp(c, r):
        return (44, 48, 60)
    grid(d, W * .06, H * .07, W * .32, H * .92, 4, 8, grp, 4)
    for r in range(8):
        for c in range(4):
            if rng.random() < .75:
                x, y = W * (.085 + c * .065), H * (.1 + r * .106)
                col = [(60, 90, 240), (240, 210, 50), (80, 210, 80), (240, 130, 40)][(r // 2) % 4]
                d.ellipse((x, y, x + H * .05, y + H * .05), fill=col)
    for r, col in enumerate([(40, 70, 220), (60, 150, 60), (200, 200, 50)]):
        grid(d, W * .34, H * (.07 + r * .11), W * .68, H * (.17 + r * .11), 6, 1, lambda c, _r: col, 4)
    for r in range(3):
        for c in range(5):
            x, y = W * (.71 + c * .047), H * (.08 + r * .11)
            d.ellipse((x, y, x + H * .075, y + H * .075), fill=POOL[(c + r * 3) % 9])
    d.rectangle((W * .34, H * .42, W * .94, H * .92), fill=(7, 8, 10))
    for c in range(10):
        d.line((W * (.36 + c * .058), H * .45, W * (.36 + c * .058), H * .6), fill=(120, 200, 60), width=3)
    d.rectangle((W * .68, H * .62, W * .93, H * .9), outline=(220, 220, 225), width=2)


def ma3_seq_pools(d, W, H, rng):
    """Compact XT style: a sheet on top with the playback bar under it."""
    ma3_sequence(d, W, int(H * .78), rng)
    d.rectangle((0, H * .78, W, H), fill=(16, 17, 20))
    _bar(d, 0, H * .79, W, H * .97, 15, rng)


def ma3_pool_enc(d, W, H, rng):
    ma3_pools(d, W, int(H * .78), rng)
    d.rectangle((0, H * .78, W, H), fill=(18, 19, 23))
    grid(d, W * .02, H * .8, W * .98, H * .85, 8, 1, lambda c, r: (70, 74, 84), 6)
    for i in range(5):
        x = W * (.1 + i * .195)
        d.ellipse((x - H * .03, H * .88, x + H * .03, H * .94), outline=(220, 220, 225), width=3)
        dash(d, x - W * .03, H * .96, W * .06, (235, 200, 60), 3)


def _bar(d, x0, y0, x1, y1, n, rng):
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * w
        kind = rng.random()
        d.rectangle((x + 1, y0, x + w - 2, y1), fill=(30, 32, 37))
        if kind < .6:
            d.rectangle((x + 1, y0, x + w - 2, y0 + (y1 - y0) * .2), fill=rng.choice([(50, 140, 60), (60, 90, 200), (150, 130, 40), (70, 74, 84)]))
            dash(d, x + w * .15, y0 + (y1 - y0) * .45, w * .6, (220, 224, 230), 2)
            dash(d, x + w * .15, y0 + (y1 - y0) * .65, w * .4, (235, 200, 60), 2)


def ma3_letterbox(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(12, 13, 15))
    _bar(d, W * .01, H * .06, W * .9, H * .46, 15, rng)
    _bar(d, W * .01, H * .52, W * .9, H * .94, 15, rng)
    d.rectangle((W * .12, H * .06, W * .17, H * .94), fill=(30, 50, 235))
    grid(d, W * .915, H * .06, W * .99, H * .94, 1, 4, lambda c, r: (80, 84, 94), 5)


def ma3_encoderbar(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(16, 17, 20))
    grid(d, W * .01, H * .06, W * .99, H * .26, 9, 1, lambda c, r: (200, 170, 50) if c == 1 else (62, 66, 76), 5)
    d.rectangle((W * .01, H * .32, W * .99, H * .36), fill=(90, 180, 80))
    for i in range(5):
        x = W * (.1 + i * .2)
        d.ellipse((x - H * .13, H * .48, x + H * .13, H * .74), outline=(235, 235, 240), width=3)
        dash(d, x - W * .04, H * .84, W * .08, (200, 205, 215), 3)


def ma3_colorfaders(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(22, 32, 42))
    d.rectangle((0, 0, W, H * .1), fill=(60, 74, 88))
    for i, (c, h) in enumerate([((230, 40, 40), .5), ((60, 210, 70), .6), ((50, 90, 240), .72), ((235, 235, 235), .3), ((240, 200, 60), .42),
                                ((220, 120, 220), .5), ((120, 220, 230), .25)]):
        x = W * (.05 + i * .13)
        d.rectangle((x, H * .18, x + W * .1, H * .86), fill=(12, 16, 20))
        d.rectangle((x, H * (.86 - .66 * h), x + W * .1, H * .86), fill=c)
    grid(d, W * .02, H * .9, W * .98, H * .99, 7, 1, lambda c, r: (80, 100, 120), 4)


def ma3_cie(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(20, 28, 36))
    d.rectangle((0, 0, W, H * .1), fill=(60, 74, 88))
    a, b, c = (W * .12, H * .16), (W * .72, H * .62), (W * .22, H * .92)
    n = 26
    for i in range(n):
        for j in range(n - i):
            s, t = i / n, j / n
            r = 1 - s - t
            p = [a[k] * r + b[k] * s + c[k] * t for k in (0, 1)]
            m = max(r, s, t, .01)
            d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=(int(255 * s / m), int(235 * r / m), int(255 * t / m)))
    d.rectangle((W * .86, H * .16, W * .94, H * .9), fill=(225, 225, 225))
    d.rectangle((W * .76, H * .16, W * .83, H * .5), fill=(110, 120, 130))


def ma3_rack(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(190, 205, 222))
    d.rectangle((0, 0, W, H * .09), fill=(60, 84, 110))
    grid(d, W * .03, H * .13, W * .8, H * .44, 7, 4, lambda c, r: (70, 100, 140), 5)
    grid(d, W * .03, H * .5, W * .8, H * .84, 7, 4, lambda c, r: (245, 248, 252) if c % 3 else (110, 140, 180), 5)
    grid(d, W * .83, H * .13, W * .98, H * .84, 1, 5, lambda c, r: (240, 244, 250), 6)
    d.rectangle((0, H * .88, W, H), fill=(70, 94, 120))


# ---- rear panels --------------------------------------------------------------------------
METAL = (92, 93, 96)


def xlr(p, a, b, r=11, pins=5, shell=(24, 24, 26)):
    p.rect(a - r * 1.1, b - r * 1.25, r * 2.2, r * 2.5, (38, 38, 40), 2, outline=(70, 70, 72), lw=.6)
    p.circle(a, b, r * .88, METAL)
    p.circle(a, b, r * .72, shell)
    for i in range(pins):
        t = math.pi * (0.15 + 1.7 * i / max(1, pins - 1)) - math.pi / 2
        p.circle(a + math.cos(t) * r * .4, b + math.sin(t) * r * .4, r * .12, (210, 180, 90))


def dsub(p, a, b, w=34, col=(150, 152, 156)):
    p.rect(a - w / 2, b - 5, w, 10, col, 3)
    p.rect(a - w / 2 + 3, b - 3, w - 6, 6, (30, 40, 90) if col[0] > 160 else (30, 30, 32), 2)
    p.circle(a - w / 2 - 4, b, 2, (170, 170, 172))
    p.circle(a + w / 2 + 4, b, 2, (170, 170, 172))


def ether(p, a, b, n=2):
    for i in range(n):
        p.rect(a + i * 24 - 11, b - 12, 22, 24, (30, 30, 32), 2, outline=(80, 80, 82), lw=.7)
        p.rect(a + i * 24 - 6, b - 5, 12, 10, (8, 8, 9))
        p.rect(a + i * 24 - 6, b + 2, 12, 1.5, (190, 160, 70))


def usb(p, a, b, n=2):
    for i in range(n):
        p.rect(a + i * 18 - 7, b - 3, 14, 6, (185, 186, 190))
        p.rect(a + i * 18 - 5.5, b - 1.8, 11, 2.2, (20, 20, 22))


def power(p, a, b, blue=False):
    if blue:
        p.circle(a, b, 13, (30, 30, 32))
        p.circle(a, b, 11.5, (40, 100, 215))
        p.circle(a, b, 7, (18, 40, 90))
    else:
        p.rect(a - 16, b - 13, 32, 26, (14, 14, 15), 2, outline=(70, 70, 72), lw=.8)
        for dx, dy in ((-6, -2), (6, -2), (0, 3)):
            p.rect(a + dx - 1, b + dy - 3, 2, 6, (190, 190, 192))
        p.rect(a + 22, b - 10, 13, 20, (190, 30, 30), 1)


def fan(p, a, b, r=30):
    p.circle(a, b, r, (12, 12, 13))
    for q in (1, .78, .56, .34):
        p.circle(a, b, r * q, None, outline=(140, 141, 144), lw=1.3)
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        p.line([(a, b), (a + math.cos(t) * r, b + math.sin(t) * r)], (140, 141, 144), 1.4)


def vents(p, a, b, w, h, pitch=7):
    n = int(w / pitch)
    for i in range(n):
        p.rect(a + i * pitch, b, pitch * .5, h, (10, 10, 11), 1)


def warning(p, a, b, col=(225, 225, 225)):
    p.rect(a - 30, b - 8, 60, 16, (14, 14, 15), 0, outline=col, lw=.8)
    p.text(a, b + 3.4, "CAUTION", 4.6, col)
    for i in range(2):
        p.line([(a - 25, b - 2 - i * 2.6), (a + 25, b - 2 - i * 2.6)], mul(col, .6), .8)


def rear(p, style):
    """Fits a believable connector row to the panel width."""
    W, m = p.W, p.L / 2
    if style == "ma1":
        power(p, 44, m)
        x = 100
        n = 6 if W > 600 else 2
        for i in range(n):
            xlr(p, x + i * 27, m, 10.5)
        x += n * 27 + 14
        dsub(p, x + 18, m + 9, 42, (206, 120, 160))
        dsub(p, x + 18, m - 10, 30)
        usb(p, x + 64, m + 9)
        dsub(p, x + 72, m - 10, 24, (170, 190, 215))
        if W > 560:
            warning(p, x + 150, m)
            ether(p, x + 206, m, 1)
            vents(p, x + 236, m - 18, W - x - 276, 34)
    elif style == "ma2":
        x = W - 46
        power(p, x, m - 6, True)
        p.rect(x - 8, m + 14, 16, 12, (20, 20, 22), 1, outline=(90, 90, 92), lw=.8)
        for i in range(6):
            xlr(p, x - 46 - i * 26, m + 12, 10)
        ether(p, x - 60, m - 18, 2)
        dsub(p, x - 120, m - 18, 36, (200, 200, 204))
        dsub(p, x - 170, m - 18, 36, (200, 200, 204))
        warning(p, x - 250, m - 12)
        usb(p, x - 248, m + 12, 3)
        xlr(p, x - 310, m + 8, 10, 3)
        xlr(p, x - 336, m + 8, 10, 3)
        if W > 700:
            fan(p, 90, m, min(34, m * .85))
            vents(p, 150, m - 16, W - 620, 32)
    elif style == "ma3":
        x = W - 34
        p.rect(x - 8, m - 4, 16, 14, (190, 34, 40), 1)
        power(p, x - 30, m, False) if W < 300 else None
        for i in range(6 if W > 550 else 2):
            xlr(p, x - 34 - i * 25, m + 2, 10)
        y = x - 34 - (6 if W > 550 else 2) * 25
        p.circle(y - 8, m + 2, 11, METAL)
        p.circle(y - 8, m + 2, 8, (16, 16, 18))
        if W > 380:
            ether(p, y - 60, m + 2, 2)
            usb(p, y - 98, m + 6, 2)
            dsub(p, y - 92, m - 8, 30)
        if W > 550:
            xlr(p, y - 136, m + 2, 10, 3)
            xlr(p, y - 161, m + 2, 10, 3)
            for i in range(3):
                p.rect(y - 205 - i * 20, m - 2, 15, 8, (10, 10, 11), 1, outline=(100, 100, 102), lw=.6)
            warning(p, y - 290, m - 4) if W > 700 else None
        if W > 800:
            vents(p, 40, m - 14, W * .25, 28)
