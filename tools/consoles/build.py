"""Generates every console asset. Run from anywhere:  python tools/consoles/build.py

Writes OBJ models, textures, icons, blockstates, item models, loot tables, recipes, the pickaxe
tag, language entries and ConsoleModel.java (names and hitboxes). Needs Pillow and numpy.
"""
import json
import os

from lib import render
from models import BUILDERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "src", "main", "resources")
MOD = "showcontrolessentials"
ASSETS, DATA = os.path.join(RES, "assets", MOD), os.path.join(RES, "data", MOD)
JAVA = os.path.join(ROOT, "src", "main", "java", "dev", "showcontrolessentials", "block", "ConsoleModel.java")
WIDE = 1000  # wider than one block: built as a left and a right half


def path(*p):
    f = os.path.join(*p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def dump(obj, *p):
    with open(path(*p), "w", newline="\n", encoding="utf-8") as o:
        json.dump(obj, o, indent=2, ensure_ascii=False)
        o.write("\n")


def obj_json(cid, suffix):
    return {
        "loader": "forge:obj",
        "model": "%s:models/block/console/%s%s.obj" % (MOD, cid, suffix),
        "flip_v": False,
        "automatic_culling": False,
        "shade_quads": True,
        "emissive_ambient": True,
        "ambientocclusion": False,
        "render_type": "minecraft:solid",
        "textures": {"tex": "%s:block/console/%s" % (MOD, cid), "particle": "%s:block/console/%s" % (MOD, cid)},
    }


def item_json(c):
    s = 0.62 if c.W > WIDE else 0.8
    return {
        "parent": "forge:item/default",
        "gui_light": "front",
        "loader": "forge:separate_transforms",
        "base": {
            "parent": "%s:block/console/%s" % (MOD, c.id),
            "display": {
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 4, 1], "scale": [s * .55] * 3},
                "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 4, 1], "scale": [s * .55] * 3},
                "firstperson_righthand": {"rotation": [10, 160, 0], "translation": [0, 5, 0], "scale": [s * .65] * 3},
                "firstperson_lefthand": {"rotation": [10, 200, 0], "translation": [0, 5, 0], "scale": [s * .65] * 3},
                "ground": {"translation": [0, 5, 0], "scale": [s * .6] * 3},
                "head": {"translation": [0, 14, 0], "scale": [1, 1, 1]},
                "fixed": {"rotation": [-60, 180, 0], "translation": [0, 0, -2], "scale": [s] * 3},
            },
        },
        "perspectives": {
            "gui": {"parent": "minecraft:item/generated", "textures": {"layer0": "%s:item/console/%s" % (MOD, c.id)}}
        },
    }


def shape_boxes(c):
    """Hitboxes in block units relative to the console centre, x mirrored like the model."""
    out = []
    for u0, u1, v0, v1, w0, w1 in c.boxes:
        b = (-(u1 - c.W / 2) / 1000, v0 / 1000, (w0 - c.D / 2) / 1000, -(u0 - c.W / 2) / 1000, v1 / 1000, (w1 - c.D / 2) / 1000)
        out.append(tuple(round(x, 4) + 0.0 for x in b))
    return out


def main():
    cons = []
    for build in BUILDERS:
        c = build()
        c.finish()
        cons.append(c)
        wide = c.W > WIDE
        quads = c.write_obj(path(ASSETS, "models", "block", "console", c.id + ".obj"), "single", "console.mtl")
        dump(obj_json(c.id, ""), ASSETS, "models", "block", "console", c.id + ".json")
        parts = ("left", "right") if wide else ()
        for part in parts:
            c.write_obj(path(ASSETS, "models", "block", "console", "%s_%s.obj" % (c.id, part)), part, "console.mtl")
            dump(obj_json(c.id, "_" + part), ASSETS, "models", "block", "console", "%s_%s.json" % (c.id, part))
        c.atlas.save(path(ASSETS, "textures", "block", "console", c.id + ".png"), optimize=True)
        render(c, (128, 128), yaw=28, pitch=34, fill=.98, ss=4).save(
            path(ASSETS, "textures", "item", "console", c.id + ".png"), optimize=True)
        variants = {}
        for facing, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            for part in parts or (None,):
                v = {"model": "%s:block/console/%s%s" % (MOD, c.id, "_" + part if part else "")}
                if y:
                    v["y"] = y
                variants["facing=" + facing + (",part=" + part if part else "")] = v
        dump({"variants": variants}, ASSETS, "blockstates", c.id + ".json")
        dump(item_json(c), ASSETS, "models", "item", c.id + ".json")

        conditions = [{"condition": "minecraft:survives_explosion"}]
        if wide:  # only one half drops the item
            conditions.append({"condition": "minecraft:block_state_property", "block": "%s:%s" % (MOD, c.id),
                               "properties": {"part": "left"}})
        dump({"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [
            {"type": "minecraft:item", "name": "%s:%s" % (MOD, c.id)}], "conditions": conditions}]},
            DATA, "loot_tables", "blocks", c.id + ".json")
        dump({"type": "minecraft:stonecutting", "ingredient": {"item": "minecraft:iron_block"},
              "result": "%s:%s" % (MOD, c.id), "count": 1}, DATA, "recipes", c.id + ".json")
        print("%-32s %5d quads  texture %s x%.2f  %.3f x %.3f m" % (c.id, quads, c.tex, c.tex_scale, c.W / 1000, c.D / 1000))

    with open(path(ASSETS, "models", "block", "console", "console.mtl"), "w", newline="\n") as o:
        o.write("# body follows the world light, glow (screens, LEDs) is always lit\n"
                "newmtl body\nKa 0 0 0\nKd 1 1 1\nmap_Kd #tex\n\nnewmtl glow\nKa 1 1 1\nKd 1 1 1\nmap_Kd #tex\n")

    dump({"parent": "minecraft:recipes/root",
          "criteria": {"has_iron_block": {"trigger": "minecraft:inventory_changed",
                                          "conditions": {"items": [{"items": ["minecraft:iron_block"]}]}}},
          "requirements": [["has_iron_block"]],
          "rewards": {"recipes": ["%s:%s" % (MOD, c.id) for c in cons]}},
         DATA, "advancements", "recipes", "decorations", "grandma_consoles.json")

    tag = os.path.join(RES, "data", "minecraft", "tags", "blocks", "mineable", "pickaxe.json")
    t = json.load(open(tag, encoding="utf-8"))
    ids = ["%s:%s" % (MOD, c.id) for c in cons]
    t["values"] = [v for v in t["values"] if not v.startswith(MOD + ":grandma")] + ids
    dump(t, tag)

    lang = os.path.join(ASSETS, "lang", "en_us.json")
    old = json.load(open(lang, encoding="utf-8"))
    new = {}
    for k, v in old.items():
        if k.startswith("block.%s.grandma" % MOD):
            continue
        new[k] = v
        if k == "block.%s.midi_button" % MOD:
            new.update({"block.%s.%s" % (MOD, c.id): c.name for c in cons})
    dump(new, lang)

    rows = []
    for c in cons:
        boxes = ",\n".join("            {%s}" % ", ".join("%s" % x for x in b) for b in shape_boxes(c))
        rows.append('    %s("%s", %s, new double[][] {\n%s\n    })' % (c.id.upper(), c.id, "true" if c.W > WIDE else "false", boxes))
    with open(path(JAVA), "w", newline="\n") as o:
        o.write("""package dev.showcontrolessentials.block;

/**
 * Every decorative console with its hitbox. Generated by tools/consoles/build.py - do not edit.
 *
 * <p>Boxes are {x0, y0, z0, x1, y1, z1} in blocks for a north-facing console, with x and z
 * measured from the centre of the console.</p>
 */
public enum ConsoleModel {
%s;

    private final String id;
    private final boolean wide;
    private final double[][] boxes;

    ConsoleModel(String id, boolean wide, double[][] boxes) {
        this.id = id;
        this.wide = wide;
        this.boxes = boxes;
    }

    public String id() {
        return id;
    }

    /** True when the console is wider than one block and is built from two halves. */
    public boolean wide() {
        return wide;
    }

    double[][] boxes() {
        return boxes;
    }
}
""" % ",\n".join(rows))


if __name__ == "__main__":
    main()
