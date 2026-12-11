# D82 build

`dragon_wars-tcbmfast.asm` is the active source, derived from the copied TCBM2SD
version. It retains the TED intro and patches the sector mapper. Tools: Java,
KickAss (`../../../loader/tools/KickAss.jar`), Exomizer, c1541, ACME, ca65, ld65 and Python 3.
The editor build and mapping test also require py65.

`make` produces `dragon_wars-d82.prg`, its SFX executable, and
`dragon_wars.d82`, copied to `games/dragon_wars.d82` for download. `build_d82.py` reads the five original D64s without
modifying them, translates the separate victory resource for TED, formats the D82,
allocates native data in its BAM, and adds the
startup as the first directory file, `DRAGON WARS`, followed by the compressed
`GAME` and `EDIT` programs. It verifies every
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


## Startup and current-save editor

The public loader is a small BASIC-launchable program showing the underlined
game title and YTM/Elysium credits. S loads `GAME`; E loads `EDIT`, using KERNAL LOAD
from the same mounted D82. A handoff at `$7000` allows the compressed
programs to replace the loader before execution.

The editor's three header rows retain the SJ/Amok copyright and show
"Patched by YTM/Elysium". Menu redraws and confirmation messages preserve
all three rows.

The editor build depacks the supplied SJ/Amok program, preserving its original
character, skill, spell, gold, experience and item editing logic. The build
adapts its text output, numeric formatting, cursor positioning and keyboard
input for TED. Its screen and color RAM occupy `$6400` and `$6000`. The wrapper
runs at `$A000`, characters at `$8000..$88FF`, and the bundled item library at
`$4000`. IRQs remain masked while the UI owns its original zero-page variables.

Opening the editor reads side 0 blocks `$CD..$D5` through TCBM2SD U0. S asks
for confirmation and writes only those nine character sectors, then reads them
back for verification. R asks before discarding edits and rereading the current
save. Q asks before returning to startup, where S and native Continue
resume the saved game. A KERNAL workspace snapshot restores ordinary disk I/O
for this handoff. The item library is bundled with the executable.

The finished image has 148 free DOS blocks. Two additional complete saves of
65 sectors each would fit with 18 blocks left. The editor currently operates
on the game's existing save area.

Run the public-entry regression from the game directory with

```sh
python3 tests/test_startup_editor.py --pi1551 tests/build/pi1551
```

This test uses physical TED matrix input for startup and the original editor
UI, checks cancelled writes, compares the complete D82 after an edit, rereads
the save, discards an unsaved edit and returns through startup to the game.
It checks the built-in item browser and assignment, edits skills, spells and
32-bit gold without saving them, and checks the edited 42/43 attributes in
the native game overview after Continue. It captures each editor page under
`tests/build/startup-editor/`. Run `tests/test_vice.py` for the native Save,
cold Continue, paragraph reader and sector-boundary regressions.
