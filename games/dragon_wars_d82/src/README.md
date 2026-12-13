# Notes

## Tools

Java, KickAss (`../../../loader/tools/KickAss.jar`), Exomizer, c1541,
ACME, ca65, ld65 and Python 3. You'll also need py65 for the editor and mapper test.

## Makefile

`make` assembles `dragon_wars-tcbmfast.asm` to `dragon_wars-d82.prg`,
packs it with Exomizer and copies the finished disk to `games/dragon_wars.d82`.
I kept the TED intro from my D64 patch and changed the sector mapping.

`build_d82.py` reads the five D64s, converts the ending and allocates the
game sectors in the D82 BAM. It checks them again after c1541 writes
`DRAGON WARS`, `GAME` and `EDIT`.

Don't use VALIDATE on this disk. Most of the data has no directory entry.

## Mapping

The entry point is still `$FF9F`. The game passes the side (0..4) in
`$F5DF`, block in `$D8/$D9`, buffer address in `$D6/$D7` and operation in `$D5`.

Each side takes 683 sectors. Blocks 0..663 follow D64 tracks 1..17 and
19..35 in track/sector order. Blocks 664..682 use track 18 backwards,
from sector 18 to 0. Disk 2 uses this space too.

For D82 I use `side * 683 + block` and count sectors on tracks 1..154,
skipping tracks 38 and 39 for DOS. The mapper fits at `$37DD..$37FF` and
in the old loader area. No Hannes RAM needed.

I use the same fast read/write loops as on D64. Send
`U0,operation,track,sector,1` on channel 15 with 0 for read and 2 for write.
Saves go straight to the D82.

## Verification

`make test` runs the 6502 mapper for all 3415 game sectors and 442 paragraph
sectors. It checks the data against the originals and the allocations in the BAM.

For `python3 ../tests/test_vice.py --pi1551 /path/to/Pi1551/Pi1541` use the
`build/vice-browser/xplus4` built by `tools/build_browser_vice_test.py` in Pi1551.
This links VICE with `tcbm_commands.cpp`, `tcbm_bus.cpp` and `tcbm2sd_protocol.cpp`
so the game can use U0. A build with just Parobek or 1551 ROM emulation won't do.

## Paragraph reader on a stock 64 KiB Plus/4

I used my [LinuxDoc source](paragraphs.sgml.gz). The text is split into pages
of 16 lines of 36 characters at build time. The header shows the paragraph
and page numbers. Cursor left/right or J/L turns pages, K/Return/Space exits.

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

I start with a copy of the D82 and copy in the 65 save sectors from
redone's starting party. The replay checks region, coordinates and direction
after each move and uses the game's menus for combat. Screenshots and the
JSONL key log go to `tests/build/campaign-*/`.

Run these from `dragon_wars_d82/`.

```sh
python3 tests/test_campaign.py --pi1551 /path/to/Pi1551/Pi1541 --routes "/path/to/redone/loader/playthrough" \
    --start-reu "/path/to/redone/loader/build/playthrough/start/start.reu"
python3 tests/test_vice.py --pi1551 /path/to/Pi1551/Pi1541 --catalog
```

## Victory in Magan

When you use Namtar's body at the pit, the game loads a separate program
from side 0. I converted its 11 panels to TED colours and replaced the
bitmap and keyboard routines. The falling animation runs in the original
order and the ending is silent.

The replay checks four 8000-byte bitmaps up to “And may that time never pass....”
and then the separate “The End” screen.

## Startup and current-save editor

S loads `GAME` and E loads `EDIT` via KERNAL LOAD. A short routine at
`$7000` lets either program overwrite the startup code. I kept SJ/Amok's
credits in the editor and added my patch credit on the third line.

I unpacked SJ/Amok's editor and adapted its printing, number formatting,
cursor and keyboard routines for TED. The code for characters, skills,
spells, gold, experience and items is original.

Screen RAM is at `$6400`, colour RAM at `$6000`, the wrapper at `$A000`,
characters at `$8000..$88FF` and the item library at `$4000`.
IRQs stay disabled while the editor uses its zero page variables.

The editor reads side 0 blocks `$CD..$D5` via U0. S writes just those nine
sectors and reads them back. R discards the changes and reloads the save.
Q restores the KERNAL workspace for disk I/O and returns to startup.
All three ask for confirmation.

There are 148 free blocks left. A full save takes 65 sectors, so two more
would fit. For now the editor uses the game's own save.

From `dragon_wars_d82/` run

```sh
python3 tests/test_startup_editor.py --pi1551 tests/build/pi1551
```

The test sends keys through the emulated TED keyboard matrix. It cancels
a write, saves an edit, compares the whole D82, reloads the characters
and discards an unsaved edit. It also tries the item library, skills,
spells and 32-bit gold. After Continue it checks the edited attributes
(42 and 43) in the game. Screenshots go to `tests/build/startup-editor/`.

`tests/test_vice.py` also checks Save, Continue after a cold start, the
paragraph reader and reads across sector boundaries.
