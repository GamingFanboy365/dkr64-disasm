# Diddy Kong Racing (N64) disassembly

A matching disassembly of all five retail builds of *Diddy Kong Racing* for the Nintendo 64.
Every build is split into named source files and reassembles to a byte-identical ROM.

| `VERSION` | Release | Build stamp in the ROM | SHA-1 (big-endian `.z64`) |
|---|---|---|---|
| `us_v77` (default) | USA (En,Fr) 1.0 | Version 7.7 29/09/97 15.00 | `0cb115d8716dbbc2922fda38e533b9fe63bb9670` |
| `pal_v77` | Europe (En,Fr,De) 1.0 | Version 7.7 29/09/97 15.00 | `dd5d64dd140cb7aa28404fa35abdcaba33c29260` |
| `jpn_v79` | Japan | Version 7.9 14/10/97 19.40 | `23ba3d302025153d111416e751027cef11213a19` |
| `us_v80` | USA (En,Fr) 1.1 | Version 8.0 27/10/97 12.30 | `6d96743d46f8c0cd0edb0ec5600b003c89b93755` |
| `pal_v80` | Europe (En,Fr,De) 1.1 | Version 8.0 27/10/97 12.30 | `b7f628073237b3d211d40406aa0884ff8fdd70d5` |

## Progress

<!-- progress:begin -->
| Version | Documentation progress | ROM match | Functions named | Functions described | Globals named |
|---|---|---|---|---|---|
| `us_v77` USA (En,Fr) | `███████████░░░░░░░░░` **57.3%** | 100% | 91.4% | 0.0% | 80.7% |
| `pal_v77` Europe (En,Fr,De) | `███████████░░░░░░░░░` **57.3%** | 100% | 91.4% | 0.0% | 80.6% |
| `jpn_v79` Japan | `███████████░░░░░░░░░` **56.9%** | 100% | 90.9% | 0.0% | 80.0% |
| `us_v80` USA (En,Fr) (Rev 1) | `███████████░░░░░░░░░` **57.3%** | 100% | 91.4% | 0.0% | 80.7% |
| `pal_v80` Europe (En,Fr,De) (Rev 1) | `███████████░░░░░░░░░` **57.3%** | 100% | 91.4% | 0.0% | 80.7% |
<!-- progress:end -->

How these are counted: [docs/progress.md](docs/progress.md).

**No ROM data is included.** The assembly and assets are generated on your machine from your own dump.

## Building

```bash
sudo apt install make python3-venv binutils-mips-linux-gnu
```

Put one or more of your own dumps in `baseroms/` (any name; `.z64`, `.v64`, `.n64` or zipped), then:

```bash
make setup
```

```bash
make VERSION=us_v77
```

`make -j4 check-all` builds and verifies all five versions; `make help` lists the rest.
The disassembly appears in `asm/<version>/`.

## Documentation

* [ROM layout](docs/rom_layout.md) and [asset banks](docs/assets.md)
* Differences between the five versions: [code](docs/versions_code.md), [assets](docs/versions_assets.md)
* Tables: [levels](docs/data/levels.md), [objects](docs/data/objects.md), [music and sounds](docs/data/audio.md)
* [Self checks](docs/self_checks.md): how the game detects changes to itself
* [Early textures](docs/early_textures.md) left in the Star Fox Adventures demo
* [Debugging](docs/debugging.md): scripted emulator runs with the symbol names

## Thanks

A big thank you to **[DavidSM64/Diddy-Kong-Racing](https://github.com/DavidSM64/Diddy-Kong-Racing)** and everyone
who contributed to it. Their CC0 decompilation is the source of most symbol names and of the file splits used here.

## License

[CC0 1.0](LICENSE) for everything in this repository. The game itself belongs to its respective owners.
