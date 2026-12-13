Bard's Tale III patched for TCBM protocol (YaPe and TCBM2SD) and TCBM2SD fastloader

by Maciej 'YTM/Elysium' Witkowiak

The [single-image D82 release](../bards_tale_iii_d82/) has its own build and tests.

# Source

Csory's version from https://plus4world.powweb.com/software/Bards_Tale_III

# Notes

In the four-D64 release, the TCBM2SD patch is on the Boot disk.

This version is fixed to disk device #8.

## Tools

KickAss

Exomizer

c1541 (from VICE)

Python 3 adds the following DEL entries to the Boot disk directory.

```text
----------------
  PATCHED FOR
   TCBM2SD BY
YTM/ELYSIUM 2026
----------------
```

## Makefile

`make` builds `bardstale3-tcbmfast.d64` and zips it together with the original
disks 2–4 (Character, Dungeon A and Dungeon B).

## `boot0.s`

The original autostart loads over the vectors and keeps LOAD open to read the rest.

## `boot1.s`

Startup code. Copies the loader from `$1C00-$1DFF` to `$C800-$CBFF`.

## `boot2.s`

The loader itself, cut out of `boot1.bin`.

## `bardstale3-tcbmfast.asm`

I patched `boot1.bin`, skipped the 1541/1551 detection and included part of
`boot0.s` so you can LOAD and RUN the game from BASIC.

I redirect the ProDOS loader calls to `$C800` to read and write single sectors.
The fast block routines come from my earlier GEOS patch.
