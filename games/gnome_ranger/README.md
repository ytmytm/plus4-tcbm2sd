Gnome Ranger patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Gnome Ranger from [Plus/4 World](https://plus4world.com/software/Gnome_Ranger).

# Notes

[Download the D80 image](../gnome_ranger.d80?raw=true)

Plus/4 with 64 KB RAM, device 8. All three parts and pictures are on the D80.

```basic
LOAD"*",8
RUN
```

Leave the disk in when asked for a game or save disk.
I removed `I0` because it unmounts the image on TCBM2SD.

`SAVE` writes sectors with U0. `RESTORE` reads the PRG with TCBMFAST.
There is room for 24 saves. Use up to 16 characters for the name.
Use the same name to overwrite a save. Avoid the game's own filenames.

Don't use VALIDATE. It frees the blocks I reserved for future saves.

RAM SAVE, RAM RESTORE, OOPS and the original diary question remain available.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64s and builds `../gnome_ranger.d80`.

I patched the loader at `$0572` twice, once in the loader itself and
once in the copy installed by the intro. I repacked both with Exomizer
and changed the intro entry from `$1010` to `$100D`.
`loader-native.prg.exo` and `intro-native.prg.exo` hold the unpacked native programs
at `$6000–$77CE` (entry `$7400`) and `$5000–$CFFF` (entry `$5000`).

## Tests

I traced the original loader in YaPe with 1551 CPU emulation. In VICE I
checked the opening picture and text and compared parts 2 and 3 with
the originals (37,056 bytes each).

I tried `SAVE`, `EAST`, `RESTORE` and loading the save again after a restart
in VICE with both drives. [Test results and screenshots](tests/).
