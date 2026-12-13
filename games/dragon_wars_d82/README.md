Dragon Wars patched for TCBM2SD and Pi1551 (D82)

by Maciej 'YTM/Elysium' Witkowiak

# Source

Dragon Wars from [Plus/4 World](https://plus4world.powweb.com/software/Dragon_Wars).

# Notes

I put all five disk sides and the 147 paragraphs on [one D82](../dragon_wars.d82?raw=true).
It works on a standard 64 KB Plus/4. The game reads and writes sectors with `U0`.
Leave the disk mounted when saving.

Mount it as device 8.

```basic
LOAD"DRAGON WARS",8,1
RUN
```

Press S for the original intro or E for the character editor.
The U/UTILS option in the intro still doesn't work.

## Paragraphs

I typed all this in twice. Back in April 1996 I borrowed the manual for a week
or so, typed the paragraphs in GEOS GeoWrite, formatted them and printed them.
A few months later I lost the disk. All I had left was the printout.

So I typed it all in again, this time in [LinuxDoc](src/paragraphs.sgml.gz),
so that others could play Dragon Wars too. Now you don't even need the printout.

When the game asks you to read a paragraph, it comes up on screen.
Use cursor left/right or J/L to turn pages. K, Return or Space takes you back
to the game.

## Character editor

I adapted SJ/Amok's editor for the Plus/4. It includes the item library
and works on the current save. Save the game before restarting to use it.

- 1–4 selects a character. The editing keys are on the screen.
- X goes back to the character list.
- S writes the characters to disk after you confirm with Y. The editor reads them back to check the write.
- R reloads the characters from disk.
- Q returns to the startup screen.

Press S there and choose Continue to play with the edited characters.

## Ending

I converted the C64 ending to TED. The epilogue is silent.

I tested the game on a real Plus/4 with an Arduino TCBM2SD. I tested the new
startup and editor in the emulator.

See [src/README.md](src/README.md) for the Makefile, disk layout and the
walkthrough all the way to The End.
