# The Bard's Tale I and II for Plus/4 and TCBM2SD

Each game has one writable disk image. The Bard's Tale uses D80 and The
Destiny Knight uses D82. Mount the image on TCBM2SD device 8, then run:

```basic
LOAD"BARDS TALE",8,1
RUN
```

For The Destiny Knight, enter `LOAD"BARDS TALE II",8,1` instead. Space
leaves the introductory sequence. Press S at Utilities to start the game.
Use the guild's usual character and party commands to save to the mounted image.

## Build

Run from this directory with Python 3, ACME and VICE's `c1541`. The inputs
are the original Plus/4 releases. For I, use the boot D64 and the protected
character G64 from the 2025 recovery. For II, pass the four D64s in order.

```sh
python3 build.py 1 /path/to/bards_tale_a.d64 /path/to/bards_tale_b.g64 \
    -o bardstale1-tcbmfast.d80

python3 build.py 2 /path/to/"Bard's Tale II - disk "{1,2,3,4}.d64 \
    -o bardstale2-tcbmfast.d82
```

The Make Disk path in I is disabled because it writes an entire floppy.
The combined image already contains the writable character disk.

## Disk I/O

Both games use the TCBM2SD `U0` sector protocol on `$FEF0`–`$FEF3`,
as in the [Dragon Wars D82 loader](../dragon_wars_d82/src/README.md).
The original application track and sector addresses stay intact. The packed
sides add track offsets 0 and 39 in I, and 0, 39, 77 and 112 in II.
The image builder allocates the reserved sectors in the BAM before
adding the BASIC launcher. It checks every packed sector afterward.

I loads its boot and intro through a linked-sector loader at `$FB00`.
The game then replaces that code while initializing its upper-memory
overlays. The runtime patch uses the 1541 loader's two overlay tables
on the boot side at track 17, sectors 0 and 1. It reads the requested
overlay from the character side and preserves the redirection from
`$F800` to `$0400` during page copies. Party writes use the original
character sector locations.

The protected G64 contains odd sectors with custom GCR headers on
tracks 3 through 29, except track 18. The builder decodes those headers
and verifies the data checksums for all 683 sectors. The ordinary D64
copies of that side are missing data. See the [Plus/4 World recovery
thread](https://plus4world.powweb.com/forum/24753).

II keeps the `$0200` to `$FB00` loader ABI throughout. The original
disk-ID check selects the embedded character or dungeon side before
reading the ID sector. The original overlay table also identifies
requests for the boot side. Some dungeon overlays finish with a track
byte of `$28` or higher. The linked-sector reader preserves that
end-of-stream convention.

## VICE regression test

Build both images, then run `python3 test_vice.py /path/to/Pi1551-project`.
The argument is the directory containing `tools/vice_session.py` and the
TCBM2SD-enabled `build/vice-browser/xplus4`. The test mounts a disposable
copy through the emulated DOS, uses KERNAL LOAD, and exits each intro using
the keyboard matrix. It checks I's recovered character-side data and
the two distinct dungeon overlays in II. It also checks that writes
change only the targeted character bytes.

Both guilds were also tested through the keyboard using Disk Options
and Save Party. On the disposable images, saving `*TEST` changed
one sector on the embedded character side of each game.
