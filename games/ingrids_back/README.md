# Ingrid's Back for TCBM2SD

[Download the D80 image](../ingrids_back.d80?raw=true).

Both original sides, all three parts and their pictures fit on one D80. On a
Plus/4 with 64 KB RAM and TCBM2SD, device 8:

```basic
LOAD"*",8
RUN
```

Press Shift at the page prompt, then choose a part.

On TCBM2SD and Pi1551, keep the D80 mounted when asked for a save or game
disk. The game skips the original I0 command, which ejects the image on
TCBM2SD. Pictures and part changes now use the same mounted disk throughout.

SAVE writes sectors via U0. RESTORE loads the named PRG via TCBMFAST.
The D80 reserves space for 24 saves. Use a distinct name of up to 16
characters for each position, avoiding names already used by the game.
Reusing a save name replaces that position. Keep the disk layout intact.
Disk validation can free the blocks reserved for unused slots.

RAM save/restore and undo remain available.

## Build

Requires `acme`, `exomizer` and `c1541`:

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

Both source hashes are checked. The initial loader and its replacement copy
installed by the intro are patched at `$0572`. The build unpacks both RLE
programs directly from side 1 and repacks them with Exomizer.
The loader covers `$5000–$77CE` (entry `$7400`) and skips the
1551 question. The intro covers `$1000–$CFFF` (entry `$5000`). Its first 16 KB
contain the character sets and screens for the opening credits.

## Verification

The original was inspected in YaPe with 1551 CPU emulation. The rebuilt D80
was cold-booted in VICE with the TCBM2SD backend. The [opening credits](tests/intro.png)
and [title picture](tests/title.png) displayed correctly. Selecting part 1
reached the village hall in Little Moaning.

The earlier [test run](tests/results.json) covered the remaining parts and
disk saves. Parts 2 and 3 were read through the native part loader
and compared byte for byte with their original 37,056 byte payloads. The original
picture callback also displayed picture 2. SAVE created a 9 block PRG, and
RESTORE read it and returned to the saved village hall state. DEL credits survived
the save. This is loader and state persistence testing, not a full playthrough.

[Test results and screenshots](tests/). Original:
[Plus/4 World](https://plus4world.com/software/Ingrids_Back).
