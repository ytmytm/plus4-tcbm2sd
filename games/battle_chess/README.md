Battle Chess 1551 patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Ceekay's [Battle Chess 1551](https://plus4world.powweb.com/software/Battle_Chess_1551).

# Notes

[Battle Chess na jednym D80](../battle_chess.d80?raw=true)

Both sides on one D80. Use device 8.

```basic
LOAD"BATTLE CHESS",8
RUN
```

Press Space to skip each of the two intro screens. I skipped the disk
copier altogether. The game selects side A or B and saves on the same D80.

## Tools

Python 3, ACME, c1541 (from VICE)

## Makefile

`make` checks both original D64s and builds `../battle_chess.d80`.

## Loader

I put side A on tracks 1–35 and B on 40–74, kept the sector numbers and
reserved both sides in the BAM. KERNAL loads the first PRG. From then on
the game reads and writes sectors with U0.

At `$23c9` I kept the original buffer pointer and the option to skip the
start of the sector. The raster interrupt still switches the TED clock.
I removed two writes to the old loader.

## Tests

Use the same patched VICE as for Dragon Wars D82.

```sh
python3 -B tests/test_vice.py /path/to/xplus4
```

The test boots a copy of the D80 and calls the game's Save and Load
routines from the monitor on the initial board. It changes two bytes
in RAM before loading, compares all 256 bytes afterwards and checks
that only sector 74/10 changed on disk.
