#!/usr/bin/env python3
"""Build a playable ROM of Diddy Kong Racing with older data that survived in the game itself and in two later games of the same studio.

usage: early_rom.py [DEMO] [--dinosaur-planet ROM] [--stage early|after|both] [--parts a,b] [--use 526=256]
                    [--version us_v77] [--out FILE]

DEMO is your own disc image of the E3 2002 demo of Star Fox Adventures, or a folder with its files (see star_fox_demo.py).
ROM is your own copy of Dinosaur Planet (see dinosaur_planet.py). Neither holds the program of Diddy Kong Racing, so your own
ROM in baseroms/ supplies the game; this only replaces data in it. The result is not a prototype: it is the released game with
the older data that has an obvious place in it. Do not share the output. Without DEMO and ROM only the parts marked "own" are built.

Stages:
  early   everything from the demo disc, whose files are from before the release or close to it, and the older pictures that the
          released game still has but does not show ("own")
  after   what Dinosaur Planet has in another form than the released game
  both    everything that the given sources allow; they touch different things (default)

Parts, to build only some of it:
{parts}
See docs/star_fox_adventures_demo.md and docs/dinosaur_planet.md.
"""
import argparse
import re
import struct
from pathlib import Path

import assets as A
import dinosaur_planet as D
from compare_tracks import offsets
from star_fox_demo import read_source
from versions import VERSIONS

PARTS = {
    "text": ("early", "menu text"),
    "race": ("early", "race position with ST, ND, RD and TH, FINISH, GO!, LAP"),
    "textures": ("early", "textures of the 3D bank with the size and format of the released ones"),
    "older": ("early", "textures that were made smaller or redrawn later, at their old size"),
    "sprites": ("early", "three balloons and the fans of the vehicles"),
    "effects": ("early", "settings of the particles"),
    "coins": ("own", "gold coins instead of bananas"),
    "signs": ("own", "earlier signs of five courses and the sun on Taj's pad"),
    "doors": ("after", "the larger level door"),
    "snow": ("after", "two level textures with small changes"),
}
__doc__ = __doc__.replace("{parts}", "\n".join(f"  {k:9} {text} ({stage})" for k, (stage, text) in PARTS.items()))

# (entry of TEX.bin, texture of the 3D bank that shows the same thing in its released design)
TEXTURES = (
    (462, 5), (478, 140),                               # water
    (484, 31), (484, 165), (485, 163), (486, 164),      # arrow signs, pink instead of blue
    (560, 339), (561, 466), (565, 343),                 # Bumper: eyes and two plain colours, blue instead of grey
    (588, 70), (612, 107), (645, 124), (831, 1144),     # walls and a fence, small changes
    (626, 451), (627, 452),                             # sky
    (707, 434), (710, 436), (778, 564), (830, 627),     # green dinosaur, tiny changes
    (717, 179),                                         # chrome of a menu model
    (520, 246), (791, 224),                             # ivy and rock of the levels
)
OLDER = (
    (558, 337), (559, 338), (563, 341), (566, 344), (769, 346),         # Bumper: body, goggles, nose, stripes
    (581, 614), (582, 661), (583, 671), (585, 694), (686, 381), (803, 473), (571, 384),     # vehicles, characters
    (692, 932), (786, 1063), (787, 1066),                               # Rare logo
    (643, 123), (556, 324), (593, 83), (826, 453), (554, 318), (823, 256),      # scenery
    (719, 1140), (711, 525), (712, 437), (797, 352),                    # dinosaurs, Banjo's backpack
)
# Race position 1st to 8th: the 2D texture with one frame per number, and the tiles that make up each early number
POSITION, DIGITS = 294, ((23,), (24, 25), (26,), (27, 28), (29, 30), (31,), (32,), (33,))
# Sprite: its early tiles. They are added to the end of the 2D bank.
RACE = {62: (((14, 15, 16, 17, 18),), True), 64: (((19, 20, 21),), True)}  # "FINISH", "GO!"
LAP = 22, 289                               # its slash and numbers are too large for the released display
ENDINGS = 295, ((41,), (42,), (43,), (44,))     # ST, ND, RD, TH
SPRITES = {147: (((147, 148),), False), 148: (((143, 144),), False), 149: (((145, 146),), False),   # balloons
           183: (tuple((n,) for n in range(404, 420)), False),              # fans, 16 views each
           184: (tuple((n,) for n in range(420, 436)), False)}
UNFINISHED = (12, 13)                       # behaviours that hold only default values in the demo
SNOW = {0x45: (194, 1002), 0xCAC: (1103,)}  # entry of TEX1.bin: textures of the 3D bank (194 is an unused copy of 1002)
DOOR = (585, 245)                           # model of Dinosaur Planet, object model it comes from
# Older pictures that are still in the released ROM, not in use, and the textures in their place
SIGNS = ((1187, 1267), (1188, 1268), (1189, 1269), (1190, 1270),    # Sherbet Island: plain lettering
         (1288, 1368),                      # "TWILIGHT CITY": "STAR CITY"
         (594, 248))                        # half of the pad: a sun, an elephant
COIN, BANANA, STILL = 159, 156, 161         # sprites: coin, spinning banana, the one on the race display
SAME_LAYOUT = ("us_v77", "pal_v77")         # the later builds have more strings and other texture numbers


def header_checksums(rom):
    """The two words at 0x10 that the boot code (CIC 6103) compares with the first MiB after itself."""
    mask = 0xFFFFFFFF
    a = b = c = d = e = f = 0xA3886759
    for v in struct.unpack_from(">262144I", rom, 0x1000):
        if f + v > mask:
            d += 1
        f = f + v & mask
        c ^= v
        shift = v & 31
        r = (v << shift | v >> 32 - shift) & mask
        e = e + r & mask
        b ^= r if b > v else f ^ v
        a = a + (e ^ v) & mask
    return ((f ^ d & mask) + c) & mask, ((e ^ b) + a) & mask


def pad(data):
    return data + bytes(-len(data) % 16)


def with_banks(rom, start, banks):
    """The ROM with its asset banks replaced. The game finds them through the table in front of them."""
    ends = [0]
    for bank in banks:
        ends.append(ends[-1] + len(bank))
    block = struct.pack(f">{len(ends) + 1}I", len(banks), *ends) + b"".join(banks)
    if start + len(block) > len(rom):
        raise SystemExit("the new data does not fit into the ROM")
    out = bytearray((rom[:start] + block).ljust(len(rom), b"\xFF"))
    struct.pack_into(">2I", out, 0x10, *header_checksums(out))
    return bytes(out)


def replace_entries(assets, name, new, added=()):
    """{bank: data, its table: data} with some entries replaced, {number: data}, and others added at the end"""
    data, starts, table = assets[name], assets.offsets(name), name + "_table"
    out, ends = bytearray(), [0]
    parts = [pad(new[n]) if n in new else data[a:b] for n, (a, b) in enumerate(zip(starts, starts[1:]))]
    for part in (*parts, *map(pad, added)):
        out += part
        ends.append(len(out))
    words = struct.pack(f">{len(ends)}I", *ends)
    rest = assets[table][4 * len(starts):] if not added else pad(words + b"\xFF" * 4)[len(words):]
    return {name: bytes(out + data[starts[-1]:]), table: words + rest}


def tile(entry):
    """(x, y, width, height, pixels) of a piece of a picture"""
    info, rgba = A.texture_frames(entry)[0]
    return (*struct.unpack_from(">2b", entry, 3), info["width"], info["height"], rgba)


def frames(released, early, views, size=(0, 0)):
    """A texture with one frame per view, made of early tiles, in the place of a released one. The early numbers are larger, so
    all frames get the size of the largest, but at least this size; the game reads it from the header."""
    pictures = []
    for tiles in views:
        _, _, width, height, rgba = A.compose([tile(early[n]) for n in tiles])
        rows = [rgba[i:i + width * 4] for i in range(0, len(rgba), width * 4)]
        while not any(rows[-1][3::4]):
            rows.pop()
        while not any(rows[0][3::4]):
            rows.pop(0)
        pictures.append((width, rows))
    width, height = max(size[0], *(w for w, _ in pictures)), max(size[1], *(len(rows) for _, rows in pictures))
    if width * height > 1024:
        raise SystemExit("the numbers are too large for the texture memory")
    out = b""
    for w, rows in pictures:
        left, top = (0, 0) if any(size) else ((width - w) // 2, (height - len(rows)) // 2)
        rows = [b""] * top + [bytes(left * 4) + row for row in rows] + [b""] * (height - top - len(rows))
        pixels = pad(b"".join(row.ljust(width * 4, b"\0") for row in rows))
        header = bytearray(released[:0x20])
        header[0:2] = width, height
        struct.pack_into(">H", header, 0x16, 0x20 + len(pixels))
        header[0x1D] = 0        # not compressed
        out += header + pixels
    return out


def fits(entry, target):
    layout = lambda e: [(i["width"], i["height"], i["format"]) for i, _ in A.texture_frames(e)]
    return layout(entry) == layout(target)


def scale_coordinates(data, level, scales):
    """A model whose texture coordinates fit textures of another size, {texture number: (horizontal, vertical factor)}, or
    None if it uses none of them. Coordinates count texels, so they grow with the texture."""
    out, changed = bytearray(data), False
    if level:
        textures, segments = struct.unpack_from(">2I", data)
        ntex, count = struct.unpack_from(">2h", data, 0x18)
        meshes = [struct.unpack_from(">4I", data, segments + 0x44 * k)[1::2] +
                  struct.unpack_from(">h", data, segments + 0x44 * k + 0x20) for k in range(count)]
    else:
        textures, _, triangles = struct.unpack_from(">3I", data)
        ntex, _, _, nbatches = struct.unpack_from(">4h", data, 0x22)
        meshes = [(triangles, struct.unpack_from(">I", data, 0x38)[0], nbatches)]
    numbers = [struct.unpack_from(">I", data, textures + 8 * k)[0] for k in range(ntex)]
    for triangles, batches, count in meshes:
        for k in range(count):
            batch = batches + 12 * k
            texture = data[batch]
            if texture == 0xFF or numbers[texture] not in scales:
                continue
            first, = struct.unpack_from(">h", data, batch + 4)
            end, = struct.unpack_from(">h", data, batch + 16)
            for t in range(triangles + 16 * first, triangles + 16 * end, 16):
                uv = [round(v * f) for v, f in zip(struct.unpack_from(">6h", data, t + 4), scales[numbers[texture]] * 3)]
                if min(uv) < -0x8000 or max(uv) > 0x7FFF:
                    raise SystemExit(f"texture {numbers[texture]}: the coordinates of a model become too large")
                struct.pack_into(">6h", out, t + 4, *uv)
                changed = True
    return bytes(out) if changed else None


def larger_door(released, points):
    """The released door with the corner points of the door in Dinosaur Planet, which are 1.1 times as far out."""
    out, (start,), (count,) = bytearray(released), struct.unpack_from(">I", released, 4), struct.unpack_from(">h", released, 0x24)
    for at in range(start, start + 10 * count, 10):
        wanted = [1.1 * v for v in struct.unpack_from(">3h", released, at)]
        distance, point = min((sum((a - b) ** 2 for a, b in zip(p, wanted)), p) for p in sorted(points))
        if distance > 4:
            raise SystemExit("the two doors do not match")
        struct.pack_into(">3h", out, at, *point)
    return bytes(out)


def repainted(released, width, height, rgba):
    """A texture entry with the header of a released one and other pixels."""
    info, _ = A.texture_frames(released)[0]
    if (info["width"], info["height"]) != (width, height) or info["format"] not in ("RGBA16", "RGBA32"):
        raise SystemExit("a texture of Dinosaur Planet does not fit")
    if info["format"] == "RGBA16":
        words = [(r >> 3) << 11 | (g >> 3) << 6 | (b >> 3) << 1 | a >> 7 for r, g, b, a in struct.iter_unpack("4B", rgba)]
        rgba = struct.pack(f">{len(words)}H", *words)
    header = bytearray(released[:0x20])
    struct.pack_into(">H", header, 6, struct.unpack_from(">H", header, 6)[0] & ~0x400)     # lines are stored plainly
    struct.pack_into(">H", header, 0x16, 0x20 + len(rgba))
    header[0x1D] = 0                                        # not compressed
    return bytes(header) + rgba


def build(assets, demo=None, dino=None, parts=PARTS, use=()):
    """demo: {file name: data}; dino: files of the ROM by number; use: ((entry of TEX.bin, texture), ...) on top"""
    parts = [p for p in parts if {"early": demo, "after": dino, "own": True}[PARTS[p][0]]]
    textures, flat = assets.entries("textures_3d"), assets.entries("textures_2d")
    new, scales, sprites, added, position, models, changed = {}, {}, {}, [], {}, {}, {}
    if demo:
        starts = offsets(demo["TEX.tab"])
        early = [demo["TEX.bin"][a:b] for a, b in zip(starts, starts[1:])]
        for source, target in TEXTURES if "textures" in parts else ():
            if not fits(early[source], textures[target]):
                raise SystemExit(f"texture {source} does not fit into the place of {target}; is this another build of the demo?")
            new[target] = early[source]
        for source, target in (*(OLDER if "older" in parts else ()), *use):
            old, now = A.texture_frames(early[source]), A.texture_frames(textures[target])
            if len(old) != len(now):
                raise SystemExit(f"texture {source} has another number of pictures than {target}")
            new[target] = early[source]
            factors = tuple(old[0][0][k] / now[0][0][k] for k in ("width", "height"))
            scales.pop(target, None)
            if factors != (1, 1):
                scales[target] = factors
        for number, (views, centred) in {**(RACE if "race" in parts else {}), **(SPRITES if "sprites" in parts else {})}.items():
            anchor, first, ends = struct.unpack_from(">2h", assets.entries("sprites")[number], 4), len(flat) + len(added), [0]
            if centred:
                left, top, width, height, _ = A.compose([tile(early[n]) for n in views[0]])
                anchor = left + width // 2, top + height // 2
            for tiles in views:
                added += [early[n] for n in tiles]
                ends.append(ends[-1] + len(tiles))
            # first texture, frames, centre, 0, 0, then the first tile of each frame and the end
            sprites[number] = struct.pack(f">4h2h{len(ends)}B", first, len(views), *anchor, 0, 0, *ends)
        if "race" in parts:
            position[POSITION] = frames(flat[POSITION], early, DIGITS)
            position[ENDINGS[0]] = frames(flat[ENDINGS[0]], early, ENDINGS[1], struct.unpack_from("2B", flat[ENDINGS[0]]))
            word = bytearray(early[LAP[0]])             # same middle as the released word, which is narrower
            word[3], word[4] = (flat[LAP[1]][0] - word[0]) // 2 & 0xFF, 0
            position[LAP[1]] = bytes(word)
        if "text" in parts:
            if demo["FRONTTEXT.tab"][:4] != assets["menu_text_table"][:4]:
                raise SystemExit("the menu text has another number of strings than the ROM")
            changed["menu_text"] = pad(demo["FRONTTEXT.bin"])
            changed["menu_text_table"] = demo["FRONTTEXT.tab"].ljust(len(assets["menu_text_table"]), b"\0")
        if "effects" in parts and "PARTICLES.bin" in demo and "TRIGGERS.bin" in demo:
            data = bytearray(assets["particles"])
            for at in range(0, len(data), 24):
                # the picture stays: its number belongs to another state of the texture bank
                data[at:at + 24] = demo["PARTICLES.bin"][at:at + 4] + data[at + 4:at + 6] + demo["PARTICLES.bin"][at + 6:at + 24]
            changed["particles"] = bytes(data)
            data = bytearray(assets["particle_behaviours"])
            for k in range(67):
                if k not in UNFINISHED:
                    data[160 * k:160 * k + 160] = demo["TRIGGERS.bin"][160 * k:160 * k + 160]
            changed["particle_behaviours"] = bytes(data)
    if "coins" in parts:
        coin = assets.entries("sprites")[COIN]
        sprites[BANANA] = coin
        # one frame only: first texture, count, centre, size, then its first tile and the end
        sprites[STILL] = coin[:2] + struct.pack(">h", 1) + coin[4:12] + bytes((0, 1))
    if "signs" in parts:
        for old, target in SIGNS:
            if not fits(textures[old], textures[target]):
                raise SystemExit(f"texture {old} does not fit into the place of {target}")
            new[target] = textures[old]
    if "snow" in parts:
        for number, frame, raw in D.frames(*(dino[n] for n in D.TEXTURES["TEX1"][:2])):
            for target in SNOW.get(number, ()) if frame == 0 else ():
                new[target] = repainted(textures[target], *D.picture(raw))
    if "doors" in parts:
        door = next(points for number, _, points, _ in D.dino_models(*(dino[n] for n in D.MODELS)) if number == DOOR[0])
        models["object_models"] = {DOOR[1]: larger_door(assets.entries("object_models")[DOOR[1]], door)}
    if scales:
        for name in ("object_models", "level_models"):
            mine = models.setdefault(name, {})
            for number, data in enumerate(assets.entries(name)):
                scaled = data and scale_coordinates(mine.get(number, data), name == "level_models", scales)
                if scaled:
                    mine[number] = scaled
    if new:
        changed |= replace_entries(assets, "textures_3d", new)
    if sprites:
        changed |= replace_entries(assets, "sprites", sprites)
    if position or added:
        changed |= replace_entries(assets, "textures_2d", position, added)
    for name, entries in models.items():
        if entries:
            changed |= replace_entries(assets, name, {n: A.deflate(data) for n, data in entries.items()})
    banks = [changed.get(name, bank) for bank, (name, _) in zip(assets.banks, A.BANKS.values())]
    counts = {"3D textures": len(new), "sprites": len(sprites), "models adapted": sum(map(len, models.values()))}
    return with_banks(assets.rom, VERSIONS[assets.version].assets, banks), counts


def pair(text):
    if not re.fullmatch(r"\d+=\d+", text):
        raise argparse.ArgumentTypeError("expected ENTRY=TEXTURE, for example 526=256")
    return tuple(map(int, text.split("=")))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", type=Path, nargs="?", metavar="DEMO")
    p.add_argument("--dinosaur-planet", type=Path, metavar="ROM")
    p.add_argument("--stage", choices=("early", "after", "both"), default="both")
    p.add_argument("--parts", help="only these, separated by commas")
    p.add_argument("--use", type=pair, action="append", default=[], metavar="ENTRY=TEXTURE",
                   help="also put this entry of the demo's TEX.bin in the place of this texture of the 3D bank")
    p.add_argument("--version", choices=SAME_LAYOUT, default="us_v77")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    parts = [k for k, (stage, _) in PARTS.items() if a.stage in (stage, "both") or (a.stage, stage) == ("early", "own")]
    if a.parts:
        wrong = set(a.parts.split(",")) - set(PARTS)
        if wrong:
            p.error(f"unknown parts: {', '.join(sorted(wrong))}")
        parts = [k for k in parts if k in a.parts.split(",")]
    demo = read_source(a.source) if a.source and a.stage != "after" else None
    dino = D.files(D.load(a.dinosaur_planet)) if a.dinosaur_planet and a.stage != "early" else None
    parts = [k for k in parts if {"early": demo, "after": dino, "own": True}[PARTS[k][0]]]
    if not parts:
        p.error("nothing to do: these parts need the demo or the Dinosaur Planet ROM")
    if a.use and not demo:
        p.error("--use needs the demo")
    if not (A.ROOT / "baseroms" / f"{a.version}.z64").exists():
        raise SystemExit(f"no ROM for {a.version} in baseroms/; see tools/import_rom.py")
    out = a.out or A.ROOT / "build" / f"{a.version}_early.z64"
    out.parent.mkdir(parents=True, exist_ok=True)
    rom, counts = build(A.Assets(a.version), demo, dino, parts, a.use)
    out.write_bytes(rom)
    print(f"{out}\nparts: {', '.join(parts)}")
    print(", ".join(f"{n} {what}" for what, n in counts.items() if n))


if __name__ == "__main__":
    main()
