"""Renders contact sheets: python preview.py <out dir> [id substring ...]

Consoles with drawers also get a sheet with every drawer open."""
import os
import sys
import time

from PIL import Image, ImageDraw

from lib import font, render
from models import BUILDERS


def main():
    out, want = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    for b in BUILDERS:
        t = time.time()
        c = b()
        if want and not any(w in c.id for w in want):
            continue
        c.finish()
        for suffix, layers in (("", c.closed()), ("_open", c.opened()))[: 2 if c.drawers else 1]:
            im = Image.new("RGB", (1500, 1000), (150, 156, 164))
            for (x, y, w, h), kw in (((0, 0, 1000, 1000), dict(yaw=22, pitch=38)), ((1000, 0, 500, 500), dict(yaw=0, pitch=75)),
                                     ((1000, 500, 500, 500), dict(yaw=20, pitch=15, back=True))):
                r = render(c, (w, h), ss=2 if w > 600 else 1, layers=layers, **kw)
                im.paste(r, (x, y), r)
            n = sum(1 for _ in c.quads(None, layers))
            ImageDraw.Draw(im).text((12, 10), "%s%s  %d quads, texture scale %.2f" % (c.id, suffix, n, c.tex_scale),
                                    font=font(22), fill=(0, 0, 0))
            im.save(os.path.join(out, c.id + suffix + ".png"))
        print(c.id, n, "quads", "tex %.2f" % c.tex_scale, "%.1fs" % (time.time() - t), flush=True)


main()
