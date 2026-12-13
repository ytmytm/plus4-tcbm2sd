Myth V6.4/C patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Plus/4 World](https://plus4world.com/software/Myth), `myth_working.d64`.

# Notes

[Download the D80 image](../myth.d80?raw=true)

PAL Plus/4 with 64 KB RAM, device 8.

```basic
LOAD"*",8
RUN
```

Press Space to start Pandemon.

This is a **preview**. The second world (Infernal) loads and hangs, just
as on the original. There are also problems with the graphics and room
boundaries. High scores aren't saved to disk.

Typing MYTH during play gives you unlimited lives. It replaces
`DEC $5A0F` at `$21EA` with `BIT $5A0F`. Without it the counter goes
from 0 to 255 and the display gets corrupted on the next death.
I found the same code in the original.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../myth.d80`.

I saved 64 KB of RAM in `startup.bin.exo` at the first `$FFD5` call from
`$16AC` with `A=0, X=$8E, Y=$16, SP=$F6, P=$26`. The bootstrap restores the zero page, pending stack and TED setup,
then resumes LOAD. It is packed with Exomizer and reads the native core from
`CORE`. The active filename loader at `$0578` and its installation source at
`$1081` are both replaced with TCBMFAST.

## Tests

I traced the loader in YaPe with 1551 CPU emulation. In VICE I started
Pandemon and checked that the routine at `$1600` loads `1.` correctly.
I compared the whole file with the original. [Test results and screenshots](tests/).
