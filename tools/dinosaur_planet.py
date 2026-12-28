#!/usr/bin/env python3
"""Find what the unreleased Dinosaur Planet (Nintendo 64, 1 December 2000) still has of Diddy Kong Racing.

usage: dinosaur_planet.py ROM [--png DIR]

ROM is your own copy of that game. Its textures, object models and sound samples are compared with those of every Diddy Kong Racing ROM
in baseroms/. --png writes the textures that are nearly the same, next to the released ones. See docs/dinosaur_planet.md.
"""
import argparse
import hashlib
import struct
from pathlib import Path

import assets as A
import audio
from compare_textures import visible
from import_rom import normalise
from models import ObjectModel
from versions import VERSIONS

SHA1 = "cb9760b49198f7b754593a01c8ed642211caacde"
TABLE, DATA = 0xA4970, 0xA4AA0          # number of files and their offsets; start of the files
SOUND = {"AUDIO": 0x01, "SFX": 0x03, "AMBIENT": 0x05, "MUSIC": 0x07}
MODELS = 0x2E, 0x2F                    # offsets, models
TEXTURES = {"TEX0": (0x28, 0x27, "2d"), "TEX1": (0x25, 0x24, "3d")}     # offsets, textures, bank of the same kind
NEAR = 4.0                              # mean difference per channel, of 255
SMALLEST = 256                          # bytes; shorter samples are left out


def load(path):
    rom = normalise(path.read_bytes())
    if rom is None or hashlib.sha1(rom).hexdigest() != SHA1:
        raise SystemExit(f"{path} is not the Dinosaur Planet ROM with SHA-1 {SHA1}")
    return rom


def files(rom):
    """The files of the ROM by number; it has no names for them."""
    count, *offsets = A.unpack("76I", rom, TABLE)
    if count != 74:
        raise SystemExit("unexpected file table")
    return [rom[DATA + a:DATA + b] for a, b in zip(offsets, offsets[1:])]


def frames(table, data):
    """(number, frame, unpacked texture). The top byte of an offset is the number of frames, each packed on its own."""
    offsets = A.unpack(f"{len(table) // 4}I", table)
    offsets = offsets[:offsets.index(A.END)]
    for number, (start, end) in enumerate(zip(offsets, offsets[1:])):
        entry, count = data[start & 0xFFFFFF:end & 0xFFFFFF], start >> 24
        starts = [A.unpack("I", entry, 8 * k)[0] for k in range(count)] if count > 1 else [0]
        for frame, at in enumerate(starts):
            yield number, frame, A.inflate(entry, at)


def picture(raw):
    """(width, height, pixels). The header is that of Diddy Kong Racing with 12-bit sizes."""
    width, height = raw[0] | raw[0x1B] >> 4 << 8, raw[1] | (raw[0x1B] & 15) << 8
    fmt = A.TEXTURE_FORMATS[raw[2] & 15]
    if raw[6] & 1:                      # smaller copies follow a 32 x 32 picture; the height counts them
        height = width
    if fmt != "CI4":
        return width, height, A.to_rgba(raw[0x20:], fmt, width, height, True)
    size = width * height // 2
    row, lines = width // 2, []
    for y in range(height):
        line = raw[0x20 + y * row:0x20 + (y + 1) * row]
        lines.append(b"".join(line[x + 4:x + 8] + line[x:x + 4] for x in range(0, row, 8)) if y & 1 else line)
    palette = [A.RGBA16[v] for v in A.unpack("16H", raw, 0x20 + size)]
    return width, height, b"".join(palette[b >> 4] + palette[b & 15] for line in lines for b in line)


def released(versions):
    """{bank: {size: {pixels: name}}} of all versions; the first version that has a picture names it."""
    banks = {}
    for version in versions:
        rom = A.Assets(version)
        for bank in ("2d", "3d"):
            for number, entry in enumerate(rom.entries(f"textures_{bank}")):
                for frame, (info, rgba) in enumerate(A.texture_frames(entry) if entry else ()):
                    name = f"{bank} {number}" + (f" frame {frame}" if frame else "")
                    banks.setdefault(bank, {}).setdefault((info["width"], info["height"]), {}).setdefault(
                        visible(rgba), name if version == versions[0] else f"{name} ({version})")
    return banks


def sums(rgba):
    step = max(4, len(rgba) // 64)
    return [sum(rgba[i:i + step]) for i in range(0, len(rgba), step)]


def near(rgba, known):
    """(mean difference, name) of the closest picture, or None. The sums of parts can never differ by more than the
    parts themselves, so they rule out nearly every candidate."""
    mine, limit, best = sums(rgba), NEAR * len(rgba), None
    for name, other, parts in known:
        if sum(map(abs, map(int.__sub__, mine, parts))) <= limit:
            total = sum(map(abs, map(int.__sub__, rgba, other)))
            if total <= limit:
                limit, best = total, (total / len(rgba), name, other)
    return best


def compare_textures(dino, versions, out=None):
    """[(texture, frame, width, height, difference, name in Diddy Kong Racing)]"""
    banks, known = released(versions), {}
    for bank, other in (("2d", "3d"), ("3d", "2d")):    # look in the bank of the same kind first
        known[bank] = {size: {**banks[other].get(size, {}), **banks[bank].get(size, {})}
                       for size in banks["2d"].keys() | banks["3d"].keys()}
    parts = {bank: {size: [(name, rgba, sums(rgba)) for rgba, name in group.items()] for size, group in sizes.items()}
             for bank, sizes in known.items()}
    found = []
    for bank, (table, data, kind) in TEXTURES.items():
        for number, frame, raw in frames(dino[table], dino[data]):
            width, height, rgba = picture(raw)
            colours = len(set(A.unpack(f"{len(rgba) // 4}I", rgba)))
            if (width, height) not in known[kind] or colours < 2:
                continue                # plain areas agree by chance
            rgba, same = visible(rgba), known[kind][width, height]
            tries = rgba, A.flip(rgba, width)       # one bank of the older game is stored bottom row first
            match = next(((0.0, same[t], t, t) for t in tries if t in same), None)
            if not match and colours >= 6:
                close = [(*n, t) for t in tries if (n := near(t, parts[kind][width, height]))]
                if not close:
                    continue
                match = min(close, key=lambda c: c[0])
            if not match:
                continue
            difference, name, other, mine = match
            found.append((f"{bank} {number:#x}", frame, width, height, difference, name))
            if out and difference:
                rows = [p[y * width * 4:(y + 1) * width * 4] for y in range(height) for p in (mine, other)]
                out.mkdir(parents=True, exist_ok=True)
                (out / f"{bank}_{number:04x}_{frame}.png").write_bytes(A.png(width * 2, height, b"".join(rows)))
    return found


def dino_models(table, data):
    """(number, texture numbers, corner points, triangles)"""
    offsets = A.unpack(f"{len(table) // 4}I", table)
    offsets = offsets[:offsets.index(A.END)]
    for number, (start, end) in enumerate(zip(offsets, offsets[1:])):
        m = A.inflate(data[start:end], 8)
        textures, vertices = A.unpack("2I", m)
        count, triangles = A.unpack("2h", m, 0x62)
        yield (number, {A.unpack("I", m, textures + 8 * i)[0] for i in range(m[0x73])},
               {A.unpack("3h", m, vertices + 16 * i) for i in range(count)}, triangles)


def compare_models(dino, version, textures):
    """The released object model that is most like each model: at least nine tenths of the corner points of both, or three
    textures in common (textures: {number in TEX1: number in the 3D bank}). Rows: (model, points, triangles, released
    models that are equally like it, points and triangles of the first, points in common, textures in common)"""
    known = []
    for number, entry in enumerate(A.Assets(version).entries("object_models")):
        if entry:
            m = ObjectModel(entry)
            known.append((number, {v[:3] for v in m.mesh.vertices}, len(m.mesh.triangles), {t[0] for t in m.textures}))
    found = []
    for number, used, points, triangles in dino_models(*(dino[n] for n in MODELS)):
        released, best = {textures[t] for t in used if t in textures}, {}
        for other, theirs, count, refs in known:
            common, pictures = len(points & theirs), len(released & refs)
            if len(theirs) >= 6 and common * 10 >= 9 * max(len(theirs), len(points)) or pictures >= 3:
                best.setdefault((pictures, common, count == triangles), []).append((other, len(theirs), count))
        if best:
            (pictures, common, _), same = max(best.items())
            found.append((number, len(points), triangles, [n for n, *_ in same], *same[0][1:], common, pictures))
    return found


def compare_samples(dino, versions):
    """{bank of Diddy Kong Racing: [number of samples, {file: [samples, bytes]}]}"""
    result = {}
    for kind in ("sequence", "sound"):
        samples = set()
        for version in versions:
            parts = dict(zip(A.AUDIO_PARTS, A.Assets(version).entries("audio")))
            _, waves = audio.parse_bank(parts[f"{kind}_ctl"])
            samples |= {parts[f"{kind}_tbl"][w["base"]:w["base"] + w["size"]] for w in waves.values()}
        samples = {s for s in samples if len(s) >= SMALLEST}
        hits = {}
        for name, number in SOUND.items():
            sizes = [len(s) for s in samples if s in dino[number]]
            if sizes:
                hits[name] = [len(sizes), sum(sizes)]
        result[kind] = [len(samples), hits]
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("rom", type=Path)
    p.add_argument("--png", type=Path, metavar="DIR")
    a = p.parse_args()
    versions = [v for v in VERSIONS if (A.ROOT / "baseroms" / f"{v}.z64").exists()]
    if not versions:
        raise SystemExit("no Diddy Kong Racing ROM in baseroms/; see tools/import_rom.py")
    dino = files(load(a.rom))
    print("compared with", ", ".join(versions))
    found = compare_textures(dino, versions, a.png)
    for texture, frame, width, height, difference, name in found:
        print(f"{texture:11}{f'frame {frame}' if frame else '':9} {width:3}x{height:<3} "
              f"{'identical' if not difference else f'near {difference:.1f}':10} {name}")
    print(f"{sum(not f[4] for f in found)} identical, {sum(f[4] > 0 for f in found)} nearly the same")
    textures = {int(t.split()[1], 16): int(name.split()[1]) for t, *_, name in found
                if t.startswith("TEX1") and name.startswith("3d") and "(" not in name}
    for number, points, triangles, other, theirs, count, common, pictures in compare_models(dino, versions[0], textures):
        print(f"model {number:4}: {points:3} points, {triangles:3} triangles; released {', '.join(map(str, other))}: {theirs:3}, {count:3}; "
              f"{common:3} points and {pictures} textures in common")
    for kind, (count, hits) in compare_samples(dino, versions).items():
        print(f"{kind} samples: {count}; also in "
              + (", ".join(f"{n}: {c} ({b:,} bytes)" for n, (c, b) in hits.items()) or "no file"))


if __name__ == "__main__":
    main()
