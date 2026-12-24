"""Renders contact sheets: python preview.py <out dir> [id substring ...]

Consoles with drawers also get a sheet with every drawer open."""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

from etc import ETC
from lib import font, render
from models import BUILDERS


def main():
    out, want = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    ids = [b().id if want else "" for b in BUILDERS + ETC]
    jobs = [i for i, cid in enumerate(ids) if not want or any(w in cid for w in want)]
    with ProcessPoolExecutor() as pool:
        for line in pool.map(sheet, [out] * len(jobs), jobs):
            print(line, flush=True)


def sheet(out, i):
    t = time.time()
    c = (BUILDERS + ETC)[i]()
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
    return "%s %d quads tex %.2f %.1fs" % (c.id, n, c.tex_scale, time.time() - t)


if __name__ == "__main__":
    main()
