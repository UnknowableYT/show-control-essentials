"""Generates every console asset. Run from anywhere:  python tools/consoles/build.py

Writes OBJ models, textures, icons, blockstates, item models, loot tables, recipes, the pickaxe
tag, language entries and ConsoleModel.java (names and hitboxes). Needs Pillow and numpy.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

from lib import render
from etc import ETC
from models import BUILDERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "src", "main", "resources")
MOD = "showcontrolessentials"
ASSETS, DATA = os.path.join(RES, "assets", MOD), os.path.join(RES, "data", MOD)
JAVA = os.path.join(ROOT, "src", "main", "java", "dev", "showcontrolessentials", "block", "ConsoleModel.java")
GENERATED = ("grandma", "ma_", "etc_")  # what the ids of generated blocks start with
NAMES = {2: ("left", "right"), 3: ("left", "center", "right"), 4: ("left", "center_left", "center_right", "right")}  # parts as the operator sees them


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
    s = {1: 0.8, 2: 0.62, 3: 0.45, 4: 0.38}[c.parts]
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


def shape_boxes(c, layer=None):
    """Hitboxes in block units relative to the console centre, x mirrored like the model."""
    out, mm = [], c.mm
    for u0, u1, v0, v1, w0, w1 in c.layer_boxes.get(layer, []):
        b = (-(u1 - c.W / 2) / mm, v0 / mm, (w0 - c.D / 2) / mm, -(u0 - c.W / 2) / mm, v1 / mm, (w1 - c.D / 2) / mm)
        out.append(tuple(round(x, 4) + 0.0 for x in b))
    return out


def drawer_models(c, parts):
    """Writes every drawer, shut and open, cut to the blocks it lies in: [(part, drawer, open, model)]."""
    out = []
    for d in range(len(c.drawers)):
        for i, part in enumerate(parts):
            for opened in (False, True):
                layers = [(d, opened)]
                if next(c.quads(i, layers), None) is None:
                    continue
                suffix = "_%s_drawer_%d_%s" % (part, d + 1, "open" if opened else "closed")
                c.write_obj(path(ASSETS, "models", "block", "console", c.id + suffix + ".obj"), i, "console.mtl", layers)
                dump(obj_json(c.id, suffix), ASSETS, "models", "block", "console", c.id + suffix + ".json")
                out.append((part, d, opened, "%s:block/console/%s%s" % (MOD, c.id, suffix)))
    return out


def multipart(variants, drawers):
    """Blockstate that adds each drawer to the fixed body of the console."""
    cases = []
    for key, model in variants.items():
        when = dict(k.split("=") for k in key.split(","))
        cases.append({"when": when, "apply": model})
        for part, d, opened, name in drawers:
            if part == when["part"]:
                cases.append({"when": dict(when, **{"drawer_%d" % (d + 1): "true" if opened else "false"}),
                              "apply": dict(model, model=name)})
    return {"multipart": cases}


def write_console(i):
    """Writes the assets of one console."""
    c = (BUILDERS + ETC)[i]()
    c.finish()
    wide = c.parts > 1
    quads = c.write_obj(path(ASSETS, "models", "block", "console", c.id + ".obj"), None, "console.mtl")
    dump(obj_json(c.id, ""), ASSETS, "models", "block", "console", c.id + ".json")
    parts = NAMES[c.parts] if wide else ()
    for i, part in enumerate(parts):
        c.write_obj(path(ASSETS, "models", "block", "console", "%s_%s.obj" % (c.id, part)), i, "console.mtl", [None])
        dump(obj_json(c.id, "_" + part), ASSETS, "models", "block", "console", "%s_%s.json" % (c.id, part))
    drawers = drawer_models(c, parts)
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
    if drawers:
        dump(multipart(variants, drawers), ASSETS, "blockstates", c.id + ".json")
    else:
        dump({"variants": variants}, ASSETS, "blockstates", c.id + ".json")
    dump(item_json(c), ASSETS, "models", "item", c.id + ".json")

    conditions = [{"condition": "minecraft:survives_explosion"}]
    if wide:  # only the left part drops the item
        conditions.append({"condition": "minecraft:block_state_property", "block": "%s:%s" % (MOD, c.id),
                           "properties": {"part": "left"}})
    dump({"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": "%s:%s" % (MOD, c.id)}], "conditions": conditions}]},
        DATA, "loot_tables", "blocks", c.id + ".json")
    dump({"type": "minecraft:stonecutting", "ingredient": {"item": "minecraft:iron_block"},
          "result": "%s:%s" % (MOD, c.id), "count": 1}, DATA, "recipes", c.id + ".json")
    print("%-36s %5d quads  texture %s x%.2f  %.3f x %.3f blocks" % (c.id, quads, c.tex, c.tex_scale, c.W / c.mm, c.D / c.mm))
    # Only sizes, hitboxes and names are still needed; drawings cannot go back to the parent process.
    c.panels, c.faces, c.tiles, c.sw, c.keycache, c.atlas = [], [], [], {}, {}, None
    return c


def main():
    with ProcessPoolExecutor() as pool:
        cons = list(pool.map(write_console, range(len(BUILDERS + ETC))))

    with open(path(ASSETS, "models", "block", "console", "console.mtl"), "w", newline="\n") as o:
        o.write("# body follows the world light, glow (screens, LEDs) is always lit\n"
                "newmtl body\nKa 0 0 0\nKd 1 1 1\nmap_Kd #tex\n\nnewmtl glow\nKa 1 1 1\nKd 1 1 1\nmap_Kd #tex\n")

    dump({"parent": "minecraft:recipes/root",
          "criteria": {"has_iron_block": {"trigger": "minecraft:inventory_changed",
                                          "conditions": {"items": [{"items": ["minecraft:iron_block"]}]}}},
          "requirements": [["has_iron_block"]],
          "rewards": {"recipes": ["%s:%s" % (MOD, c.id) for c in cons]}},
         DATA, "advancements", "recipes", "decorations", "consoles.json")

    tag = os.path.join(RES, "data", "minecraft", "tags", "blocks", "mineable", "pickaxe.json")
    t = json.load(open(tag, encoding="utf-8"))
    ids = ["%s:%s" % (MOD, c.id) for c in cons]
    t["values"] = [v for v in t["values"] if not v.startswith(tuple(MOD + ":" + g for g in GENERATED))] + ids
    dump(t, tag)

    lang = os.path.join(ASSETS, "lang", "en_us.json")
    old = json.load(open(lang, encoding="utf-8"))
    new = {}
    for k, v in old.items():
        if k.startswith(tuple("block.%s.%s" % (MOD, g) for g in GENERATED)) or ".rackworks." in k:
            continue
        new[k] = v
        if k == "block.%s.midi_button" % MOD:
            new.update({"block.%s.%s" % (MOD, c.id): c.name for c in cons})
    for c in cons:  # RackWorks looks its gear up under its own keys
        if c.rack:
            new["block.rackworks." + c.id] = c.name
            new["tooltip.rackworks.%s.1" % c.id] = "%dU rack unit, fits every RackWorks rack" % c.rack[0]
            new["tooltip.rackworks.%s.2" % c.id] = "Decorative: its sockets do not work"
    dump(new, lang)

    def java_boxes(boxes):
        """Text, because array literals of this many boxes outgrow the size limit of a static initializer."""
        return 'boxes("%s")' % "; ".join(" ".join("%g" % x for x in b) for b in boxes)

    def rack_java(c):
        if not c.rack:
            return "null"
        units, back = c.rack
        z = lambda w: round(0.5 + (w - c.D / 2) / c.mm, 5)
        return "new Rack(%d, %s, %s, %s)" % (units, round((units * 44.45 - .8) / c.mm, 5), z(back), z(c.D))

    rows = []
    for c in cons:
        args = ['"%s"' % c.id, "%d" % c.parts, rack_java(c), java_boxes(shape_boxes(c))]
        for d, (u0, u1) in enumerate(c.drawers):
            args.append("\n            new Drawer(%s, %s, %s,\n                    %s)" % (
                round((c.W / 2 - u1) / c.mm, 4), round((c.W / 2 - u0) / c.mm, 4),
                java_boxes(shape_boxes(c, (d, False))), java_boxes(shape_boxes(c, (d, True)))))
        rows.append("    %s(%s)" % (c.id.upper(), ", ".join(args).replace(", \n", ",\n")))
    with open(path(JAVA), "w", newline="\n") as o:
        o.write("""package dev.showcontrolessentials.block;

import org.jetbrains.annotations.Nullable;

import java.util.Arrays;
import java.util.List;

/**
 * Every decorative console with its hitbox. Generated by tools/consoles/build.py - do not edit.
 *
 * <p>Boxes are {x0, y0, z0, x1, y1, z1} in blocks for a north-facing console, with x and z
 * measured from the centre of the console.</p>
 */
public enum ConsoleModel {
%s;

    private final String id;
    private final int parts;
    @Nullable
    private final Rack rack;
    private final double[][] boxes;
    private final List<Drawer> drawers;

    ConsoleModel(String id, int parts, @Nullable Rack rack, double[][] boxes, Drawer... drawers) {
        this.id = id;
        this.parts = parts;
        this.rack = rack;
        this.boxes = boxes;
        this.drawers = List.of(drawers);
    }

    /** Reads boxes written as six numbers each, separated by semicolons. */
    private static double[][] boxes(String text) {
        return Arrays.stream(text.split("; "))
                .map(box -> Arrays.stream(box.split(" ")).mapToDouble(Double::parseDouble).toArray())
                .toArray(double[][]::new);
    }

    public String id() {
        return id;
    }

    /** How many blocks wide the console is (1 to 4); wider ones are built from that many parts. */
    public int parts() {
        return parts;
    }

    /** Where it sits in a 19-inch rack, or null when it is not a rack unit. */
    @Nullable
    public Rack rack() {
        return rack;
    }

    /** Hitboxes of everything but the drawers. */
    double[][] boxes() {
        return boxes;
    }

    /** Pull-out drawers from the operator's left to right. */
    public List<Drawer> drawers() {
        return drawers;
    }

    /** A drawer lying between x0 and x1, with its hitboxes when shut and when open. */
    public record Drawer(double x0, double x1, double[][] closed, double[][] open) {
    }

    /**
     * A rack unit, one block wide at RackWorks' scale: its height in units and in blocks, and the z of the
     * back of its ears and of its rear, facing north.
     */
    public record Rack(int units, double height, double mountZ, double rearZ) {
    }
}
""" % ",\n".join(rows))


if __name__ == "__main__":
    main()
