"""Shared parts of the ETC consoles: chassis, screens and their artwork, key blocks, fader banks, rear connectors."""
import math
from contextlib import contextmanager

import art
from art import dash, grid
from lib import Console, font, mul
from models import qwerty

BLACK, DARK, WHITE = (30, 30, 32), (42, 43, 47), (236, 238, 242)
BRONZE = (104, 78, 52)
CHROME = (168, 172, 178)
KEY = dict(w=15, h=13.5, color=(44, 45, 48), legend=(214, 218, 226), H=5)
LIT = dict(w=15, h=11, color=(206, 210, 216), legend=(50, 52, 58), H=4)  # keys that glow white
CAP = dict(cap=(13, 22), color=(48, 48, 51), mark=(235, 235, 235))


def console(cid, name, W, D, seed, tex=None):
    """An ETC console; its texture is as small as its controls stay readable on."""
    tex = tex or ((512, 512) if W <= 620 else (1024, 512))
    density = max(.95, W / (450 if tex[0] == 512 else 860))
    return Console("etc_" + cid, "ETC " + name, W, D, density, tex=tex, seed=seed)


# ---- chassis -------------------------------------------------------------------------------
def desk(c, hf, hr, rest, color, top=None, rest_color=None, w1=None, u0=0, u1=None, cheek=0, cheek_color=None,
         up=5, base=12, trays=(), feet=True, slide=112):
    """Wedge with an arm rest and optional side cheeks; returns the control panel.

    hf and hr are the heights at the front and the rear of the panel. trays are pull-out drawers
    under the arm rest: (u0, u1, holds a keyboard).
    """
    w1, u1 = w1 or c.D, c.W if u1 is None else u1
    rc = rest_color or mul(color, 1.15)
    a, b = u0 + cheek, u1 - cheek
    c.extrude([(rest, base), (w1, base), (w1, hr), (rest, hf)], a, b, [mul(color, f) for f in (.8, .75, 1, .8)], skip=(2,), steps=5)
    if rest:
        rb = 48 if trays else base
        drop = min(24, (hf - rb) * .5)
        prof = [(0, rb), (rest, rb), (rest, hf), (rest * .5, hf - 1.5), (rest * .16, hf - drop * .4), (0, hf - drop)]
        c.extrude(prof, a, b, [mul(rc, f) for f in (.7, .7, 1.05, 1.12, 1, .85)], skip=(1,), steps=3)
        x = a
        for i, (t0, t1, keyboard) in enumerate(trays):
            c.box(x, t0, base, 48, 3, rest, mul(rc, .7), shape=True)
            tray(c, i, t0, t1, keyboard, rest, base, rc, slide)
            x = t1
        if trays:
            c.box(x, b, base, 48, 3, rest, mul(rc, .7), shape=True)
    if cheek:
        cc = cheek_color or rc
        prof = [(0, base), (w1, base), (w1, hr + up), (max(rest, 30) * .7, hf + up), (0, hf - 12)]
        for x in (u0, u1 - cheek):
            c.extrude(prof, x, x + cheek, [mul(cc, f) for f in (.95, .8, 1.2, 1.1, .9)], steps=4)
    if feet:
        c.feet(u0 + 45, u1 - 45, max(rest, 40) + 20, w1 - 40, base + 1)
    return c.panel(a, b, (rest, hf), (w1, hr), top or color)


def tray(c, i, u0, u1, keyboard, rest, base, color, slide):
    """Drawer under the arm rest: shut it shows only its front, open it holds a keyboard or nothing."""
    c.drawers.append((u0, u1))
    a, b = u0 + 1, u1 - 1
    c.layer = (i, False)
    c.box(a, b, base + 2, 46, 1, rest, mul(color, .55), shape=True)
    c.layer = (i, True)
    s = -slide
    c.box(a, b, base + 2, 20, s, rest, mul(color, .55), shape=True)
    c.box(a, b, 20, 42, s, s + 7, mul(color, .85), shape=True)
    for x in (a, b - 6):
        c.box(x, x + 6, 20, 42, s + 7, rest, mul(color, .7), shape=True)
    t = c.panel(a + 6, b - 6, (s + 7, 21), (rest, 21), (20, 20, 22), edge=False)
    if keyboard:
        qwerty(t, 6, 5, t.W - 12, slide - 14, (36, 36, 39), (222, 224, 230))
    c.layer = None


def screen_wing(c, u0, u1, w, v, top, ang, color, face=None, th=26):
    """Monitor housing standing on the desk from (w, v) up to height top; returns its front."""
    t = math.radians(ang)
    L = (top - v) / math.sin(t)
    a, b = w + math.cos(t) * L, top
    nx, ny = math.sin(t) * th, -math.cos(t) * th
    c.extrude([(w, v), (a, b), (a + nx, b + ny), (w + nx, v + ny)], u0 + .6, u1 - .6, mul(color, .85), skip=(0,), steps=5)  # clear of the desk's side planes
    return c.panel(u0, u1, (w, v), (a, b), face or color)


def props(c, us, w, v, w2, v2, color=(28, 28, 30)):
    """Legs that hold a monitor housing up from behind."""
    for u in us:
        c.extrude([(w, v), (w + 34, v), (w2 + 16, v2), (w2, v2)], u - 11, u + 11, color, shape=False)


def monitor(c, u, w, v, sw, sh, draw, lean=78, color=(36, 36, 38), post=None):
    """Separate flat monitor whose lower edge is centred on u at (w, v)."""
    s = screen_wing(c, u - sw / 2 - 11, u + sw / 2 + 11, w, v, v + (sh + 22) * math.sin(math.radians(lean)), lean, color, th=18)
    s.screen(11, 11, sw, sh, draw, 3, max(1.2, c.density * 1.05))
    if post is not None:
        c.box(u - 12, u + 12, post, v + sh * .4, w + 26, w + 40, mul(color, .8))
    return s


# ---- controls ------------------------------------------------------------------------------
def bank(p, a, b, n, pitch, length, below=1, above=0, K=KEY, group=5, gap=8, cap=CAP, pos=None, glow=None, led=None, ky=16.5, H=9):
    """Row of faders starting at a, slots from b to b + length, with key rows under and over them."""
    rng = p.c.rng
    k = dict(K, w=min(K["w"], pitch - 3))
    f = dict(cap, cap=(min(cap["cap"][0], pitch - 5), cap["cap"][1]))
    for i in range(n):
        x = a + i * pitch + (i // group) * gap if group else a + i * pitch
        if glow:
            p.rect(x - 4.5, b - 5, 9, length + 10, glow[(i // 2) % len(glow)], 2)
        p.fader(x, b, length, pos if pos is not None else rng.choice((0, 0, .1, .45, .7, .85, 1)), H=H, **f)
        for j in range(below):
            p.key(x, b - 22 - j * ky, led=led if j == 0 and rng.random() < .5 else None, **k)
        for j in range(above):
            p.key(x, b + length + 22 + j * ky, **k)


def eos_keypad(p, a, b, K=KEY, px=17, py=17, rows=(114, 131, 164)):
    """The Eos command keypad: blocks of three columns, five rows high, with function rows above (distances from b)."""
    for g in range(4):
        n = 3 if g < 3 else 2
        x = a + g * (3 * px + 13)
        p.keys(x, b, n, 5, px, py, **K)
        for r in rows:
            p.keys(x, b + r, n, 1, px, 1, **K)


@contextmanager
def lifted(p, h):
    """The same panel, h higher: for controls that sit on a pad."""
    at = p.at
    p.at = lambda a, b, z=0.0: at(a, b, z + h)
    try:
        yield p
    finally:
        del p.at


def lit_wheel(p, a, b, color=BRONZE, plate=None, length=56, w=19):
    """Level wheel, optionally on a plate that runs down into the arm rest."""
    if not plate:
        p.wheel(a, b, w, length, color, 14)
        return
    p.pad([(a - 27, 0), (a + 27, 0), (a + 27, b + 10), (a + 19, b + 16), (a - 19, b + 16), (a - 27, b + 10)], 2, plate, mul(plate, 1.15), 2)
    b -= 4
    with lifted(p, 2.5):
        x, y = w / 2 + 2, length / 2 + 2
        p.c.poly([p.at(a - x, b - y), p.at(a + x, b - y), p.at(a + x, b + y), p.at(a - x, b + y)], p.n, p.c.swatch((6, 6, 7)))
        p.wheel(a, b, w, length, color, 14)


def target_keys(p, a, b, n, color, pitch=20):
    """Column of screens with a key each, between an up and a down arrow."""
    p.rect(a - 13, b - 16, 26, (n + 1) * pitch + 12, (12, 12, 13), 2)
    for i in range(n + 2):
        y = b - 6 + i * pitch * .97
        end = i in (0, n + 1)
        col = (40, 41, 44) if end else mul(color, .75 + .25 * ((i * 7) % 3) / 2)
        q = [p.at(a + dx, y + dy, 2.2) for dx, dy in ((-10, -8), (10, -8), (10, 8), (-10, 8))]
        bt = [p.at(a + dx, y + dy, 0) for dx, dy in ((-11, -8.6), (11, -8.6), (11, 8.6), (-11, 8.6))]
        s = p.c.swatch(col)
        p.c.hull(bt, q, p.c.swatch((22, 22, 24)), s, glow=not end)


def display_key(p, a, b, w, h, colors):
    """Key with a lit two-part display in its top."""
    n = len(colors)
    p.rect(a - w / 2 - 2, b - h / 2 - 2, w + 4, h + 4, (10, 10, 11), 1)
    for i, col in enumerate(colors):
        x0, x1 = a - w / 2 + i * w / n, a - w / 2 + (i + 1) * w / n - .8
        q = [p.at(x0, b - h / 2, 2), p.at(x1, b - h / 2, 2), p.at(x1, b + h / 2, 2), p.at(x0, b + h / 2, 2)]
        p.c.poly(q, p.n, p.c.swatch(col), glow=True)


def scroll_wheels(p, a, b, colors, pitch=19.5):
    """Lit frames with a black thumb wheel in each."""
    for i, col in enumerate(colors):
        x = a + i * pitch
        q = [p.at(x + dx, b + dy, .7) for dx, dy in ((-7, -15), (7, -15), (7, 15), (-7, 15))]
        p.c.poly(q, p.n, p.c.swatch(col), glow=True)
        with lifted(p, 1.2):
            p.wheel(x, b, 8, 24, (34, 34, 36), 6)


def encoders(p, xs, b, r, color, H=15, dimple=None):
    for x in xs:
        p.knob(x, b, r, H, color, dimple, 20)


def logo(p, a, b, s=1.0, color=WHITE):
    """ETC's name with its dotted globe."""
    for i in range(4):
        for j in range(5):
            if (i, j) not in ((0, 0), (0, 4)):
                p.circle(a - 15 * s + i * 3.4 * s, b - 6.6 * s + j * 3.3 * s, (.7 + i * .25) * s, color)
    p.text(a + 9 * s, b, "ETC", 10 * s, color)


# ---- rear ----------------------------------------------------------------------------------
def _din(p, a, m):
    p.circle(a + 9, m, 9, (150, 152, 156))
    p.circle(a + 9, m, 7.4, (16, 16, 18))


def _dp(p, a, m):
    for b in (m - 8, m + 4):
        p.rect(a, b, 18, 6, (150, 152, 156), 1)
        p.rect(a + 1.5, b + 1.2, 15, 3.4, (12, 12, 13))


def _usb(p, a, m):
    for b in (m - 6, m + 6):
        art.usb(p, a + 7, b, 1)


def _true1(p, a, m):
    for x in (a + 12, a + 38):
        p.circle(x, m, 12, (18, 18, 20), outline=(96, 97, 100), lw=1)
        p.circle(x, m, 7, (58, 60, 64))


def _fan(p, a, m):
    art.fan(p, a + 27, m, min(27, m * .82))


JACKS = {  # name: (width, draw(panel, left edge, middle))
    "iec": (52, lambda p, a, m: art.power(p, a + 16, m)),
    "true1": (50, _true1),
    "eth": (22, lambda p, a, m: art.ether(p, a + 11, m, 1)),
    "usb": (14, _usb),
    "dmx": (23, lambda p, a, m: art.xlr(p, a + 11.5, m, 10)),
    "xlr3": (23, lambda p, a, m: art.xlr(p, a + 11.5, m, 10, 3)),
    "din": (18, _din),
    "dp": (18, _dp),
    "vga": (34, lambda p, a, m: art.dsub(p, a + 17, m, 24, (60, 90, 190))),
    "db25": (52, lambda p, a, m: art.dsub(p, a + 26, m, 42)),
    "db9": (34, lambda p, a, m: art.dsub(p, a + 17, m, 24)),
    "bnc": (14, lambda p, a, m: (p.circle(a + 7, m, 7, (176, 178, 182)), p.circle(a + 7, m, 4, (30, 30, 32)))),
    "fan": (54, _fan),
    "vent": (90, lambda p, a, m: art.vents(p, a, m * .5, 90, m, 6)),
    "label": (60, lambda p, a, m: art.warning(p, a + 30, m)),
    "logo": (40, lambda p, a, m: logo(p, a + 21, m, 1.0)),
}


def jacks(p, spec):
    """Spreads connectors over a rear panel; "dmx*4" repeats one, and what does not fit is left out."""
    items = []
    for word in spec.split():
        name, _, n = word.partition("*")
        items += [name] * int(n or 1)
    while sum(JACKS[i][0] + 3 for i in items) > p.W - 16:
        items.pop()
    m = p.L / 2
    space = (p.W - 16 - sum(JACKS[i][0] for i in items)) / max(1, len(items))
    space = min(space, 16)
    x = 14
    for i, name in enumerate(items):
        w, draw = JACKS[name]
        draw(p, x, m)
        same = i + 1 < len(items) and items[i + 1] == name
        x += w + (min(3, space) if same else space)


def rear(c, spec, h, color, w=None, base=16, inset=10):
    r = c.rear_panel(inset, c.W - inset, (w or c.D) + .9, base, h, color)
    jacks(r, spec)
    return r


# ---- screen artwork, drawn from scratch ----------------------------------------------------
GOLD = (214, 160, 40)


def eos_live(d, W, H, rng):
    """Channel grid over a cue list."""
    d.rectangle((0, 0, W, H), fill=(6, 6, 8))
    for r in range(7):
        for c in range(16):
            x, y = W * (.02 + c * .06), H * (.05 + r * .085)
            on = rng.random()
            d.rectangle((x, y, x + W * .052, y + H * .07), fill=(24, 25, 30))
            dash(d, x + 3, y + 3, W * .02, (150, 152, 160), 2)
            if on < .55:
                dash(d, x + 3, y + H * .04, W * .032, (70, 200, 220) if on < .3 else (225, 90, 200) if on < .42 else GOLD, 3)
    d.line((0, H * .67, W, H * .67), fill=GOLD, width=2)
    for r in range(6):
        y = H * (.7 + r * .037)
        if r == 2:
            d.rectangle((W * .02, y - 3, W * .7, y + 6), fill=(110, 78, 14))
        for c in range(7):
            dash(d, W * (.03 + c * .095), y, W * (.02 + .045 * rng.random()), (200, 202, 210), 2)
    dash(d, W * .02, H * .955, W * .4, (240, 190, 60), 4)


def eos_magic(d, W, H, rng):
    """Direct selects beside a colour field."""
    d.rectangle((0, 0, W, H), fill=(8, 8, 11))
    n = 24
    for i in range(n):
        for j in range(n - i):
            s, t = i / n, j / n
            r = 1 - s - t
            x, y = W * (.03 + .27 * s + .06 * t), H * (.12 + .6 * r + .3 * s)
            m = max(r, s, t)
            d.ellipse((x - 7, y - 9, x + 7, y + 9), fill=(int(240 * s / m), int(240 * r / m), int(240 * t / m)))
    cols = [(200, 50, 40), (230, 120, 30), (220, 200, 60), (50, 150, 70), (40, 110, 200), (120, 70, 190), (190, 70, 140), (130, 134, 144)]
    grid(d, W * .38, H * .05, W * .7, H * .86, 6, 11, lambda c, r: cols[(c // 2 + r // 2 * 3) % 8], 4)
    d.rectangle((W * .73, H * .05, W * .98, H * .86), fill=(3, 3, 5))
    for k, col in enumerate(((230, 60, 60), (70, 210, 90), (70, 110, 240), (240, 200, 90))):
        pts = [(W * (.74 + i * .0115), H * (.82 - .6 * math.exp(-((i - 4 - k * 4) / 2.2) ** 2))) for i in range(21)]
        d.line(pts, fill=col, width=3)
    d.line((0, H * .9, W, H * .9), fill=GOLD, width=2)
    dash(d, W * .02, H * .94, W * .3, (240, 190, 60), 4)


def eos_stage(d, W, H, rng):
    """Beams over a stage, with target buttons down the side."""
    d.rectangle((0, 0, W, H), fill=(5, 5, 12))
    for i in range(5):
        x = W * (.3 + i * .14)
        d.polygon([(x, 0), (x + W * .03, 0), (W * (.5 + (i - 2) * .02) + W * .12, H * .6), (W * (.5 + (i - 2) * .16), H * .6)],
                  fill=(20, 90 + i * 12, 120 + i * 14))
    d.rectangle((W * .24, H * .56, W * .92, H * .74), fill=(70, 40, 170))
    d.rectangle((W * .3, H * .62, W * .86, H * .72), fill=(120, 90, 230))
    for i in range(8):
        d.rectangle((W * .02, H * (.06 + i * .1), W * .15, H * (.13 + i * .1)), fill=(36, 60, 190))
        dash(d, W * .05, H * (.09 + i * .1), W * .06, (220, 226, 250), 3)
    d.line((0, H * .9, W, H * .9), fill=GOLD, width=2)
    grid(d, W * .02, H * .93, W * .98, H * .98, 14, 1, lambda c, r: (52, 54, 60), 6)


def eos_softkeys(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(8, 14, 18))
    grid(d, 4, 4, W, H * .82, 5, 3, lambda c, r: (54, 132, 160) if r < 2 else (34, 84, 108), 5)
    for r in range(3):
        for c in range(5):
            dash(d, W * (.05 + c * .197), H * (.12 + r * .27), W * .1, (220, 238, 244), 3)
    dash(d, W * .04, H * .9, W * .4, GOLD, 3)


def eos_encoder(d, W, H, rng):
    """Portrait touchscreen beside the encoders."""
    d.rectangle((0, 0, W, H), fill=(10, 11, 14))
    grid(d, W * .03, H * .04, W * .24, H * .94, 1, 10, lambda c, r: [(60, 64, 72), (30, 110, 170), (40, 140, 80), (150, 60, 60)][r * 3 % 4], 4)
    d.ellipse((W * .36, H * .1, W * .7, H * .1 + W * .34), fill=(196, 214, 250))
    grid(d, W * .32, H * .36, W * .97, H * .62, 4, 4, lambda c, r: (46, 48, 56), 5)
    grid(d, W * .32, H * .68, W * .97, H * .94, 3, 3, lambda c, r: (62, 66, 76) if (c + r) % 2 else (36, 38, 45), 5)


def eos_bay(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(8, 8, 10))
    head = rng.choice([[(40, 170, 90)], [(210, 190, 60)], [(200, 60, 50)], [(60, 110, 210)]])[0]
    for i in range(5):
        x = W * (.02 + i * .196)
        d.rectangle((x, H * .06, x + W * .18, H * .3), fill=head if i != 2 else (90, 92, 100))
        for r in range(4):
            dash(d, x + 4, H * (.4 + r * .13), W * (.06 + .08 * rng.random()), (214, 218, 226), 3)


def blue_strip(d, W, H, rng):
    """Backlit label strip between fader rows."""
    d.rectangle((0, 0, W, H), fill=(34, 74, 190))
    for i in range(10):
        dash(d, W * (.02 + i * .098), H * .25, W * .05, (225, 236, 255), 3)
        dash(d, W * (.02 + i * .098), H * .62, W * .035, (190, 210, 250), 3)


def pale_lcd(d, W, H, rng):
    d.rectangle((0, 0, W, H), fill=(112, 172, 178))
    for r in range(3):
        for c in range(4):
            dash(d, W * (.04 + c * .24), H * (.18 + r * .28), W * .15, (22, 44, 52), 4)


def congo_screen(d, W, H, rng):
    """Dark blue desktop with yellow title bars, as on Congo and Cobalt."""
    d.rectangle((0, 0, W, H), fill=(14, 22, 44))
    d.rectangle((0, 0, W, H * .05), fill=(30, 40, 96))
    d.rectangle((W * .02, H * .08, W * .66, H * .13), fill=(200, 150, 30))
    for r in range(9):
        for c in range(10):
            col = rng.choice([(210, 190, 80), (200, 70, 50), (80, 170, 90), (36, 46, 76), (36, 46, 76)])
            x, y = W * (.03 + c * .062), H * (.17 + r * .062)
            d.ellipse((x, y, x + H * .035, y + H * .035), fill=col)
    d.rectangle((W * .69, H * .08, W * .98, H * .72), fill=(20, 60, 84))
    for r in range(12):
        dash(d, W * .71, H * (.12 + r * .048), W * (.08 + .14 * rng.random()), (190, 220, 226), 3)
    grid(d, W * .02, H * .77, W * .98, H * .94, 12, 2, lambda c, r: (44, 104, 110) if r else (170, 130, 40), 4)


def hog_dash(d, W, H, rng):
    """Hog OS dashboard: a dark key grid over the masters."""
    d.rectangle((0, 0, W, H), fill=(26, 27, 30))
    d.rectangle((0, 0, W * .06, H), fill=(16, 17, 19))
    d.rectangle((0, 0, W * .06, H * .1), fill=(40, 170, 220))
    d.rectangle((W * .08, H * .02, W * .2, H * .1), fill=(40, 170, 220))
    for r in range(4):
        d.line((W * .06, H * (.14 + r * .12), W, H * (.14 + r * .12)), fill=(58, 60, 66), width=2)
        for c in range(8):
            if rng.random() < .5:
                dash(d, W * (.09 + c * .11), H * (.18 + r * .12), W * .05, (210, 214, 220), 3)
    cols = [(220, 50, 50), (60, 190, 90), (220, 50, 50), (70, 130, 230), (170, 80, 220)]
    for c in range(10):
        x = W * (.08 + c * .091)
        d.rectangle((x, H * .66, x + W * .08, H * .95), fill=(12, 12, 14), outline=cols[c * 3 % 5], width=3)
        dash(d, x + W * .012, H * .72, W * .05, (232, 234, 238), 3)
        dash(d, x + W * .012, H * .8, W * .035, (232, 234, 238), 3)


def hog_main(d, W, H, rng):
    """Hog OS desktop with a colour directory."""
    d.rectangle((0, 0, W, H), fill=(18, 19, 22))
    d.rectangle((0, 0, W, H * .045), fill=(44, 46, 52))
    for c in range(14):
        h = c / 14 * 6
        i, f = int(h), h - int(h)
        col = [(1, f, 0), (1 - f, 1, 0), (0, 1, f), (0, 1 - f, 1), (f, 0, 1), (1, 0, 1 - f)][i]
        for r in range(9):
            t = r / 11
            d.rectangle((W * (.08 + c * .04), H * (.07 + r * .062), W * (.117 + c * .04), H * (.127 + r * .062)),
                        fill=tuple(int(255 * (x * (1 - t) + t)) for x in col))
    for r in range(9):
        dash(d, W * .015, H * (.1 + r * .062), W * .045, (210, 214, 220), 3)
    d.rectangle((W * .66, H * .07, W * .98, H * .6), fill=(28, 30, 40))
    grid(d, W * .68, H * .1, W * .97, H * .34, 5, 3, lambda c, r: (66, 70, 84) if (c + r) % 3 else (150, 70, 200), 5)
    grid(d, W * .68, H * .38, W * .97, H * .58, 6, 4, lambda c, r: (40, 60, 150), 4)
    grid(d, W * .08, H * .67, W * .98, H * .78, 10, 1, lambda c, r: (90, 30, 34), 6)
    d.rectangle((0, H * .82, W, H), fill=(10, 10, 12))
    grid(d, W * .08, H * .85, W * .9, H * .97, 10, 1, lambda c, r: [(200, 50, 50), (60, 180, 90), (210, 120, 40)][c % 3], 8)


def hog4_screen(d, W, H, rng):
    """Hog 4 OS: steel blue directory windows."""
    d.rectangle((0, 0, W, H), fill=(34, 40, 50))
    d.rectangle((0, 0, W, H * .06), fill=(72, 84, 104))
    for x0, x1 in ((.02, .48), (.52, .98)):
        d.rectangle((W * x0, H * .1, W * x1, H * .52), fill=(74, 92, 124))
        d.rectangle((W * x0, H * .1, W * x1, H * .15), fill=(120, 142, 178))
        grid(d, W * (x0 + .01), H * .17, W * (x1 - .01), H * .5, 7, 5, lambda c, r: (182, 200, 226) if rng.random() < .45 else (96, 116, 150), 4)
    d.rectangle((W * .02, H * .56, W * .98, H * .8), fill=(20, 24, 30))
    for r in range(5):
        for c in range(10):
            dash(d, W * (.04 + c * .094), H * (.59 + r * .042), W * .05, (200, 208, 220), 2)
    grid(d, W * .02, H * .84, W * .98, H * .97, 12, 1, lambda c, r: (132, 40, 44) if c == 3 else (62, 72, 92), 6)


def color_touch(d, W, H, rng):
    """ColorSource touchscreen: a colour picker and tiles."""
    d.rectangle((0, 0, W, H), fill=(16, 17, 21))
    d.rectangle((0, 0, W, H * .12), fill=(44, 46, 54))
    dash(d, W * .04, H * .05, W * .2, (230, 232, 238), 4)
    n = 16
    for i in range(n):
        t = 2 * math.pi * i / n
        h = i / n * 6
        k, f = int(h), h - int(h)
        col = [(1, f, 0), (1 - f, 1, 0), (0, 1, f), (0, 1 - f, 1), (f, 0, 1), (1, 0, 1 - f)][k]
        x, y, r = W * .27 + math.cos(t) * H * .26, H * .53 + math.sin(t) * H * .26, H * .075
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(255 * v) for v in col))
    grid(d, W * .54, H * .2, W * .97, H * .84, 3, 4, lambda c, r: [(200, 60, 60), (60, 150, 210), (230, 180, 50), (110, 80, 200)][(c + r * 2) % 4], 7)
    grid(d, W * .03, H * .88, W * .97, H * .97, 6, 1, lambda c, r: (58, 60, 70), 6)


def text_crt(d, W, H, rng):
    """Text-mode channel display of the 1990s desks."""
    d.rectangle((0, 0, W, H), fill=(6, 10, 60))
    for r in range(8):
        for c in range(18):
            col = rng.choice([(90, 220, 230), (240, 230, 90), (230, 90, 200), (150, 160, 220)])
            dash(d, W * (.03 + c * .053), H * (.08 + r * .09), W * .035, col, 4)
    d.rectangle((0, H * .84, W, H), fill=(40, 90, 190))
    grid(d, W * .02, H * .87, W * .98, H * .97, 8, 1, lambda c, r: (214, 222, 240), 8)


def words(*lines, bg=(120, 190, 90), fg=(20, 42, 18)):
    """Character display with fixed text."""
    def draw(d, W, H, rng):
        d.rectangle((0, 0, W, H), fill=bg)
        for i, line in enumerate(lines):
            d.text((W * .05, H * (i + .5) / len(lines)), line, font=font(H * .62 / len(lines)), fill=fg, anchor="lm")
    return draw
