# Tass Times in Tonetown for TCBM2SD

[Download the D80 image](../tass_times_in_tonetown.d80?raw=true).

Both original sides fit on one D80. On a PAL Plus/4 with 64 KB RAM and TCBM2SD,
device 8:

```basic
LOAD"*",8
RUN
```

Wait for [`READY.`](tests/ready.png) after loading, then type `RUN`.
Press a key to leave the animated intro.
Executable and data disk selection is automatic. Sector reads and writes use
TCBMFAST. Save through the original menu, F1 or `SAVE GAME`, and select a slot
0–9. Type `LOAD GAME` to restore a slot. Keep the D80 mounted for saves
and restores. The original data side reserves its directory track for saved
states, mapped to D80 track 57. TCBM2SD's directory and DEL credits use track 39.

## Build

Requires Python 3, ACME, Exomizer and VICE's `c1541`.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

Both source hashes are checked. Original tracks 1–35 are mapped to D80 tracks
1–35 and 40–74 and reserved in the BAM. The original sector data remains intact;
the patched boot file is allocated outside those sectors. The build removes the
original `$0265` LOAD trap and repacks the `$2000` payload with Exomizer.
The BASIC program loads at `$1001`. RUN unpacks the payload and enters the
native relocation loop at `$2BD5`, skipping the 1551 probe and drive upload.

`io.asm` replaces the single sector routine at `$C79A`, also used by the logical
512 byte adapter at `$C600`. The fast command sender begins at `$C6B6`, preserving
the keyboard routine's final jump at `$C6B3`. The driver ends before the native
track table at `$C7E0`. The old 1551 server upload is skipped. The call at `$B9D8`
selects the second track region after the executable files have loaded, replacing
the data disk swap. Decimal mode is cleared for track arithmetic and the caller's
flags are restored.

## Verification

The original boot and `$C79A` interface were inspected in YaPe with 1551 CPU
emulation. Allow the drive CPU to finish its cold startup before issuing LOAD;
the test used five seconds of warmup. The final D80 boots in VICE with TCBM2SD,
displays the living room and kitchen pictures and descriptions, saves slot 0 in
the living room, moves SOUTH to the kitchen and restores the living room. The
framed DEL credits are preserved. This verifies loading and saving, not the full
adventure. [Test results and screenshots](tests/).

Original: [Plus/4 World](https://plus4world.com/software/Tass_Times_In_Tonetown).
