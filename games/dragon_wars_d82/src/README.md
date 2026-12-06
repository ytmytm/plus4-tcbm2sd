# D82 build

`dragon_wars-tcbmfast.asm` is the active source, derived from the copied TCBM2SD
version. It retains the TED intro and patches the sector mapper. Tools: Java,
KickAss (`../../../loader/tools/KickAss.jar`), Exomizer, c1541, ACME, ca65, ld65 and Python 3.
The mapping test also requires py65.

`make` produces `dragon_wars-d82.prg`, its SFX executable, and
`dragon_wars-d82.d82`. `build_d82.py` reads the five original D64s without
modifying them, translates the separate victory resource for TED, formats the D82,
allocates native data in its BAM, and adds the
SFX as the first and only directory file, `DRAGON WARS`. It verifies every
native sector again after c1541 writes that file. Do not DOS-validate the image:
native game sectors are deliberately allocated without directory entries.

## Mapping

The game supplies side 0..4 at `$F5DF`, block at `$D8/$D9`, buffer pointer at
`$D6/$D7`, and operation at `$D5`; the entry remains `$FF9F`.

Each side occupies 683 sectors. Native blocks 0..663 use D64 tracks 1..17 and
19..35 in ascending track/sector order; blocks 664..682 use track 18 sectors
18..0 in reverse order. Preserving that tail also preserves the original disk
2 data. No source sectors or save bytes are discarded.

The packed index is `side * 683 + block`. Its D82 position is obtained by
walking tracks 1..154, skipping the whole of tracks 38 and 39 for DOS. All
zones on both surfaces use the normal D82 geometry. The mapper occupies
`$37DD..$37FF` and the existing high loader space; it does not allocate game
heap memory or use Hannes RAM. Native block parameters remain unchanged.

The inherited TCBM fast read/write loops send `U0,operation,track,sector,1` over
channel 15, with operation 0 for reads and 2 for writes. The save therefore
updates the currently mounted D82, with no external save file.

## Verification

`make test` executes the assembled 6502 mapper for all 3415 native sectors and all 442 paragraph sectors and checks
source bytes, BAM reservations and native block preservation.

`python3 ../tests/test_vice.py` uses the existing production Pi1551 backend:

```
/mnt/batibat/Maciejdev/plus4/Pi1551/Pi1541/build/vice-browser/xplus4
```

This executable links VICE to `tcbm_commands.cpp`, `tcbm_bus.cpp` and
`tcbm2sd_protocol.cpp` from Pi1551. It is the TCBM2SD-compatible DOS backend,
including raw `U0` read/write, rather than a 1551 ROM-only drive emulator.
Its builder is `tools/build_browser_vice_test.py` in that project. The existing
Parobek builds alone do not include this backend.

The Pi1551 revision used for development could interpret a final sector byte
in the range `$81..$84` as a command before the Plus/4 observed ACK.
`tests/pi1551-fast-write.patch` fixes the drive-side handshake. Apply it in the
Pi1541 source tree before relinking that revision. The prepared local build
is available as `tests/build/pi1551`. From the game directory use
`python3 tests/test_vice.py --pi1551 tests/build/pi1551` to check all four
values, native Save and a cold Continue. The same option works for the catalog
and campaign tests.

The test uses a disposable D82 under `../tests/build/run/`, mounts it through
DOS `CD:GAME.D82`, and uses stock KERNAL LOAD through the TCBM bus. No game
sectors are injected from the host. It checks U0 reads against original D64
bytes, an exact one-sector write/readback and restoration, then continues the
original intro and native game through Begin, confirmation, party acceptance,
and Purgatory (Y=13, X=20, region=1, facing=2). Logs, screenshots and results are kept in the
same directory. The monitor needs loopback TCP access.

Override local paths with `--pi1551`, `--vice-data`, and `--rom`. The default
ROM/data locations are `/usr/local/share/vice`. The native game always loads
from the mounted image. The focused paragraph regression sets the party at
Y=14, X=20, facing north and walks onto the event. The matrix backend presses
L, J, both horizontal cursor keys and K. The test checks the displayed text,
bitmap equality after paging back, and byte-exact RAM restoration. A native
Save followed by a new emulator process and Continue checks the persisted
position and the paragraph event on the saved tile.
The optional `--catalog` run invokes the native reader for each of the 147
numbers in that running game, comparing all displayed body text with the
transcription and checking restoration after each entry.

## Paragraph reader on a stock 64 KiB Plus/4

The packed English text comes from Maciej Witkowiak's LinuxDoc transcription
in redone (`loader/paragraphs/source.sgml.gz`). It is encoded offline at
36 characters by 16 body lines per screen. The reader uses the horizontal cursor keys or J/L for paging,
K/Return/Space to close, and shows the current paragraph and page in the header.

The mapper uses logical side 5 for 442 additional sectors. Blocks 0..3 hold
the overlay and padding, 4..5 the paragraph index, and 6 onward the 147
sector-aligned text streams. Paragraph reads go through the same mounted D82
and TCBM2SD U0 routine as game data. Each read fills a single 256-byte buffer.

The native parser captures a numbered “Read paragraph” event before displaying
its prompt. It suspends the VM, borrows SUBS1 pages `$0D00..$10FF` and runs
the reader there. Closing restores those four pages from side 0 blocks
`$004A..$004D`, redraws the game and restores its disk parameters. The native
heap upper bound is lowered by one page to `$F400` for the permanent hooks.
The overlay, buffer, and restoration use stock Plus/4 RAM.

## Campaign replay

The optional replay starts Plus/4 from a cold mount of a private D82.
It copies only the 65 save sectors from redone's prepared starting party.
Coordinates, region and facing are checked against the route after each move.
Regular encounters use the game's combat menus. Reader screens, chapter images
and a per-key JSONL log are written under `tests/build/campaign-*/`.

From `dragon_wars_d82/` run:

```sh
python3 tests/test_campaign.py --routes "/path/to/redone/loader/playthrough" \
    --start-reu "/path/to/redone/loader/build/playthrough/start/start.reu"
python3 tests/test_vice.py --catalog
```

## Victory in Magan

Using Namtar's body at the pit loads a separate program from native side 0.
The D82 builder translates this resource's 11 original illustrated and text
panels to TED bitmap colors. Its original scene order and timed falling
animation call a Plus/4 bitmap renderer and TED keyboard interrupt. The
ending runs silently. The replay checks four distinct 8000-byte screen images,
up to “And may that time never pass....”, followed by the separate “The End” screen.
