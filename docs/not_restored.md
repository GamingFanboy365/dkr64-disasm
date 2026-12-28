# What could not be restored

[`make early-rom`](star_fox_adventures_demo.md#a-playable-rom-with-the-older-data) puts older *Diddy Kong Racing* data from two later games into
your own ROM. It cannot rebuild the game from them alone. This page lists what is missing in both sources: the ROM of
[*Dinosaur Planet*](dinosaur_planet.md) (1 December 2000) and the disc of the
[E3 2002 demo of *Star Fox Adventures*](star_fox_adventures_demo.md). Everything here therefore comes from your own ROM.

## Missing completely

| What | Notes |
| --- | --- |
| Driving | `racer` and all `vehicle_...` files: car, hovercraft, plane |
| Computer racers | Their code and settings |
| Items and weapons | Balloons, rockets, magnets and shields as code. Pictures of balloons exist |
| Bosses | Code. No boss is among the models found |
| Menus and race display | `menu`, `game_ui`. Their texts and many pictures exist |
| Saved games, Controller Pak ghosts | `save_data` |
| Waves, weather, lights, screen fades | Code. The list of weather pictures and the settings of the particles exist |
| Courses | 53 of 55 level models. The two found are the hub of Dragon Forest and the "Front End" room, a plain box |
| Level headers | All 65: music, vehicles, sky and rules of every level |
| Object maps | All 136: where balloons, racers, zippers and scenery stand |
| Object headers | All 304 |
| Dialogue | What Taj, T.T., Wizpig and the others say |
| Course records | |

## Only a part exists

| What | In the released game | Found | Share |
| --- | ---: | ---: | ---: |
| Functions of the game | 1,627 | 143, most of them changed | 6 % of the bytes |
| Object models | 390 | 23 | 6 % |
| 3D textures, identical | 1,401 | 225 | 16 % |
| 2D textures, identical | 906 | 266 | 29 % |
| Menu text | 186 strings per language | all, 16 in another wording | 100 % |

The functions are the ground floor: start-up, memory, unpacking, fonts, matrices, sound, screen. None of them can be used as it is, because they
were changed for the next game.

## Found, but not put into the ROM

* **423 textures of the demo are in no version of the game.** Only those with a clear counterpart are used. For most of the others nobody knows where they belonged, and
  the released models have no place for them.
* **Two level models** of the demo (tracks 2 and 3) are in no released game either. They were most likely made after it. One is a square that repeats without a seam, the
  size of a landscape block of *Dinosaur Planet*. Loading them was not tried.
* **45 particle behaviours and nine particles** that the released game does not have. Almost all of these behaviours are unfinished, and nothing in the game asks for them.

## What this means for a prototype

The result is the released game with older pictures, texts and signs. It is **not** an early version: how the game played before its release, its older courses
and its rules are in neither source. How the numbers were counted is in
[Could the game be rebuilt from this?](dinosaur_planet.md#could-the-game-be-rebuilt-from-this)
