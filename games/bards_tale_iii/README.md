
Bard's Tale III patched for TCBM protocol (YaPe and TCBM2SD) and TCBM2SD fastloader

by Maciej 'YTM/Elysium' Witkowiak

The [single-image D82 release](../bards_tale_iii_d82/) has its own build and tests.

# Source

Csory's version version from https://plus4world.powweb.com/software/Bards_Tale_III 

# Notes

In the four-D64 release, the TCBM2SD patch is on the Boot disk.

This version is fixed to disk device #8.

## Tools

KickAss

Exomizer compresses the patched boot PRG into a self-extracting Plus/4 loader.
When updating a loader compressed with an older packer, unpack it before
recompressing it with Exomizer.

c1541 (from VICE)

Python 3 adds the patch credit and its horizontal rules to the Boot disk
directory as DEL entries. The text is centered in the 16-character name field.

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

Decompiled autostart. It loads into vector area and loads rest of the data without closing the LOAD.

## `boot1.s`

Startup program. Contains loader code that goes from `$1C00-$1DFF` to `$C800-$CBFF`.

## `boot2.s`

Loader itself, cut from the middle of `boot1.bin`.

## `bardstale3-tcbmfast.asm` Patch

Patch is applied over `boot1.bin` and changes startup slightly: there is no more detection of 1541/1551 and part of autostart (`boot0.s`) are included
to have a file that can be loaded and `RUN` from BASIC.

Patch intercepts calls to Prodos loader and redirects it to patch at `$C800` to read/write single sectors.

Fast block read/write code taken from my earlier GEOS patch.
