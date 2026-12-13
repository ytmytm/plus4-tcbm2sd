Ingrid's Back patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Ingrid's Back from [Plus/4 World](https://plus4world.com/software/Ingrids_Back).

# Notes

[Download the D80 image](../ingrids_back.d80?raw=true)

Plus/4 with 64 KB RAM, device 8. All three parts and pictures are on the D80.

```basic
LOAD"*",8
RUN
```

Press Shift at the page prompt, then choose a part.

Leave the disk in when asked for a game or save disk.
I removed `I0` because it unmounts the image on TCBM2SD.

`SAVE` writes sectors with U0. `RESTORE` reads the PRG with TCBMFAST.
There is room for 24 saves. Use up to 16 characters for the name.
Use the same name to overwrite a save. Avoid the game's own filenames.

Don't use VALIDATE. It frees the blocks I reserved for future saves.

RAM save/restore and undo remain available.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64s and builds `../ingrids_back.d80`.

I unpacked the two RLE programs from side 1, patched the loader at `$0572`
in both of them and repacked them with Exomizer.
The loader covers `$5000–$77CE` (entry `$7400`) and skips the
1551 question. The intro covers `$1000–$CFFF` (entry `$5000`). Its first 16 KB
contain the character sets and screens for the opening credits.

## Tests

I traced the original in YaPe with 1551 CPU emulation and checked the
[opening credits](tests/intro.png) and [title picture](tests/title.png)
in VICE. Part 1 starts in the village hall in Little Moaning.

I tried `SAVE`, `NORTH` and `RESTORE` with both drives in VICE.
I could load the save after restarting and switch to part 2.

In the [earlier test](tests/results.json) I compared parts 2 and 3 with
the originals (37,056 bytes each), checked picture 2 and saved a 9 block
PRG. The DEL entries were still there after saving.

[Test results and screenshots](tests/).
