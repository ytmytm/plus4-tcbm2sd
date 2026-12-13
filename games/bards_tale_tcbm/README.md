The Bard's Tale I and II patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Notes

[The Bard's Tale (D80)](../Bards_Tale_I-tcbmfast.zip?raw=true) and
[The Destiny Knight (D82)](../Bards_Tale_II-tcbmfast.zip?raw=true)
each fit on one disk. Mount a writable copy as device 8.

```basic
LOAD"BARDS TALE",8,1
RUN
```

For The Destiny Knight, enter `LOAD"BARDS TALE II",8,1` instead. Space
leaves the introductory sequence. Press S at Utilities to start the game.
Use the guild's usual character and party commands to save to the mounted image.

I disabled Make Disk in the first game. It would overwrite a whole disk and the
character disk is already part of the D80.

# Source

For the first game I used the boot D64 and the protected character G64. For the sequel I used
the four Plus/4 D64s and recovered damaged sectors from the C64 Dungeon
Disk side 1. All the source disks are here. See `sources.sha256`.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE) and `sha256sum`.

## Makefile

`make` builds four ZIPs in `games/`, two for TCBM2SD and two with the
original loaders. The TCBM2SD ZIPs include `release-i.txt` and `release-ii.txt`
respectively. `make clean` removes `build/`.

## Disk I/O

Both games use the TCBM2SD `U0` sector protocol on `$FEF0`–`$FEF3`,
as in the [Dragon Wars D82 loader](../dragon_wars_d82/src/README.md).
The original application track and sector addresses stay intact. The packed
sides add track offsets 0 and 39 in I, and 0, 39, 77 and 112 in II.
The image builder allocates the reserved sectors in the BAM before
adding the BASIC launcher. It checks every packed sector afterward.

### The Bard's Tale

The first game loads its boot and intro through a linked-sector loader at `$FB00`.
The game then replaces that code while initializing its upper-memory
overlays. The runtime patch uses the 1541 loader's two overlay tables
on the boot side at track 17, sectors 0 and 1. It reads the requested
overlay from the character side and preserves the redirection from
`$F800` to `$0400` during page copies. Party writes use the original
character sector locations.

I had to fix two addresses in Mangar's Tower.

- Level 3. Solving the seven-word riddle wrote to `$FAC9` instead of `$06C9`.
  I checked in VICE that the stairs now come up at N9 E3.
- Level 5. The check for the three silver shapes wrote to `$F954` instead of
  `$0554`. You can now go north from N15 E10.

The protected G64 contains odd sectors with custom GCR headers on
tracks 3 through 29, except track 18. The builder decodes those headers
and verifies the data checksums for all 683 sectors. The ordinary D64
copies of that side are missing data. See the [Plus/4 World recovery
thread](https://plus4world.powweb.com/forum/24753).

[Bards_Tale_I-fixed-g64.zip](../Bards_Tale_I-fixed-g64.zip?raw=true) contains
the original boot D64 and a corrected character G64. Both Mangar's Tower
fixes above are included. Only the two operand bytes and their GCR checksums
changed. The original loader, protected headers and Make Disk utility are
intact. Use a writable copy of side B. Both corrected sectors match the
completed D80 campaign image. I haven't played through the original-loader version. The source disks come
from the 2025 `bards_tale(fixed).zip`. To build just this ZIP run

```sh
make ../Bards_Tale_I-fixed-g64.zip
```

### The Destiny Knight

The second game keeps the same loader entry points at `$0200` and `$FB00`. The original
disk-ID check selects the embedded character or dungeon side before
reading the ID sector. Requests that skip the disk-ID check, including the
combat overlay, use the selected side. Some dungeon overlays finish with
a track byte of `$28` or higher. The linked-sector reader preserves that
end-of-stream convention.

The distributed Plus/4 disk 3 repeats the same unrelated block in nine
sectors on track 23. The Dark Domain level 3 riddle starts at 22/18 and
links to 23/0 on both platforms. C64 sector 23/0 ends the stream with a
52-byte payload. Plus/4 sector 23/4 preserves that payload. The builder
restores the original link and payload, and the VICE regression checks all
52 bytes through the loader. [C64 reference disk set](https://bardstale.brotherhood.de/talefiles/2/files/index.html)

The archived Plus/4 G64 also has repeated sector headers and missing
sector numbers on track 23. Two physical blocks have sector ID 13 and
the exact payload repeated across the damaged D64. The archive identifies
this G64 as an attempt to recover the protected disks. [Plus/4 archive](https://www.zimmers.net/anonftp/pub/cbm/plus4/Games/misc/b/Bards_Tale_II_d64.zip)

For the other damaged Dark Domain events, the Makefile uses the included
C64 **Dungeon Disk side 1** D64. The builder verifies the reference track and
restores the exact sectors, including the Dark Lord and the continuation of
the princess encounter. The source images are read only.

[Bards_Tale_II-fixed-d64.zip](../Bards_Tale_II-fixed-d64.zip?raw=true) contains
the four Plus/4 D64 images with nine sectors recovered on disk 3 and
the combat sector repaired on disk 4. Sector 3/9 on disk 4 has 134 corrupt
bytes in the shared combat dispatcher (`$9964–$99E9`). Its intact copies
on disks 2 and 3 are identical. I used one of those copies to fix the crash at `$99CD` when you select
Defend in Oscon’s Fortress.
The ZIP includes notes on the repairs and SHA-256 sums for the sources and
patched disks. I played through the D82. I haven't checked gameplay with
the original loader on the repaired D64s.

To build just this ZIP run

```sh
make ../Bards_Tale_II-fixed-d64.zip
```

## VICE regression test

Build both images, then run `python3 test_vice.py /path/to/Pi1551-project`.
The argument is the directory containing `tools/vice_session.py` and the
TCBM2SD-enabled `build/vice-browser/xplus4`. The test mounts a disposable
copy through the emulated DOS, uses KERNAL LOAD and BASIC RUN, and exits
each intro using the keyboard matrix. It checks I's recovered character-side data and
the two distinct dungeon overlays in II. It also checks that writes
change only the targeted character bytes.

I tried Disk Options and Save Party from the keyboard in both guilds.
Saving `*TEST` changed one sector on each character disk.

## Gameplay replays

Use the same VICE as for the sector tests.

```sh
python3 replay.py /path/to/Pi1551-project 1
python3 replay.py /path/to/Pi1551-project 2 --screenshots /tmp/bt2-replay
```

The runner mounts a disposable copy of the image, starts the original
game and injects keys into its pending-key byte after the keyboard scan.
The checkpoints verify coordinates and can also check facing, area,
dungeon level, loaded overlays and text decoded from the game’s bitmap. Both routes use the parties already on the images. The
Bard’s Tale I plays the Samurai battle through the original combat menu,
orders wine at the Scarlet Bard, and crosses the Cellars to the Sewers.
The Bard’s Tale II prepares a level-64 party, answers both Magic Mouths on
Dark Domain level 3 and descends to level 4. Both replays use the game's
Run command for incidental encounters. Both routes are partial campaigns.

Two additional replays cover the routes to Catacombs level 3 in I and
The Tombs level 2 in II. They start with the on-disk parties and prepare
them at level 64 with maximum attributes, 999 hit points and advanced
spells in the test session. They use the original spells, doors and
quest prompts. These replays end before the final bosses.

```sh
python3 replay.py /path/to/Pi1551-project 1 --route routes/campaign1.json
python3 replay.py /path/to/Pi1551-project 2 --route routes/campaign2.json
```

### Full games

I used `routes/full1.json` on the final D80. I started from a cold boot,
corrected and resumed chapters along the way, collected the Eye, Crystal
Sword, three silver shapes and Onyx Key, solved the tower riddles and
defeated Mangar. After Kylearan gives you the reward and disappears,
you're still in Mangar's Tower at N19 E10.

I made combat easier in the test runs. The script tops up hit points and
spell points, clears harmful conditions, shortens delays and selects the
fastest text speed. It keeps friendly quest characters alive but leaves
quest conditions like the Old Warrior's poisoning alone. It blocks damage
to the party except when fighting a hostile Doppelganger. Then it allows
party attacks and heals only the real characters between rounds. It clears
possession to end those encounters.

In the sequel I also gave the party 32 melee attacks, the maximum hit and damage
bonus and extra Bard songs. The spellcasters have all five schools at level
7 and use Dreamspell. The game handles monster damage, quest rewards,
inventory and map changes.

```sh
python3 replay.py /path/to/Pi1551-project 1 --route routes/full1.json
```

I first played through II while fixing the disks and the replay script.
I resumed from checkpoints during that run. See
`tests/evidence/bardstale2-discovery-run.json`.

I then ran `routes/full2.json` from a cold boot of the final D82.
I collected all seven fragments, turned into Narn, defeated Lagoth Zanta
and 60 Balder Guards, got the King's thanks and returned to the Guild.
I saved and reloaded the winning party there. Only the character side changed.

I corrected the script as I went and recovered from an early defeat in the
game. I didn't load any emulator snapshots or give the party quest items.
A duplicate combat check skipped past the King's first page. I removed
that check. The thanks and quest-complete screens are in
[`bardstale2-final-image-run.json`](tests/evidence/bardstale2-final-image-run.json)
along with the key and checkpoint logs.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/full2.json
```

I used `routes/princess2.json` for the optional Dark Domain quest in II. It covers
MANGAR and PASS, the Winged Creature, both chasms, Watchwood Melody,
the Dark Lord, and the Princess’s return through the dungeon entrance.
I got the Royal Magician’s final message on the D82. I corrected chapters
and reloaded a checkpoint on the way back. See
`tests/evidence/bardstale2-princess-run.json`.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/princess2.json
```

To continue playing and record a new route use

```sh
python3 replay.py /path/to/Pi1551-project 2 \
    --route routes/bardstale2.json --record /tmp/bt2-extended.json \
    --screenshots /tmp/bt2-extended
```

In record mode, enter batches of keys and name each checkpoint. Use
`=` for Return, `_` for Escape, `+` and `-` for the spell offset
controls, and `/512` to let 512 keyboard scans elapse while the game
prints a message. `/text` prints the current
screen text to the terminal. Press Ctrl+D at the key prompt to save the replay. Omit `--route` to record from startup.

Route references are the [Skara Brae map](https://bardstaleonline.com/bt1/maps/skara-brae)
and the [original C64 walkthrough](https://gamefaqs.gamespot.com/c64/564329-the-bards-tale-tales-of-the-unknown-volume-i/faqs/1557)
for I, and the [Tangramayne map](https://bardstaleonline.com/bt2/maps/tangramayne),
the [Dark Domain map](https://bardstaleonline.com/bt2/maps/dark-domain_1)
and [Destiny Knight walkthrough](https://bardstale.brotherhood.de/talefiles/2/docs/BT2-Walkthrough.pdf)
for II. The [C64 command summary](https://www.lemon64.com/doc/bards-tale-2/78)
gives the portal controls, which also work in the Plus/4 port.
