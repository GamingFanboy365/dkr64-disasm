# Diddy Kong Racing in Dinosaur Planet

*Dinosaur Planet* is the unreleased Nintendo 64 game that later became Star Fox Adventures. Its developers say that work on it
["began immediately after Diddy Kong Racing was finished"](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game).
A ROM of 1 December 2000 is known, and it still contains whole models, textures, fonts, sounds and code of Diddy Kong Racing. This page
lists them. The game itself is covered by its own project, [dplanet-disasm](https://github.com/GamingFanboy365/dplanet-disasm); none of its data is included here.

Repeat the comparison with your own ROMs (big-endian SHA-1 of the other game: `cb9760b49198f7b754593a01c8ed642211caacde`):

```bash
python3 tools/dinosaur_planet.py path/to/dinosaur_planet.z64
```

The Diddy Kong Racing ROMs are those in `baseroms/`; the figures here come from `us_v77`, `jpn_v79`, `us_v80` and `pal_v80`. Numbers on
the Diddy Kong Racing side are those of `us_v77`.

| What | Result |
| --- | --- |
| Object models | 23 of the 1,028 models come from Diddy Kong Racing. 20 have exactly the same corner points, one is moved up, one has the same shape in another pose, one is 10 % larger |
| Textures | 65 entries (81 frames) with identical pixels, one more that was only reduced from 32 to 16 bits, and two with small changes. 24 more frames are smoke, stored upside down |
| Samples | 70 of the 233 instrument samples are in `MUSIC.bin`, 2 in `AMBIENT.bin`; one of those two is `crowd_cheer_snd`. Three sound effects are the same recordings, encoded again |
| Code | 184 functions of the main program with the same instructions apart from addresses |

"Identical" is Proven by the comparison. Why the data is there is not: it was copied when the new game was begun or later, and much of it is not used.

## Models

| Dinosaur Planet | Diddy Kong Racing | Shows | Used by, in Dinosaur Planet |
| --- | --- | --- | --- |
| 585 | 245, `LevelDoor` | Level door with one round window in the shape of a balloon. **All sizes are 1.1 times those of the released door** | No object |
| 586 | 246, `LevelDoor` | The same door in its normal size | `ExplodingWall`, which is placed in no map |
| 587, 588 | 247, 248, `LevelDoor` | Door with a golden balloon; door with a golden balloon and the window | No object |
| 589 | 249, `LevelDoor` | Door with two golden balloons, with a lighter frame | No object |
| 590 | 241, `Dinosaur3` | Head and neck of the yellow dinosaur, now with joints | No object |
| 591 | 299, `N64logo` | The Nintendo 64 logo of the start-up scene | `N64logo`, and as a stand-in for five others such as `WarpPoint` and `PadLock` |
| 592 | 312, `postforparty` | Two palm trees with the "PARTY" banner | No object |
| 593 | 316, `Rarelogo` | The Rare logo | `Rarelogo` |
| 594 | 317, `WorldKey` | The key of a world, 40 units higher | `PadlockKey`, which is placed in no map |
| 595 | 348, `EffectBox` | Low pyramid, white and red | `EffectBox` |
| 596 | 352, in no object header | Square wooden frame | No object |
| 994 | 288, `checkpoint` | Sign "CHECK" | `checkpoint4` |
| 996 | 289, `midifade` | Sign "MIDI FADE" | `TriggerPlane` |
| 997 | 290, `modechange` and `trigger` | Sign "MODE" | No object |
| 998 | 291, `exit` | Sign "EXIT" | No object |
| 999 | 292, `bonus` | Sign "BONUS" | No object |
| 1000 | 293, `AnimCamera` | Camera | `AnimCamera`, `StaticCamera`, `WalkCamera` |
| 1001 | 294, `Animation` | Marker of an animation point | More than 60 objects that have no picture of their own, from `DummyObject` to `LaserEmitter` |
| 1003 | 296, `rgbalight` and others | Ball that marks a light | The `Trigger...` objects |
| 1002, 1004, 1005 | 295, 297, 298, `rgbalight` | Box, cylinder and cone that mark a light | No object |

So the invisible helpers of the level editor were carried over, and the new game kept using them. Even names stayed: `AnimCamera`, `EffectBox`, `N64logo`, `Rarelogo`.

## Textures

The 2D pictures went to `TEX0.bin`, the 3D ones to `TEX1.bin`. Besides those on the models above:

| Dinosaur Planet | Diddy Kong Racing | Shows |
| --- | --- | --- |
| `TEX0` 0-2, 0x385-0x387 | 2D 0-2, 159-161 | The font of the debug text, and "SubtitleFont" with all 71 letter records |
| `TEX0` 3-5 | 2D 3-5 | Aiming frames |
| `TEX0` 7 | 2D 294, first frame | The "1" of the race position |
| `TEX0` 0x23 | 2D 70 | A leaf |
| `TEX1` 0x4D7, 0xDE7 | 3D 317 | A texture of 12 level models |
| `TEX1` 0x62E, 0x63B | 3D 120 | A texture of 14 level models |
| `TEX0` 0x99, 0xC6, 0xC7 | 2D 623-638, 79-85, 78 | Smoke, upside down. The transparency is the same in every pixel. The new game uses it in many effects |
| `TEX1` 0x45 | 3D 1002 and its unused copy 194 (nearly) | White and light blue. Below, the released picture has more dark dots |
| `TEX1` 0x677 | 3D 928 (nearly) | Shine of the gold trophy, on `KrystalArms`. The same picture, reduced from 32 to 16 bits per pixel |

3D 120, a mist, was also turned into four other textures (`TEX1` 0x69E, 0x7A0, 0xA68, 0xA69), and the placeholder 72 became red (0x11). 3D 1103, the edge of
snow, has a softer shadow there (0xCAC).

## Sound effects

| Dinosaur Planet, `SFX.bin` | Diddy Kong Racing | |
| --- | --- | --- |
| Sample 465 | `explosion1_snd` | Twice the sample rate, but the end is missing. No sound effect uses it |
| Sample 141 | `rocket_engine_snd` | Twice the sample rate, and longer |
| Sample 123 | `ship_malfunc4_snd` | Longer at both ends |

Both games may have them from the same sound library, so they need not be a copy from game to game. No piece of music and no track of
Diddy Kong Racing is in the ROM; 149 sequences and all map blocks were compared.

## Code

*Dinosaur Planet* has a main program and 796 modules that are loaded when needed. The main program is the engine of Diddy Kong Racing,
developed further; the modules, which hold the actual game, are new.

- About 180 functions of the main program can be recognised, more than the exact comparison above suggests, because the other game was compiled for a later
  processor level (it uses "branch likely" instructions, this one almost never does). About 60 of them are unchanged once that is taken out.
- Its split-screen and four-player functions, such as the counterparts of `copy_viewports_to_stack`, `input_assign_players` and `input_swap_id`, are still
  there, but nothing calls them.
- The sine and arc tangent tables (2,064 bytes), the letter positions of the debug font and the tables of the unpacker are the same, and so are 59 strings.
- Its races on snow bikes have numbered gates and places too, but the code is new.

Two things that Diddy Kong Racing has but does not use turn up again:

| Diddy Kong Racing | Dinosaur Planet |
| --- | --- |
| `screenimage_load` and `screenimage_draw` have no caller, and banks 10 and 11 hold no picture | Their successors show the title cards "Sabre's Adventure..." and "Krystal's Adventure...". The files `SCREENS.bin` and `SCREENS.tab` still have the layout the functions here expect: following their steps decodes both pictures to the last byte. This was not tried in a running game |
| The object `InfoPoint`, which shows a message, is placed nowhere | `InfoPoint` is placed eight times. Its code was rewritten |

## Is anything here that Diddy Kong Racing lost?

Very little. Nearly everything is as in the released game, so the parts were taken from it after it was finished and not from an earlier state. Only
the larger door (585), two changed textures (0x45, 0xCAC) and the longer sounds are in none of the four ROMs. Which came first is not known.

For older artwork, the [demo of Star Fox Adventures](star_fox_adventures_demo.md) has much more: 423 textures that are in no released version.

`make early-rom DINO=path/to/dinosaur_planet.z64` puts the door and the two textures into your own ROM; see
[a playable ROM with the older data](star_fox_adventures_demo.md#a-playable-rom-with-the-older-data).

## Could the game be rebuilt from this?

No. *Dinosaur Planet* was made on top of this engine, so it is a fair question, but the racing game was taken out of it. This is how much of `us_v77` can be
found there and in the [demo of Star Fox Adventures](star_fox_adventures_demo.md):

| Part of Diddy Kong Racing | Of | *Dinosaur Planet* | Demo | Together |
| --- | --- | --- | --- | --- |
| Program, functions of the game itself | 1,627 (792,432 bytes) | 143 recognisable (47,504 bytes, 6 %), most of them changed | 0 | 6 % |
| 3D textures, identical | 1,401 | 80 | 190 | 225 (16 %) |
| 2D textures, identical | 906 | 12 | 262 | 266 (29 %) |
| Object models | 390 | 23 | 0 | 23 (6 %) |
| Level models | 55 | 0 | 2, a hub and a plain box | 2 |
| Level headers, object maps, object headers | 65, 136, 304 | 0 | 0 | 0 |
| Menu text | 186 strings per language | 0 | all, 16 in another wording | all |
| Dialogue, course records, computer drivers | | 0 | 0 | 0 |

Textures count if every picture of the entry is there. The two banks of the ROM hold some pictures twice, so these numbers are higher than those of the lists above, which count from
the other side.

Where the 143 functions are, by the file names of the [code map](code_map.md), with their share of the bytes of the file:

| Share | Files |
| --- | --- |
| More than half | `main`, `gzip`, `gzip_asm`, `font`, `audiosfx`, `screen_asset`, `math_util`, `unused_string`, `audiomgr`, `rcp_dkr` |
| 10 to 50 % | `video`, `memory`, `printf`, `camera`, `asset_loading`, `joypad`, `thread30_bgload`, `object_models`, `thread0_epc`, `textures_sprites` |
| 1 to 3 % | `objects`, `thread3_main`, `tracks` |
| Nothing, or a single small function | `racer`, all `vehicle_...` files, `object_functions`, `menu`, `game_ui`, `game`, `save_data`, `particles`, `waves`, `weather`, `audio`, `audio_vehicle`, `audio_spatial`, `collision`, `lights`, `fade_transition`, `game_text` |

So what is left is the ground floor: start-up, memory, unpacking, fonts, matrices, sound, screen. Everything that makes it this game is missing: driving, computer racers,
items, bosses, race display, menus, and every course (the one level that the demo has is the hub of Dragon Forest). That is why [`make early-rom`](star_fox_adventures_demo.md#a-playable-rom-with-the-older-data) starts from your
own ROM and only adds to it.

Recognisable means the same function by its instructions, order, constants and strings, not that it could be used unchanged. Small functions without anything special can be missed, so
the real number is probably a little higher. Another 13 are the task scheduler, which is part of Nintendo's library.

## Limits

- Pictures are compared at the same size only. Smaller, larger or recoloured versions would be missed. Pictures of a single colour were left out.
- Models were compared by their corner points, unscaled, and by textures. A shape that was edited all over is not found.
- The program compares sound by the encoded bytes, so it does not find the three sound effects above. They, the key and the smoke were found with separate, one-time comparisons.
- `pal_v77` needs no comparison of its own: its 50 asset banks are identical to those of `us_v77`.
