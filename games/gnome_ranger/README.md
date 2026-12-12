# Gnome Ranger for TCBM2SD

[Download the D80 image](../gnome_ranger.d80?raw=true).

Both original sides, all three parts and their pictures are on one D80. Use a
Plus/4 with 64 KB RAM and TCBM2SD, device 8:

```basic
LOAD"*",8
RUN
```

Filename loading uses TCBMFAST. Native disk SAVE uses standard TCBM; RESTORE uses TCBMFAST. Both use the same
mounted image; leave it selected when the game asks for a save or game disk. RAM SAVE,
RAM RESTORE and OOPS remain available. The game's original diary question is
retained. Sixteen free directory entries precede the framed, centered DEL credits.

## Build

Requires `acme`, `exomizer` and `c1541`:

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

Both original disk hashes are checked. The initial loader and the replacement
loader installed by the intro are patched at `$0572`. Both programs are repacked
with Exomizer, adjusting the intro entry from `$1010` to `$100D`.
`loader-native.prg.exo` and `intro-native.prg.exo` hold the unpacked native programs
at `$6000–$77CE` (entry `$7400`) and `$5000–$CFFF` (entry `$5000`).

## Verification

The original loader was inspected in YaPe with 1551 CPU emulation. The rebuilt
D80 cold boots in VICE with the TCBM2SD backend and displays the opening picture
and text. Parts 2 and 3 were loaded through the native part loader and compared
byte for byte with the original 37,056 byte payloads. Disk SAVE and RESTORE were
tested through the game's prompts. This covers loading and state persistence,
not a complete playthrough of the adventure.

[Test results and screenshots](tests/). Original:
[Plus/4 World](https://plus4world.com/software/Gnome_Ranger).
