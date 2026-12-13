The Goonies patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Csory's 1551 version from https://plus4world.powweb.com/software/Goonies

# Notes

[Download The Goonies (D80)](../goonies.d80?raw=true)

PAL Plus/4, device 8.

```basic
LOAD"GOONIES",8
RUN
```

Press Space at the crack intro, then use fire on joystick port 2 to start the game.

The 1551 version has its own table of sector chains for the title, game
and rooms. I made each chain a file and used the game's two letter keys
as filenames for TCBMFAST. I kept the title and unpackers.

I traced the first key and load address in YaPe with a 1551. In VICE
I checked the intro, title and first room. The game loads `AA`, `GO`,
`LD`, `TI` and `LH`.

## Tools

Python 3, ACME, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../goonies.d80`.
