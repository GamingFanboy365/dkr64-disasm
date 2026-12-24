# Diddy Kong Racing data in the Star Fox Adventures demo

The E3 2002 demo of Star Fox Adventures (GameCube, build date on the disc: 17 May 2002) still carries files from Diddy Kong
Racing. This page covers only those; the rest of the disc is outside the scope of this repository, and none of its files are
included. Everything below was measured on the files with the tools here.

| File | From Diddy Kong Racing? |
| --- | --- |
| `TEX.bin`, `TEX.tab` | **Yes.** A complete, early texture bank |
| `FRONTTEXT.bin`, `FRONTTEXT.tab` | **Yes.** The menu text in a wording of its own, probably an earlier one |
| `TRACKS.bin`, `TRACKS.tab` | **Two of four models, yes:** the Dragon Forest hub and the "Front End" room. The other two are in no version of the game |
| `DB_TEXTURES`, `DB_TEXTAB`, `DB_PALETTES` | **No link found.** Pictures for some racing game, but no picture and no format in common |

These were found by searching the files on the disc, apart from audio streams and video, for 16-byte runs that also occur in
the unpacked banks of `us_v77`, and by looking at the files that stood out. Data compressed on the disc in another way would be missed.
Two more files stood out but belong to the sequel: `MUSIC.bin` reuses 70 of the 233 instrument samples of the ROM
unchanged, and `FONTS.bin` shares part of the character table of the font "SubtitleFont".

## Extracting them

From your own disc image, or from a folder with the six files:

```bash
make demo-assets DEMO=path/to/demo.iso
```

writes the textures as PNG, the menu text and the two level models as glTF to `assets/star_fox_demo/`, which git ignores. With a
ROM in `baseroms/`, the models get textures and `menu_text/differences.txt` lists the changed strings.

## What is in no version of the game

Compared with all five builds, not only one:

| File | Not in any of the five ROMs |
| --- | --- |
| `TEX.bin` | 423 of 850 textures. 191 are 2D: the early race display, player number labels, balloons, explosions and wheels. 232 are 3D: early characters, signs and scenery. See [What differs](#what-differs) |
| `FRONTTEXT.bin` | 8 strings: English 99, 100 and 151, French 151, German 133, 177, 182 and 183. See [the table](#fronttextbin-menu-text) |
| `TRACKS.bin` | Models 2 and 3, most likely made after the game. Models 0 and 1 are in all five |

"Not in" means that no texture of the same size has the same pixels. The unmatched textures were also searched for as pieces of larger
released pictures (sprites, menu pictures, 3D textures), row by row: only three 3D textures (645, 736, 830) turned up
that way, all with tiny changes. 97 textures are too plain or too transparent for that second search. Two of the identical ones, 521 and 783, exist only in
`us_v77` and `pal_v77`; later builds replaced them.

## A playable ROM with the older data

The demo has no program code of Diddy Kong Racing, neither for the N64 nor for the GameCube (the longest stretch of machine code in common is
16 instructions of a number conversion that the compiler inserts everywhere). So the game cannot be built from it alone. But the older data can be
put into your own ROM:

```bash
make early-rom DEMO=path/to/demo.iso          # writes build/us_v77_early.z64
```

This replaces the menu text, the race position numbers, "FINISH", "GO!", and 20 textures of the 3D bank whose older design is known: arrow
signs in pink instead of blue, Bumper's eyes, the brown fence, sky, water and walls. It works with `us_v77` and `pal_v77`,
whose tables have the same layout as the files of the demo. **The result is not a prototype**, only the released game with older
pictures and words. Checked in the emulator with `us_v77`: it starts, passes the menus and runs a race on Ancient Lake. "FINISH" was only
checked as a picture.

The other textures have no obvious place in the released game.

# TEX.bin: early textures

## Format of the file

`TEX.tab` is a list of 852 big-endian 32-bit offsets into `TEX.bin`: 850 textures, the end offset (0x225400, the size of
`TEX.bin`), and FFFFFFFF. That is the same kind of table the ROM uses. Every one of the 850 entries has the 32-byte texture
header of the released game and decodes without errors. None is compressed, while the released game compresses some.

The file also has the same two halves as the ROM: entries 0-451 are 2D textures (sprites, text, icons) stored top row
first, 452-849 are 3D textures (levels, characters, objects) stored bottom row first. The ROM keeps them in two banks.

## Comparison with the released game

`python3 tools/compare_textures.py TEX.bin TEX.tab --list` compares the first frame of each entry with every texture of the
same size in a ROM (`us_v77` by default):

| | Entries | Identical pixels | Nearly identical | No close match |
| --- | --- | --- | --- | --- |
| 2D | 452 | 261 | 14 | 177 |
| 3D | 398 | 166 | 11 | 221 |
| Total | 850 | 427 | 25 | 398 |

The identical pictures show that the file belongs to this game, the others that it is from an earlier stage of it.

## What differs

Entry numbers and offsets are decimal and hexadecimal. The descriptions say what the picture shows; which character or
place it belonged to is a reading, and is marked as such.

### 2D

Large pictures are cut into strips, which are put together again here with the positions in their headers.

| Entries | Shows |
| --- | --- |
| 14-18, 19-21 | "FINISH" in plain yellow, "GO!" in purple to red with a yellow edge |
| 22, 34-37 | "LAP", 1, 2, 3 and a slash in dark blue |
| 23-33, 41-44 | Race positions 1 to 8 in dark blue with a yellow edge; ST, ND, RD, TH in yellow |
| 45-46 | A long orange stroke |
| 13, 38-40, 67 | Shiny red, green and blue balls |
| 48-66, 126-129 | Black and white shiny spheres in several sizes |
| 143-150 | Balloons with a string and large stars, in four colour pairs |
| 157-180 | "1 PLAYER", "2 PLAYER" and "4 PLAYER" in green, each with that many yellow karts. There is no "3 PLAYER" |
| 258-307 | Two explosions, frame by frame, the larger one with stars |
| 404-435 | Two sets of 16 views of a turning wheel with red spokes. The game has the same two sets, slightly redrawn |
| 436-451 | 16 views of a red and white barrel shape with a dark opening |

### 3D

| Entries | Offsets | Shows |
| --- | --- | --- |
| 452-459 | D6060-D8F40 | Parts of a character with orange eyes, a purple hood with a yellow stripe and a yellow safety pin on white cloth. Nothing like it is in the released game. |
| 502 | 11BD60 | Wooden sign reading "ICICLE ISLAND", a name no released level has |
| 514-517 | 1242E0-125B40 | Four-part sign reading "DINO PARK" in yellow on green |
| 484-486 | 10E320-110360 | Pink and yellow arrow sign in three parts; blue and yellow in the released game (31, 163-165) |
| 553, 554 | 13E2C0, 13F2E0 | Fence of brown wood on grass; 553 is grey in the released game (318) |
| 504-506 | 11D1A0-11E1E0 | Painted scenery: night sky with stars, green bushes, a window in a cloud |
| 558-563, 565, 566, 680, 681 | 142360-148CC0, 1A2580, 1A2DA0 | Blue character with a red belt, large eyes, a dark nose and yellow goggles (reading: an earlier Bumper; the eyes, 561, differ from his released ones, 466, only in the colour around them) |
| 669, 670, 682, 726, 763, 769, 773 | 19C020-1E2620 | Further versions of a blue and white face with a dark nose, drawn at different sizes |
| 616-619 | 16F180-1709E0 | Orange and cream face with a small black eye |
| 673-676 | 19E4A0-19FD00 | Pink skin, an oval black eye, nostrils and a small mouth |
| 683 | 1A3DE0 | Yellow C-shaped buckle on blue |
| 689, 691 | 1A76A0, 1A86E0 | Red cloth with a white pocket and three yellow buttons; "64" in blue on a white disc on red |
| 697, 700, 703, 706, 709, 714, 719, 777 | 1AC3A0-1E56A0 | The skin of a dinosaur in brown. The same nostril, stripes and folds are in the released game in yellow (textures 942, 945, 946, 948, 1050; objects `Dinosaur3` and `SeaMonster`), and the yellow set is in this file too |
| 746-758 | 1D4EC0-1DA640 | Red and yellow faces, a snout, a daisy on turquoise cloth |
| 797-800 | 1FF560-200DC0 | Blue backpack with red straps and yellow buckles; the C-shaped buckle on a green and blue belt (reading: Banjo) |
| 807-810 | 205EA0-208F00 | Horizontal traffic light: green lit, all dark, red lit, yellow lit |
| 737 | 1CDBA0 | Wooden sign reading "GOING DOWN" with an arrow |
| 787 | 1F8C20 | "RAREWARE" in orange letters |
| 628-662 | 177500-198940 | Four panoramic skies and horizons: snowy mountains, ice, sunset, water at sunset |

The development icons are there too (HIT, EXIT, MODE, CHECK, the 2D icons for camera, fog, AI, lights and sound). Most of
those are pixel-identical in the released ROMs, see [unused_content.md](unused_content.md).

# FRONTTEXT.bin: menu text

Same layout as the menu text bank of the ROM: 186 strings each for English, French and German, and an empty Japanese table.
`us_v77` and `pal_v77` also have 186; the later versions have 192. All but 16 strings are the same as in `us_v77`:

| Language | Number | Demo | Released |
| --- | --- | --- | --- |
| English | 99-100 | DOES NOT CONTAIN / THE REQUESTED FILE. | DIFFERENT CONTROLLER / PAK IS INSERTED. |
| English | 151 | NO CONTROLLERS | CONTROLLER 1 NOT CONNECTED |
| French | 151 | NO CONTROLLERS | MANETTE 1 DEBRANCHEE |
| French | 181 | GAME PAK BONUSES | BONUS LOGICIEL |
| German | 133 | PAUSE OPTIONEN | PAUSEMENUE |
| German | 151 | KEINE CONTROLLER | CONTROLLER 1 NICHT GEFUNDEN! |
| German | 169-173, 177 | Ghost data warning, with the typo "Solite" and "konnen" | Reworded: "Sollte", "koennen" |
| German | 181 | GAME PAK BONUSES | GAME PAK BONUSSE |
| German | 182-183 | SUBTITLES AN / SUBTITLES AUS | UNTERTITEL AN / UNTERTITEL AUS |

Eight of these are in no build (see above). The others are found elsewhere: German 151 and 169-173, with the typing error, are exactly the text of
`jpn_v79`, `us_v80` and `pal_v80`.

This is probably older than the first release: it has English words in the French and German text, and
"konnen" for "koennen", which every build has corrected. In that case the later builds went back to the older German warning
and `us_v77` and `pal_v77` have a version of their own. The file has no date, so the order is not proven.

# TRACKS.bin: level models

The file holds four level models, compressed exactly like those in the ROM (little-endian size, 09, raw deflate). Vertices and
triangles have the same layout too. The structures around them differ: the header is 30 bytes long and has no minimap
data, a segment takes 64 bytes instead of 44, a batch 10 instead of 0C (hexadecimal).

`python3 tools/compare_tracks.py TRACKS.bin TRACKS.tab` gives:

| Track | Vertices | Triangles | Textures | Result |
| --- | --- | --- | --- | --- |
| 0 | 1332 | 871 | 46 | **Level model 2, the Dragon Forest hub.** Every vertex, colour, triangle, texture coordinate and drawing flag is identical |
| 1 | 26 | 12 | 2 | **Level model 16, "Front End"**, a plain box. Identical as well |
| 2 | 1581 | 1131 | 29 | Two round clearings joined by a pass, on a flat square. No vertex in common with any level model |
| 3 | 2120 | 1796 | 3 | Three separate winding strips, one of them a canyon wall. No vertex in common with any level model |

So tracks 0 and 1 are not early versions. They are the finished models, repackaged for another engine. Their texture lists
support that: each entry has the same size and surface type as in the released model, but new numbers, which mostly
follow the order of the released 3D bank (1 for 14, 2 for 20, 8 for 64 and so on up to 175). That points to a smaller texture bank made
from the finished game. The bank itself was not found: the numbers fit neither `TEX.bin` nor the ROMs directly.

Track 2 uses the same numbers for 12 of its 29 textures, each with the same size and format as in track 0, so it was
built at least partly with Diddy Kong Racing textures. Track 3 uses 177-179, just past the highest number in track 0. Shapes were also compared
regardless of position, rotation and scale; no level model has more than 6 % of the triangle shapes of either.
They are therefore most likely new models made after the game, for its successor (Probable), and not cut tracks.

# DB_TEXTURES

29 pictures of up to 32 x 32 pixels in a simpler format: a list of offsets, then an 8-byte header per picture, 16-bit colour, and
for one picture a separate palette file. They show a flame pattern, twice with a white "Q" on it, a wheel hub,
a pipe, a metal grille, skin with an eye, a mouth and an ear, a red and white kerb, and edges between grass, earth, sand and rock.

The theme looks like a kart race (a reading), but nothing ties the set to Diddy Kong Racing. No picture resembles one of the same size in the
ROMs (`us_v77`, `jpn_v79`) or in `TEX.bin`: the closest pairs are plain skin and ground colours. The format is not used by the game either. Whether
it belonged to an early test for Diddy Kong Racing, to its successor, or to something else cannot be told from the
files.
