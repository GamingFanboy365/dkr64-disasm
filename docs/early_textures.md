# Early textures in the Star Fox Adventures demo

The E3 2002 demo of Star Fox Adventures (GameCube) contains two files that have nothing to do with that game: `TEX.bin`
and `TEX.tab`. They are a complete texture bank from an earlier stage of Diddy Kong Racing. The files are not part of this
repository; everything below was measured on them with the tools here.

## Format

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

Many of the 2D entries without a match are not lost artwork: large images were cut into strips of another size, so they
cannot match piece by piece. The 3D half is where the real differences are.

## What differs

Entry numbers and offsets are decimal and hexadecimal. The descriptions say what the picture shows; which character or
place it belonged to is a reading, and is marked as such.

| Entries | Offsets | Shows |
| --- | --- | --- |
| 452-459 | D6060-D8F40 | Parts of a character with orange eyes, a purple hood with a yellow stripe and a yellow safety pin on white cloth. Nothing like it is in the released game. |
| 502 | 11BD60 | Wooden sign reading "ICICLE ISLAND", a name no released level has |
| 514-517 | 1242E0-125B40 | Four-part sign reading "DINO PARK" in yellow on green |
| 484-486 | 10E320-110360 | Pink and yellow arrow sign in three parts |
| 504-506 | 11D1A0-11E1E0 | Painted scenery: night sky with stars, green bushes, a window in a cloud |
| 558-563, 565, 566, 680, 681 | 142360-148CC0, 1A2580, 1A2DA0 | Blue character with a red belt, large eyes, a dark nose and yellow goggles (reading: an earlier Bumper) |
| 669, 670, 682, 726, 763, 769, 773 | 19C020-1E2620 | Further versions of a blue and white face with a dark nose, drawn at different sizes |
| 616-619 | 16F180-1709E0 | Orange and cream face with a small black eye |
| 673-676 | 19E4A0-19FD00 | Pink skin, an oval black eye, nostrils and a small mouth |
| 683 | 1A3DE0 | Yellow C-shaped buckle on blue |
| 689, 691 | 1A76A0, 1A86E0 | Red cloth with a white pocket and three yellow buttons; "64" in blue on a white disc on red |
| 697-719 | 1AC3A0-1B8060 | Parts of a sandy brown, big-eared animal (reading: a kangaroo; no such character is in the released game) |
| 746-758 | 1D4EC0-1DA640 | Red and yellow faces, a snout, a daisy on turquoise cloth |
| 797-800 | 1FF560-200DC0 | Blue backpack with red straps and yellow buckles; the C-shaped buckle on a green and blue belt (reading: Banjo) |
| 807-810 | 205EA0-208F00 | Horizontal traffic light: green lit, all dark, red lit, yellow lit |
| 737 | 1CDBA0 | Wooden sign reading "GOING DOWN" with an arrow |
| 787 | 1F8C20 | "RAREWARE" in orange letters |
| 628-662 | 177500-198940 | Four panoramic skies and horizons: snowy mountains, ice, sunset, water at sunset |

The development icons are there too (HIT, EXIT, MODE, CHECK, the 2D icons for camera, fog, AI, lights and sound). Most of
those are pixel-identical in the released ROMs, see [unused_content.md](unused_content.md).

## Other files on the same disc

`DB_TEXTURES.bin` and `TRACKS.bin` from the same demo have not been examined yet, so this page makes no claim about them. For a
texture file, the comparison tool gives the answer directly: a high share of identical entries means it comes from Diddy
Kong Racing, and entries that do not decode at all mean another format.
