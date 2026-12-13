Tass Times in Tonetown patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Plus/4 World](https://plus4world.com/software/Tass_Times_In_Tonetown).

# Notes

[Download the D80 image](../tass_times_in_tonetown.d80?raw=true)

PAL Plus/4 with 64 KB RAM, device 8. Both sides on one D80.

```basic
LOAD"*",8
RUN
```

Wait for [`READY.`](tests/ready.png) after loading, then type `RUN`.
Press a key to leave the animated intro.
Leave the disk in. Use the menu, F1 or `SAVE GAME`, then choose a slot
from 0 to 9. Use `LOAD GAME` to get back to it.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64s and builds `../tass_times_in_tonetown.d80`.

I put the two sides on tracks 1–35 and 40–74 and reserved them in the BAM.
The game saves on the directory track of the data disk, now track 57.
The D80 directory and DEL entries are on track 39.

I removed the LOAD trap at `$0265` and repacked the program at `$2000`
with Exomizer. It now loads at `$1001`. RUN unpacks it and goes to the
relocation loop at `$2BD5`, skipping the 1551 check and drive upload.

`io.asm` replaces the single sector routine at `$C79A`, also used by the logical
512 byte adapter at `$C600`. The fast command sender begins at `$C6B6`, preserving
the keyboard routine's final jump at `$C6B3`. The driver ends before the native
track table at `$C7E0`. The call at `$B9D8`
selects the second track region after the executable files have loaded, replacing
the data disk swap. Decimal mode is cleared for track arithmetic and the caller's
flags are restored.

## Tests

I traced the boot and sector routine in YaPe with 1551 CPU emulation.
I gave the drive five seconds to start before LOAD.

In VICE with both drives I used `SAVE GAME` in the living room, selected
slot 0, went SOUTH to the kitchen and used `LOAD GAME` to get back to
the living room. The DEL entries survived the save.

[Test results and screenshots](tests/).
