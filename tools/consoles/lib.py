"""Geometry, texture baking, OBJ export and a small software renderer for the console models.

Units are millimetres in "operator space":
  u = left -> right as the operator sees it, v = up, w = away from the operator.
SCALE sets how big a console is in the world; at 1, one metre is one block.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Consoles are drawn 2.33x real size so they sit in scale with RackWorks desks.
SCALE = 2.33  # grandMA3 full size is 3 blocks wide
RACK_SCALE = 2.0  # RackWorks' racks are 2x: a 482 mm front is 0.965 blocks

SS = 4  # supersampling of baked panels


def font(px, bold=True):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", max(4, int(px)))
    except OSError:
        return ImageFont.load_default()


def mul(c, f):
    return tuple(max(0, min(255, int(x * f))) for x in c[:3])


class Tile:
    def __init__(self, img, pad=2):
        self.img, self.pad = img.convert("RGB"), pad
        self.x = self.y = 0


class Face:
    __slots__ = ("pts", "uvs", "tile", "glow", "layer")

    def __init__(self, pts, uvs, tile, glow=False, layer=None):
        self.pts, self.uvs, self.tile, self.glow, self.layer = pts, uvs, tile, glow, layer


def newell(pts):
    n = np.zeros(3)
    for i, p in enumerate(pts):
        n += np.cross(p, pts[(i + 1) % len(pts)])
    return n


def clip_poly(pts, uvs, axis, value, keep_less):
    out_p, out_u = [], []
    n = len(pts)
    for i in range(n):
        a, b, ua, ub = pts[i], pts[(i + 1) % n], uvs[i], uvs[(i + 1) % n]
        da, db = a[axis] - value, b[axis] - value
        if not keep_less:
            da, db = -da, -db
        if da <= 1e-9:
            out_p.append(a)
            out_u.append(ua)
        if (da < -1e-9 and db > 1e-9) or (da > 1e-9 and db < -1e-9):
            t = da / (da - db)
            out_p.append(a + (b - a) * t)
            out_u.append(tuple(x + (y - x) * t for x, y in zip(ua, ub)))
    return out_p, out_u


class Console:
    def __init__(self, cid, name, width, depth, density=1.6, tex=(1024, 512), seed=1, scale=SCALE):
        self.id, self.name, self.W, self.D = cid, name, width, depth
        self.density, self.tex = density, tex
        self.mm = 1000 / scale  # model mm per block
        self.rack = None  # (rack units, w of the back of the ears) for 19-inch gear
        self.faces, self.tiles, self.panels = [], [], []
        self.layer = None  # None: fixed parts; (drawer index, open?): only drawn in that state
        self.layer_boxes = {}
        self.drawers = []  # (u0, u1) of every pull-out drawer, left to right
        self.sw, self.rng = {}, random.Random(seed)
        self.keycache = {}

    @property
    def boxes(self):
        """Hitboxes of the layer being built."""
        return self.layer_boxes.setdefault(self.layer, [])

    # ---- tiles -------------------------------------------------------------------------
    def tile(self, img, pad=2):
        t = Tile(img, pad)
        self.tiles.append(t)
        return t

    def swatch(self, color):
        color = tuple(int(c) for c in color[:3])
        if color not in self.sw:
            self.sw[color] = self.tile(Image.new("RGB", (4, 4), color), 1)
        return self.sw[color]

    # ---- faces -------------------------------------------------------------------------
    def poly(self, pts, normal, tile, uvs=None, glow=False):
        """Convex polygon; wound so that `normal` is the visible side (in operator space)."""
        pts = [np.array(p, float) for p in pts]
        if uvs is None:
            uvs = [(0.5, 0.5)] * len(pts)
        # Operator space is left-handed (u right, v up, w away), and export mirrors u.
        if np.dot(newell(pts), normal) > 0:
            pts, uvs = pts[::-1], list(uvs)[::-1]
        self.faces.append(Face(pts, list(uvs), tile, glow, self.layer))

    def hull(self, pts_bottom, pts_top, side_tile, top_tile=None, top_uv=None, glow=False, bottom=None,
             side_glow=False):
        """Prism between two matching loops, outward normals found from the centroid."""
        b = [np.array(p, float) for p in pts_bottom]
        t = [np.array(p, float) for p in pts_top]
        c = sum(b + t) / (len(b) * 2)
        n = len(b)
        for i in range(n):
            j = (i + 1) % n
            q = [b[i], b[j], t[j], t[i]]
            self.poly(q, sum(q) / 4 - c, side_tile, glow=side_glow)
        if top_tile:
            self.poly(t, sum(t) / n - c, top_tile, top_uv, glow)
        if bottom:
            self.poly(b, sum(b) / n - c, bottom)

    def box(self, u0, u1, v0, v1, w0, w1, color, shape=False):
        s = self.swatch(color)
        b = [(u0, v0, w0), (u1, v0, w0), (u1, v0, w1), (u0, v0, w1)]
        t = [(p[0], v1, p[2]) for p in b]
        self.hull(b, t, s, s, bottom=s)
        if shape:
            self.boxes.append((u0, u1, v0, v1, w0, w1))

    def extrude(self, profile, u0, u1, colors, shape=True, steps=6, caps=True, skip=()):
        """Extrudes a convex (w, v) profile along u. colors: one colour or one per edge."""
        n = len(profile)
        cw = sum(p[0] for p in profile) / n
        cv = sum(p[1] for p in profile) / n
        for i in range(n):
            if i in skip:
                continue
            (wa, va), (wb, vb) = profile[i], profile[(i + 1) % n]
            col = colors[i] if isinstance(colors, list) else colors
            nw, nv = vb - va, -(wb - wa)
            if nw * ((wa + wb) / 2 - cw) + nv * ((va + vb) / 2 - cv) < 0:
                nw, nv = -nw, -nv
            self.poly([(u0, va, wa), (u1, va, wa), (u1, vb, wb), (u0, vb, wb)], (0, nv, nw), self.swatch(col))
        if caps:
            col = self.swatch(colors[0] if isinstance(colors, list) else colors)
            self.poly([(u0, v, w) for w, v in profile], (-1, 0, 0), col)
            self.poly([(u1, v, w) for w, v in profile], (1, 0, 0), col)
        if shape:
            self.step_boxes([(0, v, w) for w, v in profile], u0, u1, steps)

    def step_boxes(self, pts, u0, u1, steps):
        pts = [np.array(p, float) for p in pts]
        w0, w1 = min(p[2] for p in pts), max(p[2] for p in pts)
        for i in range(steps):
            a, b = w0 + (w1 - w0) * i / steps, w0 + (w1 - w0) * (i + 1) / steps
            q, _ = clip_poly(pts, [(0, 0)] * len(pts), 2, b, True)
            q, _ = clip_poly(q, [(0, 0)] * len(q), 2, a, False)
            if len(q) > 2:
                self.boxes.append((u0, u1, min(p[1] for p in q), max(p[1] for p in q), a, b))

    def slab(self, outline, plane, v_bottom, side_color, panel=None, top_color=None, steps=6, bottom_inset=0):
        """Plan outline [(u, w)...] raised to the sloped plane v(w)."""
        (wa, va), (wb, vb) = plane
        f = lambda w: va + (vb - va) * (w - wa) / (wb - wa)
        top = [(u, f(w), w) for u, w in outline]
        cu = sum(u for u, _ in outline) / len(outline)
        cw = sum(w for _, w in outline) / len(outline)
        s = self.swatch(side_color)
        n = len(outline)
        area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
        ins = lambda u, w: (cu + (u - cu) * (1 - bottom_inset), v_bottom, cw + (w - cw) * (1 - bottom_inset))
        for i in range(n):
            j = (i + 1) % n
            du, dw = outline[j][0] - outline[i][0], outline[j][1] - outline[i][1]
            nrm = (dw, 0, -du) if area > 0 else (-dw, 0, du)
            self.poly([ins(*outline[i]), ins(*outline[j]), top[j], top[i]], nrm, s)
        for tri in triangulate(outline):
            pts = [top[i] for i in tri]
            if panel:
                self.poly(pts, panel.n, panel.tile_ref(), [panel.uv_of(p) for p in pts])
            else:
                self.poly(pts, (0, 1, -(vb - va) / (wb - wa)), self.swatch(top_color or side_color))
        w0, w1 = min(w for _, w in outline), max(w for _, w in outline)
        flat = [np.array((u, 0, w), float) for u, w in outline]
        for i in range(steps):
            a, b = w0 + (w1 - w0) * i / steps, w0 + (w1 - w0) * (i + 1) / steps
            q, _ = clip_poly(flat, [(0, 0)] * n, 2, b, True)
            q, _ = clip_poly(q, [(0, 0)] * len(q), 2, a, False)
            if len(q) > 2:
                self.boxes.append((min(p[0] for p in q), max(p[0] for p in q), v_bottom, max(f(a), f(b)), a, b))

    def panel(self, u0, u1, p0, p1, color, **kw):
        """Sloped panel from (w, v)=p0 at the operator edge to p1 at the far edge."""
        (w0, v0), (w1, v1) = p0, p1
        L = math.hypot(w1 - w0, v1 - v0)
        eb = np.array((0, (v1 - v0) / L, (w1 - w0) / L))
        n = np.array((0, eb[2], -eb[1]))
        p = Panel(self, np.array((u0, v0, w0), float), np.array((1.0, 0, 0)), eb, n, u1 - u0, L, color, **kw)
        self.panels.append(p)
        return p

    def rear_panel(self, u0, u1, w, v0, v1, color, lean=0, **kw):
        """Panel seen from behind; a runs from the operator's right to left."""
        L = math.hypot(v1 - v0, lean)
        eb = np.array((0, (v1 - v0) / L, lean / L))
        n = np.array((0, -eb[2], eb[1]))
        p = Panel(self, np.array((u1, v0, w), float), np.array((-1.0, 0, 0)), eb, n, u1 - u0, L, color, **kw)
        self.panels.append(p)
        return p

    def gooseneck(self, base, reach, height, side=-1):
        """Little console lamp: a bent tube from `base` with a lit head."""
        dark = (30, 30, 32)
        b = np.array(base, float)
        self.cyl(b, (0, 1, 0), 9, 14, (70, 70, 72), 8)
        pts = []
        for i in range(8):
            t = i / 7
            pts.append(b + np.array((side * reach * t ** 2.2, 14 + height * math.sin(t * math.pi * 0.62),
                                     -reach * 0.55 * t ** 2)))
        for i in range(7):
            self.tube(pts[i], pts[i + 1], 3.2, dark, 5)
        d = pts[-1] - pts[-2]
        d = d / np.linalg.norm(d)
        self.tube(pts[-1], pts[-1] + d * 42, 7, dark, 6, cap=True)
        e = pts[-1] + d * 8 + np.array((0, -7.5, 0))
        f = pts[-1] + d * 38 + np.array((0, -7.5, 0))
        z = np.array((0, 0, 4.0))
        self.poly([e - z, f - z, f + z, e + z], (0, -1, 0), self.swatch((255, 246, 220)), glow=True)

    def tube(self, a, b, r, color, sides=6, cap=False):
        d = (b - a) / np.linalg.norm(b - a)
        x = np.cross(d, (0.0, 0.0, 1.0))
        if np.linalg.norm(x) < 1e-3:
            x = np.cross(d, (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        ring = [x * math.cos(2 * math.pi * i / sides) * r + y * math.sin(2 * math.pi * i / sides) * r
                for i in range(sides)]
        s = self.swatch(color)
        for i in range(sides):
            j = (i + 1) % sides
            self.poly([a + ring[i], a + ring[j], b + ring[j], b + ring[i]], ring[i] + ring[j], s)
        if cap:
            self.poly([a + q for q in ring], -d, s)
            self.poly([b + q for q in ring], d, s)

    def cyl(self, base, axis, r, h, color, sides=16):
        b = np.array(base, float)
        self.tube(b, b + np.array(axis, float) * h, r, color, sides, cap=True)

    def feet(self, u0, u1, w0, w1, h=10, color=(20, 20, 21)):
        for u in (u0, u1):
            for w in (w0, w1):
                self.box(u - 14, u + 14, 0, h, w - 14, w + 14, color)

    # ---- finish ------------------------------------------------------------------------
    def finish(self):
        for p in self.panels:
            p.bake()
        self.atlas = self.pack()

    def pack(self):
        TW, TH = self.tex
        scale = 1.0
        while True:
            items = []
            for t in self.tiles:
                w, h = t.img.size
                if t.pad > 1 and scale < 1 and w > 40:
                    w, h = max(1, int(w * scale)), max(1, int(h * scale))
                items.append((t, w, h))
            items.sort(key=lambda i: (-i[2], -i[1]))
            free = [(0, 0, TW, TH)]
            ok = True
            for t, w, h in items:
                W, H = w + 2 * t.pad, h + 2 * t.pad
                best = None
                for i, (x, y, fw, fh) in enumerate(free):
                    if W <= fw and H <= fh:
                        s = (min(fw - W, fh - H), y, x)
                        if best is None or s < best[0]:
                            best = (s, i)
                if best is None:
                    ok = False
                    break
                x, y, fw, fh = free.pop(best[1])
                t.x, t.y, t.w, t.h = x + t.pad, y + t.pad, w, h
                if fw - W > fh - H:
                    free += [(x + W, y, fw - W, fh), (x, y + H, W, fh - H)]
                else:
                    free += [(x, y + H, fw, fh - H), (x + W, y, fw - W, H)]
            if ok:
                break
            scale *= 0.96
        self.tex_scale = scale
        atlas = Image.new("RGB", (TW, TH), (24, 24, 26))
        for t, w, h in items:
            im = t.img if t.img.size == (w, h) else t.img.resize((w, h), Image.LANCZOS)
            a = np.pad(np.asarray(im), ((t.pad, t.pad), (t.pad, t.pad), (0, 0)), mode="edge")
            atlas.paste(Image.fromarray(a), (t.x - t.pad, t.y - t.pad))
        return atlas

    def block_coord(self, p, part):
        """Operator mm -> block units of a north-facing block."""
        u, v, w = p[0] - self.W / 2, p[1], p[2] - self.D / 2
        off = 0.5 if part is None else 1 - self.parts / 2 + part  # part None: the whole console
        return off - u / self.mm, v / self.mm, 0.5 + w / self.mm

    @property
    def parts(self):
        """Blocks the console spans side by side."""
        return max(1, math.ceil(self.W / self.mm - 1e-6))

    def closed(self):
        """Layers of the console with every drawer shut."""
        return [None] + [(i, False) for i in range(len(self.drawers))]

    def opened(self):
        return [None] + [(i, True) for i in range(len(self.drawers))]

    def quads(self, part, layers=None):
        layers = layers or self.closed()
        for f in self.faces:
            if f.layer not in layers:
                continue
            pts, uvs = f.pts, f.uvs
            if part is not None and self.parts > 1:
                lo = self.W / 2 + (part - self.parts / 2) * self.mm
                pts, uvs = clip_poly(pts, uvs, 0, lo, False)
                if len(pts) >= 3:
                    pts, uvs = clip_poly(pts, uvs, 0, lo + self.mm, True)
                if len(pts) < 3 or np.linalg.norm(newell(pts)) < 1e-6:
                    continue
            t = f.tile
            U = [((t.x + s * t.w) / self.tex[0], (t.y + q * t.h) / self.tex[1]) for s, q in uvs]
            B = [self.block_coord(p, part) for p in pts]
            n = len(B)
            if n <= 4:
                yield B, U, f.glow
            else:  # fan of quads
                i = 1
                while i < n - 1:
                    k = [0, i, i + 1] + ([i + 2] if i + 2 < n else [])
                    yield [B[x] for x in k], [U[x] for x in k], f.glow
                    i += 2

    def write_obj(self, path, part, mtl, layers=None):
        vs, vts, vns, groups = {}, {}, {}, {False: [], True: []}

        def idx(d, k):
            return d.setdefault(k, len(d) + 1)

        for B, U, glow in self.quads(part, layers):
            n = newell([np.array(b) for b in B])
            length = np.linalg.norm(n)
            if length < 1e-12:
                continue
            n = n / length
            ni = idx(vns, tuple("%.3f" % (x + 0.0) for x in n))
            groups[glow].append(" ".join("%d/%d/%d" % (idx(vs, tuple("%.5f" % x for x in b)),
                                                       idx(vts, tuple("%.5f" % x for x in uv)), ni)
                                         for b, uv in zip(B, U)))
        with open(path, "w", newline="\n") as o:
            o.write("# Generated by tools/consoles/build.py\nmtllib %s\n" % mtl)
            for d, k in ((vs, "v"), (vts, "vt"), (vns, "vn")):
                for key in d:
                    o.write(k + " " + " ".join(key) + "\n")
            for glow, name in ((False, "body"), (True, "glow")):
                if groups[glow]:
                    o.write("o %s\nusemtl %s\n" % (name, name))
                    for f in groups[glow]:
                        o.write("f " + f + "\n")
        return sum(len(g) for g in groups.values())


def triangulate(poly):
    """Ear clipping, returns index triples."""
    idx = list(range(len(poly)))
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in idx)
    sg = 1 if area > 0 else -1
    out = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i, j, m = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i], poly[j], poly[m]
            if cross(a, b, c) * sg <= 0:
                continue
            if any(all(cross(e[0], e[1], poly[q]) * sg >= 0 for e in ((a, b), (b, c), (c, a)))
                   for q in idx if q not in (i, j, m)):
                continue
            out.append((i, j, m))
            idx.pop(k)
            break
        else:
            break
    out.append(tuple(idx))
    return out


class Panel:
    """A flat control surface: controls add geometry and bake slots, shadows and print."""

    def __init__(self, con, o, ea, eb, n, W, L, color, quad=True, noise=2.0, density=None, edge=True):
        self.c, self.o, self.ea, self.eb, self.n, self.W, self.L, self.color = con, o, ea, eb, n, W, L, color
        self.dens = density or con.density
        self.px = (max(4, round(W / self.dens)), max(4, round(L / self.dens)))
        self.k = SS * self.px[0] / W
        size = (self.px[0] * SS, self.px[1] * SS)
        self.img = Image.new("RGB", size, color)
        self.shadow = Image.new("L", size, 0)
        self.d, self.sd = ImageDraw.Draw(self.img), ImageDraw.Draw(self.shadow)
        self.noise, self.edge = noise, edge
        self._tile = con.tile(Image.new("RGB", self.px))
        if quad:
            con.poly([self.at(0, 0), self.at(W, 0), self.at(W, L), self.at(0, L)], n, self._tile,
                     [(0, 1), (1, 1), (1, 0), (0, 0)])

    def tile_ref(self):
        return self._tile

    def at(self, a, b, h=0.0):
        return self.o + self.ea * a + self.eb * b + self.n * h

    def uv_of(self, p):
        d = np.array(p, float) - self.o
        return (float(np.dot(d, self.ea)) / self.W, 1 - float(np.dot(d, self.eb)) / self.L)

    def xy(self, a, b):
        return a * self.k, (self.L - b) * self.k

    def rect(self, a, b, w, h, color, r=0, outline=None, lw=0.0, d=None):
        x0, y1 = self.xy(a, b)
        x1, y0 = self.xy(a + w, b + h)
        (d or self.d).rounded_rectangle((x0, y0, x1, y1), r * self.k, fill=color, outline=outline,
                                        width=int(lw * self.k))

    def shade(self, a, b, w, h, amount=150, grow=1.5):
        self.rect(a - grow, b - grow * 1.6, w + 2 * grow, h + 2 * grow, amount, 1, d=self.sd)

    def circle(self, a, b, r, color, outline=None, lw=0.0, d=None):
        x, y = self.xy(a, b)
        R = r * self.k
        (d or self.d).ellipse((x - R, y - R, x + R, y + R), fill=color, outline=outline, width=int(lw * self.k))

    def line(self, pts, color, lw=1.0, close=False):
        q = [self.xy(*p) for p in pts]
        if close:
            q.append(q[0])
        self.d.line(q, fill=color, width=max(1, int(lw * self.k)), joint="curve")

    def text(self, a, b, s, size, color, bold=True, anchor="mm"):
        self.d.text(self.xy(a, b), s, font=font(size * self.k * 1.35, bold), fill=color, anchor=anchor)

    # ---- controls ----------------------------------------------------------------------
    def keytile(self, w, h, color, legend, variant):
        key = (round(w), round(h), color, legend, variant)
        if key not in self.c.keycache:
            s = 8
            pw, ph = max(7, round(w / 1.25)), max(6, round(h / 1.25))
            im = Image.new("RGB", (pw * s, ph * s), mul(color, 0.82))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((s * 0.6, s * 0.5, pw * s - s * 0.6, ph * s - s * 0.9), s, fill=mul(color, 1.12))
            d.line((s, s * 0.7, pw * s - s, s * 0.7), fill=mul(color, 1.6), width=s // 2)
            if legend:
                r = random.Random(variant * 7 + 1)
                lw = pw * s * (0.28 + 0.4 * r.random())
                cx, cy = pw * s / 2, ph * s * (0.42 if ph > 8 else 0.5)
                d.rectangle((cx - lw / 2, cy - s * 0.55, cx + lw / 2, cy + s * 0.55), fill=legend)
                if ph > 9 and r.random() < 0.4:
                    d.rectangle((cx - lw / 3, cy + s * 1.6, cx + lw / 3, cy + s * 2.3), fill=mul(legend, 0.7))
            self.c.keycache[key] = self.c.tile(im.resize((pw, ph), Image.LANCZOS), 1)
        return self.c.keycache[key]

    def key(self, a, b, w=14, h=12, color=(60, 60, 62), legend=(200, 200, 200), H=5.0, led=None):
        """Key centred at (a, b)."""
        a, b = a - w / 2, b - h / 2
        self.shade(a, b, w, h)
        i = min(w, h) * 0.1
        bt = [self.at(a, b), self.at(a + w, b), self.at(a + w, b + h), self.at(a, b + h)]
        tp = [self.at(a + i, b + i, H), self.at(a + w - i, b + i, H),
              self.at(a + w - i, b + h - i, H), self.at(a + i, b + h - i, H)]
        t = self.keytile(w, h, color, legend, self.c.rng.randrange(6))
        self.c.hull(bt, tp, self.c.swatch(mul(color, 0.8)), t, [(0, 1), (1, 1), (1, 0), (0, 0)])
        if led:
            q = [self.at(a + w * .3, b + h * .68, H + .7), self.at(a + w * .7, b + h * .68, H + .7),
                 self.at(a + w * .7, b + h * .82, H + .7), self.at(a + w * .3, b + h * .82, H + .7)]
            self.c.poly(q, self.n, self.c.swatch(led), glow=True)

    def keys(self, a, b, cols, rows, pa, pb, skip=(), **kw):
        """Grid of keys; (a, b) is the centre of the lower-left key."""
        for r in range(rows):
            for c in range(cols):
                if (c, r) not in skip:
                    self.key(a + c * pa, b + r * pb, **kw)

    def fader(self, a, b, length, pos, cap=(15, 24), color=(58, 58, 60), mark=(235, 235, 235), lit=None,
              scale=None, H=11.0):
        """Vertical fader centred on a, slot from b to b+length, pos 0..1."""
        self.rect(a - 2.2, b - 3, 4.4, length + 6, (6, 6, 7), 2)
        if lit:
            self.rect(a - 1.4, b, 2.8, length * pos, lit)
        if scale:
            for i in range(11):
                y = b + length * i / 10
                self.line([(a - cap[0] * 0.62, y), (a - cap[0] * 0.3, y)], scale, 0.8)
        y = b + length * pos
        w, h = cap
        self.shade(a - w / 2, y - h / 2, w, h, 170, 2)
        P = lambda x, yy, z: self.at(a + x, y + yy, z)
        s, dk = self.c.swatch(color), self.c.swatch(mul(color, 0.78))
        hw, hh = w / 2, h / 2
        b0 = [P(-hw, -hh, 2), P(hw, -hh, 2), P(hw, hh, 2), P(-hw, hh, 2)]
        t0 = [P(-hw * .9, -hh, H), P(hw * .9, -hh, H), P(hw * .9, hh, H), P(-hw * .9, hh, H)]
        self.c.hull(b0, t0, dk)
        # Finger dip: two slopes meeting at the pointer line.
        m, dip = h * 0.06, H * 0.7
        up = [P(-hw * .9, m, dip), P(hw * .9, m, dip), t0[2], t0[3]]
        lo = [t0[0], t0[1], P(hw * .9, -m, dip), P(-hw * .9, -m, dip)]
        self.c.poly(up, self.n, s)
        self.c.poly(lo, self.n, self.c.swatch(mul(color, 1.15)))
        self.c.poly([lo[3], lo[2], up[1], up[0]], self.n, self.c.swatch(mark))

    def disc(self, a, b, r, h0, h1, r1, side, top, sides=20, uv=True, glow=False, side_glow=False):
        an = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
        B = [self.at(a + math.cos(t) * r, b + math.sin(t) * r, h0) for t in an]
        T = [self.at(a + math.cos(t) * r1, b + math.sin(t) * r1, h1) for t in an]
        U = [(0.5 + math.cos(t) * 0.5, 0.5 - math.sin(t) * 0.5) for t in an] if uv else None
        self.c.hull(B, T, side, top, U, glow, side_glow=side_glow)

    def knobtile(self, r, color, dimple):
        """Top of a grandMA / grandMA2 encoder: flat, thin bright rim, round finger dip near the edge."""
        key = ("knob", round(r), color, dimple)
        if key not in self.c.keycache:
            n = max(12, round(2 * r / .85))
            s = 6
            N = n * s
            im = Image.new("RGB", (N, N), color)
            d = ImageDraw.Draw(im)
            d.ellipse((0, 0, N - 1, N - 1), fill=mul(color, 1.3))
            d.ellipse((N * .035, N * .035, N * .965, N * .965), fill=color)
            if dimple:
                x, y, q = N * (.5 + dimple[0] * .5), N * (.5 - dimple[1] * .5), N * .17
                d.ellipse((x - q * 1.1, y - q * 1.1, x + q * 1.1, y + q * 1.1), fill=mul(color, 1.18))
                # A concave bowl: dark at the upper lip, lighter where the light reaches its lower side.
                for i in range(12):
                    t = i / 12
                    e = q * (1 - t)
                    d.ellipse((x - e, y - e + q * t * .5, x + e, y + e + q * t * .5), fill=mul(color, .42 + .5 * t))
            self.c.keycache[key] = self.c.tile(im.resize((n, n), Image.LANCZOS), 1)
        return self.c.keycache[key]

    def knob(self, a, b, r, H=15, color=(60, 60, 62), dimple=(-.2, .5), sides=24):
        """Single encoder: a wide disc on a narrower dark foot, chamfered at the top."""
        self.circle(a, b - r * .1, r * 1.12, 185, d=self.sd)
        foot = self.c.swatch(mul(color, .35))
        side, low = self.c.swatch(mul(color, .8)), self.c.swatch(mul(color, .55))
        self.disc(a, b, r * .84, 0, H * .2, r * .84, foot, None, sides)
        self.disc(a, b, r * .84, H * .2, H * .36, r, low, None, sides)
        self.disc(a, b, r, H * .36, H * .86, r, side, None, sides)
        self.disc(a, b, r, H * .86, H, r * .93, self.c.swatch(mul(color, 1.25)), self.knobtile(r, color, dimple), sides)

    def dualtile(self, r, color, inner):
        """Tops of the grandMA3 dual encoder: the outer ring's shallow dish, or the inner knob's."""
        key = ("dual", round(r), color, inner)
        if key not in self.c.keycache:
            n = max(12, round(2 * r / .85))
            s = 6
            N = n * s
            im = Image.new("RGB", (N, N), color)
            d = ImageDraw.Draw(im)
            el = lambda q, f: d.ellipse((N * (.5 - q), N * (.5 - q), N * (.5 + q) - 1, N * (.5 + q) - 1), fill=mul(color, f))
            if inner:
                el(.5, 1.55)
                el(.46, 1.2)
                el(.40, .62)
                for i in range(8):
                    el(.385 - i * .02, .72 + i * .035)
            else:
                el(.5, 1.5)
                el(.475, 1.0)
                for i in range(8):
                    el(.46 - i * .012, 1.0 - i * .05)
                el(.355, .3)
            self.c.keycache[key] = self.c.tile(im.resize((n, n), Image.LANCZOS), 1)
        return self.c.keycache[key]

    def dual_encoder(self, a, b, r=30, color=(40, 40, 43), ring=(255, 226, 190), key=True):
        """grandMA3 dual encoder: wide flat outer ring over a lit collar, low dished knob in the middle.

        The dual-encoder key sits at the lower left of each one.
        """
        sw = self.c.swatch
        self.circle(a, b - 2, r * 1.06, 190, d=self.sd)
        self.disc(a, b, r * .97, 0, 1.6, r * .97, sw((16, 16, 17)), sw((16, 16, 17)), 28, uv=False)
        self.disc(a, b, r * .95, 1.6, 3.2, r * .95, sw(ring), sw(ring), 28, uv=False, glow=True, side_glow=True)
        self.disc(a, b, r * .86, 3.2, 5.2, r, sw(mul(color, .45)), None, 28)
        self.disc(a, b, r, 5.2, 9, r, sw(mul(color, .95)), None, 28)
        self.disc(a, b, r, 9, 10.6, r * .95, sw(mul(color, 1.6)), self.dualtile(r, color, False), 28)
        self.disc(a, b, r * .64, 10.6, 14, r * .64, sw(mul(color, .8)), None, 24)
        self.disc(a, b, r * .64, 14, 15, r * .6, sw(mul(color, 1.6)), self.dualtile(r * .6, color, True), 24)
        if key:
            x, y = a - r * .93, b - r * .87
            self.circle(x, y, 5.4, 150, d=self.sd)
            self.disc(x, y, 4.2, 0, 3.6, 3.7, sw((26, 26, 28)), sw((54, 54, 58)), 12, uv=False)

    def mini_encoder(self, a, b, led=(255, 255, 255), r=4.6, color=(48, 48, 51)):
        self.circle(a, b, r * 1.25, 140, d=self.sd)
        self.disc(a, b, r, 0, 10, r * .85, self.c.swatch(color), self.c.swatch(mul(color, 1.2)), 8, uv=False)
        s = self.c.swatch(led)
        self.disc(a, b, r * .5, 10, 10.8, r * .5, s, s, 6, uv=False, glow=True, side_glow=True)

    def ball(self, a, b, r, color=(250, 140, 20), ring=(22, 22, 23), glow=True):
        self.circle(a, b, r * 1.45, 130, d=self.sd)
        rs = self.c.swatch(ring)
        self.disc(a, b, r * 1.35, 0, 4, r * 1.25, rs, rs, 24, uv=False)
        prev = None
        for i in range(5):
            t = math.pi / 2 * i / 5
            rr, hh = r * math.cos(t), 4 + r * 0.72 * math.sin(t)
            if prev:
                self.disc(a, b, prev[0], prev[1], hh, rr, self.c.swatch(mul(color, 0.72 + 0.1 * i)),
                          self.c.swatch(mul(color, 1.15)) if i == 4 else None, 20, uv=False, glow=glow, side_glow=glow)
            prev = (rr, hh)

    def wheel(self, a, b, w, length, color=(40, 40, 42), H=13):
        """Level wheel standing out of the panel, running up-slope; (a, b) is the centre."""
        self.rect(a - w / 2 - 2, b - length / 2 - 2, w + 4, length + 4, (5, 5, 6), 2)
        n = 10
        prof = [(-math.cos(math.pi * i / n) * length / 2, math.sin(math.pi * i / n) * H) for i in range(n + 1)]
        for i in range(n):
            (y0, h0), (y1, h1) = prof[i], prof[i + 1]
            s = self.c.swatch(mul(color, 1.35 if i % 2 else 0.8))
            q = [self.at(a - w / 2, b + y0, h0), self.at(a + w / 2, b + y0, h0),
                 self.at(a + w / 2, b + y1, h1), self.at(a - w / 2, b + y1, h1)]
            self.c.poly(q, self.n + self.eb * ((y0 + y1) / length * 1.0), s)
        for sgn in (-1, 1):
            self.c.poly([self.at(a + sgn * w / 2, b + y, h) for y, h in prof], self.ea * sgn,
                        self.c.swatch(mul(color, 0.7)))

    def screen(self, a, b, w, h, draw, bezel=4, density=1.25, color=(10, 10, 11), H=2.5, glow=True):
        """Lit display; draw(d, W, H, rng) paints it in pixels."""
        pw, ph = round(w / density), round(h / density)
        im = Image.new("RGB", (pw * 2, ph * 2), (8, 8, 10))
        draw(ImageDraw.Draw(im), pw * 2, ph * 2, self.c.rng)
        im = im.resize((pw, ph), Image.LANCZOS)
        self.rect(a - bezel, b - bezel, w + 2 * bezel, h + 2 * bezel, color, 2)
        x0, y0 = self.xy(a, b + h)
        x1, y1 = self.xy(a + w, b)
        # Also baked into the panel, so distant depth fighting stays invisible.
        self.img.paste(im.resize((int(x1 - x0), int(y1 - y0))), (int(x0), int(y0)))
        t = self.c.tile(im)
        bt = [self.at(a - bezel, b - bezel), self.at(a + w + bezel, b - bezel),
              self.at(a + w + bezel, b + h + bezel), self.at(a - bezel, b + h + bezel)]
        tp = [self.at(a, b, H), self.at(a + w, b, H), self.at(a + w, b + h, H), self.at(a, b + h, H)]
        self.c.hull(bt, tp, self.c.swatch(color), t, [(0, 1), (1, 1), (1, 0), (0, 0)], glow)

    def pad(self, outline, H, color, top=None, inset=3):
        """Raised convex pad (arm rests, covers) given as panel (a, b) points."""
        ca = sum(p[0] for p in outline) / len(outline)
        cb = sum(p[1] for p in outline) / len(outline)
        sh = lambda a, b: (a + math.copysign(min(inset, abs(ca - a)), ca - a),
                           b + math.copysign(min(inset, abs(cb - b)), cb - b))
        bt = [self.at(a, b) for a, b in outline]
        tp = [self.at(*sh(a, b), H) for a, b in outline]
        self.c.hull(bt, tp, self.c.swatch(mul(color, 0.85)), self.c.swatch(top or color))

    def bake(self):
        sh = self.shadow.filter(ImageFilter.GaussianBlur(1.3 * self.k))
        a = np.asarray(self.img, float)
        a = a * (1 - np.asarray(sh, float)[..., None] / 255 * 0.75)
        im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize(self.px, Image.LANCZOS)
        a = np.array(im, float)
        rs = np.random.RandomState(len(self.c.panels) * 13 + self.px[0])
        a = a + rs.normal(0, self.noise, a.shape[:2])[..., None]
        if self.edge:
            a[0] *= 1.35
            a[:, 0] *= 1.2
            a[:, -1] *= 0.85
            a[-1] *= 0.8
        self._tile.img = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


# ---- preview renderer ------------------------------------------------------------------
def render(con, size=(900, 600), yaw=25, pitch=30, bg=None, fill=0.94, ss=2, back=False, night=False, layers=None):
    """Orthographic render with Minecraft's per-direction shading and back-face culling."""
    W, H = size[0] * ss, size[1] * ss
    tex = np.asarray(con.atlas, float)
    y, p = math.radians(yaw + (180 if back else 0)), math.radians(pitch)
    # Model space: the front faces -z. The camera sits at -z looking +z, so screen x = -X.
    quads = list(con.quads(None, layers))
    R1 = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    R2 = np.array([[1, 0, 0], [0, math.cos(p), math.sin(p)], [0, -math.sin(p), math.cos(p)]])
    R = R2 @ R1
    P = [(np.array(B) - 0.5) @ R.T for B, _, _ in quads]
    allp = np.concatenate(P)
    sx, sy = -allp[:, 0], -allp[:, 1]
    sc = min(W * fill / (sx.max() - sx.min()), H * fill / (sy.max() - sy.min()))
    ox, oy = W / 2 - sc * (sx.max() + sx.min()) / 2, H / 2 - sc * (sy.max() + sy.min()) / 2
    zb = np.full((H, W), 1e9)
    out = np.zeros((H, W, 4))
    for (B, U, glow), q in zip(quads, P):
        n = newell([np.array(b) for b in B])
        length = np.linalg.norm(n)
        if length < 1e-12:
            continue
        n /= length
        if (R @ n)[2] > -1e-6:
            continue
        k = int(np.argmax(np.abs(n)))
        s = 1.0 if glow else ((1.0 if n[1] > 0 else 0.5) if k == 1 else (0.8 if k == 2 else 0.6))
        if night and not glow:
            s *= 0.25
        X, Y, Z = -q[:, 0] * sc + ox, -q[:, 1] * sc + oy, q[:, 2]
        for tri in ((0, 1, 2), (0, 2, 3))[: len(B) - 2]:
            x, yy, z = X[list(tri)], Y[list(tri)], Z[list(tri)]
            den = (yy[1] - yy[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (yy[0] - yy[2])
            if abs(den) < 1e-9:
                continue
            x0, x1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1)
            y0, y1 = max(0, int(yy.min())), min(H - 1, int(yy.max()) + 1)
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            a = ((yy[1] - yy[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - yy[2])) / den
            b = ((yy[2] - yy[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - yy[2])) / den
            c = 1 - a - b
            m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            zz = a * z[0] + b * z[1] + c * z[2]
            m &= zz < zb[y0:y1 + 1, x0:x1 + 1]
            if not m.any():
                continue
            uv = [U[t] for t in tri]
            tu = (a * uv[0][0] + b * uv[1][0] + c * uv[2][0])[m] * con.tex[0]
            tv = (a * uv[0][1] + b * uv[1][1] + c * uv[2][1])[m] * con.tex[1]
            col = tex[np.clip(tv.astype(int), 0, con.tex[1] - 1), np.clip(tu.astype(int), 0, con.tex[0] - 1)] * s
            zb[y0:y1 + 1, x0:x1 + 1][m] = zz[m]
            out[y0:y1 + 1, x0:x1 + 1][m] = np.concatenate([col, np.full((len(col), 1), 255.0)], 1)
    out[..., :3] *= out[..., 3:] / 255
    out = out.reshape(size[1], ss, size[0], ss, 4).mean((1, 3))
    al = out[..., 3:] / 255
    rgb = out[..., :3] / np.maximum(al, 1e-6)
    im = Image.fromarray(np.clip(np.concatenate([rgb, out[..., 3:]], 2), 0, 255).astype("uint8"), "RGBA")
    if bg:
        b = Image.new("RGBA", im.size, bg + (255,))
        b.alpha_composite(im)
        im = b
    return im
