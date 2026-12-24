"""ETC's lighting consoles, wings and rack processors.

Overall sizes are ETC's published dimensions in millimetres. For the desks marked "estimated" ETC gives
no size any more; those are judged from photos.
"""
import math

import art
import etc_parts as ep
from etc_parts import (BLACK, BRONZE, CAP, CHROME, DARK, KEY, LIT, WHITE, bank, console, desk, display_key, encoders,
                       eos_keypad, jacks, lit_wheel, logo, monitor, props, rear, screen_wing, scroll_wheels, target_keys, words)
from lib import mul
from models import rack, rack_unit

# ---- Eos family: current -------------------------------------------------------------------
APEX = (27, 27, 29)
SHELL = (46, 49, 56)  # blue-grey arm rests and covers
HAPTIC = (66, 68, 74)
RING = [(230, 60, 200), (90, 150, 250), (150, 90, 240), (150, 90, 240), (70, 210, 120), (240, 200, 60), (240, 70, 60), (70, 130, 250), (70, 200, 240)]
BAY_LIGHTS = [[(70, 220, 150), (70, 220, 150), (230, 200, 70), (240, 90, 80), (240, 90, 80)], [(230, 220, 90)] * 5,
              [(240, 120, 120)] * 5, [(240, 120, 120), (240, 120, 120), (70, 230, 170), (240, 120, 120), (240, 120, 120)]]


def apex(model):
    W, H, bays = {"5": (864, 447, 1), "10": (1219, 447, 2), "20": (1422, 499, 4), "fp": (864, 180, 1)}[model]
    c = console("eos_apex_" + model, "Eos Apex " + model.upper(), W, 648, 100 + bays)
    R = lambda x: W - x  # the programming section is measured from the right edge
    trays = [(R(676), R(270), True)]
    if bays > 1:
        trays.insert(0, (R(1105 if bays == 2 else 1090), R(790), False))
    w1 = 452
    p = desk(c, 78, 126, 80, SHELL, APEX, w1=w1, trays=trays)
    k = dict(KEY, w=14, h=13)
    xs = [92] if bays == 1 else [146 + i * 153 for i in range(bays)]
    for i, m in enumerate(xs):
        a = m - 39
        scroll_wheels(p, a, 330, BAY_LIGHTS[i])
        p.screen(m - 58, 214, 116, 78, ep.eos_bay, 4, 1.2)
        p.keys(a, 196, 5, 1, 19.5, 1, **k)
        bank(p, a, 78, 5, 19.5, 88, below=2, K=k, ky=15)
    if bays > 1:
        target_keys(p, 50, 92, 8, (30, 170, 110) if bays == 4 else (190, 40, 70))
        target_keys(p, R(654), 92, 8, (120, 140, 190))
        target_keys(p, R(285), 92, 8, (40, 140, 220))
    m = R(716) if bays > 1 else R(646)
    p.text(m + 6, 334, "A P E X", 13, (150, 152, 158), False)
    p.keys(m - 13, 232, 2, 4, 26, 18, **dict(LIT, w=16, h=8))
    display_key(p, m, 196, 50, 20, [(230, 210, 70), (70, 170, 190)])
    for i in range(2):
        p.fader(m - 12 + i * 24, 84, 84, .92, H=9, **CAP)
    for i in range(2):
        p.key(m, 34 + i * 20, 36, 15, **{x: k[x] for x in ("color", "legend", "H")})
    # keypad under the softkey screen
    a = R(618)
    eos_keypad(p, a, 66, k, 16.5, 16.5, rows=(107, 137, 171))
    p.keys(a, 262, 3, 2, 16.5, 17, **k)
    p.screen(R(560), 262, 172, 64, ep.eos_softkeys, 5, 1.2)
    p.keys(R(372), 262, 4, 2, 16.5, 17, **k)
    p.keys(R(400), 192, 5, 1, 20, 1, **dict(LIT, w=14, h=7))
    p.keys(R(400), 158, 5, 1, 20, 1, **dict(LIT, w=14, h=7))
    lit_wheel(p, R(348), 96, (60, 62, 66), w=24, length=46)
    for i in range(9):
        p.mini_encoder(R(249), 74 + i * 26, RING[i], 7)
    p.keys(R(196), 318, 6, 2, 18, 17, **k)
    # encoder touchscreen with its six clear encoders
    p.rect(R(226), 16, 212, 292, (16, 16, 18), 8, outline=(52, 53, 58), lw=1)
    p.screen(R(218), 76, 140, 222, ep.eos_encoder, 3, 1.15)
    encoders(p, [R(40)], 272, 22, HAPTIC)
    encoders(p, [R(40)], 214, 22, HAPTIC)
    encoders(p, [R(40)], 156, 22, HAPTIC)
    encoders(p, [R(40)], 98, 22, HAPTIC)
    encoders(p, [R(190), R(130)], 42, 22, HAPTIC)
    # cover over the keyboard, and the logo on the arm rest
    q = c.panel(0, W, (9, 71), (40, 76.5), mul(SHELL, 1.05), density=2.4, edge=False)
    q.text(W - 80, 16, "eos", 17, (22, 23, 26))
    # rear deck
    v = 180 if model == "fp" else 150
    c.extrude([(w1, 12), (640, 12), (648, 24), (648, v - 22), (636, v), (w1 + 70, v), (w1, 126)], 0, W,
              [mul(SHELL, f) for f in (.5, .6, .7, .9, 1.05, .95, .8)], steps=5)
    rear(c, "iec fan label fan dp*3 usb*6 eth*4 logo fan xlr3", v - 24, (28, 29, 32), base=22)
    if model == "fp":
        t = c.panel(60, 260, (w1 + 78, v + .8), (w1 + 118, v + .8), (16, 16, 18))
        for i in range(10):
            display_key(t, 14 + i * 19, 20, 16, 22, [(60, 130, 220)])
        for u in (16, W - 16):
            c.cyl((u, v, 610), (0, 1, 0), 9, 14, (22, 22, 24), 10)
        return c
    lit = {"5": 1, "10": 2, "20": 2}[model]
    sw, sh = (598, 336) if model == "20" else (527, 296)
    s = screen_wing(c, 0, W, w1 + 24, 134, H, 71, SHELL, (34, 36, 41), th=34)
    props(c, (W * .2, W * .8), w1 + 90, 140, w1 + 116, 230)
    x0 = (W - lit * sw) / 2
    s.rect(x0 - 6, 6, lit * sw + 12, s.L - 12, (9, 9, 10), 3)
    for i in range(lit):
        s.screen(x0 + i * sw + 4, (s.L - sh) / 2 + 3, sw - 8, sh - 6, (ep.eos_live, ep.eos_stage)[i] if lit == 2 else ep.eos_magic, 2, 1.7)
    pitch = 19 if s.L < 370 else 21
    if x0 > 40:
        if model != "10":
            target_keys(s, x0 / 2, 36, 10, (200, 60, 40) if model == "20" else (120, 160, 200), pitch)
        target_keys(s, W - x0 / 2, 36, 10, (210, 40, 40), pitch)
    s.key(W - 18, s.L - 16, 12, 9, (30, 31, 34), None, 2)
    s.circle(W - 18, s.L - 34, 3, (60, 130, 250))
    return c


def eos_section(p, o, enc=BRONZE, white=True, wheel=BRONZE, plate=SHELL, keys=KEY, name=None, enc_r=20, name_color=(196, 198, 204)):
    """Main faders, keypad and wheels as laid out on the Ion Xe; 497 mm wide, starting at o."""
    f = p.L / 283
    B = lambda b: b * f
    k = dict(keys, w=14.5, h=13)
    p.key(o + 42, B(254), 32, 15, k["color"], k["legend"], 5)
    for i in range(2):
        p.rect(o + 28 + i * 27 - 3.4, B(102), 6.8, B(114), (120, 34, 26), 2)
        p.fader(o + 28 + i * 27, B(104), B(108), .95, H=9, **CAP)
    p.keys(o + 42, B(52), 1, 2, 1, 20, **dict(k, w=34, h=16))
    p.keys(o + 100, B(108), 2, 6, 27, 20 * f, **(dict(LIT, w=21) if white else dict(k, w=21, h=11)))
    if name:
        p.text(o + 116, B(248), name, 15, name_color, False)
    lit_wheel(p, o + 117, B(72), wheel, plate)
    if enc:
        encoders(p, [o + x for x in (198, 266, 334, 399)], B(244), enc_r, enc)
    eos_keypad(p, o + 182, B(41), k, 16.6, 17 * min(f, 1.06), rows=(114 * f, 131 * f, 164 * f - (7 if f < .95 else 0)))
    p.keys(o + 416, B(205), 4, 1, 17, 1, **k)
    p.keys(o + 416, B(158), 4, 2, 17, 18, **k)
    p.keys(o + 420, B(118), 3, 2, 24, 15, **(LIT if white else dict(k, h=11)))
    lit_wheel(p, o + 442, B(72), wheel, plate)
    p.circle(o + 468, B(246), 6, (150, 200, 235))


ION_REAR = "iec logo dp*2 eth*2 usb*3 bnc db9 dmx*4 xlr3"


def ion_xe(wide=False, wing=False):
    W = 744 if wide else 497
    cid, name = ("eos_programming_wing", "Eos Programming Wing") if wing else ("ion_xe_20", "Ion Xe 20") if wide else ("ion_xe", "Ion Xe")
    c = console(cid, name, W, 362, 110 + wide * 2 + wing, tex=None if wide else (512, 512))
    p = desk(c, 62, 92, 76, SHELL, BLACK, cheek=7, up=3)
    if wide:
        for b in (174, 36):
            bank(p, 26, b + 18, 10, 20, 58, below=1, K=dict(KEY, w=14, h=12), cap=dict(CAP, cap=(12, 18)))
        for i in range(2):
            p.screen(20 + i * 110, 134, 102, 16, ep.blue_strip, 3, 1)
        p.line([(244, 10), (244, 274)], (16, 16, 17), 1.4)
    eos_section(p, (247 if wide else 0) - 7, name="eos" if wing else "ion xe")
    rear(c, "usb*2 label logo" if wing else ION_REAR, 84, (26, 27, 30))
    return c


def gio_at_5():
    c = console("gio_at_5", "Gio @5", 641, 667, 114, tex=(1024, 512))
    body = (112, 100, 86)
    p = desk(c, 74, 116, 78, SHELL, body, w1=372, trays=[(190, 545, True)])
    p.keys(38, 262, 5, 1, 21, 1, **KEY)
    p.screen(32, 176, 98, 66, ep.eos_bay, 4, 1.1)
    bank(p, 38, 76, 5, 21, 78, below=2)
    eos_section(p, 144)
    c.extrude([(372, 12), (655, 12), (667, 24), (667, 112), (640, 150), (430, 150), (372, 116)], 0, 641,
              [mul(body, f) for f in (.4, .5, .6, .7, .85, .8, .8)], steps=5)
    s = screen_wing(c, 0, 641, 396, 140, 364, 72, body, th=26)
    props(c, (120, 520), 470, 140, 470, 230)
    s.screen(136, 12, 409, s.L - 24, ep.eos_magic, 9, 1.35)
    s.keys(58, 20, 2, 10, 32, 19.5, **dict(LIT, w=22))
    s.text(74, s.L - 12, "GIO @5", 11, (226, 222, 214))
    s.circle(612, s.L - 34, 5, (20, 20, 21), outline=(170, 168, 160), lw=1)
    rear(c, "iec dmx*4 db9 logo label dp*2 usb*4 eth*2 xlr3", 106, (44, 40, 36), base=24)
    return c


def element_2():
    c = console("element_2", "Element 2", 868, 362, 115)
    grey = (134, 148, 162)
    p = desk(c, 64, 98, 72, DARK, grey, cheek=9, up=4, cheek_color=DARK)
    k = dict(KEY, h=12)
    for b in (162, 34):
        for g in range(4):
            bank(p, 22 + g * 112, b + 6, 5, 20, 70, below=1, K=k, led=(250, 200, 50))
    eos_simple(p, 480, k, "element 2", (48, 58, 72))
    rear(c, "iec label usb*3 eth*2 dp*2 dmx*4 db9 vent*2 xlr3", 88, (32, 33, 37))
    return c


def eos_simple(p, o, k, name, ink, enc=False):
    """Element's command section: a fader pair, the keypad and one wheel."""
    f = p.L / 290
    p.keys(o + 24, 250 * f, 1, 1, 1, 1, **dict(k, w=30))
    for i in range(2):
        p.fader(o + 14 + i * 22, 100 * f, 92 * f, .9, H=9, **CAP)
    p.keys(o + 24, 36 * f, 1, 2, 1, 22, **dict(k, w=34, h=16))
    p.text(o + 158, 262 * f, name, 17, ink, False)
    eos_keypad(p, o + 72, 66 * f, dict(k, w=14), 16, 16.5, rows=(105, 123, 157))
    p.keys(o + 296, 223 * f, 4, 1, 16, 1, **dict(k, w=14))
    p.keys(o + 296, 172 * f, 4, 2, 16, 17, **dict(k, w=14))
    p.rect(o + 304, 46 * f, 34, 78, (24, 24, 26), 5)
    p.wheel(o + 321, 46 * f + 40, 19, 58, (60, 61, 64), 14)


def element(faders):
    c = console("element_%d" % faders, "Element %d" % faders, 836, 455, 116 + faders // 20)
    tan, side = (176, 164, 142), (70, 60, 50)
    p = desk(c, 66, 122, 62, side, tan, cheek=16, cheek_color=side, up=7)
    rows = faders // 20
    k = dict(KEY, h=12)
    pitch = p.L / rows
    for r in range(rows):
        for g in range(2):
            bank(p, 24 + g * 212, 26 + 24 + r * pitch, 10, 20, pitch - 76, below=1, K=k, group=0)
        p.line([(12, 20 + r * pitch), (440, 20 + r * pitch)], (120, 108, 88), 1)
    eos_simple(p, 446, k, "element", (92, 58, 34))
    rear(c, "iec usb*4 vga*2 eth db25 dmx*2 din*3 xlr3 label logo", 110, (54, 48, 42))
    return c


def eos_wing(faders, motor=False):
    """Fader wings that sit beside the current Eos desks."""
    w = {10: 307, 20: 566} if motor else {20: 307, 40: 566}
    kind = "Motorized Fader Wing" if motor else "Fader Wing"
    c = console("eos_%sfader_wing_%d" % ("motorized_" if motor else "", faders), "Eos %s %d" % (kind, faders), w[faders], 362,
                120 + faders + motor, tex=(512, 512))
    p = desk(c, 60, 96 if motor else 88, 76, SHELL, BLACK, cheek=5, up=3)
    k = dict(KEY, w=14, h=12)
    n = 2 if c.W > 400 else 1
    for g in range(n):
        x = 34 + g * 262
        if motor:
            for h in range(2):
                a = x + h * 122
                p.keys(a, 262, 5, 1, 21, 1, **k)
                p.screen(a - 11, 178, 106, 62, ep.eos_bay, 3, 1.1)
                bank(p, a, 74, 5, 21, 72, below=2, K=k)
        else:
            for h in range(2):
                a = x + h * 118
                for b in (152, 14):
                    bank(p, a, b + 34, 5, 20, 52, below=1, K=k, cap=dict(CAP, cap=(12, 18)))
                    p.screen(a - 9, b + 96, 98, 12, ep.blue_strip, 2.5, 1)
        if n == 2 and g == 0:
            p.line([(p.W / 2, 8), (p.W / 2, p.L - 8)], (16, 16, 17), 1.4)
    if n == 2:
        p.keys(p.W - 15, 60, 1, 2, 1, 22, **dict(k, w=12))
    rear(c, "iec usb*2 label logo" if motor else "usb*2 label logo", 80, (26, 27, 30))
    return c


def tk10():
    """Ten target keys in a little desktop bar."""
    c = console("tk_10", "TK 10", 246, 46, 131, tex=(256, 256))
    c.extrude([(0, 0), (46, 0), (46, 30), (24, 52), (8, 52)], 0, 246, [mul(SHELL, f) for f in (.8, .7, 1.1, 1.2, .9)], skip=(4,), steps=3)
    f = c.panel(0, 246, (0, 0), (8, 52), APEX)
    for i in range(10):
        display_key(f, 27 + i * 21.3, 28, 17, 22, [[(210, 50, 50), (60, 130, 220), (60, 180, 100), (220, 170, 50)][i % 4]])
    f.keys(10, 28, 1, 1, 1, 1, **dict(KEY, w=9, h=20))
    f.keys(236, 28, 1, 1, 1, 1, **dict(KEY, w=9, h=20))
    f.text(123, 8, "TK 10", 6, (170, 172, 178))
    r = c.rear_panel(6, 240, 46.8, 3, 28, mul(SHELL, .5))
    jacks(r, "usb logo")
    return c


def tk10_rack():
    c = rack_unit("etc_tk_10_rm", "ETC TK 10-RM", 46, 1, .8, 132, tex=(512, 128))
    p, r = rack(c, 43.5, APEX)
    for i in range(10):
        display_key(p, 118 + i * 27, 22, 22, 24, [[(210, 50, 50), (60, 130, 220), (60, 180, 100), (220, 170, 50)][i % 4]])
    for x in (92, 388):
        p.key(x, 22, 14, 24, KEY["color"], KEY["legend"], 4)
    p.text(424, 22, "TK 10", 8, (170, 172, 178))
    jacks(r, "usb logo")
    return c


# ---- rack processors -----------------------------------------------------------------------
def slots(p, a, b, n, w, color=(6, 6, 7), slant=16):
    """Long diagonal ventilation slots."""
    for i in range(n):
        y = b + i * 17
        p.d.polygon([p.xy(a + i * slant, y), p.xy(a + w, y), p.xy(a + w, y + 7), p.xy(a + 6 + i * slant, y + 7)], fill=color)


def eos_processor(kind):
    cid, name, depth, seed = {
        "apex": ("etc_eos_apex_processor", "ETC Eos Apex Processor", 345, 133),
        "rvi": ("etc_eos_remote_interface", "ETC Eos Remote Interface (RVI)", 345, 134),
        "expansion": ("etc_eos_expansion_processor", "ETC Eos Expansion Processor", 364, 135)}[kind]
    blue = (32, 36, 46) if kind != "expansion" else (24, 34, 62)
    c = rack_unit(cid, name, depth, 2, .95, seed)
    p, r = rack(c, 88, blue)
    p.rect(24, 6, 434, 76, mul(blue, .85), 3)
    if kind == "expansion":
        p.screen(38, 14, 112, 62, ep.eos_live, 3, .8)
        for i in range(9):
            for j in range(5):
                x, y = 176 + i * 26 + (13 if j % 2 else 0), 16 + j * 14
                p.circle(x, y, 6.4, (6, 7, 10))
                if (i + j) % 3 == 0:
                    p.circle(x, y, 3.4, (232, 176, 84))
        p.text(424, 20, "eos", 11, (180, 184, 194), False)
    else:
        for i, ch in enumerate("soe"):
            p.text(36, 26 + i * 17, ch, 14, (170, 174, 184), False)
        p.screen(54, 14, 112, 62, ep.eos_live if kind == "apex" else words("RVI", "192.168.0.20", "Online", bg=(16, 20, 30), fg=(210, 220, 240)), 3, .8)
        slots(p, 186, 20, 3, 216)
        if kind == "rvi":
            p.text(300, 74, "remote interface", 6, (170, 174, 184), False)
    p.circle(434, 58, 8, (18, 19, 22), outline=(70, 140, 250), lw=1.6)
    art.usb(p, 434, 34, 1)
    jacks(r, {"apex": "iec fan dp*3 usb*4 eth*4 db9 logo", "rvi": "iec dp*2 usb*4 eth*2 fan logo", "expansion": "iec eth*4 usb*2 dp fan logo"}[kind])
    return c


def key_strip_rack(cid, name, seed, metal, strip, brand, body=(40, 36, 33), depth=345, keys=True):
    """Remote processor units and light servers: two rows of keys in a dark strip over a curved lower bar."""
    c = rack_unit("etc_" + cid, "ETC " + name, depth, 2, .95, seed)
    p, r = rack(c, 88, metal, body=body)
    p.rect(26, 32, 430, 48, mul(metal, .8), 4)
    p.rect(34, 36, 262, 40, strip, 3)
    for j in range(2):
        for i in range(10):
            p.key(50 + i * 25.5, 47 + j * 18, 19, 11, LIT["color"], LIT["legend"], 3)
    p.screen(312, 38, 84, 36, words(brand[brand.find("light server"):] if "server" in brand else brand, "Ready", bg=(14, 18, 26), fg=(150, 200, 240)), 3, .8)
    art.usb(p, 424, 66, 1)
    p.circle(424, 48, 7, (24, 24, 26), outline=(120, 170, 230), lw=1.4)
    # lower bar, bulging out of the front
    prof = [(-.6, 6), (-9, 9), (-12, 17), (-9, 25), (-.6, 28)]
    c.extrude(prof, 26, 456, [mul(metal, f) for f in (.6, .85, 1.1, 1.2, .5)], skip=(4,), steps=1)
    q = c.panel(27, 455, (-12.6, 10), (-12.2, 24), mul(metal, 1.0), edge=False, density=.8)
    q.text(8, 7, brand, 8.5, mul(metal, .3) if sum(metal) > 300 else (200, 202, 208), anchor="lm")
    jacks(r, "iec dp*2 usb*4 eth*2 dmx*2 din*2 db9 fan logo")
    return c


# ---- Eos family: legacy --------------------------------------------------------------------
TI = (122, 108, 92)


def eos_ti(gio=False):
    W, D, H, front, back = (775, 589, 295, 74, 116) if gio else (1003, 667, 370, 78, 124)
    c = console("gio" if gio else "eos_ti", "Gio" if gio else "Eos Ti", W, D, 140 + gio)
    w1 = 330 if gio else 372
    p = desk(c, front, back, 74, SHELL, TI, w1=w1)
    f = p.L / 283
    n = 10
    bank(p, 30, 62, n, 23, 104 * f, below=1, above=1, group=0)
    p.keys(30, 40 - 18 + 0, 10, 1, 23, 1, **KEY)
    eos_section(p, 278 if gio else 270, enc=BRONZE if gio else None, plate=SHELL)
    if not gio:
        p.text(560, p.L - 18, "eos ti", 16, (226, 214, 196), False)
        x = 782
        p.screen(x, 34, 140, p.L - 60, lambda d, w, h, r: d.rectangle((0, 0, w, h), fill=(176, 184, 190)), 4, 2.5)
        encoders(p, [W - 38], p.L - 34, 21, BRONZE)
        for i in range(3):
            encoders(p, [W - 38], p.L - 34 - (i + 1) * 50, 21, BRONZE)
    c.extrude([(w1, 12), (D - 8, 12), (D, 22), (D, back - 6), (D - 30, back + 14), (w1 + 50, back + 14), (w1, back)], 0, W,
              [mul(TI, f) for f in (.45, .5, .6, .7, .8, .85, .85)], steps=5)
    s = screen_wing(c, 0, W, w1 + 6, back + 4, H, 66, TI, th=30)
    sw = (W - 150 if gio else W - 170) / 2 - 12
    sh = min(s.L - 22, sw * .6)
    for i, a in enumerate((20, W - 20 - sw - 34)):
        s.screen(a, (s.L - sh) / 2, sw, sh, (ep.eos_magic, ep.eos_live)[i], 7, 1.5)
    m = (20 + sw + W - 20 - sw - 34) / 2
    s.keys(m - 14, 24, 2, int((s.L - 40) // 19), 28, 19, **dict(LIT, w=22))
    s.circle(W - 22, s.L - 40, 6, (22, 22, 23), outline=(190, 180, 160), lw=1)
    props(c, (W * .2, W * .8), w1 + 90, back + 10, w1 + 90, back + 90)
    rear(c, "iec usb*4 dp*2 vga eth*2 db25 dmx*2 din*3 xlr3 label fan logo", back - 12, (52, 46, 40), base=22)
    return c


def ion():
    c = console("ion", "Ion", 455, 462, 142)
    p = desk(c, 58, 124, 66, BLACK, (36, 36, 38), cheek=12, cheek_color=(44, 44, 47), up=8)
    for u in (2, 455 - 2):  # light trim lines
        c.box(u - 2.6, u + 2.6, 47, 50, 100, 440, (190, 192, 196))
    p.fader(24, p.L - 104, 62, .8, H=9, **CAP)
    p.keys(24, p.L - 22, 1, 1, 1, 1, **KEY)
    encoders(p, (104, 188, 272, 356), p.L - 38, 25, CHROME)
    p.screen(70, p.L - 122, 330, 42, ep.pale_lcd, 5, 1)
    p.keys(82, p.L - 146, 14, 1, 24, 1, **dict(KEY, w=19))
    k = dict(KEY, w=14.5)
    p.keys(20, 160, 2, 4, 19, 18, **k)
    eos_keypad(p, 78, 44, k, 16.5, 17, rows=(105, 123, 149))
    for i in range(2):
        p.fader(310 + i * 24, 96, 84, .9, H=9, **CAP)
    p.keys(322, 36, 1, 2, 1, 22, **dict(k, w=38, h=16))
    p.keys(364, 150, 3, 4, 19, 18, **k)
    p.wheel(388, 76, 22, 66, CHROME, 15)
    p.text(44, 60, "ion", 17, (200, 204, 210), False)
    rear(c, "iec usb*4 vga*2 eth*2 dmx*2 din*3 db9 fan xlr3", 112, (30, 30, 33))
    return c


def eos_classic():
    W, D = 1004, 604
    c = console("eos_classic", "Eos (original)", W, D, 143)
    champ, dark = (176, 168, 150), (56, 57, 60)
    p = desk(c, 58, 96, 78, dark, dark, w1=318, cheek=42, cheek_color=champ, up=3)
    bank(p, 40, 56, 10, 24, 92, below=1, above=1, group=0)
    for i in range(2):
        p.fader(310 + i * 26, 84, 86, .85, H=9, **CAP)
    p.keys(322, 34, 1, 2, 1, 22, **dict(KEY, w=36, h=16))
    p.wheel(370, 84, 20, 62, CHROME, 15)
    p.keys(300, p.L - 26, 5, 1, 21, 1, **KEY)
    eos_keypad(p, 434, 36, KEY, 18, 18, rows=(111, 131, 153))
    p.keys(686, 118, 4, 5, 18.5, 18, **KEY)
    p.wheel(716, 66, 20, 62, CHROME, 15)
    encoders(p, [p.W - 40], 208, 22, CHROME)
    encoders(p, [p.W - 40], 156, 22, CHROME)
    encoders(p, [p.W - 40], 104, 22, CHROME)
    encoders(p, [p.W - 40, p.W - 96], 44, 24, CHROME)
    p.text(p.W - 110, 110, "eos", 18, (200, 196, 186), False)
    # sloped touchscreens, light frame round them
    s = screen_wing(c, 0, W, 318, 98, 236, 34, champ, th=40)
    s.rect(56, 6, W - 112, s.L - 12, (22, 22, 24), 6)
    s.screen(80, 16, 370, s.L - 32, ep.eos_softkeys, 5, 1.5)
    s.screen(512, 16, 370, s.L - 32, ep.eos_magic, 5, 1.5)
    s.keys(481, 40, 1, 8, 1, 21, **dict(KEY, h=11))
    s.keys(908, 40, 1, 8, 1, 21, **dict(KEY, h=11))
    c.extrude([(340, 12), (572, 12), (572, 214), (520, 214), (340, 92)], 24, W - 24, mul(champ, .55), steps=5)
    r = c.rear_panel(34, W - 34, 572.9, 26, 200, (46, 45, 44))
    jacks(r, "iec fan usb*4 vga*4 eth*3 db25 dmx*2 din*3 bnc xlr3 label logo")
    small = screen_wing(c, 200, 494, 508, 236, 304 + 118, 78, (40, 40, 42), th=20)
    small.screen(9, 10, 276, small.L - 20, ep.eos_live, 3, 1.5)
    small = screen_wing(c, 510, 804, 508, 236, 304 + 118, 78, (40, 40, 42), th=20)
    small.screen(9, 10, 276, small.L - 20, ep.eos_stage, 3, 1.5)
    for u in (347, 657):
        c.box(u - 14, u + 14, 200, 330, 552, 566, (40, 40, 42))
    return c


def universal_wing(cid, name, W, D, H, cols, rows, seed):
    c = console(cid, name, W, D, seed, tex=(512, 512) if rows > 1 else (512, 256))
    blue, trim = (44, 74, 128), (206, 210, 216)
    p = desk(c, H * .5, H, 14, blue, blue, cheek=6, cheek_color=trim, up=2, base=16)
    pitch = p.L / rows
    k = dict(KEY, w=14, h=12)
    for r in range(rows):
        for g in range(cols // 10):
            a = 18 + g * 212 if cols > 10 else (p.W - 180) / 2
            bank(p, a, 36 + r * pitch, 10, 20.5, pitch - 66, below=1, K=k, group=0)
            p.rect(a - 9, (r + 1) * pitch - 20, 203, 10, (226, 230, 236), 1)
    rear(c, "usb*2 label logo", H - 6, mul(blue, .6), base=22)
    return c


# ---- Congo and Cobalt ----------------------------------------------------------------------
CONGO, VIOLET = (32, 54, 156), (72, 58, 170)


def congo_programming(p, o, k, enc=CHROME):
    """Congo jr's panel: LCD, four encoders, keypad and master faders; about 430 mm wide."""
    L = p.L
    p.keys(o + 76, L - 22, 11, 1, 22, 1, **dict(k, w=17, h=11))
    p.screen(o + 66, L - 66, 246, 26, ep.blue_strip, 4, 1)
    encoders(p, [o + x for x in (92, 156, 220, 284)], L - 104, 22, enc)
    for g in range(3):
        p.keys(o + 22 + g * 62, 46, 3, 6, 18, 18, **dict(k, w=15))
    p.keys(o + 210, 46, 2, 6, 18, 18, **dict(k, w=15))
    p.keys(o + 256, 130, 3, 2, 18, 18, **dict(k, w=15))
    p.wheel(o + 274, 78, 24, 54, (226, 228, 232), 14)
    p.keys(o + 318, 42, 1, 6, 1, 18, **dict(k, w=11))
    for i in range(4):
        p.knob(o + 336 + i * 26, L - 30, 9, 14, (40, 40, 43), None, 12)
    p.keys(o + 338, L - 92, 4, 2, 19, 18, **dict(k, w=15))
    for i in range(2):
        p.fader(o + 346 + i * 24, 62, 84, .3 + .5 * i, H=9, **CAP)
    p.keys(o + 398, 50, 1, 5, 1, 21, **dict(k, w=22, h=15))


def congo_small(kid=False):
    W = 836 if kid else 455
    c = console("congo_kid" if kid else "congo_jr", "Congo Kid" if kid else "Congo jr", W, 462, 150 + kid)
    p = desk(c, 60, 130 if not kid else 130, 56, (54, 55, 60), CONGO, cheek=12, cheek_color=(40, 70, 210), up=8)
    c.box(12, W - 12, 47, 51, -1.5, 3, (196, 198, 204))
    if kid:
        for r in range(2):
            for g in range(2):
                bank(p, 26 + g * 178, 60 + r * 196, 10, 16.5, 84, below=1, above=1, group=0, K=dict(KEY, w=13, h=12), cap=dict(CAP, cap=(11, 20)))
    congo_programming(p, 378 if kid else 0, KEY)
    p.text((378 if kid else 0) + 40, p.L - 60, "CONGO", 9, WHITE)
    p.text((378 if kid else 0) + 40, p.L - 76, "kid" if kid else "jr", 11, (230, 160, 60), False)
    rear(c, "iec usb*4 vga*2 eth dmx*2 din*3 db9 fan xlr3 logo", 118, (34, 36, 44))
    return c


def congo():
    W, D = 1135, 634
    c = console("congo", "Congo", W, D, 152)
    grey = (150, 160, 180)
    p = desk(c, 70, 158, 74, (52, 48, 50), grey, w1=590, cheek=22, cheek_color=CONGO, up=8)
    c.extrude([(590, 20), (622, 20), (634, 60), (622, 140), (590, 158)], 0, W, [mul(CONGO, f) for f in (.5, .6, .8, 1, 1)], steps=2)
    k = dict(KEY, w=16)
    for r in range(2):
        for g in range(2):
            a, b = 60 + g * 262, 40 + r * 226
            bank(p, a, b + 34, 10, 22.5, 74, below=1, above=1, group=0)
            p.screen(a - 8, b + 152, 219, 20, ep.blue_strip, 4, 1.2)
            p.rect(a - 14, b + 182, 231, 16, mul(grey, .75), 3)
    p.circle(582, 268, 48, mul(grey, .7))
    p.knob(582, 268, 40, 10, (60, 100, 190), None, 28)
    p.knob(582, 268, 20, 14, (200, 206, 218), None, 20)
    p.knob(552, p.L - 46, 16, 16, (40, 40, 43), None)
    p.screen(618, p.L - 128, 122, 84, ep.congo_screen, 6, 1.2)
    p.keys(630, p.L - 158, 6, 1, 20, 1, **k)
    p.keys(640, 316, 7, 2, 21, 20, **k)
    p.rect(612, 26, 300, 262, mul(CONGO, .75), 10, outline=(200, 206, 220), lw=1.5)
    for g in range(3):
        p.keys(634 + g * 66, 48, 3, 6, 19, 20, **k)
    p.keys(634, 190, 9, 3, 21, 22, **k)
    p.wheel(866, 76, 26, 60, (226, 228, 232), 15)
    p.keys(850, 128, 3, 2, 19, 20, **k)
    p.keys(550, 40, 2, 5, 22, 24, **k)
    for i in range(4):
        p.knob(800 + i * 56, p.L - 44, 13, 18, (40, 40, 43), None, 14)
    p.keys(790, p.L - 148, 5, 3, 24, 22, **k)
    for i in range(2):
        p.fader(950 + i * 34, 130, 108, .3 + .6 * i, **CAP)
    p.keys(944, 50, 5, 3, 24, 22, **k)
    p.keys(1030, 140, 1, 4, 1, 26, **dict(k, w=24))
    p.text(470, p.L - 34, "CONGO", 14, (40, 60, 150))
    for i, u in enumerate((330, 760)):
        monitor(c, u, 604, 190, 304, 190, ep.congo_screen, 80, post=150)
    rear(c, "iec fan usb*4 vga*3 eth*2 db25 dmx*4 din*3 xlr3 label logo", 118, (30, 34, 60), base=24, inset=40)
    return c


def cobalt(n):
    W, D, H = (811, 597, 318) if n == 10 else (1036, 673, 393)
    c = console("cobalt_%d" % n, "Cobalt %d" % n, W, D, 153 + n)
    body = (62, 64, 69)
    w1 = 344 if n == 10 else 372
    trays = [(330, 680, True)] if n == 10 else [(500, 880, True)]
    p = desk(c, 74, 122, 70, (52, 56, 64), body, w1=w1, cheek=9, cheek_color=body, up=1, trays=trays)
    for u in (-3, W):
        c.extrude([(-1, 12), (66, 12), (66, 74), (12, 68), (-1, 50)], u, u + 3, (72, 62, 196), steps=1)
    sec = W - 811
    for g in range(2 if n == 10 else 4):
        a = 26 + g * 116
        p.keys(a, p.L - 24, 5, 1, 21, 1, **dict(KEY, legend=(110, 170, 250)))
        p.screen(a - 9, p.L - 92, 102, 34, [ep.blue_strip, ep.eos_bay][g % 2], 4, 1.1)
        bank(p, a, 40, 5, 21, 76, below=1, above=2, cap=CAP, ky=15)
    o = sec + 262
    if n == 10:
        p.keys(o, 58, 2, 3, 26, 74, **dict(KEY, w=22))
    p.keys(o, 78, 2, 3, 26, 74, **dict(KEY, w=22))
    for i in range(4):
        p.key(o + 116 + i * 48, p.L - 22, 32, 15, (222, 226, 232), None, 6)
    for g in range(4):
        p.keys(o + 68 + g * 57, 34, 3, 8, 17.5, 19, **dict(KEY, w=15))
    p.wheel(o + 318, 70, 28, 56, (224, 226, 230), 14)
    p.keys(o + 306, 128, 3, 5, 20, 19, **KEY)
    p.keys(o + 384, 96, 3, 5, 20, 19, **KEY)
    for i in range(2):
        p.fader(o + 390 + i * 24, 30, 44 + 4, .3, H=9, **CAP)
    p.wheel(o + 466, 118, 20, 60, (224, 226, 230), 14)
    p.key(o + 466, 50, 36, 20, KEY["color"], KEY["legend"])
    q = c.panel(14, 214, (9, 66), (38, 72.6), (56, 60, 68), density=1.4, edge=False)
    q.text(70, 15, "COBALT", 16, (120, 100, 230))
    c.extrude([(w1, 12), (D - 8, 12), (D, 24), (D, 118), (D - 30, 136), (w1 + 50, 136), (w1, 122)], 0, W,
              [mul(body, f) for f in (.45, .5, .6, .7, .8, .85, .85)], steps=5)
    s = screen_wing(c, 0, W, w1 + 6, 126, H, 68, body, th=30)
    sw = (W - 140) / 2 - 24
    sh = min(s.L - 20, sw * .58)
    for i, a in enumerate((24, 24 + sw + 78)):
        s.screen(a, (s.L - sh) / 2, sw, sh, ep.congo_screen, 9, 1.45)
    m = 24 + sw + 39
    s.keys(m - 12, 26, 2, 7, 24, 18 if n == 10 else 24, **KEY)
    s.circle(W - 22, s.L - 44, 6, (20, 20, 22), outline=(90, 140, 240), lw=1.4)
    logo(s, W - 24, s.L - 20, .8)
    props(c, (W * .2, W * .8), w1 + 96, 132, w1 + 96, 210)
    rear(c, "iec fan usb*6 dp*3 eth*2 dmx*4 db25 din*3 xlr3 label logo", 112, (36, 38, 43), base=26)
    return c


# ---- SmartFade -----------------------------------------------------------------------------
def smartfade(model):
    W = 681 if model in ("2496", "ml") else 447
    names = {"1248": "SmartFade 1248", "1296": "SmartFade 1296", "2496": "SmartFade 2496", "ml": "SmartFade ML"}
    c = console("smartfade_" + model, names[model], W, 261, 170 + len(model) + W // 100 + (model == "1296"), tex=(512, 512))
    grey = (196, 200, 204)
    p = desk(c, 40, 54, 20, mul(grey, .95), grey, cheek=9, cheek_color=mul(grey, .9), up=2, base=10)
    purple = (90, 74, 178)
    gk = dict(w=13, h=9, color=(96, 190, 110), legend=None, H=4)
    cap = dict(cap=(12, 19), color=(38, 38, 41), mark=(235, 235, 235))
    if model == "ml":
        for i in range(24):
            p.fader(24 + i * 17.6, 50, 74, (.2, .7, .5, .9, .1)[i % 5], H=9, **cap)
            p.key(24 + i * 17.6, 24, 13, 10, (96, 190, 110) if i < 12 else (90, 140, 220), None, 4)
        for i in range(12):
            p.key(26 + i * 34.5, 168, 24, 12, [(230, 90, 80), (240, 170, 60), (240, 224, 90), (100, 200, 110), (90, 150, 230), (190, 110, 210)][i // 2], None, 4)
        p.text(120, 206, "smartfade ML", 15, purple)
        x = 462
        for i in range(2):
            p.screen(x + i * 100, 158, 86, 40, words("Moving Lights", "Pan  Tilt", "Color", bg=(90, 120, 210), fg=(236, 240, 255)), 4, .95)
        encoders(p, (x + 16, x + 74, x + 132), 124, 17, (228, 230, 234), 13)
        p.keys(x + 10, 62, 6, 2, 22, 19, **dict(gk, w=16, h=12, color=(116, 120, 128)))
    else:
        n = 24 if model == "2496" else 12
        for r in range(2):
            for i in range(n):
                x = 26 + i * 19.6 + (6 if i > 11 else 0)
                p.fader(x, 134 - r * 98, 46, (.8, .3, .6, 0, .9)[(i + r) % 5], H=9, **cap)
                p.key(x, 118 - r * 98, 13, 9, gk["color"], None, 4)
        p.text(92, 205, names[model].replace("SmartFade", "smartfade"), 13, purple)
        x = 26 + n * 19.6 + 14
        p.screen(x + 4, 172, 92, 32, words("SmartFade", "Memory  1", bg=(90, 120, 210), fg=(236, 240, 255)), 4, .95)
        p.keys(x + 8, 146, 5, 1, 19, 1, **dict(gk, w=15, h=11, color=(116, 120, 128)))
        encoders(p, [x + 128], 176, 21, (232, 234, 238), 13)
        for i in range(4):
            p.fader(x + 16 + i * 32, 44, 70, (1, 1, .1, .9)[i], H=9, **cap)
            p.key(x + 16 + i * 32, 22, 16, 11, (116, 120, 128), None, 4)
    rear(c, "iec dmx*2 xlr3 usb*2 vga eth db9 din*2 logo", 50, mul(grey, .7), base=12)
    return c


# ---- ColorSource ---------------------------------------------------------------------------
def colorsource(n, av):
    W = 465 if n == 20 else 668
    c = console("colorsource_%d%s" % (n, "_av" if av else ""), "ColorSource %d%s" % (n, " AV" if av else ""), W, 279, 180 + n + av, tex=(512, 512))
    p = desk(c, 36, 54, 0, (32, 32, 34), (28, 28, 30), cheek=4, cheek_color=(36, 36, 39), up=2, base=10)
    cols = n // 2
    k = dict(KEY, w=14, h=11, color=(96, 98, 104) if n == 20 else (214, 110, 170), legend=None)
    for r in range(2):
        for i in range(cols):
            x = 24 + i * 20.2 + (i // 5) * 3
            p.fader(x, 160 - r * 128, 72, (.7, .2, 0, .95, .5)[(i + r * 2) % 5], H=9, **dict(CAP, cap=(13, 20)))
            p.key(x, 143 - r * 128, **k)
        p.rect(14, 246 - r * 128, cols * 20.2 + 12, 8, (66, 68, 74), 1)
    x = 24 + cols * 20.2 + (cols // 5) * 3 + 6
    room = p.W - x - 10
    sw = min(176, room)
    p.screen(x, 62, sw, sw * .6, ep.color_touch, 4, 1)
    m = 4 if av else 3
    for i in range(m):
        p.fader(x + 14 + i * (sw - 60) / m, 196, 52, (1, 1, .4, .8)[i], H=9, **dict(CAP, cap=(13, 20)))
    p.keys(x + 10, 40, 7, 1, (sw - 20) / 6, 1, **dict(LIT, w=17, h=11))
    p.keys(x + 10, 20, 7, 1, (sw - 20) / 6, 1, **dict(LIT, w=17, h=11))
    logo(p, p.W - 34, 250, 1.1)
    p.text(p.W - 38, 232, "ColorSource", 7, (206, 208, 214))
    p.text(p.W - 38, 220, "%d%s" % (n, " AV" if av else ""), 9, (240, 120, 40))
    rear(c, "iec dmx*2 usb*2" + (" dp eth din*2 xlr3" if av else "") + " label logo", 50, (30, 30, 32), base=12)
    return c


# ---- Hog: current --------------------------------------------------------------------------
HOG = (29, 29, 31)
HKEY = dict(w=16, h=15, color=(34, 34, 37), legend=(196, 200, 250), H=6)
RGB = [[(150, 110, 240), (60, 200, 120), (230, 90, 70), (230, 60, 70)], [(70, 150, 230), (90, 90, 240), (150, 80, 230), (230, 200, 60)]]


def hog_playback(p, o, banks, ox=0):
    """Playback section of the current Hogs. o is the left edge; positions as on the Flex Hog."""
    s = p.L / 294
    B = lambda b: b * s
    left = 57 + ox if banks == 2 else 30
    if banks == 2 or ox == 0:
        for b in (243, 213, 175, 142, 112, 86, 58, 30):
            p.key(o + left, B(b), **HKEY)
    for g in range(banks):
        a = o + left + 34 + g * 138
        for b in (243, 213, 194, 175, 30):
            p.keys(a, B(b), 5, 1, 23.7, 1, **HKEY)
        for i in range(5):
            col = RGB[g % 2][i % 4]
            p.rect(a + i * 23.7 - 5.5, B(54), 11, B(88), mul(col, .85), 2)
            p.fader(a + i * 23.7, B(58), B(80), (.9, .2, .15, .4, .1, .1, .15, .2, .85, .1)[g * 5 + i], H=9,
                    cap=(14, 20), color=(30, 30, 33), mark=col)


def hog_programming(p, o, disp=True, step=60.5, r=22):
    s = p.L / 294
    B = lambda b: b * s
    dark = (44, 45, 49)
    for i in range(5):
        x = o + 24 + i * step
        p.knob(x, B(243), r, 16, dark, None, 22)
        for t in range(3):  # finger holes
            an = math.pi / 2 + t * math.tau / 3
            q = p.at(x + math.cos(an) * r * .5, B(243) + math.sin(an) * r * .5, 16.7)
            pts = [q + p.ea * math.cos(v * math.tau / 8) * r * .27 + p.eb * math.sin(v * math.tau / 8) * r * .27 for v in range(8)]
            p.c.poly(pts, p.n, p.c.swatch((12, 12, 13)))
        p.circle(x - r * .9, B(243) - r * 1.35, 4, (170, 160, 250))
    ky = [20 * i for i in range(3)]
    for b in ky:
        for x0, n in ((o + 6, 3), (o + 74, 4)):
            p.keys(x0, B(143 + b), n, 1, 19, 1, **HKEY)
    for b in (30, 50, 86, 106):
        p.keys(o + 6, B(b), 3, 1, 19, 1, **HKEY)
    p.keys(o + 74, B(30), 4, 5, 19, 19 * s, **HKEY)
    for b in (30, 52, 80, 102, 143, 163, 183):
        p.key(o + 164, B(b), **HKEY)
    if disp:
        x = o + 206
        p.rect(x - 14, B(14), 120, B(190), mul(HOG, .8), 4, outline=(48, 48, 52), lw=1)
        cols = [[(230, 220, 90), (150, 230, 80)], [(226, 230, 238), (214, 220, 230)], [(150, 200, 235), (170, 180, 240)],
                [(226, 230, 238), (110, 90, 220)], [(120, 220, 230), (226, 230, 238)], [(230, 120, 80), (226, 230, 238)]]
        for r_ in range(3):
            for g in range(2):
                display_key(p, x + 18 + g * 50, B(58 + r_ * 61), 36, 26, cols[r_ * 2 + g])
                p.keys(x + 9 + g * 50, B(30 + r_ * 61), 2, 1, 18, 1, **HKEY)


def hog(model):
    W, D, H = {"tour": (784, 547, 525), "stage": (737, 579, 202), "flex": (737, 384, 121), "gig": (450, 321, 107), "wing": (387, 546, 202)}[model]
    cid, name = {"tour": ("tour_hog", "Tour Hog"), "stage": ("stage_hog", "Stage Hog"), "flex": ("flex_hog", "Flex Hog"),
                 "gig": ("gig_hog", "Gig Hog"), "wing": ("hog_tour_wing", "Hog Tour Wing")}[model]
    c = console(cid, name, W, D, 190 + W % 97)
    rest = 40 if model == "gig" else 84
    w1 = D if model in ("flex", "gig") else 378
    low = {"flex": (66, 104), "gig": (56, 90)}.get(model, (70, 116))
    trays = [(W / 2 + 6, W - 50, True)] if model in ("tour", "stage") else ()
    p = desk(c, low[0], low[1], rest, (36, 36, 39), HOG, w1=w1, cheek=5, up=3, trays=trays)
    o = (W - 737) / 2 - 5 if W > 700 else 0
    if model == "gig":
        s = p.L / 294
        p.keys(18, 34 * s, 1, 2, 1, 26, **dict(HKEY, w=26))
        p.keys(18, 116 * s, 1, 6, 1, 28 * s, **HKEY)
        hog_playback(p, 16, 1, ox=1)
        hog_programming(p, 196, False, 45, 17)
    else:
        hog_playback(p, o if W > 700 else -34, 2)
        if W > 700:
            p.keys(o + 366, 104, 1, 2, 1, 22, **HKEY)
            p.keys(o + 366, 176, 1, 4, 1, 22, **HKEY)
            p.key(o + 366, 58, 38, 17, HKEY["color"], HKEY["legend"], 6)
            p.key(o + 366, 32, 38, 17, HKEY["color"], (90, 160, 255), 6)
            hog_programming(p, o + 402)
    if w1 == D:
        rear(c, "true1 fan logo usb*3 eth*2 dmx*4 xlr3 bnc label" if model == "flex" else "true1 usb*3 eth*2 bnc dmx*2 label", low[1] - 8, (24, 24, 26))
        r = c.panel(20, 220, (4, 24), (6, 44), (36, 36, 39), density=1.2, edge=False) if model == "flex" else None
        if r:
            r.text(60, 9, "FLEX HOG", 10, (120, 122, 128))
        return c
    # dashboard: a sloped glass front with the 12" displays, blue behind
    lit = (30, 60, 190)
    top = 202 - 4
    c.extrude([(w1, 12), (D, 12), (D, 112), (w1, 112)], 0, W, mul(HOG, .8), skip=(2,), steps=3)
    s = screen_wing(c, 0, W, w1, 117, top, 36, (32, 32, 35), (12, 12, 13), th=22)
    c.extrude([(w1 + 24, 112), (D - 30, 112), (D - 44, top - 34), (w1 + 78, top - 34)], 14, W - 14, lit, steps=2)
    sw, sh = 296, min(110, s.L - 26)
    xs = [(W - sw) / 2] if W < 700 else [W * .27 - sw / 2, W * .73 - sw / 2]
    for i, a in enumerate(xs):
        s.screen(a, (s.L - sh) / 2, sw, sh, ep.hog_dash, 4, 1.35)
    if len(xs) == 2:
        s.line([(W / 2, 4), (W / 2, s.L - 4)], (44, 44, 48), 1.5)
    r = c.rear_panel(12, W - 12, D + .9, 18, 108, (24, 24, 26))
    jacks(r, "true1 fan logo usb*2 dmx*4 label" if model == "wing" else "true1 fan logo label usb*4 dp*2 eth*2 dmx*4 din*3 bnc xlr3")
    if model == "stage":
        for u in (20, W - 20):
            c.box(u - 11, u + 11, 108, 150, D - 40, D - 12, (24, 24, 26))
            c.cyl((u - 16, 140, D - 26), (1, 0, 0), 8, 32, (18, 18, 19), 10)
    if model == "tour":
        t = screen_wing(c, W / 2 - 290, W / 2 + 290, w1 + 104, 206, H, 74, (30, 30, 33), th=30)
        t.screen(24, (t.L - 299) / 2, 532, 299, ep.hog_main, 5, 1.8)
        for u in (1.2, W - 25.2):  # arms
            c.extrude([(D - 110, 108), (D - 40, 108), (D - 30, 330), (D - 66, 330)], u, u + 24, (38, 38, 41), steps=3)
        c.tube(vec(20, 316, D - 48), vec(W - 20, 316, D - 48), 13, (38, 38, 41), 10)
    return c


def vec(*p):
    import numpy as np
    return np.array(p, float)


def hpu(plus):
    if plus:
        c = rack_unit("etc_hpu_plus", "ETC HPU+", 440, 2, .95, 201)
        p, r = rack(c, 88, (22, 22, 24))
        p.rect(26, 6, 430, 76, (15, 15, 17), 3)
        p.screen(222, 12, 180, 64, ep.hog4_screen, 4, .85)
        x0, step = 60, 11.5
    else:
        c = rack_unit("etc_hpu", "ETC HPU", 357, 2, .95, 202)
        p, r = rack(c, 88, (28, 28, 30))
        p.rect(26, 6, 430, 76, (20, 20, 22), 3)
        p.screen(210, 18, 150, 50, words("HPU", "Net 172.31.0.1", "Show loaded", bg=(20, 50, 130), fg=(220, 230, 250)), 4, .85)
        p.keys(386, 24, 1, 3, 1, 19, **dict(KEY, w=16, h=13))
        x0, step = 60, 11.5
    for i in range(9):
        a = x0 + i * step
        pts = [p.at(a, 12, .6), p.at(a + 6.5, 12, .6), p.at(a + 20.5, 40, .6), p.at(a + 14, 40, .6)]
        p.c.poly(pts, p.n, p.c.swatch((40, 120, 240)), glow=True)
    art.usb(p, 62, 66, 1)
    p.text(120, 66, "HOG", 13, (206, 210, 218))
    p.circle(426, 62, 9, (18, 18, 20), outline=(90, 130, 230), lw=1.6)
    art.usb(p, 426, 34, 1)
    jacks(r, "true1 fan usb*4 dp*2 eth*4 dmx*4 din*2 logo" if plus else "iec fan usb*4 vga*2 eth*2 dmx*4 din*3")
    return c


# ---- Hog 4 family --------------------------------------------------------------------------
H4 = (30, 30, 32)
H4KEY = dict(w=15, h=12, color=(40, 41, 44), legend=(200, 204, 212), H=5)


def leds(c, u0, u1, v, w, n):
    """White desk lights along the front edge."""
    s = c.swatch((244, 246, 255))
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        c.poly([(u - 4, v - 2.4, w), (u + 4, v - 2.4, w), (u + 4, v + 2.4, w), (u - 4, v + 2.4, w)], (0, 0, -1), s, glow=True)


def hog4_controls(p, o, W, ball, enc=5, h=None):
    """Ten masters, the keypad under five wheels and (big desks) the trackball."""
    s = (h or p.L) / 250
    B = lambda b: b * s
    left = 330 if W > 560 else 262
    pitch = 26 if W > 560 else 21
    p.keys(o + 20, B(200), 1, 2, 1, 18, **H4KEY)
    p.fader(o + 20, B(60), B(96), .9, H=9, **CAP)
    a = o + 50
    p.keys(a, B(206), 10, 2, pitch, 16, **dict(H4KEY, w=min(15, pitch - 4)))
    bank(p, a, B(74), 10, pitch, B(92), below=3, group=0, K=dict(H4KEY, w=15), ky=17)
    x = o + left
    p.keys(x, B(30), 1, 9, 1, B(24), **H4KEY)
    x += 34
    room = W - (x - o) - (150 if ball else 24)
    step = (room - 20) / (enc - 1)
    for i in range(enc):
        p.knob(x + 12 + i * step, B(214), min(20, step * .42), 15, (46, 46, 50), (.3, .3), 20)
    for g in range(3):
        gx = x + 6 + g * (room / 3)
        cols = max(2, int((room / 3 - 8) / 18))
        p.keys(gx, B(26), cols, 4, 17.5, 18, **H4KEY)
        p.keys(gx, B(26) + 86, cols, 3, 17.5, 18, **H4KEY)
    if ball:
        bx = o + W - 78
        p.ball(bx, B(118), 27, (228, 232, 240))
        for dx, dy in ((-52, 14), (52, 14), (-44, -28), (44, -28), (0, -48), (0, 50)):
            p.key(bx + dx, B(118) + dy, 24, 13, H4KEY["color"], H4KEY["legend"])
        p.keys(bx - 40, B(214), 5, 1, 20, 1, **H4KEY)


def hog4_top(c, w, v, H, ang):
    """Closed housing behind the controls with the sloped screen on its front."""
    W, D = c.W, c.D
    t = math.radians(ang)
    c.extrude([(w, 12), (D, 12), (D, v - 4), (w, v)], 0, W, mul(H4, .85), steps=3)
    c.extrude([(w + 3, v - 12), (D - 10, v - 14), (D - 10, v + 16), (w + (H - v) / math.tan(t) + math.sin(t) * 24, H - math.cos(t) * 24)],
              6, W - 6, mul(H4, .8), steps=3)
    return screen_wing(c, 0, W, w, v, H, ang, H4, th=26)


def hog4(cid, name, W, D, H, seed, screens, ball=True, size=(410, 231), rest=54, w1=318, ang=36):
    """Hog 4 desks with built-in touchscreens."""
    c = console(cid, name, W, D, seed)
    vr = 98 if H > 110 else 78
    p = desk(c, 62, vr, rest, (38, 38, 41), H4, w1=w1, cheek=16, cheek_color=(40, 40, 43), up=6)
    leds(c, 30, W - 30, 34, -.6, max(8, int(W / 38)))
    hog4_controls(p, 6, p.W - 8, ball)
    s = hog4_top(c, w1, vr, H, ang)
    sw, sh = size
    sh = min(sh, s.L - 26)
    gap = (W - len(screens) * sw) / (len(screens) + 1)
    for i, f in enumerate(screens):
        s.screen(gap + i * (sw + gap), (s.L - sh) / 2 - 2, sw, sh, f, 7, 1.5)
    s.text(48, s.L - 9, name, 7, (214, 216, 222))
    rear(c, "iec fan usb*4 vga*2 eth*2 dmx*4 din*3 bnc xlr3 label logo", vr - 14, (24, 24, 26), base=18)
    return c


def hog4_flagship(cid, name, W, D, H, seed, size):
    """Hog 4 and Hog 4-18: two large touchscreens on a tilting rail behind the desk."""
    c = console(cid, name, W, D, seed)
    p = desk(c, 74, 130, 72, (38, 38, 41), H4, w1=430, cheek=18, cheek_color=(40, 40, 43), up=6, trays=[(W * .5, W * .5 + 370, True)])
    q = p.W
    hog4_controls(p, 6, 750, False, h=p.L - 92)
    x = q - 152
    p.ball(x + 66, 150, 29, (228, 232, 240))
    for dx, dy in ((-52, 12), (52, 12), (-46, -30), (46, -30), (0, -50), (0, 52)):
        p.key(x + 66 + dx, 150 + dy, 24, 13, H4KEY["color"], H4KEY["legend"])
    p.keys(x + 10, 30, 6, 3, 21, 18, **H4KEY)
    p.screen(24, p.L - 82, 330, 66, ep.hog_dash, 5, 1.4)
    p.screen(400, p.L - 82, 330, 66, ep.hog_dash, 5, 1.4)
    c.extrude([(430, 12), (D, 12), (D, 130), (D - 30, 160), (450, 160), (430, 130)], 0, W, [mul(H4, f) for f in (.6, .7, .8, .9, 1, .9)], steps=4)
    sw, sh = size
    for i in range(2):
        u = W / 2 + (i - .5) * (sw + 34)
        t = screen_wing(c, u - sw / 2 - 14, u + sw / 2 + 14, 486, 160, H, 72, (34, 34, 37), th=30)
        t.screen(14, (t.L - min(sh, t.L - 22)) / 2, sw, min(sh, t.L - 22), (ep.hog4_screen, ep.hog_main)[i], 6, 1.8)
    props(c, (W * .28, W * .72), 560, 156, 580, 260)
    rear(c, "iec fan label usb*6 vga*3 eth*4 dmx*8 din*3 bnc xlr3 logo", 122, (24, 24, 26), base=22)
    return c


def hog_wing(master):
    cid, name = ("hog_master_wing_4", "Hog Master Wing 4") if master else ("hog_playback_wing_4", "Hog Playback Wing 4")
    W, D, H = 512, 610, 244
    c = console(cid, name, W, D, 214 + master)
    p = desk(c, 62, 104, 54, (38, 38, 41), H4, w1=346, cheek=14, cheek_color=(40, 40, 43), up=6)
    leds(c, 26, W - 26, 34, -.6, 12)
    if master:
        for r in range(3):
            b = 26 + r * 94
            bank(p, 42, b + 22, 10, 42, 44, below=1, group=0, K=H4KEY)
    else:
        bank(p, 42, 96, 10, 42, 104, below=3, above=2, group=0, K=H4KEY, ky=19)
    s = hog4_top(c, 346, 104, H, 35)
    s.screen(56, 14, 400, s.L - 38, ep.hog4_screen, 7, 1.35)
    s.text(W / 2, s.L - 11, "HOG", 13, (216, 218, 224))
    rear(c, "iec usb*4 vga label logo", 92, (24, 24, 26), base=18)
    return c


def hog_flat(cid, name, W, D, H, seed, kind):
    """Desks without a screen: Nano Hog 4 and Hoglet 4, and the MiniWing."""
    c = console(cid, name, W, D, seed)
    p = desk(c, H * .68, H, 36, (38, 38, 41), H4, cheek=10, cheek_color=(40, 40, 43), up=3)
    if kind == "mini":
        p.keys(28, p.L - 46, 10, 2, 25, 18, **H4KEY)
        bank(p, 28, 82, 10, 25, p.L - 168, below=3, group=0, K=H4KEY, ky=18)
    else:
        hog4_controls(p, 4, p.W - 6, False)
    p.text(p.W - 46, p.L - 8 if kind == "mini" else 9, name, 7, (214, 216, 222))
    rear(c, "usb*2 label logo" if kind == "mini" else "iec usb*4 vga*2 eth*2 dmx*4 din*2 logo", H - 6, (24, 24, 26), base=14)
    return c


def rack_hog():
    c = rack_unit("etc_rack_hog_4", "ETC Rack Hog 4", 422, 3, 1.0, 220)
    p, r = rack(c, 131.5, (30, 30, 32), handles=True)
    p.rect(40, 8, 402, 115, (22, 22, 24), 3)
    p.screen(56, 28, 176, 84, ep.hog4_screen, 5, .95)
    p.text(98, 16, "Rack Hog 4", 8, (214, 216, 222))
    art.vents(p, 252, 60, 118, 52, 8)
    for i in range(3):
        art.usb(p, 262 + i * 26, 38, 1)
    p.circle(414, 96, 9, (18, 18, 20), outline=(90, 130, 230), lw=1.6)
    p.rect(252, 14, 118, 12, (12, 12, 13), 1, outline=(70, 70, 74), lw=.8)
    p.keys(414, 26, 1, 3, 1, 18, **dict(H4KEY, w=20))
    jacks(r, "iec fan usb*6 dp*2 vga eth*2 dmx*8 din*3 bnc")
    return c


def dmx_processor():
    c = rack_unit("etc_dmx_processor_8000", "ETC DMX Processor 8000", 280, 1, .8, 221, tex=(1024, 128))
    p, r = rack(c, 43.5, (32, 32, 34))
    p.text(82, 28, "HOG", 13, (216, 218, 224))
    p.text(82, 13, "DMX Processor 8000", 6, (200, 202, 208), False)
    p.screen(170, 12, 104, 21, words("DP8000   Net 2", "DMX 1-16   OK", bg=(40, 90, 200), fg=(230, 238, 255)), 3, .6, H=1.4)
    p.keys(300, 22, 4, 1, 17, 1, **dict(H4KEY, w=13, h=12, H=3))
    for i in range(8):
        for j in range(2):
            p.circle(382 + i * 9, 27 - j * 10, 2.4, (80, 220, 100) if (i + j) % 5 else (240, 180, 50))
    jacks(r, "iec eth*2 usb dmx*8")
    return c


# ---- before Eos ----------------------------------------------------------------------------
EXP = (166, 176, 188)


def express(cid, name, W, D, rows, cols, seed, subs=False):
    """rows x cols channel faders, the crossfaders and the keypad."""
    c = console(cid, name, W, D, seed)
    side = (84, 88, 96)
    p = desk(c, 66, 122, 34, mul(EXP, .9), EXP, w1=D - 44, cheek=26, cheek_color=side, up=8)
    c.extrude([(D - 44, 12), (D, 12), (D, 138), (D - 10, 150), (D - 36, 150), (D - 44, 122)], W * .18, W * .82, [mul(side, f) for f in (.5, .6, .8, .9, .9, .8)], steps=2)
    for a, b in ((0, W * .18), (W * .82, W)):
        c.extrude([(D - 44, 12), (D, 12), (D, 116), (D - 44, 122)], a, b, mul(side, .8), steps=1)
    k = dict(w=11, h=9, color=(50, 52, 58), legend=None, H=4)
    cap = dict(cap=(10, 17), color=(38, 39, 43), mark=(236, 238, 242))
    big = rows >= 2 and D > 500
    fw = 300 if not big else 0
    usable = p.W - 24 - fw
    pitch = min(17.5 if cols > 12 else 27, (usable - (cols // 12 - 1) * 14) / cols)
    x0 = 18 if cols > 12 else 70
    room = p.L - (150 if big else 0)
    rp = room / rows
    for r in range(rows):
        for i in range(cols):
            x = x0 + i * pitch + (i // 12) * 14
            y = (150 if big else 0) + r * rp + 34
            p.fader(x, y, rp - 58, ((i * 5 + r * 3) % 9) / 9, H=9, **cap)
            p.key(x, y - 16, **k)
        for g in range(cols // 12):
            x = x0 + g * (12 * pitch + 14)
            p.rect(x - 7, (150 if big else 0) + (r + 1) * rp - 14, 11 * pitch + 14, 7, (226, 230, 236), 1)
    o = p.W - 300
    top = 150 if big else p.L
    if big:
        for i in range(24):
            p.fader(60 + i * 17 + (i // 12) * 10, 46, 62, ((i * 7) % 10) / 10, H=9, **cap)
            p.key(60 + i * 17 + (i // 12) * 10, 28, **k)
        o -= 60
    for g in range(2):
        for i in range(2):
            p.fader(o + 12 + g * 48 + i * 19, 50, min(86, top - 74), .1 + .8 * (i ^ g), H=9, **dict(cap, cap=(12, 20)))
        p.keys(o + 12 + g * 48, 24, 2, 1, 19, 1, **dict(k, w=15, h=13))
    kk = dict(KEY, w=15, h=13, color=(54, 56, 62))
    p.keys(o + 118, 30, 4, 5, 18, 17, **kk)
    p.keys(o + 196, 30, 3, 5, 18, 17, **kk)
    if not big:
        p.keys(o + 118, 144, 8, 3, 18, 17, **kk)
        p.fader(o + 12, 170, p.L - 210, 1, H=9, **dict(cap, cap=(12, 20)))
        p.rect(o + 50, 176, 52, p.L - 220, mul(EXP, .85), 3)
    p.rect(o + 258, 40, 32, 46, mul(EXP, .82), 4)
    p.text(p.W - 52, p.L - 14 if not big else 124, "ETC express", 9, (56, 66, 96))
    r = c.rear_panel(W * .18 + 8, W * .82 - 8, D + .9, 20, 136, (60, 63, 70))
    jacks(r, "iec db25 vga*2 dmx*2 din*3 db9*2 xlr3 label logo")
    return c


def cream_desk(c, hf, hr, corner, top=(214, 214, 206), rest=40):
    """Off-white desk with coloured corner caps, as ETC built them in the early 1990s."""
    p = desk(c, hf, hr, rest, top, top, cheek=22, cheek_color=corner, up=4)
    return p


def expression():
    c = console("expression", "Expression", 1020, 420, 240)
    p = cream_desk(c, 74, 150, (96, 98, 96))
    cap = dict(cap=(12, 18), color=(44, 45, 48), mark=(236, 238, 242))
    for r in range(2):
        for i in range(12):
            p.fader(36 + i * 20, 40 + r * 158, 76, ((i * 5 + r) % 7) / 7, H=9, **cap)
            p.key(36 + i * 20, 24 + r * 158, 13, 10, (110, 114, 120), None, 4)
    for i in range(6):
        p.fader(310 + i * 26 + (i // 2) * 10, 190, 110, (.9, .1, .8, .2, 1, .5)[i], **cap)
        p.key(310 + i * 26 + (i // 2) * 10, 166, 17, 13, (60, 62, 68), WHITE, 5)
    p.rect(496, 24, 206, p.L - 60, (190, 192, 188), 4, outline=(120, 122, 122), lw=1)
    p.keys(516, 44, 5, 5, 21, 20, **dict(KEY, w=18, h=16))
    p.keys(638, 44, 3, 5, 21, 20, **dict(KEY, w=18, h=16))
    p.keys(516, 168, 9, 5, 21, 20, **dict(KEY, w=18, h=16, color=(150, 156, 164), legend=(30, 30, 34)))
    p.key(742, 250, 30, 44, (54, 56, 60), None, 8)
    p.fader(800, 190, 110, .8, **cap)
    for i in range(2):
        p.knob(858 + i * 62, 290, 13, 14, (50, 52, 56), None)
    p.rect(840, 150, 96, 74, (60, 62, 64), 4)
    p.rect(850, 180, 76, 6, (10, 10, 11), 1)
    p.text(120, p.L - 14, "expression", 17, (150, 40, 44), False)
    rear(c, "iec fan db25*2 vga*2 dmx*3 din*4 db9 xlr3 label logo", 136, (120, 122, 118))
    return c


def insight():  # estimated size
    c = console("insight_2x", "Insight 2x", 1220, 480, 241)
    p = cream_desk(c, 70, 148, (92, 24, 32))
    ln = [(60, 62, 66), (60, 62, 66), (150, 40, 46)]
    for r in range(3):
        b = 70 + (2 - r) * 104
        p.rect(24, b - 26, 640, 90, (176, 178, 174), 3)
        for i in range(36):
            x = 36 + i * 17.6
            p.fader(x, b, 54, ((i * 5 + r * 3) % 9) / 9, H=9, cap=(11, 16), color=ln[r], mark=WHITE)
            p.key(x, b - 15, 11, 9, (222, 222, 214), None, 4)
    for g in range(2):
        for i in range(4):
            p.fader(706 + i * 24, 72 + g * 176, 90, (.9, .1, .3, .8)[i], cap=(13, 20), color=(200, 60, 50) if i % 2 else (60, 90, 180), mark=WHITE)
            p.key(706 + i * 24, 48 + g * 176, 16, 12, (70, 120, 200), None, 5)
    for g in range(3):
        p.keys(828 + g * 74, 60, 3, 6, 20, 19, **dict(KEY, w=17))
        p.keys(828 + g * 74, 214, 3, 5, 20, 19, **dict(KEY, w=17, color=(60, 116, 196)))
    p.wheel(1086, 150, 26, 70, (110, 28, 36), 16)
    p.wheel(1122, 150, 26, 70, (110, 28, 36), 16)
    p.fader(1072, 260, 74, .9, **CAP)
    p.knob(1120, 316, 12, 26, (40, 40, 43), None)
    p.text(110, p.L - 18, "insight 2x", 20, (60, 62, 70), False)
    rear(c, "iec fan db25*2 vga*2 dmx*3 din*4 db9 xlr3 label logo", 134, (130, 130, 124))
    return c


def obsession():  # estimated size
    W, D = 1260, 560
    c = console("obsession", "Obsession", W, D, 242)
    red, navy = (92, 26, 38), (40, 48, 78)
    p = desk(c, 80, 178, 20, red, red, cheek=18, cheek_color=mul(red, .9), up=4)
    mods = ((14, 380), (404, 380), (794, 414))
    for a, w in mods:
        p.rect(a, 56, w, p.L - 130, navy, 5, outline=mul(navy, .5), lw=2)
    ivory = dict(w=17, h=15, color=(222, 220, 208), legend=(50, 50, 54), H=6)
    a = mods[0][0]
    p.keys(a + 36, 330, 10, 1, 26, 1, **ivory)
    for i in range(10):
        p.fader(a + 36 + i * 26, 92, 170, (.2, .4, .6, .7, .5, .3, .5, .8, .2, .1)[i], cap=(13, 22), color=(210, 212, 214), mark=(40, 40, 44))
    p.wheel(a + 326, 170, 48, 110, (150, 156, 170), 26)
    p.keys(a + 300, 340, 3, 2, 24, 22, **ivory)
    a = mods[1][0]
    for g in range(3):
        p.keys(a + 34 + g * 88, 90, 4, 6, 21, 21, **ivory)
        p.keys(a + 34 + g * 88, 250, 4, 5, 21, 21, **ivory)
    p.wheel(a + 330, 170, 48, 110, (150, 156, 170), 26)
    a = mods[2][0]
    for r in range(2):
        for i in range(18):
            p.fader(a + 28 + i * 21, 104 + r * 150, 92, ((i * 7 + r) % 11) / 11, cap=(13, 20), color=(210, 212, 214), mark=(40, 40, 44))
            p.key(a + 28 + i * 21, 84 + r * 150, 14, 10, (170, 60, 60), None, 4)
    p.text(92, p.L - 30, "OBSESSION", 17, (222, 190, 150))
    rear(c, "iec fan label db25*3 vga*3 dmx*4 din*4 bnc db9 xlr3 logo", 160, mul(red, .5))
    return c


def obsession_2():
    W, D = 1206, 626
    c = console("obsession_2", "Obsession II", W, D, 243)
    silver, rubber = (172, 176, 178), (44, 48, 52)
    p = desk(c, 66, 137, 120, rubber, silver, w1=D - 30, cheek=26, cheek_color=mul(silver, .8), up=2)
    c.extrude([(D - 30, 20), (D - 8, 20), (D, 60), (D - 8, 126), (D - 30, 137)], 0, W, [mul(rubber, f) for f in (.6, .7, .9, 1, 1.1)], steps=2)
    cap = dict(cap=(14, 22), color=(40, 41, 44), mark=WHITE)
    for i in range(48):
        x = 120 + i * 18.5 + (i // 24) * 16
        p.fader(x, p.L - 118, 66, ((i * 7) % 11) / 11, **dict(cap, cap=(11, 18)))
        p.key(x, p.L - 136, 13, 9, (60, 62, 66), None, 4)
    p.keys(60, p.L - 178, 10, 1, 26, 1, **KEY)
    bank(p, 60, 66, 10, 26, 128, below=1, group=0, cap=cap)
    p.fader(46, p.L - 110, 60, .8, **cap)
    p.ball(376, 60, 30, (52, 54, 58), glow=False)
    for g in range(3):
        p.keys(450 + g * 82, 50, 4, 5, 19, 19, **KEY)
        p.keys(450 + g * 82, 160, 4, 4, 19, 19, **KEY)
    p.keys(380, 176, 3, 4, 20, 19, **KEY)
    p.keys(704, 50, 2, 9, 19, 19, **KEY)
    p.rect(766, 24, 356, 300, mul(silver, .82), 16, outline=mul(silver, .6), lw=2)
    encoders(p, [806], 270, 20, (54, 56, 60), 20)
    encoders(p, [806], 190, 20, (54, 56, 60), 20)
    encoders(p, [806], 110, 20, (54, 56, 60), 20)
    encoders(p, [1082], 270, 20, (54, 56, 60), 20)
    encoders(p, [1082], 190, 20, (54, 56, 60), 20)
    encoders(p, [1082], 110, 20, (54, 56, 60), 20)
    p.screen(858, 160, 172, 122, ep.pale_lcd, 6, 1.5)
    p.keys(868, 128, 7, 1, 25, 1, **dict(KEY, w=20))
    p.rect(896, 50, 96, 56, (120, 126, 134), 3)
    rear(c, "iec fan label db25*2 vga*3 eth*2 usb*2 dmx*4 din*4 bnc xlr3 logo", 118, rubber, base=26, inset=40)
    # moulded front bumps
    for u, w in ((180, 200), (560, 230), (960, 220)):
        c.extrude([(-14, 30), (4, 24), (30, 58), (18, 64), (-6, 54)], u - w / 2, u + w / 2, mul(rubber, 1.1), steps=2)
    return c


def crt(c, u, w, v, W, H, D, color, draw=ep.text_crt, foot=22):
    """Picture-tube monitor on a foot, its front at w."""
    c.box(u - W * .25, u + W * .25, v, v + foot, w + 30, w + D - 30, mul(color, .8), shape=True)
    y = v + foot
    c.extrude([(w, y), (w + D * .45, y), (w + D, y + H * .18), (w + D, y + H * .8), (w + D * .45, y + H), (w, y + H)], u - W / 2, u + W / 2,
              [mul(color, f) for f in (.7, .7, .75, .85, 1, .95)], skip=(5,), steps=3)
    s = c.panel(u - W / 2, u + W / 2, (w, y), (w + .01, y + H), color)
    s.screen(W * .11, H * .15, W * .78, H * .74, draw, 7, 1.4, color=(20, 20, 22), H=1.6)
    s.circle(W * .92, H * .06, 2.4, (70, 210, 90))


def vision():  # estimated size
    c = console("vision", "Vision", 660, 430, 244)
    white = (222, 222, 218)
    p = desk(c, 84, 150, 0, white, white, cheek=4, cheek_color=mul(white, .9), up=0)
    p.rect(150, 40, 440, p.L - 90, (238, 238, 234), 5, outline=(60, 62, 66), lw=1.4)
    for i in range(6):
        p.fader(178 + i * 26 + (i // 2) * 12, 150, 130, (.9, .1, .8, .3, 1, .6)[i], cap=(14, 20), color=(50, 52, 56), mark=WHITE)
    for i in range(6):
        p.key(178 + i * 26 + (i // 2) * 12, 122, 17, 13, (70, 74, 82), WHITE)
    for g in range(3):
        p.keys(378 + g * 72, 70, 3, 5, 20, 20, **dict(KEY, w=17))
        p.keys(378 + g * 72, 190, 3, 4, 20, 20, **dict(KEY, w=17))
    p.text(496, p.L - 60, "VISION", 13, (44, 46, 52))
    f = c.panel(20, 120, (-.7, 20), (-.6, 78), (40, 42, 46))  # floppy drive in the front
    f.rect(8, 26, 84, 5, (8, 8, 9), 1)
    f.rect(44, 18, 14, 22, (70, 72, 78), 2)
    g = c.panel(150, 640, (-.7, 20), (-.6, 50), mul(white, .92), noise=1)
    for i in range(48):
        g.rect(8 + i * 10, 6, 5, 18, (60, 62, 64), 1)
    rear(c, "iec fan db25 vga*2 dmx*2 din*3 db9 label logo", 138, mul(white, .7))
    return c


def idea():  # estimated size
    c = console("idea", "Idea", 760, 520, 245)
    white, black = (218, 218, 212), (34, 34, 36)
    p = desk(c, 56, 116, 0, white, white, w1=360, cheek=4, cheek_color=mul(white, .9), up=0)
    c.extrude([(360, 12), (520, 12), (520, 132), (360, 116)], 0, 760, black, steps=2)
    cap = dict(cap=(13, 20), color=(44, 45, 48), mark=WHITE)
    for r in range(2):
        for i in range(10):
            p.fader(28 + i * 22, 40 + r * 158, 84, ((i * 3 + r) % 8) / 8, **cap)
            p.key(28 + i * 22, 20 + r * 158, 15, 12, (60, 62, 68), None, 4)
    p.rect(256, 14, 490, p.L - 28, (28, 28, 30), 4)
    for i in range(4):
        p.fader(280 + i * 28, 90, 170, (.9, .1, .9, .1)[i], **cap)
        p.key(280 + i * 28, 52, 22, 24, (222, 222, 216), None, 5)
    for g in range(4):
        p.keys(410 + g * 66, 44, 3, 5, 19, 20, **dict(KEY, w=16, color=(214, 214, 208), legend=(40, 40, 44)))
    p.keys(410, 180, 13, 2, 20, 24, **dict(KEY, w=17, color=(214, 214, 208), legend=(40, 40, 44)))
    p.fader(716, 60, 220, 1, **cap)
    p.text(540, p.L - 36, "idea", 24, (232, 232, 228), False)
    p.keys(276, p.L - 34, 8, 1, 26, 1, **dict(LIT, w=20, h=14))
    crt(c, 400, 372, 124, 330, 250, 146, (44, 44, 47), foot=8)
    rear(c, "iec db25 vga dmx*2 din*3 db9 label logo", 112, (40, 40, 43))
    return c


def microvision():  # estimated size
    c = console("microvision", "MicroVision", 400, 470, 246)
    grey = (150, 152, 150)
    p = desk(c, 62, 118, 30, grey, grey, w1=300, cheek=5, up=0)
    c.extrude([(300, 12), (470, 12), (470, 128), (300, 118)], 0, 400, mul(grey, .9), steps=2)
    cap = dict(cap=(13, 20), color=(46, 47, 50), mark=WHITE)
    for g in range(2):
        for i in range(6 if g == 0 else 5):
            p.fader(56 + g * 170 + i * 23, 186, 66, ((i * 3 + g) % 5) / 5, **cap)
            p.key(56 + g * 170 + i * 23, 166, 12, 9, (210, 212, 208), None, 4)
    p.keys(46, 38, 6, 5, 21, 22, **dict(KEY, w=14, h=11, color=(206, 208, 204), legend=(60, 62, 66)))
    p.keys(206, 38, 7, 5, 21, 22, **dict(KEY, w=14, h=11, color=(206, 208, 204), legend=(60, 62, 66)))
    p.text(300, 150, "microvision", 9, (60, 62, 70), False)
    f = c.panel(210, 330, (-.7, 20), (-.6, 44), (60, 62, 62))
    f.rect(8, 11, 100, 4, (8, 8, 9), 1)
    crt(c, 200, 318, 124, 320, 246, 140, grey, foot=14)
    rear(c, "iec db25 dmx*2 din*3 db9 label", 112, mul(grey, .6))
    return c


def reflection():  # estimated size
    c = console("reflection", "Reflection", 260, 380, 247, tex=(256, 512))
    beige = (196, 198, 170)
    p = desk(c, 46, 74, 0, beige, beige, cheek=2, cheek_color=mul(beige, .8), up=0, base=10)
    for r in range(2):
        for i in range(6):
            x = 82 + i * 24
            p.fader(x, 60 + (1 - r) * 142, 82, .06 if (i + r) else .1, cap=(13, 18), color=(120, 122, 116), mark=(40, 40, 40), scale=(90, 92, 84))
            p.circle(x, 40 + (1 - r) * 142, 5.5, (50, 50, 52))
    p.fader(230, 236, 80, .95, cap=(13, 18), color=(50, 50, 52), mark=WHITE)
    for i in range(5):
        p.disc(30, 184 + i * 24, 6, 0, 4, 5, c.swatch((40, 40, 42)), c.swatch((190, 50, 50) if i == 0 else (70, 70, 74)), 10, uv=False)
        p.circle(46, 184 + i * 24, 1.8, (70, 220, 80))
    p.disc(230, 184, 6, 0, 4, 5, c.swatch((40, 40, 42)), c.swatch((190, 50, 50)), 10, uv=False)
    p.text(66, p.L - 28, "reflection", 13, (150, 50, 50), False)
    logo(p, 214, p.L - 28, .9, (90, 92, 84))
    rear(c, "xlr3 dmx*2 din db9", 68, mul(beige, .6), base=12)
    return c


SILVER, COPPER = (150, 152, 156), (132, 104, 76)

ETC = [
    lambda: apex("5"), lambda: apex("10"), lambda: apex("20"), lambda: apex("fp"),
    gio_at_5,
    ion_xe, lambda: ion_xe(wide=True),
    element_2,
    lambda: ion_xe(wing=True),
    lambda: eos_wing(10, True), lambda: eos_wing(20, True), lambda: eos_wing(20), lambda: eos_wing(40),
    tk10, tk10_rack,
    lambda: eos_processor("apex"), lambda: key_strip_rack("ion_xe_rpu", "Ion Xe RPU", 136, (34, 35, 39), (18, 18, 20), "ion xe", body=(30, 30, 33)),
    lambda: eos_processor("rvi"), lambda: eos_processor("expansion"),
    eos_ti, lambda: eos_ti(gio=True),
    ion, lambda: element(40), lambda: element(60),
    eos_classic,
    lambda: universal_wing("universal_fader_wing_1x20", "Universal Fader Wing 1x20", 448, 186, 80, 20, 1, 144),
    lambda: universal_wing("universal_fader_wing_2x10", "Universal Fader Wing 2x10", 240, 405, 133, 10, 2, 145),
    lambda: universal_wing("universal_fader_wing_2x20", "Universal Fader Wing 2x20", 454, 405, 133, 20, 2, 146),
    lambda: key_strip_rack("eos_rpu", "Eos RPU", 137, COPPER, (30, 36, 62), "eos rpu", depth=403),
    lambda: key_strip_rack("ion_rpu", "Ion RPU", 138, SILVER, (30, 36, 62), "ion rpu", depth=403),
    congo, congo_small, lambda: congo_small(kid=True),
    lambda: cobalt(10), lambda: cobalt(20),
    lambda: key_strip_rack("congo_light_server", "Congo Light Server", 139, SILVER, (30, 36, 62), "congo light server", depth=403),
    lambda: key_strip_rack("cobalt_light_server", "Cobalt Light Server", 149, (40, 41, 46), (72, 58, 170), "cobalt light server", body=(30, 30, 33)),
    lambda: smartfade("1248"), lambda: smartfade("1296"), lambda: smartfade("2496"), lambda: smartfade("ml"),
    lambda: colorsource(20, False), lambda: colorsource(20, True), lambda: colorsource(40, False), lambda: colorsource(40, True),
    lambda: hog("tour"), lambda: hog("stage"), lambda: hog("flex"), lambda: hog("gig"), lambda: hog("wing"),
    lambda: hpu(True),
    lambda: hog4_flagship("hog_4", "Hog 4", 1028.7, 723.7, 417, 210, (450, 253)),
    lambda: hog4_flagship("hog_4_18", "Hog 4-18", 994, 746, 430, 211, (430, 242)),
    lambda: hog4("full_boar_4", "Full Boar 4", 901, 575, 244, 212, (ep.hog4_screen, ep.hog4_screen), size=(345, 194)),
    lambda: hog4("road_hog_4", "Road Hog 4", 678, 701, 206, 213, (ep.hog4_screen,), False, (477, 268), w1=372, ang=24),
    lambda: hog4("road_hog_4_21", "Road Hog 4-21", 678, 701, 206, 216, (ep.hog_main,), False, (477, 268), w1=372, ang=24),
    lambda: hog4("hedgehog_4", "HedgeHog 4", 527, 554, 200, 217, (ep.hog4_screen,), False, (198, 112), w1=350, ang=48),
    lambda: hog4("hedgehog_4x", "HedgeHog 4X", 527, 554, 200, 218, (ep.hog_main,), False, (198, 112), w1=350, ang=48),
    lambda: hog_flat("nano_hog_4", "Nano Hog 4", 678, 349.5, 89.9, 219, "nano"),
    lambda: hog_flat("hoglet_4", "Hoglet 4", 603, 314, 67, 222, "nano"),
    lambda: hog_flat("hog_miniwing_4", "Hog MiniWing 4", 308, 315, 67, 223, "mini"),
    lambda: hog_wing(False), lambda: hog_wing(True),
    lambda: hpu(False), rack_hog, dmx_processor,
    lambda: express("express_125", "Express 125", 890, 380, 2, 12, 230), lambda: express("express_250", "Express 250", 890, 380, 2, 12, 231),
    lambda: express("express_24_48", "Express 24/48", 1090, 380, 2, 24, 232),
    lambda: express("express_48_96", "Express 48/96", 1090, 610, 2, 48, 233),
    lambda: express("express_72_144", "Express 72/144", 1370, 610, 2, 72, 234),
    expression, insight, obsession, obsession_2, vision, idea, microvision, reflection,
]
